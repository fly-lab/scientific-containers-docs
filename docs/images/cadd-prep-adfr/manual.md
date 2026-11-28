# cadd-prep 26.0 with ADFR suite container image

## 1. What this image is

`firesimulations/cadd-prep:26.0-adfr-r1` prepares ligands and receptors and builds systems for molecular simulation: **ligand parameters (AmberTools, GAFF2, ACPYPE), receptor preparation, CPU docking (AutoDock Vina, QuickVina, smina, LeDock) and system building for GROMACS**, in one image with direct commands (no conda activation, no shell wrapper). Nothing about the chemistry is guessed: you give the net charge, the pH and the search box. CPU only, `linux/amd64`. This variant adds the **ADFR suite 1.0** (`prepare_receptor`, `prepare_ligand`) for AutoDockTools-style PDBQT preparation. Use it only if you need ADFR's own preparation (for example to reproduce an older workflow); `cadd dock` uses Meeko and does not need ADFR.

## 2. Tags and versions

| Tag | Contents |
| --- | --- |
| `26.0-r1` | cadd-prep core ([manual](../cadd-prep/manual.md)) |
| `26.0-adfr-r1` | core plus the ADFR suite ([manual](../cadd-prep-adfr/manual.md)) |
| `26.0-vinacarb-r1` | core plus Vina-Carb ([manual](../cadd-prep-vinacarb/manual.md)) |

Tag pattern: `<AmberTools release>[-<variant>]-r<N>`. The `adfr` variant is the only one that contains the ADFR programs.

A published tag never changes; a changed image gets the next `-rN` ([tags and revisions](../../concepts/tags-and-revisions.md)). Digests and DOIs: [release notes](releases/index.md).

## 3. Get the image

!!! note "No image archive on Zenodo"
    The Zenodo record of this image documents it (manifest, digests, package list, SBOM, licences, manual) but does **not** contain an image archive, because of component licences: the image contains the LeDock suite (`ledock`, `lepro`, `lefrag`, `lewater`, vendored binaries), which is distributed for academic use only, and the image ships no LeDock licence text. The ADFR variant also contains ADFRsuite parts (mslib, UTpackages, MSMS) that are free for academic and non-commercial use only. Pull the image from Docker Hub.

```bash
docker pull firesimulations/cadd-prep:26.0-adfr-r1
docker pull firesimulations/cadd-prep@sha256:<digest of the release note>   # byte-exact; preferred in papers
```

See [verify an image](../../getting-started/verify-an-image.md).

## 4. Quick start

```bash
docker run --rm firesimulations/cadd-prep:26.0-adfr-r1 cadd versions
```

=== "Linux / WSL"

    ```bash
    docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/cadd-prep:26.0-adfr-r1 cadd prep-receptor -i protein.pdb -o receptor --chains A --ph 7.0
    ```

=== "PowerShell"

    ```powershell
    docker run --rm -v "${PWD}:/workspace" firesimulations/cadd-prep:26.0-adfr-r1 cadd prep-receptor -i protein.pdb -o receptor --chains A --ph 7.0
    ```

There is no entrypoint: the command follows the image name. The working directory is `/workspace`. The image runs as the unprivileged user `mambauser`; pass `-u "$(id -u):$(id -g)"` so that files belong to you. All commands read and write below the current directory and write a `*.report.json`; a failed check exits non-zero. `HOME` and caches point to `/tmp`.

## 5. What is inside

| Package | Version |
| --- | --- |
| Python | 3.12.16 |
| AmberTools | 26.0 |
| ACPYPE, ParmEd | 2026.10.15, 4.3.1 |
| RDKit, Meeko, AutoDock Vina | 2026.3.1, 0.8.0, 1.2.7 |
| gemmi, ProDy, MDAnalysis | 0.7.5, 2.6.1, 2.11.0 |
| NumPy, SciPy, molscrub | 2.5.5, 1.18.1, 0.3.2 |

Other tools on `PATH`: `antechamber`, `parmchk2`, `tleap`, `sqm`, `pdb4amber`, `obabel`, `vina`, `autogrid4`, `fpocket`, `pdb2pqr30`, `propka3`, `mk_prepare_ligand.py`, `mk_prepare_receptor.py`, `scrub.py`, vendored static binaries `smina`, `qvina2.1`, `qvina-w` (in `/opt/cadd/bin`) and the **LeDock suite** (`ledock`, `lepro`, `lefrag`, `lewater`; **academic use only**). Print everything with `cadd versions`. The conda packages come from conda-forge at exact builds; `molscrub` from PyPI with a hash.

**ADFR extras:** `prepare_receptor` and `prepare_ligand` are wrapper commands that start ADFR's own Python 2.7 only for their own process; that Python is not on your `PATH`. The wrappers need a **writable and executable `/tmp`**: with `--read-only` add `--tmpfs /tmp:exec`, otherwise ADFR stops with a `MemoryError`.

The complete package list is `software-versions.txt` in each Zenodo record; the SBOM is `sbom.spdx.json`.

