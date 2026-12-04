# GPU validation and reproducibility

A container image fixes the software, including the CUDA runtime inside it. It does **not** fix the NVIDIA driver, the GPU architecture or the host system, which can change numerical behaviour. This page lists, for every GPU image, what is compiled into it, which hosts it was tested on, and how CPU and GPU results compare.

!!! note "Scope of the claims"
    Results on a CPU and a GPU are compared within stated tolerances. Bitwise identical results are **not** claimed, and molecular dynamics trajectories are chaotic: only statistics of observables are comparable. Only the hosts in the table below were tested; all Modal GPUs share one driver version, so driver effects are only partly separated.

## Tested hosts

| GPU | Compute capability | Memory | Driver | Max CUDA of driver | Runtime | CPU | Docker engine | Provider, date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tesla T4 | 7.5 | 15 GB | 620.70.06 | 13.5 | Modal container (GPU type T4) | model hidden by the sandbox; 8 vCPUs and 16 GiB requested | n/a | modal, 2026-12-04 |
| NVIDIA A100-SXM4-40GB | 8.0 | 40 GB | 620.70.06 | 13.5 | Modal container (GPU type A100-40GB) | model hidden by the sandbox; 8 vCPUs and 16 GiB requested | n/a | modal, 2026-12-04 |
| NVIDIA GeForce RTX 3060 | 8.6 | 12 GB | 621.24 | 13.5 | Docker Desktop with WSL2 | 13th Gen Intel(R) Core(TM) i7-13700 | 29.3.1 | local, 2026-12-04 |
| NVIDIA L4 | 8.9 | 22 GB | 620.70.06 | 13.5 | Modal container (GPU type L4) | model hidden by the sandbox; 8 vCPUs and 16 GiB requested | n/a | modal, 2026-12-04 |
| NVIDIA H100 80GB HBM3 | 9.0 | 79 GB | 620.70.06 | 13.5 | Modal container (GPU type H100) | model hidden by the sandbox; 8 vCPUs and 16 GiB requested | n/a | modal, 2026-12-04 |
| NVIDIA B200 | 10.0 | 179 GB | 620.70.06 | 13.5 | Modal container (GPU type B200) | model hidden by the sandbox; 8 vCPUs and 16 GiB requested | n/a | modal, 2026-12-04 |

## Tolerances

The tolerances were fixed after the first results, so they are engineering tolerances for these checks, not hypothesis tests; the observed values are shown next to them.

| Check | Tolerance (engineering, set after the first results) | Largest observed over all tested GPUs | Within? |
| --- | --- | --- | --- |
| single frame: force RMS difference and potential energy relative difference (gromacs-cuda) | < 1e-4 | 5.09e-06 | yes |
| average potential over runs: difference of means (gromacs-cuda) | < 3 combined standard errors | 1.97 | yes |
| OpenMM force RMS difference vs Reference (single, mixed, double) (free-energy) | < 1e-4 | 6.97e-06 | yes |
| ESM-2 minimum cosine similarity per token (1 - value) (esm) | < 1e-4 | 5.36e-07 | yes |
| ADMET-AI maximum absolute difference (ml-qsar) | < 1e-3 | 3.05e-05 | yes |

## Minimum NVIDIA driver

Minimum drivers are defined by NVIDIA for each CUDA major version ([CUDA minor version compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/minor-version-compatibility.html), checked 4 Dec 2026). A driver at or above the minimum runs images built with a toolkit of that major version with a limited feature set; GPUs of newer generations than the toolkit knows need a driver that supports them (the B200 was tested with driver 620.70.06).

