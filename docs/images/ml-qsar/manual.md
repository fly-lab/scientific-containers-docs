# Machine-learning QSAR and ADMET container image (CUDA 12.8)

## 1. What this image is

`firesimulations/ml-qsar:1.0-cuda12.8-r1` is a Python 3.12 chemistry and machine-learning stack for QSAR and ADMET work on an NVIDIA GPU: **RDKit, DeepChem, PyTorch 2.8.0 (CUDA 12.8 wheels), PyTorch Geometric, scikit-learn, XGBoost, LightGBM, Optuna, SHAP, UMAP and ADMET-AI**, with ChEMBL and PubChem clients. The exact versions come from a locked dependency resolution. A recent NVIDIA driver is needed (`--gpus all`); the CUDA libraries are inside the image. Linux `amd64` only. The [ESM](../esm/manual.md) and [GNINA](../gnina/manual.md) images are built on top of it.

## 2. Tags and versions

| Tag | Contents |
| --- | --- |
| `1.0-cuda12.8-r1` | the stack below |

Tag pattern: `<stack line>-cuda<CUDA of the PyTorch wheels>-r<N>`; the line `1.0` is the version of the locked stack.

A published tag never changes; a changed image gets the next `-rN` ([tags and revisions](../../concepts/tags-and-revisions.md)). Digests and DOIs: [release notes](releases/index.md).

## 3. Get the image

```bash
docker pull firesimulations/ml-qsar:1.0-cuda12.8-r1
docker pull firesimulations/ml-qsar@sha256:<digest of the release note>   # byte-exact; preferred in papers
```

Without Docker Hub, download the archive from the Zenodo record of the tag and follow [load an image from Zenodo](../../getting-started/load-from-zenodo.md). See also [verify an image](../../getting-started/verify-an-image.md).

This image needs an NVIDIA driver and Docker GPU support: see [NVIDIA GPU setup](../../getting-started/nvidia-gpu-containers.md).

## 4. Quick start

```bash
docker run --rm --gpus all -e OMP_NUM_THREADS=2 firesimulations/ml-qsar:1.0-cuda12.8-r1
```

=== "Linux / WSL"

    ```bash
    docker run --rm --gpus all -u "$(id -u):$(id -g)" -v "$PWD:/workspace" -w /workspace -e HOME=/tmp -e NUMBA_CACHE_DIR=/tmp/numba firesimulations/ml-qsar:1.0-cuda12.8-r1 python workflow.py
    ```

=== "PowerShell"

    ```powershell
    docker run --rm --gpus all -v "${PWD}:/workspace" -w /workspace firesimulations/ml-qsar:1.0-cuda12.8-r1 python workflow.py
    ```

The default command runs the image's smoke test (chemistry and API imports, classical model fits, Optuna, SHAP, UMAP, a CUDA graph convolution and local ADMET-AI inference). The image runs as root unless you pass `-u`; when you run as another user or with a read-only root file system, set `-e HOME=/tmp -e NUMBA_CACHE_DIR=/tmp/numba` (numba needs a writable cache). The working directory is `/workspace`.

## 5. What is inside

| Package | Version |
| --- | --- |
| Python | 3.12 |
| PyTorch, PyTorch Geometric | 2.8.0+cu128, 2.7.0 |
| RDKit, DeepChem, ADMET-AI | 2026.9.2, 2.8.1.dev20260821122258, 2.0.1 |
| scikit-learn, XGBoost, LightGBM | 1.9.1, 3.4.1, 4.7.0 |
| Optuna, SHAP, UMAP | 5.1.0, 0.48.0, 0.5.12 |
| NumPy | 1.26.4 |
| ChEMBL web-resource client, PubChemPy | 0.10.9, 1.0.5 |

The DeepChem version is a development release that declares Python 3.12 support; its NumPy constraint also decides the SHAP and UMAP versions. PyTorch takes its CUDA 12.8 build from the official wheel index. Base: `python:3.12-slim-bookworm`.

The complete package list is `software-versions.txt` in each Zenodo record; the SBOM is `sbom.spdx.json`.

## 6. Usage guide

```bash
docker run --rm --gpus all -u "$(id -u):$(id -g)" -v "$PWD:/workspace" -w /workspace -e HOME=/tmp -e NUMBA_CACHE_DIR=/tmp/numba firesimulations/ml-qsar:1.0-cuda12.8-r1 python path/to/workflow.py
```

The built-in smoke test is a good first example of the APIs. ChEMBL client start-up needs a live API and is not part of it. **ADMET-AI outputs are model predictions**, not measurements.

## 7. Input and output conventions

| Item | Value |
| --- | --- |
| Working directory | `/workspace` |
| Environment | `HOME`, `NUMBA_CACHE_DIR` must point to a writable folder when not running as root |
| Threads | `OMP_NUM_THREADS` |
| Exit status | the exit status of your command |

## 8. Performance and resources

GPU work uses CUDA 12.8; any NVIDIA GPU supported by that PyTorch build works with a recent driver. Set `OMP_NUM_THREADS` for repeatable CPU timings.

## 9. Verification

```bash
docker run --rm --gpus all -e OMP_NUM_THREADS=2 firesimulations/ml-qsar:1.0-cuda12.8-r1
```

The command must finish without an error and print the package versions, including `Local ADMET smoke passed`. The release pipeline ran it with a GPU as root and as uid 4242 on a read-only root file system (with `HOME` and `NUMBA_CACHE_DIR` set to `/tmp`).

The release pipeline additionally ran the image's smoke test as the image user and as uid 4242 on a read-only root file system, scanned the image for fixable critical or high vulnerabilities and for embedded secrets, and recorded the results in the release note and in `smoke-test-report.txt` of the Zenodo record.

