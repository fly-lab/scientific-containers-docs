"""GPU validation page and the GPU block of the five GPU manuals, generated from catalog/gpu-validation/*/*.json."""
from __future__ import annotations

import json
import re

from .common import CATALOG, DOCS, ROOT, lines, load_yaml

BEGIN, END = "<!-- BEGIN gpu -->", "<!-- END gpu -->"
LINES = ["gromacs-cuda", "free-energy", "ml-qsar", "esm", "gnina"]


def g(x, n=3):
    return f"{x:.{n}g}" if isinstance(x, (int, float)) else str(x)


def results(line_id: str) -> list[dict]:
    rs = [json.loads(f.read_text()) for f in sorted((CATALOG / "gpu-validation" / line_id).glob("*.json"))]
    return sorted(rs, key=lambda r: (float(r["host"]["compute_capability"]), r["host"]["gpu_name"]))


def host_row(r: dict) -> str:
    h = r["host"]
    return (f"| {h['gpu_name']} | {h['compute_capability']} | {h['memory_mib'] // 1024} GB | {h['driver_version']} | {h['driver_max_cuda_version']} | {r['provider']['runtime']} (kernel {h['kernel']}) "
            f"| {h['docker_engine']} | {h['container_toolkit']} | {r['provider']['name']}, {r['collected'][:10]} |")


def image_lines(r: dict) -> list[str]:
    p = {x["kind"]: x for x in r["image_probe"]}
    out = []
    if "gromacs" in p:
        x = p["gromacs"]
        out += [f"CUDA runtime {x['cuda_runtime']}, compiler {x['cuda_compiler'].split('(')[-1].rstrip(')')}, CUDA driver reported by GROMACS {x['cuda_driver']} (the host's), GPU FFT {x['gpu_fft_library']}, precision {x['precision']}, compiled architectures {x['cuda_targets']}"]
    if "torch" in p:
        x = p["torch"]
        cd = str(x["cudnn"])
        out += [f"PyTorch {x['torch']} (CUDA build {x['cuda_build']}, cuDNN {int(cd) // 10000}.{(int(cd) // 100) % 100}.{int(cd) % 100}), compiled architectures {', '.join(x['arch_list'])}"]
    if "openmm" in p:
        x = p["openmm"]
        out += [f"OpenMM {x['openmm']}, platforms {', '.join(x['platforms'])}, CUDA default precision {x['cuda_properties'].get('Precision', '?')}"]
    if "gnina" in p:
        out += [p["gnina"]["gnina"].split("Built")[0].strip() + " (CUDA 12.8 executable)"]
    return out


def validation_text(r: dict) -> list[str]:
    v = r["validation"]
    k = v["kind"]
    if k == "gromacs_cpu_vs_gpu":
        s, a, rp = v["single_frame"], v["average_potential_5000_steps_3_seeds"], v["gpu_repeat_same_tpr_final_potential"]
        return [f"{v['system']}.",
                f"One frame (same coordinates, `-rerun`): potential energy CPU {g(s['potential_cpu_kj_mol'], 7)} and GPU {g(s['potential_gpu_kj_mol'], 7)} kJ/mol (relative difference {s['potential_rel_diff']:.1e}); force RMS difference {g(s['force_rms_diff_rel'])} of the force RMS ({g(s['force_rms'])} kJ/mol/nm).",
                f"Average potential over 5000 steps, 3 seeds each: CPU {a['cpu_mean']:.0f} ± {a['cpu_sem']:.0f} kJ/mol, GPU {a['gpu_mean']:.0f} ± {a['gpu_sem']:.0f} kJ/mol (standard errors); difference of means {a['difference_of_means']:.0f} kJ/mol.",
                f"GPU run-to-run: the same input run three times on the GPU ended with potential energies spread over {rp['spread']:.0f} kJ/mol: GPU trajectories are not bitwise reproducible, only their statistics are comparable."]
    if k == "openmm_platforms":
        rows = v["platforms_vs_reference"]
        t = ", ".join(f"{n} {g(x['force_rms_diff_rel'])}" for n, x in rows.items())
        return [f"{v['system']}; energy {g(v['reference_energy_kj_mol'], 7)} kJ/mol on the Reference platform.",
                f"Force RMS difference relative to Reference (RMS force {g(v['reference_force_rms'])} kJ/mol/nm): {t}.",
                f"Energy relative difference to Reference: " + ", ".join(f"{n} {x['energy_rel_diff']:.1e}" for n, x in rows.items()) + ".",
                f"CUDA mixed precision repeated on the same input: energy differs by {g(v['cuda_mixed_repeat_energy_diff'])} kJ/mol, largest force component by {g(v['cuda_mixed_repeat_force_max_diff'])} kJ/mol/nm."]
    if k == "esm2_cpu_vs_gpu":
        t = "; ".join(f"{n}: max absolute difference {g(x['max_abs_diff'])} (embedding values up to {g(x['max_abs_value'], 2)}), minimum cosine similarity per token {x['min_cosine_token']:.7f}" for n, x in v["models"].items())
        return [f"ESM-2 last-layer embeddings in {v['dtype']} (TF32 off), {v['n_sequences']} sequences, CPU vs GPU: {t}."]
    if k == "admet_ai_cpu_vs_gpu":
        return [f"ADMET-AI predictions for {v['n_molecules']} molecules and {v['n_endpoints']} endpoints, CPU ({v['cpu_device']}) vs GPU ({v['gpu_device']}): maximum absolute difference {g(v['max_abs_diff'])}, mean {g(v['mean_abs_diff'])}."]
    if k == "gnina_cpu_vs_gpu":
        s, d = v["score_only_crystal_pose"], v["docking_seed1_top3"]
        f = lambda x: float(x.split()[0])
        return [f"{v['system']}.",
                f"Scoring the crystal pose: CNN score GPU {f(s['gpu']['CNNscore']):.6f} vs CPU {f(s['cpu']['CNNscore']):.6f}; CNN affinity GPU {f(s['gpu']['CNNaffinity']):.5f} vs CPU {f(s['cpu']['CNNaffinity']):.5f}; minimised affinity GPU {f(s['gpu']['minimizedAffinity'])} vs CPU {f(s['cpu']['minimizedAffinity'])}.",
                f"Docking with seed 1 (top 3 poses): minimised affinities GPU {d['gpu_run1']['minimizedAffinity'].strip()} and CPU {d['cpu']['minimizedAffinity'].strip()}; CNN scores GPU {d['gpu_run1']['CNNscore'].strip()} vs CPU {d['cpu']['CNNscore'].strip()}; two GPU runs with the same seed gave {'identical' if d['gpu_run1'] == d['gpu_run2'] else 'different'} results."]
    return []