| Toolkit family | Linux x86_64 | Windows (where NVIDIA's own pages differ, both are given) |
| --- | --- | --- |
| CUDA 12.x (`gromacs-cuda` 12.9.1, `ml-qsar`, `esm`, `gnina` 12.8) | 525.60.13 or newer | 527.41 or newer (NVIDIA's compatibility PDF) or 528.33 (toolkit release notes) |
| CUDA 11.x (`free-energy` 11.8) | 450.80.02 or newer | 452.39 or newer |

## Images

### GROMACS 2026.4 CUDA 12.9.1 container image

`firesimulations/gromacs:2026.4-cuda12.9.1-auto-r1` · registry digest (linux/amd64) `sha256:f0753ed09ec9b8f9ec05698449e24b2192512e8e18de39020c296bfa4c310332` · [manual](images/gromacs-cuda/manual.md)

- CUDA runtime 12.90, compiler NVIDIA 12.9.86, GPU FFT library cuFFT, precision mixed
- Compiled GPU architectures: 50;60;70;75;80;86;89;90;100;120;120-virtual

| GPU | Compute capability | Driver | CPU vs GPU |
| --- | --- | --- | --- |
| Tesla T4 | 7.5 | 620.70.06 | force RMS diff 2.2e-06; energy diff 8.9e-07; mean potential CPU -35003 ± 31, GPU -35065 ± 10 kJ/mol |
| A100-SXM4-40GB | 8.0 | 620.70.06 | force RMS diff 2.4e-06; energy diff 2.2e-06; mean potential CPU -35018 ± 37, GPU -35044 ± 58 kJ/mol |
| RTX 3060 | 8.6 | 621.24 | force RMS diff 1.9e-06; energy diff 5.1e-06; mean potential CPU -35000 ± 19, GPU -35012 ± 20 kJ/mol |
| L4 | 8.9 | 620.70.06 | force RMS diff 2.2e-06; energy diff 3.0e-06; mean potential CPU -35059 ± 44, GPU -35045 ± 63 kJ/mol |
| H100 80GB HBM3 | 9.0 | 620.70.06 | force RMS diff 2e-06; energy diff 1.7e-06; mean potential CPU -34993 ± 14, GPU -35027 ± 9 kJ/mol |
| B200 | 10.0 | 620.70.06 | force RMS diff 2.1e-06; energy diff 2.2e-06; mean potential CPU -35076 ± 12, GPU -35027 ± 24 kJ/mol |

One frame (same coordinates, `-rerun`) and 5000-step runs with 3 seeds per side on the CPU and on the GPU; the same input run three times on the GPU does not give identical trajectories (they are chaotic and GPU summation order varies), so only statistics are compared. The size of the single-frame differences is similar on all GPUs; it depends on the frame and is **not an accuracy ranking of the GPUs**.

Longer statistical check (100 ps NVT water box, 5 seeds per side, mean potential energy after discarding 20 percent; difference in units of the combined standard error):

| GPU | CPU mean ± SEM (kJ/mol) | GPU mean ± SEM (kJ/mol) | Difference | Difference / combined SEM |
| --- | --- | --- | --- | --- |
| Tesla T4 | -35029 ± 9 | -35038 ± 11 | -9 | 0.59 |
| RTX 3060 | -35020 ± 4 | -35018 ± 9 | 2 | 0.16 |
| L4 | -35030 ± 12 | -35039 ± 10 | -9 | 0.55 |
| H100 80GB HBM3 | -35038 ± 9 | -35030 ± 7 | 8 | 0.71 |
| B200 | -35025 ± 11 | -35029 ± 7 | -4 | 0.26 |

Raw results (JSON): [nvidia-a100-sxm4-40gb-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/gromacs-cuda/nvidia-a100-sxm4-40gb-modal.json), [nvidia-b200-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/gromacs-cuda/nvidia-b200-modal.json), [nvidia-geforce-rtx-3060-local](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/gromacs-cuda/nvidia-geforce-rtx-3060-local.json), [nvidia-h100-80gb-hbm3-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/gromacs-cuda/nvidia-h100-80gb-hbm3-modal.json), [nvidia-l4-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/gromacs-cuda/nvidia-l4-modal.json), [tesla-t4-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/gromacs-cuda/tesla-t4-modal.json)

### OpenFE 1.13.0 free-energy container image (CUDA 11.8)

`firesimulations/free-energy:1.13.0-cuda11.8-r1` · registry digest (linux/amd64) `sha256:41d62c797c3272ad89d8da2a62cf11903193b4ca04529f2fc0c36f8912e182d0` · [manual](images/free-energy/manual.md)

- OpenMM 8.2.0.dev-5377094, platforms Reference, CPU, CUDA, CUDA default precision single (modes tested: single, mixed, double)

| GPU | Compute capability | Driver | CPU vs GPU |
| --- | --- | --- | --- |
| Tesla T4 | 7.5 | 620.70.06 | force RMS diff vs Reference: CPU 6.4e-06, CUDA single 7e-06, CUDA mixed 7e-06, CUDA double 5.1e-06 |
| A100-SXM4-40GB | 8.0 | 620.70.06 | force RMS diff vs Reference: CPU 6.4e-06, CUDA single 7e-06, CUDA mixed 7e-06, CUDA double 5.1e-06 |
| RTX 3060 | 8.6 | 621.24 | force RMS diff vs Reference: CPU 6.4e-06, CUDA single 7e-06, CUDA mixed 7e-06, CUDA double 5.1e-06 |
| L4 | 8.9 | 620.70.06 | force RMS diff vs Reference: CPU 6.5e-06, CUDA single 7e-06, CUDA mixed 7e-06, CUDA double 5.1e-06 |
| H100 80GB HBM3 | 9.0 | 620.70.06 | force RMS diff vs Reference: CPU 6.4e-06, CUDA single 7e-06, CUDA mixed 7e-06, CUDA double 5.1e-06 |
| B200 | 10.0 | 620.70.06 | force RMS diff vs Reference: CPU 6.4e-06, CUDA single 7e-06, CUDA mixed 7e-06, CUDA double 5.1e-06 |

Single water box with PME, forces and energy against the Reference platform in double precision. This validates the OpenMM numerical backend, **not a complete free-energy calculation**.

Raw results (JSON): [nvidia-a100-sxm4-40gb-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/free-energy/nvidia-a100-sxm4-40gb-modal.json), [nvidia-b200-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/free-energy/nvidia-b200-modal.json), [nvidia-geforce-rtx-3060-local](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/free-energy/nvidia-geforce-rtx-3060-local.json), [nvidia-h100-80gb-hbm3-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/free-energy/nvidia-h100-80gb-hbm3-modal.json), [nvidia-l4-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/free-energy/nvidia-l4-modal.json), [tesla-t4-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/free-energy/tesla-t4-modal.json)

### Machine-learning QSAR and ADMET container image (CUDA 12.8)

`firesimulations/ml-qsar:1.0-cuda12.8-r1` · registry digest (linux/amd64) `sha256:e4f1d80dba4985e35b02800c6f31115022d6882f32f0379650f29b03558828d7` · [manual](images/ml-qsar/manual.md)

- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2)
- Compiled GPU architectures of PyTorch: sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120

| GPU | Compute capability | Driver | CPU vs GPU |
| --- | --- | --- | --- |
| Tesla T4 | 7.5 | 620.70.06 | max abs diff 1.5e-05, mean 2.7e-07 (10 molecules, 41 endpoints) |
| A100-SXM4-40GB | 8.0 | 620.70.06 | max abs diff 3.1e-05, mean 4.3e-07 (10 molecules, 41 endpoints) |
| RTX 3060 | 8.6 | 621.24 | max abs diff 1.5e-05, mean 3.2e-07 (10 molecules, 41 endpoints) |
| L4 | 8.9 | 620.70.06 | max abs diff 1.5e-05, mean 2.3e-07 (10 molecules, 41 endpoints) |
| H100 80GB HBM3 | 9.0 | 620.70.06 | max abs diff 1.5e-05, mean 2.8e-07 (10 molecules, 41 endpoints) |
| B200 | 10.0 | 620.70.06 | max abs diff 1.5e-05, mean 2.4e-07 (10 molecules, 41 endpoints) |

Local ADMET-AI predictions for 10 fixed molecules (41 endpoints); the same model on the CPU (`CUDA_VISIBLE_DEVICES` empty) and on the GPU.

Raw results (JSON): [nvidia-a100-sxm4-40gb-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/ml-qsar/nvidia-a100-sxm4-40gb-modal.json), [nvidia-b200-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/ml-qsar/nvidia-b200-modal.json), [nvidia-geforce-rtx-3060-local](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/ml-qsar/nvidia-geforce-rtx-3060-local.json), [nvidia-h100-80gb-hbm3-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/ml-qsar/nvidia-h100-80gb-hbm3-modal.json), [nvidia-l4-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/ml-qsar/nvidia-l4-modal.json), [tesla-t4-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/ml-qsar/tesla-t4-modal.json)

### ESM-2 protein language model container image (CUDA 12.8)

`firesimulations/esm:2-cuda12.8-r1` · registry digest (linux/amd64) `sha256:cc5a8ec771a3fd01d78d73fe1e2f660276d51b96cc958d8de11186d13d4fea5d` · [manual](images/esm/manual.md)

- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2)
- Compiled GPU architectures of PyTorch: sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- facebook/esm2_t12_35M_UR50D revision `6fbf070e65b0b7291e7bbcd451118c216cff79d8`, `model.safetensors` SHA-256 `e35647818e0e064351d4531ed480d225a002567b4b2b93ad3a9246d753150fc0`
- facebook/esm2_t33_650M_UR50D revision `08e4846e537177426273712802403f7ba8261b6c`, `model.safetensors` SHA-256 `a08adabb949fa67ad3c14b509d04fd60368b35007b0095e3358f81200c4f4db0`

