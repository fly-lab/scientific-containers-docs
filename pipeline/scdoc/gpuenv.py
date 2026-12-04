"""GPU environment and CPU-vs-GPU validation of the GPU image lines: collects the host facts, probes the image, runs the comparison scripts."""
from __future__ import annotations

import datetime as dt
import json
import os
import platform
import re
import shutil
import subprocess
from pathlib import Path

from .common import CATALOG, ROOT, lines, load_yaml
from .ledger import latest_entries
from .sh import run

GPU = CATALOG / "gpu"
RESULTS = CATALOG / "gpu-validation"
# line -> (container env, probes, validation script)
SPEC = {
    "gromacs-cuda": {"env": {}, "probes": [("bash", "probe-gromacs.sh")], "validate": ("bash", "validate-gromacs.sh")},
    "free-energy": {"env": {}, "probes": [("python", "probe-openmm.py")], "validate": ("python", "validate-openmm.py")},
    "ml-qsar": {"env": {"HOME": "/tmp", "NUMBA_CACHE_DIR": "/tmp/numba", "OMP_NUM_THREADS": "2"}, "probes": [("python", "probe-torch.py")], "validate": ("python", "validate-admet.py")},
    "esm": {"env": {"HOME": "/tmp", "NUMBA_CACHE_DIR": "/tmp/numba"}, "probes": [("python", "probe-torch.py")], "validate": ("python", "validate-esm.py")},
    "gnina": {"env": {"HOME": "/tmp"}, "probes": [("bash", "probe-gnina.sh"), ("python", "probe-torch.py")], "validate": ("bash", "validate-gnina.sh")},
}


# additional steps that are merged into the existing result file of a GPU host (key in the JSON, interpreter, script)
EXTRA = {"gromacs-cuda": [("validation_long", "bash", "validate-gromacs-long.sh")], "esm": [("weights", "bash", "probe-esm-weights.sh")]}


def merge_extra(path: Path, results: dict) -> None:
    doc = json.loads(path.read_text())
    for key, val in results.items():
        if key == "weights":
            doc["image_probe"] = [p for p in doc["image_probe"] if p.get("kind") != "esm_weights"] + [val]
        else:
            doc[key] = val
    path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


def extra_local(line_id: str) -> Path | None:
    steps = EXTRA.get(line_id)
    if not steps:
        return None
    spec = SPEC[line_id]
    ls = {l["id"]: l for l in lines()}
    line = ls[line_id]
    entries = latest_entries([load_yaml(f) for f in sorted((CATALOG / "ledger").glob("*/*.yaml"))])
    e = entries[(line_id, line["tag"])]
    digest = e["platforms"].get("linux/amd64", e["digest_index"])
    ref = f"{line['repository']}@{digest}"
    host = host_facts()
    slug = re.sub(r"[^a-z0-9]+", "-", f"{host['gpu_name']}-local".lower()).strip("-")
    path = RESULTS / line_id / f"{slug}.json"
    res = {key: in_image(ref, spec["env"], (interp, script)) for key, interp, script in steps}
    merge_extra(path, res)
    print(f"gpu-extra: {line_id} -> {path.relative_to(ROOT)} ({', '.join(res)})")
    return path


def sh(cmd: list[str]) -> str:
    p = subprocess.run(cmd, capture_output=True, text=True)
    return (p.stdout or p.stderr).strip() if p.returncode == 0 else ""


