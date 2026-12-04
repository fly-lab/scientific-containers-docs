"""Coverage check of the GROMACS GPU result files: which GPU has which result (validation, 100 ps validation, benchmark, simultaneous runs, MPS, thread sweep)."""
from __future__ import annotations

import json
import re

from .common import CATALOG

# column -> (directory under catalog, check on the parsed JSON returning a short detail string or None when incomplete)
def _val(d):
    return "force %.1e" % d["validation"]["single_frame"]["force_rms_diff_rel"] if d.get("validation", {}).get("single_frame") else None


def _long(d):
    v = d.get("validation_long")
    return "|z| %.2f" % v["difference_in_combined_sem"] if v else None


def _single(d):
    n = len(d.get("benchmark", {}).get("results", []))
    return f"{n} rows" if n >= 15 else None


def _parallel(d):
    n = len(d.get("benchmark", {}).get("results", []))
    return f"{n} rows" if n >= 16 else None


def _ntomp(d):
    n = len(d.get("benchmark", {}).get("results", []))
    return f"{n} rows" if n >= 10 else None


def _mpsval(d):
    v = d.get("validation", {})
    return "mps=%s" % v.get("mps") if v.get("mps") and v.get("validation", {}).get("single_frame") else None


COLUMNS = [
    ("validation", "gpu-validation/gromacs-cuda", _val),
    ("100 ps", "gpu-validation/gromacs-cuda", _long),
    ("single", "gpu-benchmark/gromacs-cuda", _single),
    ("parallel", "gpu-benchmark/gromacs-cuda-parallel", _parallel),
    ("MPS", "gpu-benchmark/gromacs-cuda-parallel-mps", _parallel),
    ("ntomp", "gpu-benchmark/gromacs-cuda-ntomp", _ntomp),
    ("MPS valid.", "gpu-validation/gromacs-cuda-mps", _mpsval),
]
ALIASES = {"T4": "t4", "L4": "l4", "A10G": "a10g", "A100-40GB": "a100-sxm4-40gb", "L40S": "l40s", "H100": "h100", "B200": "b200", "RTX3060": "rtx-3060"}


def run(expect: list[str] | None = None) -> int:
    gpus: dict[str, dict[str, str]] = {}
    for col, rel, fn in COLUMNS:
        for f in sorted((CATALOG / rel).glob("*.json")) if (CATALOG / rel).is_dir() else []:
            d = json.loads(f.read_text())
            name = d["host"]["gpu_name"].replace("NVIDIA ", "").replace("GeForce ", "")
            where = d["provider"]["name"] if "provider" in d else "?"
            try:
                det = fn(d)
            except (KeyError, TypeError):
                det = None
            gpus.setdefault(f"{name} ({where})", {})[col] = det or "INCOMPLETE"
    for e in expect or []:
        key = ALIASES.get(e, e.lower())
        if not any(key in g.lower().replace(" ", "-") for g in gpus):
            gpus[f"{e} (expected)"] = {}
    heads = [c for c, _, _ in COLUMNS]
    print(f"{'GPU':34s} | " + " | ".join(f"{h:10s}" for h in heads))
    print("-" * (36 + 13 * len(heads)))
    missing = 0
    for g, cells in sorted(gpus.items()):
        row = []
        for h in heads:
            v = cells.get(h)
            row.append("-" if v is None else ("ok" if v != "INCOMPLETE" else "INCOMPLETE"))
            missing += v == "INCOMPLETE"
        print(f"{g:34s} | " + " | ".join(f"{x:10s}" for x in row))
    print("\nok = file with the expected content; - = no file (not every column applies to every GPU); INCOMPLETE = file present but content too small.")
    return 1 if missing else 0
