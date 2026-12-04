"""Run the GPU probes and CPU-vs-GPU comparison of the GPU image lines on Modal GPUs (other architectures than the local GPU)."""
from __future__ import annotations

import datetime as dt
import json
import os
import re

from .common import CATALOG, ROOT, lines, load_yaml
from .doctor import load_env
from .gpuenv import GPU, RESULTS, SPEC
from .ledger import latest_entries

# Modal GPU name -> (cpu cores, memory MiB); the compute capability comes from nvidia-smi inside the container
GPUS = {"T4": 7.5, "L4": 8.9, "A10G": 8.6, "A100-40GB": 8.0, "L40S": 8.9, "H100": 9.0, "B200": 10.0}
NEEDS_PYTHON = {"gromacs-cuda"}   # the GROMACS image has no Python; Modal needs one to start its agent


class WrongCard(Exception):
    """Modal gave another GPU model than the one required (--require-gpu)."""


def with_card(call, require: str | None, attempts: int):
    """Call call(require) until Modal gives a GPU whose nvidia-smi name contains `require` (at most `attempts` tries; a wrong card ends the job within seconds)."""
    if not require:
        return call(None)
    last = ""
    for i in range(1, attempts + 1):
        try:
            return call(require)
        except WrongCard as exc:
            last = str(exc)
            print(f"modal: attempt {i}/{attempts}: got {last}, need '{require}'; trying again", flush=True)
    raise RuntimeError(f"no '{require}' card in {attempts} attempts (last: {last})")


def run_line(line_id: str, gpu: str, provider: str = "modal", extra_only: bool = False, require: str | None = None) -> str:
    import modal
    from . import modal_remote
    spec = SPEC[line_id]

    ls = {l["id"]: l for l in lines()}
    line = ls[line_id]
    entries = latest_entries([load_yaml(f) for f in sorted((CATALOG / "ledger").glob("*/*.yaml"))])
    e = entries[(line_id, line["tag"])]
    ref = f"{line['repository']}@{e['digest_index']}"
    amd64 = e["platforms"].get("linux/amd64", e["digest_index"])
    image = modal.Image.from_registry(ref, add_python="3.12" if line_id in NEEDS_PYTHON else None).entrypoint([]).add_local_dir(str(GPU), "/v").add_local_python_source("scdoc")
    app = modal.App(f"scdoc-gpu-{line_id}")
    fn = app.function(image=image, gpu=gpu, cpu=8.0, memory=16384, timeout=2400)(modal_remote.remote_job)
    from .gpuenv import EXTRA, merge_extra
    if extra_only:
        steps = EXTRA.get(line_id)
        if not steps:
            return ""
        with modal.enable_output():
            with app.run():
                res = fn.remote({"env": spec["env"], "extra": [list(x) for x in steps], "probes": spec["probes"], "validate": spec["validate"], "require": require})
        if res.get("skipped"):
            raise WrongCard(res["host"]["gpu_name"])
        slug = re.sub(r"[^a-z0-9]+", "-", f"{res['host']['gpu_name']}-{provider}".lower()).strip("-")
        out = RESULTS / line_id / f"{slug}.json"
        if not out.exists():   # no base result for the GPU that Modal actually gave: write it from this run
            doc = {"schema": "gpu-validation/1", "line": line_id, "repository": line["repository"], "tag": line["tag"], "registry_digest_linux_amd64": amd64,
                   "collected": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                   "provider": {"name": provider, "runtime": f"Modal container (GPU type {gpu})"},
                   "host": res["host"], "image_probe": res["probes"], "validation": res["validation"],
                   "statement": "CPU and GPU results are compared within stated numerical differences; bitwise identical results are not claimed. Only the listed GPU and driver were tested."}
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
            print(f"modal-extra: no earlier result for {res['host']['gpu_name']}; wrote the base result as well")
        merge_extra(out, res["extra"])
        print(f"modal-extra: {line_id} on {res['host']['gpu_name']} -> {out.relative_to(ROOT)} ({', '.join(res['extra'])})")
        return str(out)
    with modal.enable_output():
        with app.run():
            res = fn.remote({"env": spec["env"], "probes": spec["probes"], "validate": spec["validate"], "require": require})
    if res.get("skipped"):
        raise WrongCard(res["host"]["gpu_name"])
    doc = {
        "schema": "gpu-validation/1", "line": line_id, "repository": line["repository"], "tag": line["tag"], "registry_digest_linux_amd64": amd64,
        "collected": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "provider": {"name": provider, "runtime": f"Modal container (GPU type {gpu})"},
        "host": res["host"], "image_probe": res["probes"], "validation": res["validation"],
        "statement": "CPU and GPU results are compared within stated numerical differences; bitwise identical results are not claimed. Only the listed GPU and driver were tested.",
    }
    slug = re.sub(r"[^a-z0-9]+", "-", f"{res['host']['gpu_name']}-{provider}".lower()).strip("-")
    out = RESULTS / line_id / f"{slug}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"modal: {line_id} on {res['host']['gpu_name']} (cc {res['host']['compute_capability']}, driver {res['host']['driver_version']}) -> {out.relative_to(ROOT)}")
    return str(out)


