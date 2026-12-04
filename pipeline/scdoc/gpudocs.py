"""GPU validation page and the GPU block of the five GPU manuals, generated from catalog/gpu-validation/*/*.json and catalog/gpu-benchmark/*/*.json."""
from __future__ import annotations

import json
import re

from .common import CATALOG, DOCS, ROOT, lines, load_yaml

BEGIN, END = "<!-- BEGIN gpu -->", "<!-- END gpu -->"
LINES = ["gromacs-cuda", "free-energy", "ml-qsar", "esm", "gnina"]
REPO = "https://github.com/fly-lab/scientific-containers-docs"
RAW = f"{REPO}/blob/main/catalog"


def g(x, n=3):
    return f"{x:.{n}g}" if isinstance(x, (int, float)) else str(x)


def results(line_id: str) -> list[dict]:
    rs = [json.loads(f.read_text()) for f in sorted((CATALOG / "gpu-validation" / line_id).glob("*.json"))]
    return sorted(rs, key=lambda r: (float(r["host"]["compute_capability"]), r["host"]["gpu_name"]))


ORDER = ["T4", "RTX 3060", "L4", "A10", "A100", "H100", "L40S", "B200"]  # ascending by speed, used for all benchmark tables and plots
_PAT = [r"\bT4\b", r"RTX 3060", r"\bL4\b", r"\bA10G?\b", r"A100", r"H100", r"L40S", r"B200"]
_RATE_OF = ["T4", None, "L4", "A10G", "A100-40GB", "H100", "L40S", "B200"]   # key in modalrun.RATE (Modal list price per GPU hour)


def gpu_index(label: str) -> int:
    for i, pat in enumerate(_PAT):
        if re.search(pat, label):
            return i
    return 99


def rate_key(label: str):
    i = gpu_index(label)
    return _RATE_OF[i] if i < len(_RATE_OF) else None


def _rank(r: dict) -> tuple:
    n = short_gpu(r)
    cpu = r["host"]["gpu_name"].startswith("none")
    return (cpu, gpu_index(n), n)


def bench_results(line_id: str) -> list[dict]:
    d = CATALOG / "gpu-benchmark" / line_id
    rs = [json.loads(f.read_text()) for f in sorted(d.glob("*.json"))] if d.is_dir() else []
    return sorted(rs, key=_rank)


def parallel_results() -> list[dict]:
    d = CATALOG / "gpu-benchmark" / "gromacs-cuda-parallel"
    rs = [json.loads(f.read_text()) for f in sorted(d.glob("*.json"))] if d.is_dir() else []
    return sorted(rs, key=_rank)


def short_gpu(r: dict) -> str:
    return r["host"]["gpu_name"].replace("NVIDIA ", "").replace("GeForce ", "")


def cpu_text(r: dict) -> str:
    c = r["host"].get("cpu") or ""
    if r["provider"]["name"] == "modal":
        return "model hidden by the sandbox; 8 vCPUs and 16 GiB requested"
    return c or "not recorded"


def host_row(r: dict) -> str:
    h = r["host"]
    return (f"| {h['gpu_name']} | {h['compute_capability']} | {h['memory_mib'] // 1024} GB | {h['driver_version']} | {h['driver_max_cuda_version']} | {r['provider']['runtime']} | {cpu_text(r)} | {h['docker_engine']} | {r['provider']['name']}, {r['collected'][:10]} |")


def probe_common(rs: list[dict]) -> list[str]:
    """Image facts that are the same on every host (shown once)."""
    r = rs[0]
    p = {x["kind"]: x for x in r["image_probe"]}
    out = []
    if "gromacs" in p:
        x = p["gromacs"]
        out += [f"CUDA runtime {x['cuda_runtime']}, compiler {x['cuda_compiler'].split('(')[-1].rstrip(')')}, GPU FFT library {x['gpu_fft_library']}, precision {x['precision']}",
                f"Compiled GPU architectures: {x['cuda_targets']}"]
    if "torch" in p:
        x = p["torch"]
        cd = int(x["cudnn"])
        out += [f"PyTorch {x['torch']} (CUDA build {x['cuda_build']}, cuDNN {cd // 10000}.{(cd // 100) % 100}.{cd % 100})", f"Compiled GPU architectures of PyTorch: {', '.join(x['arch_list'])}"]
    if "openmm" in p:
        x = p["openmm"]
        out += [f"OpenMM {x['openmm']}, platforms {', '.join(x['platforms'])}, CUDA default precision {x['cuda_properties'].get('Precision', '?')} (modes tested: single, mixed, double)"]
    if "gnina" in p:
        out += [p["gnina"]["gnina"].split("Built")[0].strip() + " (CUDA 12.8 executable; CUDA libraries from the PyTorch wheels)"]
    if "esm_weights" in p:
        for model, d in p["esm_weights"].items():
            if model == "kind":
                continue
            out += [f"{model} revision `{d['revision']}`, `model.safetensors` SHA-256 `{d['sha256']['model.safetensors']}`"]
    return out


def compare_cell(r: dict) -> str:
    v = r["validation"]
    k = v["kind"]
    if k == "gromacs_cpu_vs_gpu":
        s, a = v["single_frame"], v["average_potential_5000_steps_3_seeds"]
        return f"force RMS diff {g(s['force_rms_diff_rel'], 2)}; energy diff {s['potential_rel_diff']:.1e}; mean potential CPU {a['cpu_mean']:.0f} ± {a['cpu_sem']:.0f}, GPU {a['gpu_mean']:.0f} ± {a['gpu_sem']:.0f} kJ/mol"
    if k == "openmm_platforms":
        rows = v["platforms_vs_reference"]
        return "force RMS diff vs Reference: " + ", ".join(f"{n.replace('CUDA_', 'CUDA ')} {g(x['force_rms_diff_rel'], 2)}" for n, x in rows.items())
    if k == "esm2_cpu_vs_gpu":
        return "; ".join(f"{n.split('_')[1]}: max diff {g(x['max_abs_diff'], 2)}, min cosine {x['min_cosine_token']:.7f}" for n, x in v["models"].items())
    if k == "admet_ai_cpu_vs_gpu":
        return f"max abs diff {g(v['max_abs_diff'], 2)}, mean {g(v['mean_abs_diff'], 2)} ({v['n_molecules']} molecules, {v['n_endpoints']} endpoints)"
    if k == "gnina_cpu_vs_gpu":
        s, d = v["score_only_crystal_pose"], v["docking_seed1_top3"]
        f = lambda x: float(x.split()[0])
        same = "identical" if d["gpu_run1"] == d["gpu_run2"] else "different"
        eq = "same" if d["gpu_run1"]["minimizedAffinity"] == d["cpu"]["minimizedAffinity"] else "different"
        return f"CNN score GPU {f(s['gpu']['CNNscore']):.6f} vs CPU {f(s['cpu']['CNNscore']):.6f}; docking (seed 1) GPU runs {same}, minimised affinities GPU vs CPU {eq}"
    return ""


