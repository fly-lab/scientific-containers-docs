# MDAnalysis 2.11.0 trajectory analysis container image

## 1. What this image is

`firesimulations/md-analysis:2.11.0-r1` is a Python 3.12 environment with the tools for reading trajectories and structures, computing statistics, plotting and testing: **MDAnalysis, MDTraj, DeepTime, ParmEd, ProLIF, PLIP (tables), RDKit, Open Babel, fpocket/mdpocket, gemmi, Biopython**, pandas, scikit-learn, SciPy, matplotlib, seaborn, pyarrow, pytest, poppler (`pdftotext`) and git. It replaces a host Python environment. CPU only, `linux/amd64`. RDKit, Open Babel, MDAnalysis, ParmEd, ProLIF, gemmi, Biopython and fpocket have the same versions as in the [cadd-prep image](../cadd-prep/manual.md), so a molecule behaves the same in preparation and analysis.

## 2. Tags and versions

| Tag | Contents |
| --- | --- |
| `2.11.0-r1` | MDAnalysis 2.11.0 and the stack below |

Tag pattern: `<MDAnalysis release>-r<N>` (Python 3.12 and all package versions are in the image labels).

A published tag never changes; a changed image gets the next `-rN` ([tags and revisions](../../concepts/tags-and-revisions.md)). Digests and DOIs: [release notes](releases/index.md).

## 3. Get the image

```bash
docker pull firesimulations/md-analysis:2.11.0-r1
docker pull firesimulations/md-analysis@sha256:<digest of the release note>   # byte-exact; preferred in papers
```

Without Docker Hub, download the archive from the Zenodo record of the tag and follow [load an image from Zenodo](../../getting-started/load-from-zenodo.md). See also [verify an image](../../getting-started/verify-an-image.md).

## 4. Quick start

```bash
docker run --rm firesimulations/md-analysis:2.11.0-r1 python -c "import MDAnalysis; print(MDAnalysis.__version__)"
```

=== "Linux / WSL"

    ```bash
    docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/md-analysis:2.11.0-r1 python scripts/analysis.py
    ```

=== "PowerShell"

    ```powershell
    docker run --rm -v "${PWD}:/workspace" firesimulations/md-analysis:2.11.0-r1 python scripts/analysis.py
    ```

There is no entrypoint: the command follows the image name. The working directory is `/workspace`. Pass `-u "$(id -u):$(id -g)"` so that files belong to you; caches and configuration go to `/tmp`, so any user id and a read-only root file system work. `HOME`, the matplotlib and numba caches point to `/tmp`; `MPLBACKEND=Agg`, so figures are written to files. pip is not in the image (the packages are fixed). The default command is `python`.

## 5. What is inside

| Group | Packages |
| --- | --- |
| Trajectories | MDAnalysis 2.11.0, MDTraj 1.11.2, ParmEd 4.3.1 |
| Kinetics, statistics | DeepTime 0.5.0, SciPy 1.18.1, NumPy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, networkx 3.7, pyarrow 26.0.1 |
| Plots | matplotlib 3.11.2, seaborn 0.13.2 |
| Structure, chemistry | gemmi 0.7.5, Biopython 1.88, RDKit 2026.03.1, Open Babel 3.2.1 |
| Interactions, pockets | ProLIF 2.2.3, PLIP 3.0.1 (tables; pictures need the [interaction-profiler image](../interaction-profiler/manual.md)), fpocket 4.2.3 with `mdpocket` |
| Testing, utilities | pytest 9.2.0, PyYAML, tqdm, poppler 26.11.0 (`pdftotext`), git 2.56.1, Python 3.12 |

Not included on purpose: JupyterLab, compilers, GPU libraries.

The complete package list is `software-versions.txt` in each Zenodo record; the SBOM is `sbom.spdx.json`.

## 6. Usage guide

| Program | What it does |
| --- | --- |
| `python` | Python 3.12 with all libraries above (default command) |
| `pytest` | run test files |
| `plip` | PLIP interaction tables from a complex |
| `fpocket`, `mdpocket` | pockets in one structure / along a trajectory |
| `obabel` | convert chemical file formats |
| `pdftotext` | PDF to text |
| `git` | version control inside the container |

```bash
mda() { docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/md-analysis:2.11.0-r1 "$@"; }
mda python scripts/analysis.py --config cfg.yaml
mda pytest -q tests/
mda pdftotext paper.pdf -
mda plip -f complex.pdb -x -o out        # tables; pictures need PyMOL (interaction-profiler image)
```

Examples whose results are known and were checked at release: the distance of a 3-4-5 triangle with MDAnalysis equals 5.0 Å; a rigid shift of 2 Å gives RMSD 2 without fitting and 0 after fitting; the stationary distribution of the Markov model [[0.9, 0.1], [0.2, 0.8]] with DeepTime is (2/3, 1/3); RDKit gives 46.069 for ethanol's molecular weight; PLIP on the public complex 3PTB (trypsin with benzamidine) reports a hydrogen bond to Asp189 and a hydrophobic contact with Val213.