# approximate Modal prices in USD per hour (GPU) plus CPU and memory of the container (8 cores, 16 GiB); used only to keep the spending under the budget
RATE = {"T4": 0.59, "L4": 0.80, "A10G": 1.10, "A100-40GB": 2.10, "L40S": 1.95, "H100": 3.95, "B200": 6.25}
OVERHEAD_PER_H = 0.55
SAFETY = 1.4          # billed time also includes container start and image load
DEFAULT_MINUTES = 6   # assumed duration of one run until it was measured (measured so far: 0.3 to 2.2 minutes)


def run_bench(line_id: str, gpu: str | None, threads: int = 8, parallel: bool = False, penv: dict | None = None, pdir: str = "parallel", study: str | None = None, require: str | None = None) -> str:
    """GROMACS ns/day benchmark of an image on a Modal GPU (gpu given) or on a CPU-only Modal container (gpu None)."""
    import modal
    from . import modal_remote
    from .gpuenv import BENCH, BENCHDIR, STUDIES
    ls = {l["id"]: l for l in lines()}
    line = ls[line_id]
    b = BENCH[line_id]
    entries = latest_entries([load_yaml(f) for f in sorted((CATALOG / "ledger").glob("*/*.yaml"))])
    e = entries[(line_id, line["tag"])]
    ref = f"{line['repository']}@{e['digest_index']}"
    amd64 = e["platforms"].get("linux/amd64", e["digest_index"])
    image = modal.Image.from_registry(ref, add_python="3.12" if line_id in NEEDS_PYTHON or line_id == "gromacs-cpu" else None).entrypoint([]).add_local_dir(str(GPU), "/v").add_local_python_source("scdoc")
    app = modal.App(f"scdoc-bench-{line_id}")
    if study:
        vcpu = STUDIES[study]["vcpu"]
    elif parallel:
        threads = int((penv or {}).get("BENCH_THREADS", 2))   # threads per run
        mx = max(int(c) for c in (penv or {}).get("BENCH_CONCURRENT", "1 2 4 8").split())
        vcpu = min(max(8, threads * mx), 32)
    else:
        vcpu = threads
    fn = app.function(image=image, gpu=gpu, cpu=float(vcpu), memory=2048 * vcpu if parallel else 16384, timeout=3600)(modal_remote.remote_job)
    spec = {"env": {"BENCH_MODE": b["mode"], **{k: str(v) for k, v in (penv or {}).items()}, "BENCH_THREADS": str(threads)}, "bench": STUDIES[study]["script"] if study else "bench-gromacs-parallel.sh" if parallel else "bench-gromacs.sh", "require": require}
    with modal.enable_output():
        with app.run():
            res = fn.remote(spec)
    if res.get("skipped"):
        raise WrongCard(res["host"]["gpu_name"])
    host = res["host"]
    doc = {"schema": "gpu-benchmark/1", "line": line_id, "repository": line["repository"], "tag": line["tag"], "registry_digest_linux_amd64": amd64,
           "collected": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
           "provider": {"name": "modal", "runtime": f"Modal container ({gpu or 'CPU only'}; {vcpu} vCPUs requested)"},
           "host": host, (STUDIES[study]["key"] if study else "benchmark"): res["benchmark"],
           "statement": "Short runs on public systems for orientation; ns/day depends on system, settings, CPU, driver and host (shared or virtualised hosts are noisier)."}
    slug = re.sub(r"[^a-z0-9]+", "-", f"{host['gpu_name']}-modal".lower()).strip("-")
    out = (CATALOG / STUDIES[study]["root"] / STUDIES[study]["dir"] if study else BENCHDIR / (line_id + (("-" + pdir) if parallel else ""))) / f"{slug}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"modal-bench: {line_id} on {host['gpu_name']} -> {out.relative_to(ROOT)}")
    return str(out)