<!-- BEGIN gpu -->
### GPU environment and CPU-vs-GPU comparison

The CUDA runtime is inside the image; the **NVIDIA driver and the GPU are outside it** and are listed here for the tests that were actually run. Full matrix: [GPU validation and reproducibility](../../gpu-validation.md).

**Tested host** (2026-12-04): Tesla T4 (compute capability 7.5, 15 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type T4), Docker engine n/a.

- Image: PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Comparison: ADMET-AI predictions for 10 molecules and 41 endpoints, CPU (cpu) vs GPU (cuda): maximum absolute difference 1.53e-05, mean 2.66e-07.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA A100-SXM4-40GB (compute capability 8.0, 40 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type A100-40GB), Docker engine n/a.

- Image: PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Comparison: ADMET-AI predictions for 10 molecules and 41 endpoints, CPU (cpu) vs GPU (cuda): maximum absolute difference 3.05e-05, mean 4.29e-07.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA GeForce RTX 3060 (compute capability 8.6, 12 GB), driver 621.24 (maximum CUDA supported by the driver: 13.5), Docker Desktop with WSL2, Docker engine 29.3.1.

- Image: PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Comparison: ADMET-AI predictions for 10 molecules and 41 endpoints, CPU (cpu) vs GPU (cuda): maximum absolute difference 1.53e-05, mean 3.22e-07.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA L4 (compute capability 8.9, 22 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type L4), Docker engine n/a.

- Image: PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Comparison: ADMET-AI predictions for 10 molecules and 41 endpoints, CPU (cpu) vs GPU (cuda): maximum absolute difference 1.53e-05, mean 2.31e-07.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA H100 80GB HBM3 (compute capability 9.0, 79 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type H100), Docker engine n/a.

- Image: PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Comparison: ADMET-AI predictions for 10 molecules and 41 endpoints, CPU (cpu) vs GPU (cuda): maximum absolute difference 1.53e-05, mean 2.75e-07.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA B200 (compute capability 10.0, 179 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type B200), Docker engine n/a.

- Image: PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Comparison: ADMET-AI predictions for 10 molecules and 41 endpoints, CPU (cpu) vs GPU (cuda): maximum absolute difference 1.53e-05, mean 2.37e-07.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
<!-- END gpu -->

## 10. Reproducibility checklist for a paper

Record: the tag, the digest and the version DOI of the release note; the exact command lines; the SHA-256 of every input file; the package versions printed by the smoke test, the random seeds of every library (NumPy, PyTorch, scikit-learn, XGBoost, LightGBM, Optuna), the GPU model and driver, and whether deterministic algorithms were enabled. GPU results are not bit-identical between GPU models.

## 11. How to cite

<!-- BEGIN cite -->
**Primary reference: this container image.** If you use this image, cite its Zenodo record (the version DOI of the tag you used):

> Noor, D. H. (2026). *Machine-learning QSAR and ADMET container image (CUDA 12.8)* (Version 1.0-cuda12.8-r1+doc3) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24801062

```bibtex
@software{scdoc_ml_qsar_1_0_cuda12_8_r1_doc3,
  author    = {Noor, Dilwar Hossain},
  title     = {Machine-learning QSAR and ADMET container image (CUDA 12.8)},
  version   = {1.0-cuda12.8-r1+doc3},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24801062},
  url       = {https://doi.org/10.5281/zenodo.24801062}
}
```

All versions of this image line: concept DOI [10.5281/zenodo.24617195](https://doi.org/10.5281/zenodo.24617195). Each Zenodo record also contains `CITATION.cff` and `CITATION.bib`; the [release notes](releases/index.md) list every tag.
<!-- END cite -->

**Secondary references: the programs inside this image.** Please also cite the original publications of the programs you used:

- **RDKit:** cite as requested at https://www.rdkit.org/
- **PyTorch:** Paszke, A. et al. (2019). PyTorch: An imperative style, high-performance deep learning library. *NeurIPS 32*.
- **ADMET-AI:** Swanson, K. et al. (2024). ADMET-AI: a machine learning ADMET platform for evaluation of large-scale chemical libraries. *Bioinformatics* 40, btae416.
- and DeepChem, scikit-learn, XGBoost, LightGBM, Optuna, SHAP, UMAP and PyTorch Geometric as you use them.

## 12. Licences and source offer

Mixed open-source licences per package (BSD-3-Clause for PyTorch, RDKit, scikit-learn and UMAP; MIT for DeepChem, ADMET-AI, LightGBM, Optuna, SHAP and PyTorch Geometric; Apache-2.0 for XGBoost, among others). The NVIDIA CUDA runtime libraries that PyTorch brings as wheels fall under the **NVIDIA EULA**. Per-package licences are in `THIRD_PARTY_LICENSES.txt` and the SBOM of the Zenodo record.

**Source offer.** All Python packages are downloaded from PyPI and the PyTorch wheel index at the exact versions in section 5 (the complete lock is in `software-versions.txt`); sources are available from the upstream projects. On request to the maintainer, the corresponding source of any GPL/LGPL component will be provided for three years from the release date. The build recipe is not distributed.

## 13. Known limits and troubleshooting

- A GPU is required for the default smoke test.
- The image runs as root by default; for other users or a read-only root file system set `HOME` and `NUMBA_CACHE_DIR` (section 4).
- The image has no compiler; installing packages at run time is not supported.
- Model predictions (ADMET-AI) carry model uncertainty.

## 14. Changelog

| Tag | Date | Change |
| --- | --- | --- |
| `1.0-cuda12.8-r1` | 2026-11-28 | first release |