| GPU | Compute capability | Driver | CPU vs GPU |
| --- | --- | --- | --- |
| Tesla T4 | 7.5 | 620.70.06 | t12: max diff 3.3e-06, min cosine 0.9999995; t33: max diff 1.7e-05, min cosine 0.9999996 |
| A100-SXM4-40GB | 8.0 | 620.70.06 | t12: max diff 3.3e-06, min cosine 0.9999996; t33: max diff 1.4e-05, min cosine 0.9999996 |
| RTX 3060 | 8.6 | 621.24 | t12: max diff 3.3e-06, min cosine 0.9999995; t33: max diff 1e-05, min cosine 0.9999997 |
| L4 | 8.9 | 620.70.06 | t12: max diff 3.8e-06, min cosine 0.9999995; t33: max diff 2.4e-05, min cosine 0.9999996 |
| H100 80GB HBM3 | 9.0 | 620.70.06 | t12: max diff 4.8e-06, min cosine 0.9999995; t33: max diff 2.9e-05, min cosine 0.9999996 |
| B200 | 10.0 | 620.70.06 | t12: max diff 3.8e-06, min cosine 0.9999995; t33: max diff 3.3e-05, min cosine 0.9999996 |

Last-layer embeddings of 5 fixed sequences in float32 with TF32 off. Cosine similarity is per token; embedding values are of order 1 to 10.