## 6. Usage guide

```bash
cadd() { docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/cadd-prep:26.0-adfr-r1 cadd "$@"; }
cadd prep-receptor -i protein.pdb -o receptor --chains A --ph 7.0
cadd check-ligand  -i ligand.sdf -o ligand
cadd param-ligand  -i ligand/LIG_H.sdf -n 0 -o ligand            # -n = net charge (required)
cadd dock -r receptor/receptor_amber.pdb -l ligand/LIG_H.sdf -o docking --auto-pocket
cadd map-pose -p docking/poses.sdf -l ligand/LIG_H.sdf --param-dir ligand -o pose
cadd assemble -r receptor/receptor_amber.pdb --param-dir ligand --pose-mol2 pose/LIG_pose.mol2 -o system --salt 0.15
cadd report .
```

Then run GROMACS on `system/complex.gro` and `system/complex.top` (the [GROMACS images](../gromacs-cpu/manual.md)). 

| Command | What it does |
| --- | --- |
| `cadd prep-receptor` | keeps the chosen chains and the first model; refuses metal ions, non-standard residues and hetero groups (`--drop-hetero` removes ligands and cofactors); protonates with PROPKA at `--ph` (pdb2pqr), then `pdb4amber`; writes `receptor_amber.pdb` |
| `cadd check-ligand` | one molecule, 3D, one fragment, no metals, supported elements; adds hydrogens; does **not** change protonation or tautomer: confirm them yourself |
| `cadd param-ligand` | ACPYPE with GAFF2 and AM1-BCC; `-n` (net charge) is required and must match the SDF; checks atom count and total charge of the topology |
| `cadd dock` | Meeko preparation, then `vina`, `qvina2.1`, `qvina-w` or `smina`; box from `--center/--size`, `--box-from <ligand>` or `--auto-pocket` (fpocket); seed and box are recorded |
| `cadd map-pose` | puts the docked pose into the topology's atom order by chemical graph match, rebuilds hydrogens, checks bond lengths |
| `cadd assemble` | `tleap` (ff14SB or ff19SB, GAFF2, TIP3P/OPC/SPC-E, neutralised, optional NaCl), then ParmEd to `complex.top/.gro`; checks charge, atom counts and one ligand |
| `cadd report` | collects all `*.report.json` into `summary.json` and `summary.md`; exit 1 if any step failed |
| `cadd versions` | tool and package versions as JSON |

Each command also exists as a stand-alone executable (`cadd-dock`, `cadd-assemble`, and so on). Metal ions in a receptor are not supported.

The ADFR wrappers (`prepare_receptor -r receptor.pdb -o receptor.pdbqt`, `prepare_ligand -l ligand.mol2 -o ligand.pdbqt`) are in `/opt/cadd/bin`; `autogrid4` is in every variant.

## 7. Input and output conventions

| Item | Value |
| --- | --- |
| Working directory | `/workspace` |
| Reports | one `*.report.json` per step, collected by `cadd report` |
| Exit status | non-zero when a check fails |
| Seed, box | recorded in the docking report |

## 8. Performance and resources

CPU docking time grows with exhaustiveness and ligand count; `cadd dock` options set threads and exhaustiveness (see `cadd dock --help`). AM1-BCC charges for larger ligands take minutes.

## 9. Verification

```bash
docker run --rm firesimulations/cadd-prep:26.0-adfr-r1 cadd versions
```

The release pipeline checks that `cadd versions` reports AmberTools 26.0, that `antechamber` and `tleap` run, and (for the variants) the extra programs, as the image user and as uid 4242 on a read-only root file system. The maintainers' own test suite before release covers every `cadd` command on a real protein (ubiquitin, PDB 1UBQ) including the failure cases, runs as a non-root user on a read-only root, and verifies that GROMACS accepts the built systems without `-maxwarn`. Scan results are in the release note.

The release pipeline additionally ran the image's smoke test as the image user and as uid 4242 on a read-only root file system, scanned the image for fixable critical or high vulnerabilities and for embedded secrets, and recorded the results in the release note and in `smoke-test-report.txt` of the Zenodo record.

## 10. Reproducibility checklist for a paper

Record: the tag, the digest and the version DOI of the release note; the exact command lines; the SHA-256 of every input file; the full command lines, the net charge and pH you chose, the docking box and seed (recorded in the reports), the hashes of the input files, and the output of `cadd versions`.

## 11. How to cite

<!-- BEGIN cite -->
**Primary reference: this container image.** If you use this image, cite its Zenodo record (the version DOI of the tag you used):

> Noor, D. H. (2026). *cadd-prep 26.0 with ADFR suite container image* (Version 26.0-adfr-r1+doc2) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24628468

```bibtex
@software{scdoc_cadd_prep_adfr_26_0_adfr_r1_doc2,
  author    = {Noor, Dilwar Hossain},
  title     = {cadd-prep 26.0 with ADFR suite container image},
  version   = {26.0-adfr-r1+doc2},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24628468},
  url       = {https://doi.org/10.5281/zenodo.24628468}
}
```

