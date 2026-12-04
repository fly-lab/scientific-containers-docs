# OpenFE 1.13.0 free-energy container image (CUDA 11.8)

## 1. What this image is

`firesimulations/free-energy:1.13.0-cuda11.8-r1` is **OpenFE 1.13.0** (relative and absolute binding free energies) on **OpenMM 8.2.0 with the CUDA platform**, with openmmtools, openmmforcefields, AmberTools 24.8, openff-toolkit and pymbar, installed from OpenFE's own release lock. An **NVIDIA GPU is required** for real runs (`--gpus all`); without a GPU only the CPU platform is available. Python 3.12.15, `linux/amd64`. **Supported GPUs:** the OpenMM build uses CUDA 11.8, so GPUs up to Hopper (compute capability 9.0: RTX 20/30/40, A100, H100) are the designed target. The CPU-vs-GPU comparison also passed on a data-centre Blackwell GPU (B200, compute capability 10.0) in December 2026, see the [GPU validation page](../../gpu-validation.md); **consumer Blackwell GPUs (RTX 50 series, compute capability 12.0) were not tested**.

## 2. Tags and versions

| Tag | Contents |
| --- | --- |
| `1.13.0-cuda11.8-r1` | OpenFE 1.13.0, OpenMM 8.2.0 (CUDA 11.8 build) |

Tag pattern: `<OpenFE release>-cuda<toolkit>-r<N>`; a later CUDA line is a separate tag series.

A published tag never changes; a changed image gets the next `-rN` ([tags and revisions](../../concepts/tags-and-revisions.md)). Digests and DOIs: [release notes](releases/index.md).

## 3. Get the image

```bash
docker pull firesimulations/free-energy:1.13.0-cuda11.8-r1
docker pull firesimulations/free-energy@sha256:<digest of the release note>   # byte-exact; preferred in papers
```

Without Docker Hub, download the archive from the Zenodo record of the tag and follow [load an image from Zenodo](../../getting-started/load-from-zenodo.md). See also [verify an image](../../getting-started/verify-an-image.md).

This image needs an NVIDIA driver (CUDA 11.8 or newer supported) and Docker GPU support: see [NVIDIA GPU setup](../../getting-started/nvidia-gpu-containers.md).

## 4. Quick start

```bash
docker run --rm --gpus all firesimulations/free-energy:1.13.0-cuda11.8-r1 python -m openmm.testInstallation
```

=== "Linux / WSL"

    ```bash
    docker run --rm --gpus all -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/free-energy:1.13.0-cuda11.8-r1 openfe --help
    ```

=== "PowerShell"

    ```powershell
    docker run --rm --gpus all -v "${PWD}:/workspace" firesimulations/free-energy:1.13.0-cuda11.8-r1 openfe --help
    ```

There is no entrypoint: the command follows the image name. The working directory is `/workspace`. Pass `-u "$(id -u):$(id -g)"` so that files belong to you; caches and configuration go to `/tmp`, so any user id and a read-only root file system work. `OMP_NUM_THREADS` is 1 by default; `OPENMM_CPU_THREADS` sets the threads of the CPU platform.

## 5. What is inside

| Part | Version |
| --- | --- |
| OpenFE | 1.13.0 |
| OpenMM / CUDA | 8.2.0 (CUDA 11.8 build) / cudatoolkit 11.8.0 |
| openmmtools, openmmforcefields, openff-toolkit, pymbar | 0.26.0, 0.15.1, 0.19.0, 4.2.0 |
| AmberTools, RDKit | 24.8, 2025.09.6 |
| Python, NumPy | 3.12.15, 2.5.4 (387 packages in total) |