def interpretation(line_id: str, rs: list[dict]) -> list[str]:
    v0 = rs[0]["validation"]["kind"]
    if v0 == "gromacs_cpu_vs_gpu":
        out = ["One frame (same coordinates, `-rerun`) and 5000-step runs with 3 seeds per side on the CPU and on the GPU; the same input run three times on the GPU does not give identical trajectories (they are chaotic and GPU summation order varies), so only statistics are compared. The size of the single-frame differences is similar on all GPUs; it depends on the frame and is **not an accuracy ranking of the GPUs**."]
        long = [r for r in rs if r.get("validation_long")]
        if long:
            out += ["", "Longer statistical check (100 ps NVT water box, 5 seeds per side, mean potential energy after discarding 20 percent; difference in units of the combined standard error):", "",
                    "| GPU | CPU mean ± SEM (kJ/mol) | GPU mean ± SEM (kJ/mol) | Difference | Difference / combined SEM |", "| --- | --- | --- | --- | --- |"]
            out += [f"| {short_gpu(r)} | {r['validation_long']['cpu_mean']:.0f} ± {r['validation_long']['cpu_sem']:.0f} | {r['validation_long']['gpu_mean']:.0f} ± {r['validation_long']['gpu_sem']:.0f} | {r['validation_long']['difference_of_means']:.0f} | {r['validation_long']['difference_in_combined_sem']:.2f} |" for r in long]
        return out
    if v0 == "openmm_platforms":
        return ["Single water box with PME, forces and energy against the Reference platform in double precision. This validates the OpenMM numerical backend, **not a complete free-energy calculation**."]
    if v0 == "esm2_cpu_vs_gpu":
        return ["Last-layer embeddings of 5 fixed sequences in float32 with TF32 off. Cosine similarity is per token; embedding values are of order 1 to 10."]
    if v0 == "admet_ai_cpu_vs_gpu":
        return ["Local ADMET-AI predictions for 10 fixed molecules (41 endpoints); the same model on the CPU (`CUDA_VISIBLE_DEVICES` empty) and on the GPU."]
    if v0 == "gnina_cpu_vs_gpu":
        return ["One protein-ligand complex (PDB 3PTB). Broader generalisation needs more complexes."]
    return []


TOLERANCES = [
    ("gromacs-cuda", "single frame: force RMS difference and potential energy relative difference", "< 1e-4", lambda r: max(r["validation"]["single_frame"]["force_rms_diff_rel"], r["validation"]["single_frame"]["potential_rel_diff"])),
    ("gromacs-cuda", "average potential over runs: difference of means", "< 3 combined standard errors", lambda r: abs(r["validation"]["average_potential_5000_steps_3_seeds"]["difference_of_means"]) / ((r["validation"]["average_potential_5000_steps_3_seeds"]["cpu_sem"] ** 2 + r["validation"]["average_potential_5000_steps_3_seeds"]["gpu_sem"] ** 2) ** 0.5)),
    ("free-energy", "OpenMM force RMS difference vs Reference (single, mixed, double)", "< 1e-4", lambda r: max(x["force_rms_diff_rel"] for x in r["validation"]["platforms_vs_reference"].values())),
    ("esm", "ESM-2 minimum cosine similarity per token (1 - value)", "< 1e-4", lambda r: max(1 - x["min_cosine_token"] for x in r["validation"]["models"].values())),
    ("ml-qsar", "ADMET-AI maximum absolute difference", "< 1e-3", lambda r: r["validation"]["max_abs_diff"]),
]


def tolerance_table() -> list[str]:
    out = ["| Check | Tolerance (engineering, set after the first results) | Largest observed over all tested GPUs | Within? |", "| --- | --- | --- | --- |"]
    for lid, label, tol, fn in TOLERANCES:
        vals = [fn(r) for r in results(lid)]
        if not vals:
            continue
        limit = float(re.search(r"([0-9.]+(?:e-?\d+)?)", tol.replace("< ", "")).group(1))
        out.append(f"| {label} ({lid}) | {tol} | {g(max(vals), 3)} | {'yes' if max(vals) < limit else 'no'} |")
    return out


DRIVERS = [
    ("CUDA 12.x (`gromacs-cuda` 12.9.1, `ml-qsar`, `esm`, `gnina` 12.8)", "525.60.13 or newer", "527.41 or newer (NVIDIA's compatibility PDF) or 528.33 (toolkit release notes)"),
    ("CUDA 11.x (`free-energy` 11.8)", "450.80.02 or newer", "452.39 or newer"),
]


def driver_table() -> list[str]:
    out = ["Minimum drivers are defined by NVIDIA for each CUDA major version ([CUDA minor version compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/minor-version-compatibility.html), checked 4 Dec 2026). A driver at or above the minimum runs images built with a toolkit of that major version with a limited feature set; GPUs of newer generations than the toolkit knows need a driver that supports them (the B200 was tested with driver 620.70.06).", "",
           "| Toolkit family | Linux x86_64 | Windows (where NVIDIA's own pages differ, both are given) |", "| --- | --- | --- |"]
    out += [f"| {a} | {b} | {c} |" for a, b, c in DRIVERS]
    return out


def bench_block(line_id: str = "gromacs-cuda") -> list[str]:
    gpu = bench_results("gromacs-cuda")
    cpu = bench_results("gromacs-cpu")
    if not gpu:
        return []
    systems = {"S": "S 3 nm water", "M": "M 6 nm water", "L": "L 10 nm water", "XL": "XL 15 nm water", "P": "P trypsin 3PTB"}
    atoms = {}
    for r in gpu:
        for x in r["benchmark"]["results"]:
            atoms[x["system"]] = x["atoms"]
    out = ["## GROMACS speed (ns/day) on the tested hosts", "",
           "Short runs on public systems, for orientation: median of 3 runs of a few thousand steps (2 fs), `-resethway`, PME tuning off, 8 OpenMP threads, no output except the log. Variant A: nonbonded, PME, bonded (protein only) and update on the GPU; B: nonbonded and PME on the GPU, update on the CPU; C: as A with `nstlist 100`. Spread above 5 percent between the 3 runs is marked with `*`.", "",
           "| GPU (compute capability) | " + " | ".join(f"{systems[s]} ({atoms[s] // 1000} k atoms)" for s in systems if s in atoms) + " |", "| --- | " + " | ".join("---" for s in systems if s in atoms) + " |"]
    for r in gpu:
        cells = []
        for s in systems:
            if s not in atoms:
                continue
            vs = {x["variant"]: x for x in r["benchmark"]["results"] if x["system"] == s}
            def f(v):
                x = vs.get(v)
                return "n/a" if not x or not x["ns_per_day_median"] else f"{x['ns_per_day_median']:.0f}{'*' if x['spread_percent'] > 5 else ''}"
            cells.append(f"A {f('A')} / B {f('B')} / C {f('C')}")
        out.append(f"| {short_gpu(r)} ({r['host']['compute_capability']}; {r['provider']['name']}) | " + " | ".join(cells) + " |")
    if cpu:
        out += ["", "CPU baseline (the CPU image, `-ntomp 8`, 2000 steps; CPU only):", "", "| Host | S | M | P |", "| --- | --- | --- | --- |"]
        for r in cpu:
            vs = {x["system"]: x for x in r["benchmark"]["results"]}
            out.append(f"| {r['provider']['name']} ({r['provider']['runtime']}; {cpu_text(r)}) | " + " | ".join((f"{vs[s]['ns_per_day_median']:.0f}{'*' if vs[s]['spread_percent'] > 5 else ''}" if s in vs else "n/a") for s in ("S", "M", "P")) + " |")
    peak = max((x["gpu_memory_peak_mib"] for r in gpu for x in r["benchmark"]["results"]), default=0)
    out += ["", f"Notes: speeds depend on system size, settings, CPU, driver and host; Modal containers are shared and sandboxed and the local run is a WSL2 virtual machine, where kernel launch overhead is higher than on a bare-metal host. Small systems cannot fill large GPUs, so large GPUs look no faster there. GPU memory in use during the runs (sampled once per second, includes other processes on the GPU) peaked at {peak} MiB. Raw results: [`catalog/gpu-benchmark/`]({RAW}/gpu-benchmark/). These numbers are not a ranking or a purchase recommendation."]
    return out


