# GNINA 1.3.3 docking container image (CUDA 12.8)

## 1. What this image is

`firesimulations/gnina:1.3.3-cuda12.8-r1` is **GNINA 1.3.3** (molecular docking with convolutional-neural-network scoring), the upstream **static CUDA 12.8 executable** (about 2 GB), on the [ml-qsar image](../ml-qsar/manual.md), which supplies the CUDA and cuDNN libraries. CNN scoring needs an NVIDIA GPU (`--gpus all`). Linux `amd64` only.

## 2. Tags and versions

| Tag | Contents |
| --- | --- |
| `1.3.3-cuda12.8-r1` | GNINA 1.3.3 (CUDA 12.8 executable) |

Tag pattern: `<GNINA release>-cuda<CUDA of the executable>-r<N>`.

A published tag never changes; a changed image gets the next `-rN` ([tags and revisions](../../concepts/tags-and-revisions.md)). Digests and DOIs: [release notes](releases/index.md).

## 3. Get the image

```bash
docker pull firesimulations/gnina:1.3.3-cuda12.8-r1
docker pull firesimulations/gnina@sha256:<digest of the release note>   # byte-exact; preferred in papers
```

Without Docker Hub, download the archive from the Zenodo record of the tag and follow [load an image from Zenodo](../../getting-started/load-from-zenodo.md). See also [verify an image](../../getting-started/verify-an-image.md).

This image needs an NVIDIA driver and Docker GPU support: see [NVIDIA GPU setup](../../getting-started/nvidia-gpu-containers.md).

## 4. Quick start

```bash
docker run --rm --gpus all firesimulations/gnina:1.3.3-cuda12.8-r1 --version
```

=== "Linux / WSL"

    ```bash
    docker run --rm --gpus all -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/gnina:1.3.3-cuda12.8-r1 -r receptor.pdb -l ligand.sdf --autobox_ligand ligand.sdf -o out.sdf
    ```

=== "PowerShell"

    ```powershell
    docker run --rm --gpus all -v "${PWD}:/workspace" firesimulations/gnina:1.3.3-cuda12.8-r1 -r receptor.pdb -l ligand.sdf --autobox_ligand ligand.sdf -o out.sdf
    ```

The entrypoint is `gnina`: the arguments after the image name are GNINA's arguments (`--version`, `--help`). To run something else, override it with `--entrypoint`. The image runs as root unless you pass `-u`. The working directory is `/workspace`.

## 5. What is inside

| Component | Version |
| --- | --- |
| GNINA | 1.3.3, static CUDA 12.8 executable from https://github.com/gnina/gnina/releases/download/v1.3.3/gnina.cuda12.8.static (SHA-256 `3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172`) |
| CUDA and cuDNN libraries | from the PyTorch wheels of the ml-qsar base (listed in `/etc/ld.so.conf.d`) |
| Base | the ml-qsar image (Python 3.12 stack) |

The complete package list is `software-versions.txt` in each Zenodo record; the SBOM is `sbom.spdx.json`.

## 6. Usage guide

```bash
# dock one ligand into the box defined by a reference ligand
docker run --rm --gpus all -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/gnina:1.3.3-cuda12.8-r1 \
  -r receptor.pdb -l ligand.sdf --autobox_ligand reference.sdf --exhaustiveness 8 --num_modes 9 --seed 1 -o out.sdf
```

The output SDF contains the poses with `minimizedAffinity`, `CNNscore` and `CNNaffinity` fields. Options are described by `--help` and the GNINA documentation. For reproducible docking fix `--seed`. The release check ran a small docking job (a short peptide fragment as receptor, ethanol as ligand, `--seed 1`, `--exhaustiveness 2`, one CPU) and verified that an output with CNN scores was written. Scores are model predictions that need a target-specific benchmark before use.

## 7. Input and output conventions

| Item | Value |
| --- | --- |
| Working directory | `/workspace` |
| Inputs | receptor PDB, ligands SDF/MOL2/PDBQT |
| Outputs | SDF with scores |
| Exit status | non-zero on failure |

## 8. Performance and resources

CNN scoring uses the GPU; `--cpu` sets the CPU threads for the search. Time grows with exhaustiveness and the number of ligands.

## 9. Verification

```bash
docker run --rm --gpus all firesimulations/gnina:1.3.3-cuda12.8-r1 --version
```

Expected: `gnina v1.3.3`. The release pipeline also ran the docking check above as root and as uid 4242 on a read-only root file system, with a GPU.