def run_bench_cmd(gpus: list[str], budget: float, parallel: bool = False, penv: dict | None = None, pdir: str = "parallel", study: str | None = None, require: str | None = None, attempts: int = 1) -> int:
    """gpus: Modal GPU names, or the word 'cpu' for a CPU-only container running the CPU image."""
    import json as j
    import time
    env = load_env()
    for k in ("MODAL_TOKEN_ID", "MODAL_TOKEN_SECRET"):
        os.environ[k] = env[k]
    os.environ.setdefault("MODAL_IMAGE_BUILDER_VERSION", "2025.06")
    spendf = ROOT / "state" / ("modal-bench-spend-" + (study + "-" if study else pdir + "-" if parallel else "") + "-".join(gpus) + ".json")
    spent = j.loads(spendf.read_text()) if spendf.exists() else {"total_usd": 0.0, "runs": []}
    for g in gpus:
        est = (25 / 60) * ((RATE.get(g, 0.0)) + OVERHEAD_PER_H) * SAFETY
        if spent["total_usd"] + est > budget:
            print(f"modal-bench: stop before {g}: estimated spend {spent['total_usd']:.2f} + {est:.2f} USD would exceed the budget of {budget:.2f} USD")
            return 3
        t0 = time.time()
        ok = True
        try:
            with_card(lambda rq: run_bench("gromacs-cpu" if g == "cpu" else "gromacs-cuda", None if g == "cpu" else g, parallel=parallel, penv=penv, pdir=pdir, study=study, require=rq), require, attempts)
        except Exception as exc:
            ok = False
            print(f"modal-bench: {g} FAILED: {type(exc).__name__}: {str(exc)[:600]}")
        minutes = (time.time() - t0) / 60
        cost = (minutes / 60) * (RATE.get(g, 0.0) + OVERHEAD_PER_H) * SAFETY
        spent["total_usd"] = round(spent["total_usd"] + cost, 4)
        spent["runs"].append({"gpu": g, "minutes": round(minutes, 2), "estimated_usd": round(cost, 3), "ok": ok})
        spendf.write_text(j.dumps(spent, indent=2))
        print(f"modal-bench: {g}: {minutes:.1f} min, estimated {cost:.2f} USD, running total {spent['total_usd']:.2f} USD (budget {budget:.2f})", flush=True)
    return 0


def run_cmd(line_ids: list[str], gpus: list[str], budget: float = 12.0, extra: bool = False, require: str | None = None, attempts: int = 1) -> int:
    import json as j
    import time
    spendf = ROOT / "state" / ("modal-spend-" + ("extra-" if extra else "") + "-".join(gpus) + ".json")   # one file per GPU group, so parallel runs do not overwrite each other
    spendf.parent.mkdir(parents=True, exist_ok=True)
    spent = j.loads(spendf.read_text()) if spendf.exists() else {"total_usd": 0.0, "runs": []}
    return _run(line_ids, gpus, budget, spent, spendf, j, time, extra, require, attempts)


def _run(line_ids, gpus, budget, spent, spendf, j, time, extra=False, require=None, attempts=1) -> int:
    env = load_env()
    for k in ("MODAL_TOKEN_ID", "MODAL_TOKEN_SECRET"):
        if not env.get(k):
            print(f"{k} is missing in ~/.config/scdoc/env")
            return 2
        os.environ[k] = env[k]
    os.environ.setdefault("MODAL_IMAGE_BUILDER_VERSION", "2025.06")
    ids = line_ids or list(SPEC)
    bad = [g for g in gpus if g not in GPUS]
    if bad:
        print(f"unknown Modal GPU {bad}; choose from {', '.join(GPUS)}")
        return 2
    failed = 0
    measured: dict = {}
    for g in gpus:
        for l in ids:
            est = (measured.get(l, DEFAULT_MINUTES) / 60) * (RATE[g] + OVERHEAD_PER_H) * SAFETY
            if spent["total_usd"] + est > budget:
                print(f"modal: stop before {l} on {g}: estimated spend {spent['total_usd']:.2f} + {est:.2f} USD would exceed the budget of {budget:.2f} USD")
                return 3
            t0 = time.time()
            try:
                with_card(lambda rq: run_line(l, g, extra_only=extra, require=rq), require, attempts)
                ok = True
            except Exception as exc:   # keep going: one failed combination must not stop the others
                failed += 1
                ok = False
                print(f"modal: {l} on {g} FAILED: {type(exc).__name__}: {str(exc)[:600]}")
            minutes = (time.time() - t0) / 60
            cost = (minutes / 60) * (RATE[g] + OVERHEAD_PER_H) * SAFETY
            if ok:
                measured[l] = minutes
            spent["total_usd"] = round(spent["total_usd"] + cost, 4)
            spent["runs"].append({"line": l, "gpu": g, "minutes": round(minutes, 2), "estimated_usd": round(cost, 3), "ok": ok})
            spendf.write_text(j.dumps(spent, indent=2))
            print(f"modal: {l} on {g}: {minutes:.1f} min, estimated {cost:.2f} USD, running total {spent['total_usd']:.2f} USD (budget {budget:.2f})", flush=True)
    return 1 if failed else 0
