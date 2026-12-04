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


def run_line(line_id: str, gpu: str, provider: str = "modal") -> str:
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
    with modal.enable_output():
        with app.run():
            res = fn.remote({"env": spec["env"], "probes": spec["probes"], "validate": spec["validate"]})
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


def run_cmd(line_ids: list[str], gpus: list[str]) -> int:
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
    for g in gpus:
        for l in ids:
            try:
                run_line(l, g)
            except Exception as exc:   # keep going: one failed combination must not stop the others
                failed += 1
                print(f"modal: {l} on {g} FAILED: {type(exc).__name__}: {str(exc)[:600]}")
    return 1 if failed else 0