The release pipeline additionally ran the image's smoke test as the image user and as uid 4242 on a read-only root file system, scanned the image for fixable critical or high vulnerabilities and for embedded secrets, and recorded the results in the release note and in `smoke-test-report.txt` of the Zenodo record.

<!-- BEGIN gpu -->
### GPU environment and CPU-vs-GPU comparison

The CUDA runtime is inside the image; the **NVIDIA driver and the GPU are outside it** and are listed here for the tests that were actually run. Full matrix: [GPU validation and reproducibility](../../gpu-validation.md).

**Tested host** (2026-12-04): Tesla T4 (compute capability 7.5, 15 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type T4), Docker engine n/a.

- Image: PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Image: gnina v1.3.3 master:6fe1ce2 (CUDA 12.8 executable)
- Comparison: PDB 3PTB, trypsin with benzamidine (public).
- Comparison: Scoring the crystal pose: CNN score GPU 0.963402 vs CPU 0.963401; CNN affinity GPU 3.66241 vs CPU 3.66241; minimised affinity GPU -5.80642 vs CPU -5.80642.
- Comparison: Docking with seed 1 (top 3 poses): minimised affinities GPU -6.20468 -6.20508 -5.75778 and CPU -6.20468 -6.20508 -5.75778; CNN scores GPU 0.9811676145 0.9811102748 0.9488848448 vs CPU 0.9811676145 0.9811102748 0.9488849044; two GPU runs with the same seed gave identical results.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA A100-SXM4-40GB (compute capability 8.0, 40 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type A100-40GB), Docker engine n/a.

- Image: PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Image: gnina v1.3.3 master:6fe1ce2 (CUDA 12.8 executable)
- Comparison: PDB 3PTB, trypsin with benzamidine (public).
- Comparison: Scoring the crystal pose: CNN score GPU 0.963367 vs CPU 0.963402; CNN affinity GPU 3.66229 vs CPU 3.66241; minimised affinity GPU -5.80642 vs CPU -5.80642.
- Comparison: Docking with seed 1 (top 3 poses): minimised affinities GPU -6.20468 -6.20508 -5.75778 and CPU -6.20468 -6.20508 -5.75778; CNN scores GPU 0.9811326861 0.9810761213 0.9488064647 vs CPU 0.9811676145 0.9811102748 0.9488850236; two GPU runs with the same seed gave identical results.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA GeForce RTX 3060 (compute capability 8.6, 12 GB), driver 621.24 (maximum CUDA supported by the driver: 13.5), Docker Desktop with WSL2, Docker engine 29.3.1.

- Image: PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Image: gnina v1.3.3 master:6fe1ce2 (CUDA 12.8 executable)
- Comparison: PDB 3PTB, trypsin with benzamidine (public).
- Comparison: Scoring the crystal pose: CNN score GPU 0.963388 vs CPU 0.963402; CNN affinity GPU 3.66232 vs CPU 3.66241; minimised affinity GPU -5.80642 vs CPU -5.80642.
- Comparison: Docking with seed 1 (top 3 poses): minimised affinities GPU -6.20468 -6.20508 -5.75778 and CPU -6.20468 -6.20508 -5.75778; CNN scores GPU 0.9811563492 0.9810936451 0.9488507509 vs CPU 0.9811676145 0.9811102748 0.9488850236; two GPU runs with the same seed gave identical results.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA L4 (compute capability 8.9, 22 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type L4), Docker engine n/a.

- Image: PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Image: gnina v1.3.3 master:6fe1ce2 (CUDA 12.8 executable)
- Comparison: PDB 3PTB, trypsin with benzamidine (public).
- Comparison: Scoring the crystal pose: CNN score GPU 0.963388 vs CPU 0.963401; CNN affinity GPU 3.66228 vs CPU 3.66241; minimised affinity GPU -5.80642 vs CPU -5.80642.
- Comparison: Docking with seed 1 (top 3 poses): minimised affinities GPU -6.20468 -6.20508 -5.75778 and CPU -6.20468 -6.20508 -5.75778; CNN scores GPU 0.9811562300 0.9810935259 0.9488422275 vs CPU 0.9811676145 0.9811102748 0.9488849044; two GPU runs with the same seed gave identical results.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA H100 80GB HBM3 (compute capability 9.0, 79 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type H100), Docker engine n/a.