def block(line_id: str) -> str:
    rs = results(line_id)
    if not rs:
        return "_No GPU validation result recorded yet._"
    out = ["### GPU environment and CPU-vs-GPU comparison", "",
           "The CUDA runtime is inside the image; the **NVIDIA driver and the GPU are outside it** and are listed here for the tests that were actually run. Full matrix: [GPU validation and reproducibility](../../gpu-validation.md).", ""]
    for r in rs:
        h = r["host"]
        out += [f"**Tested host** ({r['collected'][:10]}): {h['gpu_name']} (compute capability {h['compute_capability']}, {h['memory_mib'] // 1024} GB), driver {h['driver_version']} (maximum CUDA supported by the driver: {h['driver_max_cuda_version']}), {r['provider']['runtime']}, Docker engine {h['docker_engine']}.", ""]
        out += [f"- Image: {t}" for t in image_lines(r)]
        out += [f"- Comparison: {t}" for t in validation_text(r)]
        out += ["", "Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical."]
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
    return n


def page() -> str:
    ls = {l["id"]: l for l in lines()}
    out = ["# GPU validation and reproducibility\n",
           "A container image fixes the software, including the CUDA runtime inside it. It does **not** fix the NVIDIA driver, the GPU architecture or the host system, which can change numerical behaviour. This page lists, for every GPU image, what is compiled into it, which host it was tested on, and how CPU and GPU results compare.\n",
           "!!! note \"Scope of the claims\"\n    Results on a CPU and a GPU are compared within stated differences. Bitwise identical results are **not** claimed, and molecular dynamics trajectories are chaotic: only statistics of observables are comparable. Only the GPUs listed in the tables were tested.\n",
           "## Tested hosts\n", "| GPU | Compute capability | Memory | Driver | Max CUDA of driver | Runtime | Docker engine | Container GPU support | Provider, date |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    seen = set()
    for lid in LINES:
        for r in results(lid):
            row = host_row(r)
            if row not in seen:
                out.append(row)
                seen.add(row)
    out += ["", "## Images", ""]
    for lid in LINES:
        l = ls[lid]
        out += [f"### {l['title']}", "", f"`{l['repository']}:{l['tag']}` · [manual](images/{lid}/manual.md)", ""]
        for r in results(lid):
            out += [f"- Registry digest (linux/amd64): `{r['registry_digest_linux_amd64']}`"] + [f"- {t}" for t in image_lines(r)] + [f"- Host: {r['host']['gpu_name']}, driver {r['host']['driver_version']} ({r['provider']['name']}, {r['collected'][:10]})"]
            out += [f"- **CPU vs GPU:** {t}" for t in validation_text(r)] + [""]
    out += ["## What is not covered", "",
            "- GPU architectures and driver versions other than the tested hosts above.",
            "- The minimum driver per CUDA version and operating system: it is defined by NVIDIA, see [CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/).",
            "- Multi-GPU runs and long production simulations.", "",
            "## Add your GPU", "",
            "Results from other GPUs are welcome. On a machine with an NVIDIA GPU, Docker with GPU support, `git` and [`uv`](https://docs.astral.sh/uv/):", "",
            "```bash", "git clone https://github.com/fly-lab/scientific-containers-docs", "cd scientific-containers-docs",
            "uv run --project pipeline scdoc gpu esm --provider community      # or gromacs-cuda, free-energy, ml-qsar, gnina", "```", "",
            "The command writes a JSON file under `catalog/gpu-validation/`. Open an issue in the repository and attach it; results are added with their provenance.", ""]
    return "\n".join(out)


def run() -> int:
    (DOCS / "gpu-validation.md").write_text(page(), encoding="utf-8")
    n = update_manuals()
    print(f"gpu-docs: docs/gpu-validation.md written, {n} manual(s) updated")
    return 0