def block(line_id: str) -> str:
    rs = results(line_id)
    if not rs:
        return "_No GPU validation result recorded yet._"
    out = ["### GPU environment and CPU-vs-GPU comparison", "",
           "The CUDA runtime is inside the image; the **NVIDIA driver and the GPU are outside it**. Common facts of the image:", ""]
    out += [f"- {t}" for t in probe_common(rs)]
    out += ["", f"Tested on {len(rs)} GPUs (compute capability {rs[0]['host']['compute_capability']} to {rs[-1]['host']['compute_capability']}); drivers {', '.join(sorted({r['host']['driver_version'] for r in rs}))}. Results on a CPU and a GPU agree within the differences below; they are not bitwise identical. Full matrix, tolerances and minimum drivers: [GPU validation and reproducibility](../../gpu-validation.md).", "",
            "| GPU | Compute capability | Driver | Result (CPU vs GPU) |", "| --- | --- | --- | --- |"]
    out += [f"| {short_gpu(r)} | {r['host']['compute_capability']} | {r['host']['driver_version']} | {compare_cell(r)} |" for r in rs]
    if line_id == "gromacs-cuda":
        b = bench_block()
        if b:
            out += ["", "Speed (ns/day, median, higher is faster) on the tested hosts; see the GPU validation page for the conditions."]
            for l in b[4:]:
                out.append(l) if l.startswith("|") else None
    return "\n".join(out)


def update_manuals() -> int:
    n = 0
    for lid in LINES:
        p = DOCS / "images" / lid / "manual.md"
        s = p.read_text(encoding="utf-8")
        new = f"{BEGIN}\n{block(lid)}\n{END}"
        if BEGIN in s:
            s = re.sub(re.escape(BEGIN) + ".*?" + re.escape(END), lambda m: new, s, flags=re.S)
        else:
            i = s.index("## 10. Reproducibility checklist")
            s = s[:i] + new + "\n\n" + s[i:]
        p.write_text(s, encoding="utf-8")
        n += 1
    cpu = bench_block_cpu()
    p = DOCS / "images" / "gromacs-cpu" / "manual.md"
    t = p.read_text(encoding="utf-8")
    new = f"{BEGIN}\n{cpu}\n{END}"
    if BEGIN in t:
        t = re.sub(re.escape(BEGIN) + ".*?" + re.escape(END), lambda m: new, t, flags=re.S)
    else:
        i = t.index("## 10. Reproducibility checklist")
        t = t[:i] + new + "\n\n" + t[i:]
    p.write_text(t, encoding="utf-8")
    return n + 1


def bench_block_cpu() -> str:
    rs = bench_results("gromacs-cpu")
    if not rs:
        return "_No CPU benchmark recorded yet._"
    out = ["### CPU speed (ns/day)", "", "Short runs for orientation (2000 steps, 2 fs, `-ntomp 8`, median of 3 runs; `*` marks more than 5 percent spread): S 3 nm water box (2.7 k atoms), M 6 nm water box (21 k atoms), P trypsin 3PTB (37 k atoms).", "", "| Host | S | M | P |", "| --- | --- | --- | --- |"]
    for r in rs:
        vs = {x["system"]: x for x in r["benchmark"]["results"]}
        out.append(f"| {r['provider']['name']} ({cpu_text(r)}) | " + " | ".join((f"{vs[k]['ns_per_day_median']:.0f}{'*' if vs[k]['spread_percent'] > 5 else ''}" if k in vs else "n/a") for k in ("S", "M", "P")) + " |")
    out += ["", f"Speeds depend on the CPU, thread count and host. Raw results: [`catalog/gpu-benchmark/gromacs-cpu/`]({RAW}/gpu-benchmark/gromacs-cpu/)."]
    return "\n".join(out)