- Image: PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Image: gnina v1.3.3 master:6fe1ce2 (CUDA 12.8 executable)
- Comparison: PDB 3PTB, trypsin with benzamidine (public).
- Comparison: Scoring the crystal pose: CNN score GPU 0.963365 vs CPU 0.963402; CNN affinity GPU 3.66226 vs CPU 3.66241; minimised affinity GPU -5.80642 vs CPU -5.80642.
- Comparison: Docking with seed 1 (top 3 poses): minimised affinities GPU -6.20468 -6.20508 -5.75778 and CPU -6.20468 -6.20508 -5.75778; CNN scores GPU 0.9811336994 0.9810773730 0.9488184452 vs CPU 0.9811676145 0.9811102748 0.9488850236; two GPU runs with the same seed gave identical results.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
**Tested host** (2026-12-04): NVIDIA B200 (compute capability 10.0, 179 GB), driver 620.70.06 (maximum CUDA supported by the driver: 13.5), Modal container (GPU type B200), Docker engine n/a.

- Image: PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Image: gnina v1.3.3 master:6fe1ce2 (CUDA 12.8 executable)
- Comparison: PDB 3PTB, trypsin with benzamidine (public).
- Comparison: Scoring the crystal pose: CNN score GPU 0.963371 vs CPU 0.963402; CNN affinity GPU 3.66228 vs CPU 3.66241; minimised affinity GPU -5.80642 vs CPU -5.80642.
- Comparison: Docking with seed 1 (top 3 poses): minimised affinities GPU -6.20468 -6.20508 -5.75778 and CPU -6.20468 -6.20508 -5.75778; CNN scores GPU 0.9811340570 0.9810769558 0.9488047361 vs CPU 0.9811676145 0.9811102748 0.9488849044; two GPU runs with the same seed gave identical results.

Only the host above was tested. Other GPU architectures and driver versions are not tested; the minimum driver follows from the CUDA runtime of the image ([NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)). Results on a CPU and a GPU agree within the differences above, they are not bitwise identical.
<!-- END gpu -->

## 10. Reproducibility checklist for a paper

Record: the tag, the digest and the version DOI of the release note; the exact command lines; the SHA-256 of every input file; the exact command line including `--seed`, the receptor and ligand files' hashes, the box definition, and the GPU model and driver.

## 11. How to cite

<!-- BEGIN cite -->
**Primary reference: this container image.** If you use this image, cite its Zenodo record (the version DOI of the tag you used):

> Noor, D. H. (2026). *GNINA 1.3.3 docking container image (CUDA 12.8)* (Version 1.3.3-cuda12.8-r1+doc3) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24801089

```bibtex
@software{scdoc_gnina_1_3_3_cuda12_8_r1_doc3,
  author    = {Noor, Dilwar Hossain},
  title     = {GNINA 1.3.3 docking container image (CUDA 12.8)},
  version   = {1.3.3-cuda12.8-r1+doc3},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24801089},
  url       = {https://doi.org/10.5281/zenodo.24801089}
}
```

All versions of this image line: concept DOI [10.5281/zenodo.24618630](https://doi.org/10.5281/zenodo.24618630). Each Zenodo record also contains `CITATION.cff` and `CITATION.bib`; the [release notes](releases/index.md) list every tag.
<!-- END cite -->

**Secondary references: the programs inside this image.** Please also cite the original publications of the programs you used:

- **GNINA:** McNutt, A. T. et al. (2021). GNINA 1.0: molecular docking with deep learning. *J. Cheminform.* 13, 43. https://doi.org/10.1186/s13321-021-00522-2 and the GNINA 1.3 publication (McNutt et al., 2025, *J. Cheminform.*)
- the publications of AutoDock Vina and smina on which GNINA builds, as described in the GNINA documentation.

## 12. Licences and source offer

GNINA is distributed under **GPL-2.0 and Apache-2.0** (as stated by the upstream project); this image contains the **unmodified upstream binary**. The NVIDIA CUDA/cuDNN libraries from the ml-qsar base fall under the NVIDIA EULA; other packages are described in the [ml-qsar manual](../ml-qsar/manual.md).

**Source offer.** Source: https://github.com/gnina/gnina (release v1.3.3). On request to the maintainer, the same source will be provided for three years from the release date. The build recipe of this image is not distributed; it only adds the verified upstream binary to the ml-qsar image.

## 13. Known limits and troubleshooting

- CNN scoring needs a GPU.
- The executable is large (about 2 GB).
- Docking scores are predictions; validate on your target before using them for selection.

## 14. Changelog

| Tag | Date | Change |
| --- | --- | --- |
| `1.3.3-cuda12.8-r1` | 2026-11-28 | first release |
