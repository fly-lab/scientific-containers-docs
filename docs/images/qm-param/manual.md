# Psi4 1.11 QM and parameterisation container image

## 1. What this image is

`firesimulations/qm-param:1.11-r1` is for quantum-chemical reference calculations (**Psi4 1.11**, **xTB 6.7.1**), **RESP charges** (the Psi4 `resp` module) and AMBER-style parameter building for non-standard molecules such as cofactors. It is the published [cadd-prep](../cadd-prep/manual.md) image `26.0-r1` **plus** one extra conda environment `qm`; the base environment is not changed. CPU only, `linux/amd64`. The result of this image is **calculations, not a validated force field**: check charges and parameters in your own workflow.

## 2. Tags and versions

| Tag | Contents |
| --- | --- |
| `1.11-r1` | cadd-prep 26.0-r1 plus the `qm` environment (Psi4 1.11) |

Tag pattern: `<Psi4 release>-r<N>` (the base image digest is in the image labels).

A published tag never changes; a changed image gets the next `-rN` ([tags and revisions](../../concepts/tags-and-revisions.md)). Digests and DOIs: [release notes](releases/index.md).

## 3. Get the image

!!! note "No image archive on Zenodo"
    The Zenodo record of this image documents it (manifest, digests, package list, SBOM, licences, manual) but does **not** contain an image archive, because of component licences: the image is built on cadd-prep and therefore contains the LeDock suite (`ledock`, `lepro`, `lefrag`, `lewater`, vendored binaries), which is distributed for academic use only, and the image ships no LeDock licence text. Pull the image from Docker Hub.

```bash
docker pull firesimulations/qm-param:1.11-r1
docker pull firesimulations/qm-param@sha256:<digest of the release note>   # byte-exact; preferred in papers
```

See [verify an image](../../getting-started/verify-an-image.md).

## 4. Quick start

```bash
docker run --rm firesimulations/qm-param:1.11-r1
```

=== "Linux / WSL"

    ```bash
    docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/qm-param:1.11-r1 qm psi4 input.dat -n 4 --memory 8GB -o output.out
    ```

=== "PowerShell"

    ```powershell
    docker run --rm -v "${PWD}:/workspace" firesimulations/qm-param:1.11-r1 qm psi4 input.dat -n 4 --memory 8GB -o output.out
    ```

There is no entrypoint: the command follows the image name. The working directory is `/workspace`. `qm <command>` runs the command inside the `qm` environment (`micromamba run -n qm`); everything else is the unchanged cadd-prep image. Scratch files go to `/tmp/psi4` (`PSI_SCRATCH`); `HOME` is `/tmp`, so any user id and a read-only root file system work (mount a volume or `--tmpfs` for big scratch). `OMP_NUM_THREADS` is 1 by default: set Psi4's `-n` or `-e OMP_NUM_THREADS=8`. The default command prints the Psi4 version.

## 5. What is inside

| Part | Versions |
| --- | --- |
| base (unchanged) | `cadd-prep:26.0-r1` (AmberTools 26.0, ACPYPE, RDKit, OpenMM, Vina, …; see its manual) |
| environment `qm` | Python 3.12.16, Psi4 1.11, resp 1.0.0, xTB 6.7.1, QCEngine 0.52.0, QCElemental 0.51.4, RDKit 2026.03.1 and Open Babel 3.2.1 (the versions cadd-prep has), NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.1 (186 packages) |
| **Intel MKL 2025.3.1** | installed by Psi4 itself (conda-forge `mkl`, Intel Simplified Software License); its licence text is in `/opt/conda/licenses/qm/mkl-licensing`; the declared licence of every package is in `/opt/conda/licenses/qm/PACKAGES.tsv` |

The complete package list is `software-versions.txt` in each Zenodo record; the SBOM is `sbom.spdx.json`.

## 6. Usage guide

```bash
qmp() { docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/qm-param:1.11-r1 "$@"; }
qmp qm psi4 input.dat -n 4 --memory 8GB -o output.out     # Psi4 (threads -n, memory --memory)
qmp qm xtb mol.xyz --gfn 2 --chrg 0 --opt                 # xTB
qmp qm python resp_script.py                              # Python with psi4, resp, qcengine, RDKit, Open Babel
qmp antechamber -i lig.mol2 -fi mol2 -o lig_bcc.mol2 -fo mol2 -c bcc -nc 0 -at gaff2   # AmberTools tools are called directly, no "qm"
qmp cadd --help                                           # the cadd-prep command line
```

**RESP charges in short** (the release check uses the small STO-3G basis for speed; use a larger basis and an optimised geometry for real work):

```python
import psi4, resp
mol = psi4.geometry("""0 1\n ...your molecule, fixed geometry... \nsymmetry c1\nno_reorient\nno_com""")
mol.update_geometry()
esp_charges, resp_charges = resp.resp([mol], {"VDW_SCALE_FACTORS": [1.4, 1.6, 1.8, 2.0], "VDW_POINT_DENSITY": 1.0, "RESP_A": 0.0005, "RESP_B": 0.1, "BASIS_ESP": "6-31G*"})
```

Known reference values from the release check: water HF/STO-3G −74.9630231385 Eh, xTB GFN2 water −5.070370762 Eh; RESP on methanol gives charges that sum to 0 with a negative oxygen. `psiresp` is not used (its conda-forge package needs an `h5py` version that no longer exists).

## 7. Input and output conventions