def page() -> str:
    ls = {l["id"]: l for l in lines()}
    out = ["# GPU validation and reproducibility\n",
           "A container image fixes the software, including the CUDA runtime inside it. It does **not** fix the NVIDIA driver, the GPU architecture or the host system, which can change numerical behaviour. This page lists, for every GPU image, what is compiled into it, which hosts it was tested on, and how CPU and GPU results compare.\n",
           "**Scope of the claims.** Results on a CPU and a GPU are compared within stated tolerances. Bitwise identical results are **not** claimed, and molecular dynamics trajectories are chaotic: only statistics of observables are comparable. Only the hosts in the table below were tested; all Modal GPUs share one driver version, so driver effects are only partly separated.\n",
           "## Tested hosts\n", "| GPU | Compute capability | Memory | Driver | Max CUDA of driver | Runtime | CPU | Docker engine | Provider, date |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    seen = set()
    for lid in LINES:
        for r in results(lid):
            row = host_row(r)
            if row not in seen:
                out.append(row)
                seen.add(row)
    out += ["", "## Tolerances", "",
            "The tolerances were fixed after the first results, so they are engineering tolerances for these checks, not hypothesis tests; the observed values are shown next to them.", ""] + tolerance_table()
    out += ["", "## Minimum NVIDIA driver", ""] + driver_table()
    out += ["", "## Images", ""]
    for lid in LINES:
        rs = results(lid)
        if not rs:
            continue
        l = ls[lid]
        out += [f"### {l['title']}", "", f"`{l['repository']}:{l['tag']}` · registry digest (linux/amd64) `{rs[0]['registry_digest_linux_amd64']}` · [manual](images/{lid}/manual.md)", ""]
        out += [f"- {t}" for t in probe_common(rs)] + [""]
        out += ["| GPU | Compute capability | Driver | CPU vs GPU |", "| --- | --- | --- | --- |"]
        out += [f"| {short_gpu(r)} | {r['host']['compute_capability']} | {r['host']['driver_version']} | {compare_cell(r)} |" for r in rs]
        out += [""] + interpretation(lid, rs) + ["", "Raw results: " + ", ".join(f"[{short_gpu(r)}]({RAW}/gpu-validation/{lid}/{f.name})" for r, f in zip(rs, sorted(rs_files(lid), key=lambda f: 0))) if False else "Raw results (JSON): " + ", ".join(f"[{f.stem}]({RAW}/gpu-validation/{lid}/{f.name})" for f in sorted((CATALOG / 'gpu-validation' / lid).glob('*.json'))), ""]
    if bench_results("gromacs-cuda"):
        out += ["## GROMACS speed", "", "Short ns/day benchmarks of the GPU image on the same GPUs and of the CPU image are on the [GROMACS benchmark](gpu-benchmark.md) page.", ""]
    out += ["## Scripts and inputs", "",
            f"The probes and comparison scripts are public: [`catalog/gpu/`]({REPO}/tree/main/catalog/gpu) (GROMACS, OpenMM, ESM-2, ADMET-AI and GNINA comparisons, the benchmark; test input PDB 3PTB is a public structure). The same JSON results are inside the Zenodo record of every GPU image as `gpu-environment.json` (and `gpu-benchmark.json` for GROMACS).", "",
            "## What is not covered", "",
            "- GPU architectures and driver versions other than the tested hosts above (the Modal GPUs share driver 620.70.06; the local RTX 3060 uses 621.24). Maxwell and Pascal GPUs are not in the PyTorch builds.",
            "- A plain Linux Docker host: the Modal runs are sandboxed (gVisor) and the local run is Docker Desktop with WSL2.",
            "- Multi-GPU runs and long production simulations (the longest statistical check is 100 ps).", "",
            "## Add your GPU", "",
            "Results from other GPUs are welcome. You need an NVIDIA GPU with a current driver, Docker with GPU support (NVIDIA Container Toolkit, or Docker Desktop with WSL2), `git` and [`uv`](https://docs.astral.sh/uv/). No virtual environment and no `pip install` are needed: `uv run` creates the environment from `pipeline/pyproject.toml` on the first call and downloads a suitable Python if one is missing. The first run also pulls the image from Docker Hub (several GB).", "",
            "```bash", f"git clone {REPO}", "cd scientific-containers-docs", "# pick one line: esm, gromacs-cuda, free-energy, ml-qsar or gnina", "uv run --project pipeline scdoc gpu esm --provider community", "```", "",
            "The command writes a JSON file under `catalog/gpu-validation/`. Open an issue in the repository and attach it; results are added with their provenance.", ""]
    return "\n".join(out)


def rs_files(lid):
    return []


PARALLEL_TEXT = '- **Without MPS there is no general gain.** Against one well-configured run (8 threads), the total of several simultaneous runs is within about 10 percent of it for most GPU and system combinations. The totals are roughly flat from 2 to 8 runs, so each individual run gets about 1/n of the speed (10 to 19 percent of a single run with 8 runs at once, ideal sharing is 12.5 percent), and the GPU is shared evenly (slowest and fastest run differ by 2 to 10 percent). Only the fastest GPUs gain on the largest systems (L and XL): H100 1.2x to 1.3x, B200 1.2x to 1.3x, L40S 1.3x, A100 up to 1.17x; the L40S also gains 1.1x on M and P.\n- **Where it does not help without MPS.** On small systems (S, M) and the protein system (P) the total is at best equal to a single run and often lower (S on the B200 0.77x, P on the H100 0.92x). The idle RTX 3060 loses in every system: with two runs at once the total falls to about half on S (1045 to 545 ns/day) and by 4 to 20 percent on the others.\n- **With NVIDIA MPS it does help (all seven Modal GPUs, most on the fastest).** The total of up to 8 simultaneous runs is 1.5x to 2.7x that of a single 8-thread run on the H100 and B200 (S 2.6x and 2.7x, M 2.1x and 2.2x, P 2.2x, L and XL 1.5x to 1.7x) and 1.5x to 2.6x on the A100, 1.4x to 3.8x on the L40S (S 3.8x, M 2.2x, P 2.2x, L 1.5x, XL 1.4x) (measured on an 80 GB card against the single-run baseline of the 40 GB card, so the gain may be somewhat overstated). Most of the gain is there with 4 runs; 8 runs add another 10 to 25 percent on the small systems. The L4 gains 3.0x on S but only 1.1x on L and XL and 1.3x to 1.4x on M and P, and saturates at 2 to 4 runs. The A10 behaves like the L4 (S 2.5x, M and P 1.3x, L and XL 1.1x) and the T4 gains 1.6x on S and only 1.1x to 1.15x on the others: a GPU that is already full with one run has nothing left to share. Each simulation then takes about 2 to 3 times longer than alone, but the GPU finishes several of them in that time.\n- **Why.** Without MPS the kernels of different processes are time-sliced on one GPU instead of running side by side. This is consistent with the flat totals, with the loss on small systems, and with the MPS result; we did not look inside the GPU scheduler. Putting several simulations into one MPI job with `gmx_mpi -multidir` gave the same totals as separate processes on the RTX 3060, so it does not replace MPS.\n- **Threads matter (single run).** A clean thread sweep shows that a GPU-resident run still depends on the CPU: with 2 instead of 8 threads the B200 keeps 68 percent of its speed on the protein system and 67 percent on XL, the L4 83 and 81 percent; pinning makes no difference. Hence the 2-thread single run used as a first baseline understated what one run can do.\n- **Threads matter (simultaneous runs).** On the RTX 3060, four simultaneous runs with 1, 2 or 4 threads each give 0.5 to 1.0 times the total of a single run, and with 6 threads each (24 threads on a CPU with 24 logical processors) the total collapses to 0.2 to 0.45 times: never oversubscribe the CPU.\n- **Campaign view (16 replicas of 10 ns of the protein system).** Without MPS, simultaneous runs change the time and cost of the whole campaign by 12 percent or less on every GPU. With MPS the L40S finishes in 1.8 hours instead of 3.9, the H100 in 1.9 instead of 4.2, the A100 in 3.5 instead of 6.1 and the B200 in 1.5 instead of 3.2, and the cost of GPU time at Modal list prices falls by 43 to 55 percent (L40S 7.6 to 3.5 USD, H100 16.5 to 7.6 USD, A100 12.9 to 7.4 USD, B200 20.3 to 9.4 USD; the A100 is priced at the A100-40GB list price although the card was an 80 GB card); the T4 saves 13 percent and the A10 24 percent. Without MPS the L4 is the cheapest (6.6 USD, 8.3 hours). With MPS the **L40S is both the cheapest and among the fastest** (3.5 USD in 1.8 hours), ahead of the L4 (4.8 USD, 6.0 hours) and the H100 (7.6 USD, 1.9 hours).\n- **Practical rule.** One simulation per GPU with enough CPU threads (8 here) is the right default when MPS is not available. When you control the GPU server and can start MPS, run 4 to 8 independent simulations at once on an L40S, H100, A100 or B200 (the L40S gives the lowest cost per ns in this study); on a T4, L4 or A10 MPS helps only the smallest systems, and without MPS there is nothing to gain on any of them. Never run more simulations than the CPU can feed.\n- **Limits.** MPS was tested on seven GPUs in Modal containers, with one protein and four water systems, one GROMACS build, 2 threads per run and up to 8 runs; MPS was not tested on the local WSL2 setup. The numerical check under MPS (below) covers the H100 and the L4. The `A10G` request returned a card that `nvidia-smi` reports as `NVIDIA A10` (compute capability 8.6, 24 GB); it is listed under that name.\n- **Correction.** The first version of this section (4 December) reported gains of up to 1.8x on Modal and up to 3.2x on the local GPU without MPS. It compared against a single run with 2 threads only, which is CPU-limited on large systems, and the local run overlapped with another job on the GPU. Both are corrected here; the old data is replaced by the series above.'

SYSTEMS5 = ("S", "M", "L", "XL", "P")


def par_data() -> dict:
    """{gpu label: {"r": result, "by": {(system, c): rec}, "single8": {system: ns/day}}} for the main simultaneous-runs series."""
    single8 = {short_gpu(r): {x["system"]: x["ns_per_day_median"] for x in r["benchmark"]["results"] if x["variant"] == "A"} for r in bench_results("gromacs-cuda")}
    out = {}
    for r in parallel_results():
        lab = short_gpu(r)
        out[lab] = {"r": r, "by": {(x["system"], x["concurrent"]): x for x in r["benchmark"]["results"]},
                    "single8": single8.get(lab) or single8.get(lab.replace("80GB", "40GB")) or {}}
    return out


def variant_data(dirname: str) -> dict:
    """Like par_data for another result directory (parallel-mps, parallel-multidir); entries with 0 ns/day (failed) are dropped."""
    single8 = {short_gpu(r): {x["system"]: x["ns_per_day_median"] for x in r["benchmark"]["results"] if x["variant"] == "A"} for r in bench_results("gromacs-cuda")}
    d = CATALOG / "gpu-benchmark" / ("gromacs-cuda-" + dirname)
    rs = sorted((json.loads(f.read_text()) for f in d.glob("*.json")), key=_rank) if d.is_dir() else []
    out = {}
    for r in rs:
        lab = short_gpu(r)
        out[lab] = {"r": r, "by": {(x["system"], x["concurrent"]): x for x in r["benchmark"]["results"] if x["aggregate_ns_per_day"] > 0}, "single8": single8.get(lab) or single8.get(lab.replace("80GB", "40GB")) or {}}
    return out


def ntomp_results() -> list[dict]:
    d = CATALOG / "gpu-benchmark" / "gromacs-cuda-ntomp"
    return sorted((json.loads(f.read_text()) for f in d.glob("*.json")), key=_rank) if d.is_dir() else []


def mps_validation_results() -> list[dict]:
    d = CATALOG / "gpu-validation" / "gromacs-cuda-mps"
    return sorted((json.loads(f.read_text()) for f in d.glob("*.json") if json.loads(f.read_text()).get("validation", {}).get("mps")), key=_rank) if d.is_dir() else []


def thread_results() -> dict:
    """{threads per run: result} of the local thread study (4 simultaneous runs against one)."""
    out = {}
    for d in sorted((CATALOG / "gpu-benchmark").glob("gromacs-cuda-parallel-threads-*")):
        for f in d.glob("*.json"):
            r = json.loads(f.read_text())
            out[r["benchmark"]["threads_per_run"]] = r
    return dict(sorted(out.items()))


def parallel_section() -> list[str]:
    pd = par_data()
    if not pd:
        return []
    from .modalrun import RATE
    rk = rate_key
    first = next(iter(pd.values()))
    atoms = {x["system"]: x["atoms"] for x in first["r"]["benchmark"]["results"]}
    systems = [s for s in SYSTEMS5 if any(s == k[0] for v in pd.values() for k in v["by"])]
    A = "assets/benchmark/"
    gain8 = {}   # best aggregate over all concurrency levels / single run with 8 threads
    for lab, v in pd.items():
        for s in systems:
            recs = [x for (sn, c), x in v["by"].items() if sn == s]
            if recs and v["single8"].get(s):
                best = max(recs, key=lambda x: x["aggregate_ns_per_day"])
                gain8[(lab, s)] = (best["aggregate_ns_per_day"] / v["single8"][s], best["concurrent"])
    vals = [g for g, _ in gain8.values()]
    top = max(gain8.items(), key=lambda kv: kv[1][0])
    n_low = sum(1 for g in vals if g < 1.05)
    out = ["## Several runs at once on one GPU", "",
           "Does an idle large GPU become more efficient when several independent simulations run on it at the same time (separate processes, same system, same settings as variant A, 2 OpenMP threads each, no CPU pinning, no MPS)? The tables give the **sum** of the ns/day of all simultaneous runs (median of 3 repeats; 2 for the first A100-80GB series), with the gain in brackets **against the single run with 8 threads of the benchmark above**. That is the fair baseline: a single run with only 2 threads is often limited by the CPU, so comparing against it would credit the simultaneous runs with the extra CPU threads. Modal containers had 16 vCPUs, the local CPU has 16 cores and 24 threads.", "",
           f"**Short answer:** without NVIDIA MPS, no. Compared with one well-configured run, running several at once gave at most {top[1][0]:.2f}x ({top[0][0]}, system {top[0][1]}); in {n_low} of {len(vals)} GPU and system combinations the gain is below 5 percent, and for several small systems the total is lower than a single run. The gain exists on the fastest GPUs and the largest systems, where a single run cannot use all of the GPU. **With NVIDIA MPS the picture is different**: see [With NVIDIA MPS](#with-nvidia-mps) below, where the H100 and B200 reach 1.5x to 2.7x of a single run, and the L4 3x on the smallest system but little on large ones.", ""]
    cols = sorted({c for v in pd.values() for (_, c) in v["by"]})
    for s in systems:
        out += [f"### System {s} ({atoms[s] / 1000:.0f} k atoms)", "", "Sum of ns/day (gain over one run with 8 threads).", "",
                "| GPU | 1 run, 8 threads | " + " | ".join(f"{c} at once" for c in cols) + " |", "| --- | --- | " + " | ".join("---" for _ in cols) + " |"]
        for lab, v in pd.items():
            sg = v["single8"].get(s)
            row = []
            for c in cols:
                x = v["by"].get((s, c))
                row.append("n/a" if not x or not sg else f"{x['aggregate_ns_per_day']:.0f} ({x['aggregate_ns_per_day'] / sg:.2f}x{'' if x['all_runs_finished'] else ', incomplete'})")
            out.append(f"| {lab} | {sg:.0f} | " + " | ".join(row) + " |" if sg else f"| {lab} | n/a | " + " | ".join("n/a" for _ in cols) + " |")
        out.append("")
    out += ["The A100 appears twice because Modal gave an 80 GB card in the first series (2 repeats, 1, 2, 4, 8 runs) and the 40 GB card in the second; the single-run table above used the 40 GB card for both. The RTX 3060 was measured on an idle GPU (an earlier series on a busy GPU was replaced and is not used).", "",
            "### Plots", "",
            f"![aggregate ns/day with simultaneous runs]({A}parallel-aggregate.svg)", "",
            "Aggregate speed against the number of simultaneous runs; the star marks the single run with 8 threads. A line that stays below the star means that the extra runs do not pay off.", "",
            f"![gain heat maps]({A}parallel-gain-heatmaps.svg)", "",
            "Best total speed over 1 to 8 simultaneous runs, divided by a single run with 2 threads (left) and with 8 threads (right). The left map mixes two effects: sharing the GPU and using more CPU threads in total. The right map is the practical gain.", "",
            f"![speed of each run]({A}parallel-per-run.svg)", "",
            "What each individual simulation gets: its own ns/day relative to a single run with the same 2 threads. With n runs at once, each run takes at least n times as long to finish unless the total speed rises. Time to the first result gets worse when the GPU is already full.", "",
            f"![fairness]({A}parallel-fairness.svg)", "",
            "Slowest run divided by fastest run among the 8 simultaneous runs (1.0 means all runs are equally fast). Values clearly above 1 mean that the GPU scheduler favours some processes.", "",
            f"![ns per dollar with simultaneous runs]({A}parallel-ns-per-dollar.svg)", "",
            "Simulated ns per US dollar of GPU time (Modal list prices, GPU time only) against the number of simultaneous runs; the star is the single run with 8 threads.", "",
            f"![campaign time and cost]({A}parallel-campaign.svg)", "",
            "A practical case: 16 independent replicas of 10 ns each of the protein system (160 ns in total). Time to finish all replicas, and the GPU cost on Modal, with the single 8-thread run one after another and with the best number of simultaneous runs.", ""]
    # campaign table
    out += ["| GPU | One after another (8 threads): hours | Best simultaneous (2 threads each): hours | Best number at once | Cost one after another (USD) | Cost best simultaneous (USD) |", "| --- | --- | --- | --- | --- | --- |"]
    for lab, v in pd.items():
        recs = [x for (sn, c), x in v["by"].items() if sn == "P"]
        sg = v["single8"].get("P")
        if not recs or not sg:
            continue
        best = max(recs, key=lambda x: x["aggregate_ns_per_day"])
        h1, h2 = 160 / sg * 24, 160 / best["aggregate_ns_per_day"] * 24
        price = RATE.get(rk(lab) or "")
        out.append(f"| {lab} | {h1:.1f} | {h2:.1f} | {best['concurrent']} | " + (f"{h1 * price:.2f} | {h2 * price:.2f} |" if price else "- | - |"))
    out += mps_section(pd, atoms, systems, rk, RATE)
    th = thread_results()
    if th:
        out += ["", "### How many threads per run? (local RTX 3060)", "",
                f"![threads study]({A}parallel-threads.svg)", "",
                "Four simultaneous runs against one run, with 1, 2, 4 and 6 OpenMP threads per run (systems S, M, P): total ns/day of 4 runs relative to the single run with the same thread count.", "",
                "| Threads per run | " + " | ".join(f"{s}: 1 run / 4 runs" for s in ("S", "M", "P")) + " |", "| --- | --- | --- | --- |"]
        for t, r in th.items():
            g = lambda sn, c: next((x["aggregate_ns_per_day"] for x in r["benchmark"]["results"] if x["system"] == sn and x["concurrent"] == c), None)
            out.append(f"| {t} | " + " | ".join(f"{g(sn, 1):.0f} / {g(sn, 4):.0f} ({g(sn, 4) / g(sn, 1):.2f}x)" if g(sn, 1) and g(sn, 4) else "n/a" for sn in ("S", "M", "P")) + " |")
    out += ["", "### What it shows", "", PARALLEL_TEXT, ""]
    return out


def mps_section(pd, atoms, systems, rk, RATE) -> list[str]:
    md = variant_data("parallel-mps")
    mu = variant_data("parallel-multidir")
    A = "assets/benchmark/"
    out = []
    if md:
        cols = sorted({c for v in md.values() for (_, c) in v["by"]})
        out += ["", "### With NVIDIA MPS", "",
                "NVIDIA MPS (multi-process service) lets kernels of several processes run on the GPU at the same time instead of being time-sliced. The benchmark script starts the MPS daemon inside the container (`nvidia-cuda-mps-control -d`) and records whether it started (`\"mps\": true` in the result files); it started on all GPUs tested. Everything else is as above: separate processes, 2 threads each, 3 repeats. Tested on " + ", ".join(md) + " (all Modal). Numbers in brackets are the gain over one run with 8 threads without MPS.", ""]
        for s in systems:
            if not any(k[0] == s for v in md.values() for k in v["by"]):
                continue
            out += [f"#### System {s} ({atoms[s] / 1000:.0f} k atoms), MPS", "", "| GPU | 1 run, 8 threads | " + " | ".join(f"{c} at once" for c in cols) + " |", "| --- | --- | " + " | ".join("---" for _ in cols) + " |"]
            for lab, v in md.items():
                sg = v["single8"].get(s)
                row = []
                for c in cols:
                    x = v["by"].get((s, c))
                    row.append("n/a" if not x or not sg else f"{x['aggregate_ns_per_day']:.0f} ({x['aggregate_ns_per_day'] / sg:.2f}x)")
                out.append(f"| {lab} | {sg:.0f} | " + " | ".join(row) + " |")
            out.append("")
        out += [f"![MPS against no MPS]({A}mps-aggregate.svg)", "",
                "Total speed with MPS (solid) and without MPS (dashed, separate processes as in the previous section); the star is the single run with 8 threads.", "",
                f"![MPS gain]({A}mps-gain-heatmap.svg)", "",
                "Best total speed with MPS over 1 to 8 simultaneous runs divided by a single run with 8 threads (left) and by the best total without MPS (right).", "",
                f"![MPS cost and campaign]({A}mps-campaign.svg)", "",
                "The 16 replicas of 10 ns of the protein system (P) again: time to finish and GPU cost on Modal with the single 8-thread run one after another, with the best number of simultaneous runs without MPS, and with MPS (best of 1 to 8 at once).", "",
                "| GPU | One after another (h) | Best without MPS (h) | Best with MPS (h) | Cost: one after another (USD) | Cost: with MPS (USD) |", "| --- | --- | --- | --- | --- | --- |"]
        for lab, v in md.items():
            sg = v["single8"].get("P")
            recs = [x["aggregate_ns_per_day"] for (sn, c), x in v["by"].items() if sn == "P"]
            nm = [x["aggregate_ns_per_day"] for (sn, c), x in pd.get(lab, {"by": {}})["by"].items() if sn == "P"]
            if not sg or not recs:
                continue
            h1, h3 = 160 / sg * 24, 160 / max(recs) * 24
            h2 = 160 / max(nm) * 24 if nm else float("nan")
            price = RATE.get(rk(lab) or "")
            out.append(f"| {lab} | {h1:.1f} | {h2:.1f} | {h3:.1f} | " + (f"{h1 * price:.2f} | {h3 * price:.2f} |" if price else "- | - |"))
        out += ["", "MPS needs the daemon to be started by whoever controls the GPU; inside the Modal container it was possible. We did not test it on the local WSL2 setup. The simulations are the same; MPS changes only how the GPU is shared, and the results were not checked for numerical equivalence beyond the ns/day measurement.", ""]
    if mu:
        cols = sorted({c for v in mu.values() for (_, c) in v["by"]})
        out += ["### With `gmx_mpi -multidir` (one MPI job, no MPS)", "",
                "GROMACS can also run several simulations in one MPI job (`mpirun -np N gmx_mpi mdrun -multidir ...`), all sharing one GPU. Local RTX 3060 (WSL2, no MPS), 2 threads per simulation; the result for one simulation is not available because the MPI job does not start with a single directory. Sum of ns/day (gain over one run with 8 threads):", "",
                "| System | 1 run, 8 threads | " + " | ".join(f"{c} at once" for c in cols) + " |", "| --- | --- | " + " | ".join("---" for _ in cols) + " |"]
        for lab, v in mu.items():
            for s in systems:
                sg = v["single8"].get(s)
                if not sg or not any(k[0] == s for k in v["by"]):
                    continue
                out.append(f"| {s} | {sg:.0f} | " + " | ".join((f"{v['by'][(s, c)]['aggregate_ns_per_day']:.0f} ({v['by'][(s, c)]['aggregate_ns_per_day'] / sg:.2f}x)" if (s, c) in v["by"] else "n/a") for c in cols) + " |")
        out += ["", "It gives the same totals as separate processes, so the time-slicing limit is in how the GPU is shared, not in the number of processes; one MPI job does not replace MPS.", ""]
    mv = mps_validation_results()
    if mv:
        out += ["### Are results under MPS still correct?", "",
                "The CPU-vs-GPU check of the GROMACS image (`validate-gromacs.sh`) was repeated while three other GROMACS runs shared the GPU under MPS. Same measures as on the [GPU validation](gpu-validation.md) page: single-frame force RMS difference and potential-energy relative difference against the CPU, and the difference of the mean potential over 5000 steps and 3 seeds in units of the combined standard error.", "",
                "| GPU | Force RMS difference | Potential energy difference | Mean potential difference (kJ/mol) | Difference / combined SEM |", "| --- | --- | --- | --- | --- |"]
        for r in mv:
            f = r["validation"]["validation"]
            a = f["average_potential_5000_steps_3_seeds"]
            z = a["difference_of_means"] / ((a["cpu_sem"] ** 2 + a["gpu_sem"] ** 2) ** 0.5)
            out.append(f"| {short_gpu(r)} | {f['single_frame']['force_rms_diff_rel']:.2e} | {f['single_frame']['potential_rel_diff']:.2e} | {a['difference_of_means']:.1f} | {abs(z):.2f} |")
        out += ["", "The values are of the same size as without MPS (force differences about 2e-6, differences of the mean within 2 combined standard errors); MPS did not change the numerical agreement within what this test can resolve.", ""]
    nt = ntomp_results()
    if nt:
        A2 = "assets/benchmark/"
        out += ["### OpenMP threads of a single GPU-resident run", "",
                "Why a single run with 2 threads is slower than one with 8 threads even though everything runs on the GPU: the host thread still launches kernels and does the remaining CPU work. A clean sweep (variant A, 1, 2, 4, 8 and 16 threads, pinning off and on, median of 3 repeats):", "",
                "| GPU | System | " + " | ".join(f"{t} threads" for t in (1, 2, 4, 8, 16)) + " |", "| --- | --- | --- | --- | --- | --- | --- |"]
        for r in nt:
            for sname in ("P", "XL"):
                row = {}
                for x in r["benchmark"]["results"]:
                    if x["system"] == sname and x["pin"] == "off":
                        row[x["threads"]] = x["ns_per_day_median"]
                if row:
                    out.append(f"| {short_gpu(r)} | {sname} | " + " | ".join((f"{row[t]:.0f} ({100 * row[t] / row[8]:.0f}%)" if t in row and 8 in row else "n/a") for t in (1, 2, 4, 8, 16)) + " |")
        out += ["", "ns/day with pinning off; the percentage is relative to 8 threads.", "",
                f"![thread sweep]({A2}ntomp-sweep.svg)", "",
                "The same sweep with `-pin on` (solid) and `-pin off` (dashed). The two agree within the run-to-run spread, so pinning does not explain the thread dependence; the faster GPU loses more when threads are taken away (B200 on P: 2 threads give 68 percent of the 8-thread speed, L4: 83 percent). Going to 16 threads adds at most 10 percent.", ""]
    return out


def bench_page() -> str:
    gpu, cpu = bench_results("gromacs-cuda"), bench_results("gromacs-cpu")
    if not gpu:
        return "# GROMACS benchmark\n\nNo results yet.\n"
    atoms = {x["system"]: x["atoms"] for x in gpu[0]["benchmark"]["results"]}
    steps = {x["system"]: x["steps"] for x in gpu[0]["benchmark"]["results"] if x["variant"] == "A"}
    A = "assets/benchmark/"
    out = ["# GROMACS benchmark: ns/day on GPUs and CPU\n",
           "How fast does the GROMACS image run on different NVIDIA GPUs, and how much does a GPU gain over the CPU image? This page answers with short, reproducible measurements. They are for orientation: they are **not a ranking, not a purchase recommendation and not a statement about production runs**.\n",
           "The RTX 3060 was measured locally in Docker Desktop with WSL2 (the same GPU drives the display); the other seven GPUs ran in Modal containers (gVisor sandbox, one driver version). A different host, CPU, driver or system can change the numbers by tens of percent.\n",
           "## What was measured\n",
           f"Image `{gpu[0]['repository']}:{gpu[0]['tag']}` (GROMACS {gpu[0]['benchmark']['gromacs']}, CUDA runtime in the image) for the GPUs and `gromacs-cpu` for the CPU baseline. Single GPU, one thread-MPI rank, 8 OpenMP threads (`-ntmpi 1 -ntomp 8`), 2 fs time step, `-resethway -noconfout -notunepme` (timings start half-way, no trajectory output, no PME tuning), median of 3 runs. Systems:\n",
           "| System | Content | Atoms | Steps (GPU / CPU) |", "| --- | --- | --- | --- |"]
    desc = {"S": "3 nm cubic water box (TIP3P, rigid)", "M": "6 nm water box", "L": "10 nm water box", "XL": "15 nm water box", "P": "trypsin with benzamidine (PDB 3PTB), AMBER99SB-ILDN, water, NPT (C-rescale)"}
    for s in ("S", "M", "L", "XL", "P"):
        if s in atoms:
            out.append(f"| {s} | {desc[s]} | {atoms[s]:,} | {steps.get(s, '')} / {'2000' if s in ('S', 'M', 'P') else 'not run'} |")
    out += ["", "Variants (water boxes use A, B and C; the protein system also uses bonded interactions on the GPU in A and C):", "",
            "- **A**: nonbonded, PME and coordinate update on the GPU (GPU-resident step).",
            "- **B**: nonbonded and PME on the GPU, update on the CPU.",
            "- **C**: as A with `-nstlist 100` (fewer pair-list rebuilds).", ""]
    def avg(r, sname):
        v = [x["ns_per_day_median"] for x in r["benchmark"]["results"] if x["system"] == sname]
        return sum(v) / len(v)
    out += ["## Summary", "",
            "Average ns/day over the three variants A, B and C (they differ by a few percent only), and the speed relative to the Tesla T4. GPUs are ordered from the slowest to the fastest.", "",
            "| GPU | S | M | L | XL | P | Mean speed relative to T4 |", "| --- | --- | --- | --- | --- | --- | --- |"]
    base = gpu[0]
    for r in gpu:
        gm = 1.0
        for k in ("S", "M", "L", "XL", "P"):
            gm *= avg(r, k) / avg(base, k)
        gm **= 1 / 5
        out.append(f"| {short_gpu(r)} | " + " | ".join(f"{avg(r, k):.0f}" for k in ("S", "M", "L", "XL", "P")) + f" | {gm:.1f}x |")
    out += ["", "Mean speed relative to T4 is the geometric mean over the five systems; it summarises these systems only.", "",
            "### Time to simulate 100 ns", "",
            "Wall-clock time that the average speed above corresponds to (100 ns divided by ns/day, times 24). It shows what the differences mean in practice; the real time of a production run also depends on output, analysis and the host.", "",
            "| GPU | S | M | L | XL | P |", "| --- | --- | --- | --- | --- | --- |"]
    fh = lambda h: f"{h:.1f} h" if h < 100 else f"{h:.0f} h"
    for r in gpu:
        out.append(f"| {short_gpu(r)} | " + " | ".join(fh(100 / avg(r, k) * 24) for k in ("S", "M", "L", "XL", "P")) + " |")
    out += ["", "### Time the benchmark itself took", "",
            "Timed mdrun time summed over all runs on that host (the second half of each run, after `-resethway`), derived from the steps and the measured ns/day. Start-up, system preparation and container start are not included.", "",
            "| Host | Timed mdrun time (minutes) |", "| --- | --- |"]
    for r in gpu + cpu:
        sec = sum(x["steps"] * 0.002 / 1000 / v * 86400 for x in r["benchmark"]["results"] for v in x["ns_per_day_runs"] if v) / 2
        out.append(f"| {short_gpu(r) if r in gpu else 'CPU image on ' + r['provider']['name']} | {sec / 60:.1f} |")
    out += ["", "Billed time on Modal for the whole job per GPU (container start, image load and preparation included) was 1.5 to 2.7 minutes, about 0.02 to 0.42 USD at list prices.", ""]
    out += [            "## Results", "", "### All GPUs and systems", "", "Median ns/day of 3 runs; `*` marks more than 5 percent spread between the runs (see the [spread plot](#repeat-spread)).", "",
            "| GPU | System | A | B | C | GPU memory peak (MiB) |", "| --- | --- | --- | --- | --- | --- |"]
    for r in gpu:
        for s in ("S", "M", "L", "XL", "P"):
            vs = {x["variant"]: x for x in r["benchmark"]["results"] if x["system"] == s}
            if not vs:
                continue
            c = lambda v: (f"{vs[v]['ns_per_day_median']:.0f}{'*' if vs[v]['spread_percent'] > 5 else ''}" if v in vs else "n/a")
            out.append(f"| {short_gpu(r)} ({r['host']['compute_capability']}) | {s} | {c('A')} | {c('B')} | {c('C')} | {max(x['gpu_memory_peak_mib'] for x in vs.values())} |")
    out += ["", "### CPU baseline", "", "`gromacs-cpu`, 8 threads, 2000 steps.", "", "| Host | CPU | S | M | P |", "| --- | --- | --- | --- | --- |"]
    for r in cpu:
        vs = {x["system"]: x for x in r["benchmark"]["results"]}
        out.append(f"| {r['provider']['name']} ({r['provider']['runtime']}) | {cpu_text(r)} | " + " | ".join((f"{vs[k]['ns_per_day_median']:.0f}{'*' if vs[k]['spread_percent'] > 5 else ''}" if k in vs else "n/a") for k in ("S", "M", "P")) + " |")
    out += ["",
            "## Plots", "", "### Speed by system", "", f"![ns/day by system and GPU]({A}ns-per-day-by-system.svg)", "",
            "All seven Modal GPUs are within a factor of about 1.7 on the 3 nm box (about 2000 to 3400 ns/day): the step is so short that launch and synchronisation overhead, not arithmetic, set the speed. The differences open up with size.", "",
            "### Scaling with system size", "", f"![speed against system size]({A}scaling-with-size.svg)", "",
            "Speed falls roughly in proportion to the number of atoms once a GPU is full. The dashed lines are the CPU image on 8 threads (S and M only).", "",
            "### Throughput", "", f"![throughput]({A}throughput-saturation.svg)", "",
            "Atom-steps per second rise with system size until the GPU is full. Large GPUs need large systems: the B200 and H100 are far from full at 2.6 k atoms. A curve that is still rising at 326 k atoms means that the GPU could take a larger system.", "",
            "### GPU against CPU image", "", f"![speed-up over the CPU image]({A}speedup-over-cpu.svg)", "",
            "Speed-up over the CPU image on the local CPU (8 threads).", "",
            "### Effect of the mdrun settings", "", f"![variants]({A}variants.svg)", "",
            "Moving the update to the CPU (B) or rebuilding the pair list less often (C) does not give a consistent gain on any GPU. Differences of a few percent are within the run-to-run noise (see below); larger single deviations were not reproduced across GPUs and should not be read as an effect of the setting.", "",
            "### Cost per nanosecond", "", f"![ns per dollar]({A}ns-per-dollar.svg)", "",
            "Modal list prices per GPU hour at the time of the runs (T4 0.59, L4 0.80, A10G 1.10, A100-40GB 2.10, L40S 1.95, H100 3.95, B200 6.25 USD); GPU time only, ignoring container start, CPU and memory charges and any idle time. Prices change; use this as a method, not as a quote.", "",
            "### Repeat spread", "", f"![spread of the repeats]({A}repeat-spread.svg)", "",
            "Spread of the three repeats (max minus min, percent of the median). Small systems on fast GPUs show the largest spread because a run lasts only a second or two.", "",
            "## PARALLEL_MARK", "",
            "## Limits", "",
            "- Short runs of 2000 to 20000 steps: start-up effects are removed with `-resethway`, but this is not a production measurement.",
            "- One protein system and water boxes only; membranes, free-energy perturbation or other force-field settings differ in speed.",
            "- Single GPU, one container; no multi-GPU or multi-node runs.",
            "- Modal hides the CPU model; 8 vCPUs and 16 GiB were requested for every run, so CPU-bound parts (and the CPU image) depend on the host.",
            "",
            "## Reproduce", "",
            f"Script: [`catalog/gpu/bench-gromacs.sh`]({REPO}/blob/main/catalog/gpu/bench-gromacs.sh). Raw results (JSON, one per host, with every run): [`catalog/gpu-benchmark/`]({RAW}/gpu-benchmark/). They are also in the Zenodo record of `gromacs-cuda` and `gromacs-cpu` as `gpu-benchmark.json`.", "",
            "```bash", f"git clone {REPO}", "cd scientific-containers-docs", "uv run --project pipeline scdoc gpu-bench --local        # needs Docker with GPU support", "```", "",
            "See [GPU validation](gpu-validation.md) for the numerical agreement between CPU and GPU results.", ""]
    txt = "\n".join(out)
    ps = parallel_section()
    txt = txt.replace("## PARALLEL_MARK\n\n", "\n".join(ps) + "\n" if ps else "")
    return txt


def run() -> int:
    (DOCS / "gpu-benchmark.md").write_text(bench_page(), encoding="utf-8")
    (DOCS / "gpu-validation.md").write_text(page(), encoding="utf-8")
    n = update_manuals()
    print(f"gpu-docs: docs/gpu-validation.md written, {n} manual(s) updated")
    return 0