All versions of this image line: concept DOI [10.5281/zenodo.24617101](https://doi.org/10.5281/zenodo.24617101). Each Zenodo record also contains `CITATION.cff` and `CITATION.bib`; the [release notes](releases/index.md) list every tag.
<!-- END cite -->

**Secondary references: the programs inside this image.** Please also cite the original publications of the programs you used:

- **AmberTools:** Case, D. A. et al. (2023). AmberTools. *J. Chem. Inf. Model.* 63, 6183–6191. https://doi.org/10.1021/acs.jcim.3c01153
- **ACPYPE:** Sousa da Silva, A. W. & Vranken, W. F. (2012). *BMC Res. Notes* 5, 367. https://doi.org/10.1186/1756-0500-5-367
- **AutoDock Vina:** Eberhardt, J. et al. (2021). *J. Chem. Inf. Model.* 61, 3891–3898. https://doi.org/10.1021/acs.jcim.1c00203 and Trott, O. & Olson, A. J. (2010). *J. Comput. Chem.* 31, 455–461. https://doi.org/10.1002/jcc.21334
- **smina:** Koes, D. R. et al. (2013). *J. Chem. Inf. Model.* 53, 1893–1904. https://doi.org/10.1021/ci300604z
- **fpocket:** Le Guilloux, V. et al. (2009). *BMC Bioinformatics* 10, 168. https://doi.org/10.1186/1471-2105-10-168
- **LeDock** (if used): cite as requested at https://www.lephar.com/
- RDKit, Meeko, Open Babel, PROPKA and the other packages as you use them.
- **AutoDockFR / ADFRsuite:** Ravindranath, P. A. et al. (2015). AutoDockFR: Advances in protein-ligand docking with explicitly specified binding site flexibility. *PLoS Comput. Biol.* 11, e1004586. https://doi.org/10.1371/journal.pcbi.1004586

## 12. Licences and source offer

**This image is documented on Zenodo but its archive is not deposited there:** the image contains the LeDock suite (`ledock`, `lepro`, `lefrag`, `lewater`, vendored binaries), which is distributed for academic use only, and the image ships no LeDock licence text. The ADFR variant also contains ADFRsuite parts (mslib, UTpackages, MSMS) that are free for academic and non-commercial use only.

| Component | Licence |
| --- | --- |
| AmberTools 26.0 | GPL-3.0-or-later, LGPL-3.0-or-later, BSD-3-Clause and MIT (as declared in the conda package metadata) |
| RDKit, Meeko, Open Babel | BSD-3-Clause, Apache-2.0, GPL-2.0 |
| Intel MKL (a dependency of AmberTools) | Intel Simplified Software License (October 2022) |
| NVIDIA CUDA runtime packages (conda, from OpenMM's CUDA build) | NVIDIA End User License Agreement |
| smina | GPL-2.0 (vendored static binary) |
| QuickVina 2.1, QuickVina-W | Apache-2.0 (vendored static binaries) |
| **LeDock suite** | **academic use only**; commercial use requires a licence from the authors (https://www.lephar.com/) |
| **ADFRsuite 1.0** | LGPL-2 for most components; **mslib, UTpackages and the bundled MSMS are free for academic use only** (commercial use: contact the authors); the ADFR licence file is in the image (`/opt/adfr/LICENSE.txt`) |

Per-package licences are in `THIRD_PARTY_LICENSES.txt` and the SBOM of the Zenodo record.

**Source offer.** Conda packages come from conda-forge at the exact builds in `software-versions.txt`; sources are available from the upstream projects and the conda-forge feedstocks (https://github.com/conda-forge). smina: https://sourceforge.net/projects/smina/ ; QuickVina: https://github.com/QVina/qvina . The vendored binaries are used unmodified. On request to the maintainer, the corresponding source of any GPL/LGPL component will be provided for three years from the release date. The build recipe is not distributed.

## 13. Known limits and troubleshooting

- The image is large (about 5 GB uncompressed).
- Metal ions in a receptor are not supported; protonation and tautomer states of ligands are not decided for you.
- `pip check` reports problems that come from AmberTools' own bundled tools (they want NumPy below 2) and from ACPYPE asking for `openbabel-wheel`; none of these tools are used by the `cadd` commands.
- The 200-step minimisation in the maintainers' GROMACS check only shows that the topology is valid: equilibrate before production.
- Scan: the maintainers' vulnerability scan reported fixable HIGH findings only in libraries vendored inside `pip` (urllib3, msgpack, a setuptools record); no `cadd` command imports them. The scan result of this release is in the release note.
- Check the Scripps ADFR licence terms for your kind of use before using or sharing this image.
- ADFR's Python 2.7 needs an executable `/tmp` (see section 4).


## 14. Changelog

| Tag | Date | Change |
| --- | --- | --- |
| `26.0-adfr-r1` | 2026-11-28 | first release |