Raw results (JSON): [nvidia-a100-sxm4-40gb-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/esm/nvidia-a100-sxm4-40gb-modal.json), [nvidia-b200-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/esm/nvidia-b200-modal.json), [nvidia-geforce-rtx-3060-local](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/esm/nvidia-geforce-rtx-3060-local.json), [nvidia-h100-80gb-hbm3-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/esm/nvidia-h100-80gb-hbm3-modal.json), [nvidia-l4-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/esm/nvidia-l4-modal.json), [tesla-t4-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/esm/tesla-t4-modal.json)

### GNINA 1.3.3 docking container image (CUDA 12.8)

`firesimulations/gnina:1.3.3-cuda12.8-r1` · registry digest (linux/amd64) `sha256:38d09ba953346fa2e2f375723fe3e581aa9cc77091603b91b5172a560c616078` · [manual](images/gnina/manual.md)

- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2)
- Compiled GPU architectures of PyTorch: sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- gnina v1.3.3 master:6fe1ce2 (CUDA 12.8 executable; CUDA libraries from the PyTorch wheels)

| GPU | Compute capability | Driver | CPU vs GPU |
| --- | --- | --- | --- |
| Tesla T4 | 7.5 | 620.70.06 | CNN score GPU 0.963402 vs CPU 0.963401; docking (seed 1) GPU runs identical, minimised affinities GPU vs CPU same |
| A100-SXM4-40GB | 8.0 | 620.70.06 | CNN score GPU 0.963367 vs CPU 0.963402; docking (seed 1) GPU runs identical, minimised affinities GPU vs CPU same |
| RTX 3060 | 8.6 | 621.24 | CNN score GPU 0.963388 vs CPU 0.963402; docking (seed 1) GPU runs identical, minimised affinities GPU vs CPU same |
| L4 | 8.9 | 620.70.06 | CNN score GPU 0.963388 vs CPU 0.963401; docking (seed 1) GPU runs identical, minimised affinities GPU vs CPU same |
| H100 80GB HBM3 | 9.0 | 620.70.06 | CNN score GPU 0.963365 vs CPU 0.963402; docking (seed 1) GPU runs identical, minimised affinities GPU vs CPU same |
| B200 | 10.0 | 620.70.06 | CNN score GPU 0.963371 vs CPU 0.963402; docking (seed 1) GPU runs identical, minimised affinities GPU vs CPU same |

One protein-ligand complex (PDB 3PTB). Broader generalisation needs more complexes.

Raw results (JSON): [nvidia-a100-sxm4-40gb-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/gnina/nvidia-a100-sxm4-40gb-modal.json), [nvidia-b200-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/gnina/nvidia-b200-modal.json), [nvidia-geforce-rtx-3060-local](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/gnina/nvidia-geforce-rtx-3060-local.json), [nvidia-h100-80gb-hbm3-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/gnina/nvidia-h100-80gb-hbm3-modal.json), [nvidia-l4-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/gnina/nvidia-l4-modal.json), [tesla-t4-modal](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-validation/gnina/tesla-t4-modal.json)

## GROMACS speed (ns/day) on the tested hosts

