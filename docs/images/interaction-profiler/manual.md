# PLIP 3.0.1 interaction profiler container image

## 1. What this image is

`firesimulations/interaction-profiler:3.0.1-r1` is **PLIP 3.0.1** (Protein-Ligand Interaction Profiler) with Open Babel and headless **PyMOL**, to compute interaction tables (XML, text) and pictures from a complex PDB file. It is lean (0.55 GB compressed), CPU only, Python 3.12, `linux/amd64`. The [md-analysis image](../md-analysis/manual.md) also has PLIP, but for tables only; this image adds PyMOL for pictures and sessions.

## 2. Tags and versions

| Tag | Contents |
| --- | --- |
| `3.0.1-r1` | PLIP 3.0.1, Open Babel 3.2.1, PyMOL open-source 3.1.0 |

Tag pattern: `<PLIP release>-r<N>`.

A published tag never changes; a changed image gets the next `-rN` ([tags and revisions](../../concepts/tags-and-revisions.md)). Digests and DOIs: [release notes](releases/index.md).

## 3. Get the image

```bash
docker pull firesimulations/interaction-profiler:3.0.1-r1
docker pull firesimulations/interaction-profiler@sha256:<digest of the release note>   # byte-exact; preferred in papers
```

Without Docker Hub, download the archive from the Zenodo record of the tag and follow [load an image from Zenodo](../../getting-started/load-from-zenodo.md). See also [verify an image](../../getting-started/verify-an-image.md).

## 4. Quick start

```bash
docker run --rm firesimulations/interaction-profiler:3.0.1-r1
```

=== "Linux / WSL"

    ```bash
    docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/interaction-profiler:3.0.1-r1 plip -f complex.pdb -x -t -o out
    ```

=== "PowerShell"

    ```powershell
    docker run --rm -v "${PWD}:/workspace" firesimulations/interaction-profiler:3.0.1-r1 plip -f complex.pdb -x -t -o out
    ```

There is no entrypoint: the command follows the image name. The working directory is `/workspace`. Pass `-u "$(id -u):$(id -g)"` so that files belong to you; caches and configuration go to `/tmp`, so any user id and a read-only root file system work. PLIP also writes the protonated structure and a fixed PDB next to the report.

## 5. What is inside

| Component | Version |
| --- | --- |
| PLIP | 3.0.1 |
| Open Babel | 3.2.1 (same as cadd-prep and md-analysis) |
| PyMOL (open-source, headless) | 3.1.0 |
| NumPy, Python | 2.5.5, 3.12.16 (165 packages in total) |

The complete package list is `software-versions.txt` in each Zenodo record; the SBOM is `sbom.spdx.json`.

## 6. Usage guide

```bash
plip() { docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/interaction-profiler:3.0.1-r1 plip "$@"; }
plip -f complex.pdb -x -t -o out                       # tables: out/<name>_report.xml and .txt
plip -f complex.pdb -y -p -o out                       # PyMOL sessions (.pse) and PNG pictures, one per binding site
plip -f complex.pdb --chains "[['A'], ['B', 'C']]" -x -o out   # chain A receptor, B and C ligands
plip --help                                            # all options
```

Verified example: PDB entry 3PTB (trypsin with benzamidine, public) gives a hydrogen bond between benzamidine and Asp189, a hydrophobic contact with Val213 and a calcium site; the same interaction list as the official `pharmai/plip:v3.0.1` image (9 interactions, same residues and distances).

## 7. Input and output conventions

| Item | Value |
| --- | --- |
| Working directory | `/workspace` |
| Outputs | `<name>_report.xml`, `<name>_report.txt`, `.pse` sessions and `.png` pictures under `-o` |
| Caches | `/tmp` |

## 8. Performance and resources

Seconds per complex on a normal CPU; no GPU is used.

## 9. Verification

```bash
docker run --rm firesimulations/interaction-profiler:3.0.1-r1 bash /opt/tests/smoke.sh
```

The built-in smoke test (8 checks): PLIP, Python, Open Babel and PyMOL versions; PyMOL runs headless; PLIP on 3PTB finds the expected interactions; a session and a PNG are written. Maintainers' results before release (19 Nov 2026): 8 of 8 as the image user and as uid 4242 on a read-only root file system; no fixable critical or high vulnerabilities.

The release pipeline additionally ran the image's smoke test as the image user and as uid 4242 on a read-only root file system, scanned the image for fixable critical or high vulnerabilities and for embedded secrets, and recorded the results in the release note and in `smoke-test-report.txt` of the Zenodo record.

## 10. Reproducibility checklist for a paper

Record: the tag, the digest and the version DOI of the release note; the exact command lines; the SHA-256 of every input file; the PLIP options and chain selection, the input structure's hash and its protonation state (PLIP adds hydrogens).

## 11. How to cite

<!-- BEGIN cite -->
**Primary reference: this container image.** If you use this image, cite its Zenodo record (the version DOI of the tag you used):

> Noor, D. H. (2026). *PLIP 3.0.1 interaction profiler container image* (Version 3.0.1-r1+doc2) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24628531

```bibtex
@software{scdoc_interaction_profiler_3_0_1_r1_doc2,
  author    = {Noor, Dilwar Hossain},
  title     = {PLIP 3.0.1 interaction profiler container image},
  version   = {3.0.1-r1+doc2},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24628531},
  url       = {https://doi.org/10.5281/zenodo.24628531}
}
```

All versions of this image line: concept DOI [10.5281/zenodo.24616057](https://doi.org/10.5281/zenodo.24616057). Each Zenodo record also contains `CITATION.cff` and `CITATION.bib`; the [release notes](releases/index.md) list every tag.
<!-- END cite -->

**Secondary references: the programs inside this image.** Please also cite the original publications of the programs you used:

- **PLIP:** Adasme, M. F. et al. (2021). PLIP 2021: expanding the scope of the protein–ligand interaction profiler to DNA and RNA. *Nucleic Acids Res.* 49, W530–W534. https://doi.org/10.1093/nar/gkab294
- **PyMOL** and **Open Babel**: cite as requested by their projects.

## 12. Licences and source offer

PLIP is GPL-2.0, Open Babel is GPL-2.0, PyMOL open-source has its own licence; the image is a GPL work. All package licences are in `THIRD_PARTY_LICENSES.txt` and the SBOM of the Zenodo record.

**Source offer.** All packages come from conda-forge at the exact builds recorded in `software-versions.txt`; source is available from the upstream projects (PLIP https://github.com/pharmai/plip, Open Babel https://github.com/openbabel/openbabel, PyMOL open-source https://github.com/schrodinger/pymol-open-source) and the conda-forge feedstocks. On request to the maintainer, the corresponding source will be provided for three years from the release date. The build recipe is not distributed.

## 13. Known limits and troubleshooting

- PLIP follows its own rules: the benzamidine–Asp189 contact of 3PTB is reported as a hydrogen bond, not as a salt bridge.
- Headless PyMOL renders with software rendering; very large complexes can be slow.

## 14. Changelog

| Tag | Date | Change |
| --- | --- | --- |
| `3.0.1-r1` | 2026-11-28 | first release |