The packages come from the official OpenFE release lock `openfe-1.13.0-conda-lock.yml` (https://github.com/OpenFreeEnergy/openfe/releases/tag/v1.13.0, SHA-256 `316b313f6377e02474b06f0072ce733bfe1915bb2eda4ebaf8fedaa57b547e6f`). **One deviation:** four leaf libraries were raised to fixed versions because a vulnerability scan reported critical or high findings for the October lock (Pillow 12.3.0 to 13.0.0, certifi 2026.7.22 to 2026.10.23, Brotli 1.2.0 to 1.2.1, filelock 4.1.1 to 4.2.12, and their direct dependants). OpenFE and OpenMM are unchanged. AmberTools here is 24.8 while the cadd-prep image has 26.0: prepare parameters there and hand them over as files.

The complete package list is `software-versions.txt` in each Zenodo record; the SBOM is `sbom.spdx.json`.

## 6. Usage guide

```bash
fe() { docker run --rm --gpus all -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/free-energy:1.13.0-cuda11.8-r1 "$@"; }
fe openfe plan-rbfe-network -M ligands/ -p protein.pdb -o network                         # plan: one JSON per leg
fe openfe quickrun network/transformations/<leg>.json -o results/<leg>.json -d results/<leg>   # run one leg on the GPU
fe python script.py                                                                        # Python with openfe, openmm, openmmtools, openff-toolkit, pymbar
fe python -m openmm.testInstallation                                                       # platforms; CUDA must appear
```

The OpenFE documentation (https://docs.openfree.energy/) is the command reference; tutorials with example data: `openfe fetch rbfe-tutorial` (needs internet). Each leg of a real calculation takes hours on one GPU: use `docker run -d` and keep the results folder on a mounted volume. Non-standard residues and cofactors of your receptor must be parameterised before planning.

## 7. Input and output conventions

| Item | Value |
| --- | --- |
| Working directory | `/workspace` |
| Threads | `OMP_NUM_THREADS` (1), `OPENMM_CPU_THREADS` |
| Caches, `HOME`, `USER` | set to values that work for any uid |

## 8. Performance and resources

Real legs are GPU-bound and take hours. The image tests used an NVIDIA RTX 3060; performance on other GPUs differs.

## 9. Verification

```bash
docker run --rm --gpus all firesimulations/free-energy:1.13.0-cuda11.8-r1 python -m openmm.testInstallation
docker run --rm --gpus all firesimulations/free-energy:1.13.0-cuda11.8-r1 bash /opt/tests/smoke.sh
```

Expected: the platforms Reference, CPU and **CUDA**; forces agree on all platforms. Maintainers' results before release (19 Nov 2026, RTX 3060, driver 621.24): 13 of 13 checks with the GPU (Lennard-Jones energy equals the analytic value on every platform to 1e-4 relative; Reference versus CUDA median force difference 6.7e-6; `plan-rbfe-network` runs), also as uid 4242 on a read-only root file system; OpenFE's own fast test set: 1970 passed, 139 skipped, 0 failed; no fixable critical or high vulnerabilities.

The release pipeline additionally ran the image's smoke test as the image user and as uid 4242 on a read-only root file system, scanned the image for fixable critical or high vulnerabilities and for embedded secrets, and recorded the results in the release note and in `smoke-test-report.txt` of the Zenodo record.

<!-- BEGIN gpu -->
### GPU environment and CPU-vs-GPU comparison

The CUDA runtime is inside the image; the **NVIDIA driver and the GPU are outside it** and are listed here for the tests that were actually run. Full matrix: [GPU validation and reproducibility](../../gpu-validation.md).

**Tested host** (2026-12-04): Tesla T4 (compute capability 7.5, 15 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type T4), Docker engine n/a.

- Image: OpenMM 8.2.0.dev-5377094, platforms Reference, CPU, CUDA, CUDA default precision single
- Comparison: TIP3P water box, 1503 particles, PME, cutoff 0.9 nm; energy -1606.997 kJ/mol on the Reference platform.
- Comparison: Force RMS difference relative to Reference (RMS force 1.11e+04 kJ/mol/nm): CPU 6.44e-06, CUDA_single 6.97e-06, CUDA_mixed 6.97e-06, CUDA_double 5.08e-06.
- Comparison: Energy relative difference to Reference: CPU 3.0e-05, CUDA_single 5.2e-05, CUDA_mixed 5.1e-05, CUDA_double 2.8e-05.
- Comparison: CUDA mixed precision repeated on the same input: energy differs by 4.85e-05 kJ/mol, largest force component by 0.000175 kJ/mol/nm.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA A100-SXM4-40GB (compute capability 8.0, 40 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type A100-40GB), Docker engine n/a.

- Image: OpenMM 8.2.0.dev-5377094, platforms Reference, CPU, CUDA, CUDA default precision single
- Comparison: TIP3P water box, 1503 particles, PME, cutoff 0.9 nm; energy -1606.997 kJ/mol on the Reference platform.
- Comparison: Force RMS difference relative to Reference (RMS force 1.11e+04 kJ/mol/nm): CPU 6.44e-06, CUDA_single 6.97e-06, CUDA_mixed 6.97e-06, CUDA_double 5.08e-06.
- Comparison: Energy relative difference to Reference: CPU 3.0e-05, CUDA_single 5.4e-05, CUDA_mixed 5.1e-05, CUDA_double 2.8e-05.
- Comparison: CUDA mixed precision repeated on the same input: energy differs by 5.37e-05 kJ/mol, largest force component by 0.000183 kJ/mol/nm.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA GeForce RTX 3060 (compute capability 8.6, 12 GB), driver 621.24 (maximum CUDA supported by the driver: 13.5), Docker Desktop with WSL2, Docker engine 29.3.1.

- Image: OpenMM 8.2.0.dev-5377094, platforms Reference, CPU, CUDA, CUDA default precision single
- Comparison: TIP3P water box, 1503 particles, PME, cutoff 0.9 nm; energy -1606.997 kJ/mol on the Reference platform.
- Comparison: Force RMS difference relative to Reference (RMS force 1.11e+04 kJ/mol/nm): CPU 6.43e-06, CUDA_single 6.97e-06, CUDA_mixed 6.97e-06, CUDA_double 5.08e-06.
- Comparison: Energy relative difference to Reference: CPU 3.0e-05, CUDA_single 5.2e-05, CUDA_mixed 5.1e-05, CUDA_double 2.8e-05.
- Comparison: CUDA mixed precision repeated on the same input: energy differs by 1.46e-06 kJ/mol, largest force component by 0.000259 kJ/mol/nm.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA L4 (compute capability 8.9, 22 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type L4), Docker engine n/a.

- Image: OpenMM 8.2.0.dev-5377094, platforms Reference, CPU, CUDA, CUDA default precision single
- Comparison: TIP3P water box, 1503 particles, PME, cutoff 0.9 nm; energy -1606.997 kJ/mol on the Reference platform.
- Comparison: Force RMS difference relative to Reference (RMS force 1.11e+04 kJ/mol/nm): CPU 6.46e-06, CUDA_single 6.97e-06, CUDA_mixed 6.97e-06, CUDA_double 5.08e-06.
- Comparison: Energy relative difference to Reference: CPU 3.0e-05, CUDA_single 5.2e-05, CUDA_mixed 5.1e-05, CUDA_double 2.8e-05.
- Comparison: CUDA mixed precision repeated on the same input: energy differs by -3.1e-05 kJ/mol, largest force component by 0.000183 kJ/mol/nm.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA H100 80GB HBM3 (compute capability 9.0, 79 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type H100), Docker engine n/a.

- Image: OpenMM 8.2.0.dev-5377094, platforms Reference, CPU, CUDA, CUDA default precision single
- Comparison: TIP3P water box, 1503 particles, PME, cutoff 0.9 nm; energy -1606.997 kJ/mol on the Reference platform.
- Comparison: Force RMS difference relative to Reference (RMS force 1.11e+04 kJ/mol/nm): CPU 6.45e-06, CUDA_single 6.97e-06, CUDA_mixed 6.97e-06, CUDA_double 5.08e-06.
- Comparison: Energy relative difference to Reference: CPU 3.0e-05, CUDA_single 5.0e-05, CUDA_mixed 5.1e-05, CUDA_double 2.8e-05.
- Comparison: CUDA mixed precision repeated on the same input: energy differs by 5.67e-06 kJ/mol, largest force component by 0.000168 kJ/mol/nm.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA B200 (compute capability 10.0, 179 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type B200), Docker engine n/a.

- Image: OpenMM 8.2.0.dev-5377094, platforms Reference, CPU, CUDA, CUDA default precision single
- Comparison: TIP3P water box, 1503 particles, PME, cutoff 0.9 nm; energy -1606.997 kJ/mol on the Reference platform.
- Comparison: Force RMS difference relative to Reference (RMS force 1.11e+04 kJ/mol/nm): CPU 6.44e-06, CUDA_single 6.97e-06, CUDA_mixed 6.97e-06, CUDA_double 5.08e-06.
- Comparison: Energy relative difference to Reference: CPU 3.0e-05, CUDA_single 5.3e-05, CUDA_mixed 5.1e-05, CUDA_double 2.8e-05.
- Comparison: CUDA mixed precision repeated on the same input: energy differs by -3.78e-05 kJ/mol, largest force component by 0.000153 kJ/mol/nm.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
<!-- END gpu -->

## 10. Reproducibility checklist for a paper

Record: the tag, the digest and the version DOI of the release note; the exact command lines; the SHA-256 of every input file; the OpenFE protocol settings, the planned network JSON files, the random seeds, the GPU model and driver, and the platform used (CUDA, mixed precision).

## 11. How to cite

<!-- BEGIN cite -->
**Primary reference: this container image.** If you use this image, cite its Zenodo record (the version DOI of the tag you used):

> Noor, D. H. (2026). *OpenFE 1.13.0 free-energy container image (CUDA 11.8)* (Version 1.13.0-cuda11.8-r1+doc3) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24801047

```bibtex
@software{scdoc_free_energy_1_13_0_cuda11_8_r1_doc3,
  author    = {Noor, Dilwar Hossain},
  title     = {OpenFE 1.13.0 free-energy container image (CUDA 11.8)},
  version   = {1.13.0-cuda11.8-r1+doc3},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24801047},
  url       = {https://doi.org/10.5281/zenodo.24801047}
}
```

All versions of this image line: concept DOI [10.5281/zenodo.24616691](https://doi.org/10.5281/zenodo.24616691). Each Zenodo record also contains `CITATION.cff` and `CITATION.bib`; the [release notes](releases/index.md) list every tag.
<!-- END cite -->

**Secondary references: the programs inside this image.** Please also cite the original publications of the programs you used:

- **OpenFE:** see https://docs.openfree.energy/ for the current citation recommendation.
- **OpenMM:** Eastman, P. et al. (2017). OpenMM 7: Rapid development of high performance algorithms for molecular dynamics. *PLoS Comput. Biol.* 13, e1005659. https://doi.org/10.1371/journal.pcbi.1005659
- and openmmtools, openmmforcefields, the Open Force Field, pymbar and AmberTools as appropriate.

## 12. Licences and source offer

OpenFE and OpenMM are MIT-licensed; AmberTools 24.8 components carry their own licences (some with restrictions; check them for your use); the CUDA runtime libraries from the conda packages fall under the NVIDIA licence. Per-package licences are listed in `THIRD_PARTY_LICENSES.txt` and the SBOM of the Zenodo record.

**Source offer.** All packages come from conda-forge at the exact builds recorded in `software-versions.txt`; sources are available from the upstream projects and the conda-forge feedstocks. On request to the maintainer, the corresponding source of any GPL/LGPL package will be provided for three years from the release date. The build recipe is not distributed.

## 13. Known limits and troubleshooting

- **Consumer Blackwell GPUs (RTX 50 series, compute capability 12.0) were not tested.** A data-centre Blackwell GPU (B200, compute capability 10.0) passed the comparison tests, but the image is built for the CUDA 11.8 toolkit; a later image with a newer CUDA toolkit will be published as a separate tag series when OpenFE publishes a lock for it.
- Tested on one GPU model (RTX 3060); not tested on multi-GPU hosts.
- Not tested: your receptor's non-standard residues or cofactors, long production runs.

## 14. Changelog

| Tag | Date | Change |
| --- | --- | --- |
| `1.13.0-cuda11.8-r1` | 2026-11-28 | first release |