| Item | Value |
| --- | --- |
| Working directory | `/workspace` |
| Scratch | `/tmp/psi4` (`PSI_SCRATCH`) |
| Threads and memory | Psi4 `-n` and `--memory`, `OMP_NUM_THREADS` |
| Exit status | non-zero on failure |

## 8. Performance and resources

The Docker VM used for the checks had 8 CPUs and 15.6 GiB; Psi4's thread and memory flags decide speed, and large molecules need much more memory.

## 9. Verification

```bash
docker run --rm firesimulations/qm-param:1.11-r1 bash /opt/tests/smoke.sh
```

The built-in smoke test (27 checks): the AmberTools tools and `cadd` are callable; `qm python` is 3.12 with Psi4 1.11, xTB 6.7.1 and the libraries; Psi4 is not in the base environment; licence files are present; the water HF/STO-3G and xTB energies equal the references; RESP on methanol gives sensible charges; one `antechamber -c bcc`/`parmchk2` pass works. Maintainers' results before release (19 Nov 2026): 27 of 27 as the image user and as uid 4242 on a read-only root file system. The vulnerability scan reported 5 fixable HIGH findings, all in libraries vendored inside `pip` of the cadd-prep base image (the same as for that image); the `qm` environment adds none.

The release pipeline additionally ran the image's smoke test as the image user and as uid 4242 on a read-only root file system, scanned the image for fixable critical or high vulnerabilities and for embedded secrets, and recorded the results in the release note and in `smoke-test-report.txt` of the Zenodo record.

## 10. Reproducibility checklist for a paper

Record: the tag, the digest and the version DOI of the release note; the exact command lines; the SHA-256 of every input file; the Psi4 input (method, basis, geometry, convergence settings), thread and memory settings, and the versions printed by `qm psi4 --version` and `qm xtb --version`.

## 11. How to cite

<!-- BEGIN cite -->
**Primary reference: this container image.** If you use this image, cite its Zenodo record (the version DOI of the tag you used):

> Noor, D. H. (2026). *Psi4 1.11 QM and parameterisation container image* (Version 1.11-r1+doc2) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24628519

```bibtex
@software{scdoc_qm_param_1_11_r1_doc2,
  author    = {Noor, Dilwar Hossain},
  title     = {Psi4 1.11 QM and parameterisation container image},
  version   = {1.11-r1+doc2},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24628519},
  url       = {https://doi.org/10.5281/zenodo.24628519}
}
```

All versions of this image line: concept DOI [10.5281/zenodo.24617116](https://doi.org/10.5281/zenodo.24617116). Each Zenodo record also contains `CITATION.cff` and `CITATION.bib`; the [release notes](releases/index.md) list every tag.
<!-- END cite -->

**Secondary references: the programs inside this image.** Please also cite the original publications of the programs you used:

- **Psi4:** Smith, D. G. A. et al. (2020). Psi4 1.4: Open-source software for high-throughput quantum chemistry. *J. Chem. Phys.* 152, 184108. https://doi.org/10.1063/5.0006002
- **xTB / GFN2-xTB:** Bannwarth, C., Ehlert, S. & Grimme, S. (2019). *J. Chem. Theory Comput.* 15, 1652–1671. https://doi.org/10.1021/acs.jctc.8b01176
- **RESP:** Bayly, C. I. et al. (1993). *J. Phys. Chem.* 97, 10269–10280. https://doi.org/10.1021/j100142a004 and the Psi4 `resp` plug-in as documented by Psi4.
- **AmberTools:** Case, D. A. et al. (2023). *J. Chem. Inf. Model.* 63, 6183–6191. https://doi.org/10.1021/acs.jcim.3c01153

## 12. Licences and source offer

**This image is documented on Zenodo but its archive is not deposited there:** the image is built on cadd-prep and therefore contains the LeDock suite (`ledock`, `lepro`, `lefrag`, `lewater`, vendored binaries), which is distributed for academic use only, and the image ships no LeDock licence text.

| Component | Licence |
| --- | --- |
| Psi4, xTB | LGPL-3.0 |
| RDKit, resp | BSD-3-Clause |
| Open Babel | GPL-2.0 |
| **Intel MKL** | Intel Simplified Software License (redistributable with its licence text, which is in the image) |
| NVIDIA CUDA runtime packages (from the cadd-prep base) | NVIDIA End User License Agreement |
| cadd-prep base | see the [cadd-prep manual](../cadd-prep/manual.md) including the **LeDock suite (academic use only)** |

Per-package licences are in `THIRD_PARTY_LICENSES.txt` and the SBOM of the Zenodo record and in the image (`/opt/conda/licenses/qm/PACKAGES.tsv`).

**Source offer.** All packages come from conda-forge at the exact builds recorded in the labels and in `software-versions.txt`; sources are available from the upstream projects (Psi4 https://github.com/psi4/psi4, xTB https://github.com/grimme-lab/xtb) and the conda-forge feedstocks. On request to the maintainer, the corresponding source of any GPL/LGPL component will be provided for three years from the release date. The build recipe is not distributed.

## 13. Known limits and troubleshooting

- The image is large (8.3 GB uncompressed).
- Psi4 brings Intel MKL; see section 12.
- Not a validated force field; validate charges and parameters yourself.
- Container memory limits matter for Psi4: set `--memory` below the Docker limit.

## 14. Changelog

| Tag | Date | Change |
| --- | --- | --- |
| `1.11-r1` | 2026-11-28 | first release |