## 7. Input and output conventions

| Item | Value |
| --- | --- |
| Working directory | `/workspace` |
| Figures | written to files (`MPLBACKEND=Agg`) |
| Caches | `/tmp` |
| Exit status | the exit status of your command |

## 8. Performance and resources

CPU only; set thread counts of NumPy/SciPy libraries yourself (for example `OMP_NUM_THREADS`) when you need repeatable timings. Large trajectories are read in chunks by MDAnalysis; memory depends on your analysis.

## 9. Verification

```bash
docker run --rm firesimulations/md-analysis:2.11.0-r1 bash /opt/tests/smoke.sh
```

The built-in smoke test (19 checks) covers imports, Python 3.12, the command-line tools and the known-answer checks above. Maintainers' results before release (19 Nov 2026): 19 of 19 as the image user and 19 of 19 as uid 4242 on a read-only root file system; no fixable critical or high vulnerabilities (pip was removed from the image because its vendored libraries are what scanners flag).

The release pipeline additionally ran the image's smoke test as the image user and as uid 4242 on a read-only root file system, scanned the image for fixable critical or high vulnerabilities and for embedded secrets, and recorded the results in the release note and in `smoke-test-report.txt` of the Zenodo record.

## 10. Reproducibility checklist for a paper

Record: the tag, the digest and the version DOI of the release note; the exact command lines; the SHA-256 of every input file; the scripts and configuration files (with hashes), the random seeds, and the versions printed by your script (`MDAnalysis.__version__` and others).

## 11. How to cite

<!-- BEGIN cite -->
**Primary reference: this container image.** If you use this image, cite its Zenodo record (the version DOI of the tag you used):

> Noor, D. H. (2026). *MDAnalysis 2.11.0 trajectory analysis container image* (Version 2.11.0-r1+doc2) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24628522

```bibtex
@software{scdoc_md_analysis_2_11_0_r1_doc2,
  author    = {Noor, Dilwar Hossain},
  title     = {MDAnalysis 2.11.0 trajectory analysis container image},
  version   = {2.11.0-r1+doc2},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24628522},
  url       = {https://doi.org/10.5281/zenodo.24628522}
}
```

All versions of this image line: concept DOI [10.5281/zenodo.24616013](https://doi.org/10.5281/zenodo.24616013). Each Zenodo record also contains `CITATION.cff` and `CITATION.bib`; the [release notes](releases/index.md) list every tag.
<!-- END cite -->

**Secondary references: the programs inside this image.** Please also cite the original publications of the programs you used:

- **MDAnalysis:** Michaud-Agrawal, N. et al. (2011). *J. Comput. Chem.* 32, 2319–2327. https://doi.org/10.1002/jcc.21787 and Gowers, R. J. et al. (2016). *Proc. 15th Python in Science Conf.*, 98–105. https://doi.org/10.25080/Majora-629e541a-00e
- **MDTraj:** McGibbon, R. T. et al. (2015). *Biophys. J.* 109, 1528–1532. https://doi.org/10.1016/j.bpj.2015.08.015
- **PLIP:** Adasme, M. F. et al. (2021). *Nucleic Acids Res.* 49, W530–W534. https://doi.org/10.1093/nar/gkab294
- **ProLIF:** Bouysset, C. & Fiorucci, S. (2021). *J. Cheminform.* 13, 72. https://doi.org/10.1186/s13321-021-00548-6
- **DeepTime:** Hoffmann, M. et al. (2022). *Mach. Learn.: Sci. Technol.* 3, 015009. https://doi.org/10.1088/2632-2153/ac3de0
- and the publications of RDKit, Open Babel, fpocket, scikit-learn and the other packages you use.

## 12. Licences and source offer

The image bundles packages under BSD, MIT, Apache-2.0, LGPL and GPL licences. Notably **PLIP and Open Babel are GPL-2.0**, so the image as a whole is distributed under GPL terms for those parts. The licence of every package is listed in `THIRD_PARTY_LICENSES.txt` and the SBOM of the Zenodo record.

**Source offer.** All packages come from conda-forge at the exact builds recorded in `software-versions.txt` (the explicit lock, 298 packages with checksums). The source of each is available from its upstream project and from the conda-forge feedstocks (https://github.com/conda-forge). On request to the maintainer, the corresponding source of any GPL/LGPL package will be provided for three years from the release date. The build recipe of this image is not distributed.

## 13. Known limits and troubleshooting

- No GPU libraries, no compiler, no JupyterLab.
- pip is removed: installing extra packages at run time is not supported; mount your own code instead.
- PLIP pictures and PyMOL sessions need the interaction-profiler image.
- PLIP 3.0.1 reports the benzamidine–Asp189 contact of 3PTB as a hydrogen bond, not as a salt bridge; the tables follow PLIP's own rules.

## 14. Changelog

| Tag | Date | Change |
| --- | --- | --- |
| `2.11.0-r1` | 2026-11-28 | first release |