def host_facts(gpu: bool = True) -> dict:
    q = sh(["nvidia-smi", "--query-gpu=name,driver_version,compute_cap,memory.total", "--format=csv,noheader,nounits"]) if gpu else ""
    name, drv, cc, mem = [x.strip() for x in q.splitlines()[0].split(",")] if q else ("none (CPU only)", "", "", "0")
    header = sh(["nvidia-smi"]).splitlines() if gpu else []
    cuda_max = ""
    for l in header[:6]:
        m = re.search(r"CUDA (?:UMD )?Version:\s*([0-9.]+)", l)
        if m:
            cuda_max = m.group(1)
    smi_ver = ""
    for l in header[:6]:
        m = re.search(r"NVIDIA-SMI\s+([0-9.]+)", l)
        if m:
            smi_ver = m.group(1)
    kernel = platform.release()
    cpu = ""
    try:
        for l in open("/proc/cpuinfo"):
            if l.startswith("model name"):
                cpu = l.split(":", 1)[1].strip()
                break
    except OSError:
        pass
    di = sh(["docker", "info", "--format", "{{.ServerVersion}}|{{.OperatingSystem}}"]).split("|")
    ctk = sh(["nvidia-ctk", "--version"]).splitlines()[0] if shutil.which("nvidia-ctk") else ""
    wsl = "microsoft" in kernel.lower()
    return {"gpu_name": name, "compute_capability": cc, "memory_mib": int(mem or 0), "driver_version": drv, "nvidia_smi_version": smi_ver, "driver_max_cuda_version": cuda_max,
            "kernel": kernel, "wsl2": wsl, "docker_version": sh(["docker", "--version"]), "docker_engine": di[0] if di else "", "docker_host_os": di[1] if len(di) > 1 else "",
            "container_toolkit": ctk or ("Docker Desktop built-in GPU support (no nvidia-ctk in the WSL distribution)" if "Docker Desktop" in (di[1] if len(di) > 1 else "") else "not detected"),
            "cpu": cpu}


def in_image(ref: str, env: dict, entry: tuple[str, str]) -> dict:
    interp, script = entry
    cmd = ["docker", "run", "--rm", "--gpus", "all", "-v", f"{GPU}:/v:ro"]
    for k, v in env.items():
        cmd += ["-e", f"{k}={v}"]
    cmd += ["--entrypoint", interp, ref, f"/v/{script}"]
    p = run(cmd, check=False, quiet=True, timeout=3600)
    out = (p.stdout or "").strip().splitlines()
    for l in reversed(out):
        if l.startswith("{"):
            return json.loads(l)
    raise RuntimeError(f"{script} gave no JSON (exit {p.returncode}):\n{(p.stdout + p.stderr)[-1500:]}")


def collect(line_id: str, provider: str = "local") -> Path:
    ls = {l["id"]: l for l in lines()}
    line = ls[line_id]
    spec = SPEC[line_id]
    entries = latest_entries([load_yaml(f) for f in sorted((CATALOG / "ledger").glob("*/*.yaml"))])
    e = entries[(line_id, line["tag"])]
    digest = e["platforms"].get("linux/amd64", e["digest_index"])
    ref = f"{line['repository']}@{digest}"
    run(["docker", "pull", "--platform", "linux/amd64", ref], quiet=True)
    host = host_facts()
    probes = [in_image(ref, spec["env"], p) for p in spec["probes"]]
    validation = in_image(ref, spec["env"], spec["validate"])
    doc = {
        "schema": "gpu-validation/1", "line": line_id, "repository": line["repository"], "tag": line["tag"], "registry_digest_linux_amd64": digest,
        "collected": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "provider": {"name": provider, "runtime": "Docker Desktop with WSL2" if host["wsl2"] else "Docker Engine"},
        "host": host, "image_probe": probes, "validation": validation,
        "statement": "CPU and GPU results are compared within stated numerical differences; bitwise identical results are not claimed. Only the listed GPU and driver were tested.",
    }
    slug = re.sub(r"[^a-z0-9]+", "-", f"{host['gpu_name']}-{provider}".lower()).strip("-")
    out = RESULTS / line_id / f"{slug}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"gpu: {line_id} -> {out.relative_to(ROOT)}")
    return out


