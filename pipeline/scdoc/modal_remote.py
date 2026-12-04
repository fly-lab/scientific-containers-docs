"""Runs inside the Modal container (standard library only): host facts, probes and the CPU-vs-GPU comparison scripts."""

def remote_job(spec: dict) -> dict:
    """Runs inside the Modal container: host facts, probes and the comparison scripts."""
    import json as j
    import os
    import platform
    import re
    import subprocess

    def sh(cmd, **kw):
        p = subprocess.run(cmd, capture_output=True, text=True, **kw)
        return (p.stdout or "").strip(), p

    try:
        q, _ = sh(["nvidia-smi", "--query-gpu=name,driver_version,compute_cap,memory.total", "--format=csv,noheader,nounits"])
        name, drv, cc, mem = [x.strip() for x in q.splitlines()[0].split(",")]
        header, _ = sh(["nvidia-smi"])
    except (FileNotFoundError, IndexError):
        name, drv, cc, mem, header = "none (CPU only)", "", "", "0", ""
    cuda_max = smi = ""
    for l in header.splitlines()[:6]:
        m = re.search(r"CUDA (?:UMD )?Version:\s*([0-9.]+)", l)
        cuda_max = m.group(1) if m else cuda_max
        m = re.search(r"NVIDIA-SMI\s+([0-9.]+)", l)
        smi = m.group(1) if m else smi
    cpu = ""
    for l in open("/proc/cpuinfo"):
        if l.startswith("model name"):
            cpu = l.split(":", 1)[1].strip()
            break
    host = {"gpu_name": name, "compute_capability": cc, "memory_mib": int(mem), "driver_version": drv, "nvidia_smi_version": smi, "driver_max_cuda_version": cuda_max,
            "kernel": platform.release(), "wsl2": False, "docker_version": "not applicable (Modal managed container runtime)", "docker_engine": "n/a", "docker_host_os": "Modal",
            "container_toolkit": "Modal managed", "cpu": cpu}

    if spec.get("require") and spec["require"] not in name:   # wrong card (Modal may give another model than requested): stop at once, costs only the container start
        return {"host": host, "skipped": True}

    def script(entry):
        interp, f = entry
        env = dict(os.environ, **spec["env"])
        p = subprocess.run([interp, f"/v/{f}"], capture_output=True, text=True, env=env)
        for l in reversed((p.stdout or "").splitlines()):
            if l.startswith("{"):
                return j.loads(l)
        raise RuntimeError(f"{f} gave no JSON (exit {p.returncode}): {(p.stdout + p.stderr)[-1200:]}")

    if spec.get("extra"):
        res = {"host": host, "extra": {key: script((interp, f)) for key, interp, f in spec["extra"]}}
        if spec.get("probes"):   # also the base result, for the case that this GPU has no result file yet (for example A100-40GB requests that land on an 80 GB card)
            res["probes"] = [script(e) for e in spec["probes"]]
            res["validation"] = script(spec["validate"])
        return res
    if spec.get("bench"):
        env = dict(os.environ, **spec["env"])
        p = subprocess.run(["bash", f"/v/{spec['bench']}"], capture_output=True, text=True, env=env)
        for l in reversed((p.stdout or "").splitlines()):
            if l.startswith("{"):
                return {"host": host, "benchmark": j.loads(l)}
        raise RuntimeError(f"benchmark gave no JSON (exit {p.returncode}): {(p.stdout + p.stderr)[-1200:]}")
    return {"host": host, "probes": [script(e) for e in spec["probes"]], "validation": script(spec["validate"])}