Short runs on public systems, for orientation: median of 3 runs of a few thousand steps (2 fs), `-resethway`, PME tuning off, 8 OpenMP threads, no output except the log. Variant A: nonbonded, PME, bonded (protein only) and update on the GPU; B: nonbonded and PME on the GPU, update on the CPU; C: as A with `nstlist 100`. Spread above 5 percent between the 3 runs is marked with `*`.

| GPU (compute capability) | S 3 nm water (2 k atoms) | M 6 nm water (21 k atoms) | L 10 nm water (98 k atoms) | XL 15 nm water (325 k atoms) | P trypsin 3PTB (36 k atoms) |
| --- | --- | --- | --- | --- | --- |
| Tesla T4 (7.5; modal) | A 2146 / B 2134 / C 2125 | A 417 / B 414 / C 412 | A 104 / B 103 / C 103 | A 30 / B 30 / C 30 | A 260 / B 268 / C 261 |
| A100-SXM4-40GB (8.0; modal) | A 2022* / B 2017 / C 1994* | A 842 / B 835 / C 829 | A 348 / B 350 / C 353 | A 107 / B 107 / C 108 | A 627 / B 613 / C 607* |
| RTX 3060 (8.6; local) | A 113* / B 127* / C 129* | A 81* / B 102 / C 103* | A 57* / B 57* / C 58* | A 18* / B 19* / C 19* | A 108* / B 111 / C 84* |
| L4 (8.9; modal) | A 2239 / B 2166* / C 2030* | A 744 / B 738 / C 740 | A 225 / B 225 / C 224 | A 66 / B 66 / C 66 | A 464 / B 478 / C 462 |
| H100 80GB HBM3 (9.0; modal) | A 2680* / B 2687 / C 2695* | A 1100 / B 1116 / C 1112* | A 458* / B 478 / C 473 | A 161 / B 161 / C 158* | A 920* / B 786* / C 945* |
| B200 (10.0; modal) | A 3435 / B 3408 / C 3355 | A 1430 / B 1412* / C 1437 | A 610 / B 615 / C 598 | A 209 / B 209 / C 211 | A 1182* / B 1065* / C 1195* |

CPU baseline (the CPU image, `-ntomp 8`, 2000 steps; CPU only):

| Host | S | M | P |
| --- | --- | --- | --- |
| local (Docker Desktop with WSL2; 13th Gen Intel(R) Core(TM) i7-13700) | 409* | 68* | 38* |
| modal (Modal container (CPU only; 8 vCPUs requested); model hidden by the sandbox; 8 vCPUs and 16 GiB requested) | 328* | 65* | 40* |

Notes: speeds depend on system size, settings, CPU, driver and host; Modal containers are shared and sandboxed and the local run is a WSL2 virtual machine, where kernel launch overhead is higher, so small systems are slower than on a bare-metal host. The RTX 3060 was shared with another running GPU job during the measurement (and also drives the display), so its numbers are lower bounds, not a clean measurement. Small systems cannot fill large GPUs, so large GPUs look no faster there. GPU memory in use during the runs (sampled once per second, includes other processes on the GPU) peaked at 5731 MiB. Raw results: [`catalog/gpu-benchmark/`](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-benchmark/). These numbers are not a ranking or a purchase recommendation.

## Scripts and inputs

The probes and comparison scripts are public: [`catalog/gpu/`](https://github.com/fly-lab/scientific-containers-docs/tree/main/catalog/gpu) (GROMACS, OpenMM, ESM-2, ADMET-AI and GNINA comparisons, the benchmark; test input PDB 3PTB is a public structure). The same JSON results are inside the Zenodo record of every GPU image as `gpu-environment.json` (and `gpu-benchmark.json` for GROMACS).

## What is not covered

- GPU architectures and driver versions other than the tested hosts above (the Modal GPUs share driver 620.70.06; the local RTX 3060 uses 621.24). Maxwell and Pascal GPUs are not in the PyTorch builds.
- A plain Linux Docker host: the Modal runs are sandboxed (gVisor) and the local run is Docker Desktop with WSL2.
- Multi-GPU runs and long production simulations (the longest statistical check is 100 ps).

## Add your GPU

Results from other GPUs are welcome. On a machine with an NVIDIA GPU, Docker with GPU support, `git` and [`uv`](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/fly-lab/scientific-containers-docs
cd scientific-containers-docs
uv run --project pipeline scdoc gpu esm --provider community      # or gromacs-cuda, free-energy, ml-qsar, gnina
```

The command writes a JSON file under `catalog/gpu-validation/`. Open an issue in the repository and attach it; results are added with their provenance.