BENCH = {"gromacs-cuda": {"mode": "gpu", "gpus": True}, "gromacs-cpu": {"mode": "cpu", "gpus": False}}
BENCHDIR = CATALOG / "gpu-benchmark"
# side studies of the GROMACS GPU image: script in catalog/gpu, result directory, vCPUs on Modal, key of the result inside the JSON file
STUDIES = {
    "ntomp": {"script": "bench-gromacs-ntomp.sh", "root": "gpu-benchmark", "dir": "gromacs-cuda-ntomp", "vcpu": 16, "key": "benchmark"},
    "mps-validate": {"script": "validate-gromacs-mps.sh", "root": "gpu-validation", "dir": "gromacs-cuda-mps", "vcpu": 8, "key": "validation"},
}


def bench_local(line_id: str, threads: int = 8, parallel: bool = False, penv: dict | None = None, pdir: str = "parallel", study: str | None = None) -> Path:
    """GROMACS ns/day benchmark of one image on this machine (GPU image with the GPU, CPU image without)."""
    ls = {l["id"]: l for l in lines()}
    line = ls[line_id]
    b = BENCH[line_id]
    entries = latest_entries([load_yaml(f) for f in sorted((CATALOG / "ledger").glob("*/*.yaml"))])
    e = entries[(line_id, line["tag"])]
    digest = e["platforms"].get("linux/amd64", e["digest_index"])
    ref = f"{line['repository']}@{digest}"
    run(["docker", "pull", "--platform", "linux/amd64", ref], quiet=True)
    host = host_facts(gpu=b["gpus"])
    cmd = ["docker", "run", "--rm"] + (["--gpus", "all"] if b["gpus"] else []) + ["-v", f"{GPU}:/v:ro", "-e", f"BENCH_MODE={b['mode']}", "-e", f"BENCH_THREADS={(penv or {}).get('BENCH_THREADS', 2) if parallel else threads}"] + [x for k, v in (penv or {}).items() if k != "BENCH_THREADS" for x in ("-e", f"{k}={v}")] + (["-e", f"QUICK={os.environ['QUICK']}"] if os.environ.get("QUICK") else []) + ["--entrypoint", "bash", ref, "/v/" + (STUDIES[study]["script"] if study else "bench-gromacs-parallel.sh" if parallel else "bench-gromacs.sh")]
    p = run(cmd, check=False, quiet=True, timeout=7200)
    bench = None
    for l in reversed((p.stdout or "").splitlines()):
        if l.startswith("{"):
            bench = json.loads(l)
            break
    if bench is None:
        raise RuntimeError(f"benchmark gave no JSON (exit {p.returncode}):\n{(p.stdout + p.stderr)[-1500:]}")
    doc = {"schema": "gpu-benchmark/1", "line": line_id, "repository": line["repository"], "tag": line["tag"], "registry_digest_linux_amd64": digest,
           "collected": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
           "provider": {"name": "local", "runtime": "Docker Desktop with WSL2" if host["wsl2"] else "Docker Engine"},
           "host": host, (STUDIES[study]["key"] if study else "benchmark"): bench,
           "statement": "Short runs on public systems for orientation; ns/day depends on system, settings, CPU, driver and host (shared or virtualised hosts are noisier)."}
    slug = re.sub(r"[^a-z0-9]+", "-", f"{host['gpu_name']}-local".lower()).strip("-")
    out = (CATALOG / STUDIES[study]["root"] / STUDIES[study]["dir"] if study else BENCHDIR / (line_id + (("-" + pdir) if parallel else ""))) / f"{slug}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"bench: {line_id} on {host['gpu_name']} -> {out.relative_to(ROOT)}")
    return out


def run_cmd(line_ids: list[str], provider: str, extra: bool = False) -> int:
    ids = line_ids or list(SPEC)
    for l in ids:
        if l not in SPEC:
            print(f"{l} is not a GPU line; choose from {', '.join(SPEC)}")
            return 2
    for l in ids:
        if extra:
            extra_local(l)
        else:
            collect(l, provider)
    return 0
