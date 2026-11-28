# Scientific containers: manuals and citation records

Public manuals, release notes and citation information for the `firesimulations/*` container images (Docker Hub) and their Zenodo archives.

<p align="center">
  <img src="assets/Scientific%20Containers%20Infographic.png" alt="Scientific Containers: 20 versioned, citable container images on Docker Hub (firesimulations/*), archived on Zenodo with DOIs, with manuals on GitHub Pages. Research domains: molecular dynamics, quantum chemistry and QM/MM, docking and CADD preparation, free energy, analysis and interaction profiling, ML/QSAR/ADMET, protein language models, structural bioinformatics and phylogeny." width="100%">
</p>

**Website:** https://fly-lab.github.io/scientific-containers-docs/

- Manuals: one per image line under `docs/images/<line>/manual.md`
- Release notes (digest, DOI, checksums): `docs/images/<line>/releases/<tag>.md`
- Machine-readable records: `catalog/` (image lines, ledger of released tags)
- Release automation (no secrets): `pipeline/`

The container build recipes are not part of this repository.

## Image lines

<!-- BEGIN catalog -->
| Line | Repository : tag | Manual |
| --- | --- | --- |
| GROMACS 2026.4 CPU container image | `firesimulations/gromacs:2026.4-auto-r1` | [manual](docs/images/gromacs-cpu/manual.md) |
| GROMACS 2026.4 CUDA 12.9.1 container image | `firesimulations/gromacs:2026.4-cuda12.9.1-auto-r1` | [manual](docs/images/gromacs-cuda/manual.md) |
| CP2K 2026.2 container image | `firesimulations/gromacs:cp2k2026.2-r1` | [manual](docs/images/cp2k/manual.md) |
| GROMACS 2026.4 with CP2K 2026.2 (QM/MM) container image | `firesimulations/gromacs:2026.4-cp2k2026.2-r1` | [manual](docs/images/gromacs-cp2k/manual.md) |
| GROMACS 2026.4 with gmxapi container image | `firesimulations/gromacs:gmxapi2026.4-r1` | [manual](docs/images/gmxapi/manual.md) |
| gmx_MMPBSA 1.7.1 container image | `firesimulations/gromacs:mmpbsa1.7.1-r1` | [manual](docs/images/mmpbsa/manual.md) |
| cadd-prep 26.0 container image (docking and MD preparation) | `firesimulations/cadd-prep:26.0-r1` | [manual](docs/images/cadd-prep/manual.md) |
| cadd-prep 26.0 with ADFR suite container image | `firesimulations/cadd-prep:26.0-adfr-r1` | [manual](docs/images/cadd-prep-adfr/manual.md) |
| cadd-prep 26.0 with Vina-Carb container image | `firesimulations/cadd-prep:26.0-vinacarb-r1` | [manual](docs/images/cadd-prep-vinacarb/manual.md) |
| MDAnalysis 2.11.0 trajectory analysis container image | `firesimulations/md-analysis:2.11.0-r1` | [manual](docs/images/md-analysis/manual.md) |
| PLIP 3.0.1 interaction profiler container image | `firesimulations/interaction-profiler:3.0.1-r1` | [manual](docs/images/interaction-profiler/manual.md) |
| CAVER 3.0.3 tunnel analysis container image | `firesimulations/tunnel-analysis:3.0.3-r1` | [manual](docs/images/tunnel-analysis/manual.md) |
| Psi4 1.11 QM and parameterisation container image | `firesimulations/qm-param:1.11-r1` | [manual](docs/images/qm-param/manual.md) |
| OpenFE 1.13.0 free-energy container image (CUDA 11.8) | `firesimulations/free-energy:1.13.0-cuda11.8-r1` | [manual](docs/images/free-energy/manual.md) |
| Machine-learning QSAR and ADMET container image (CUDA 12.8) | `firesimulations/ml-qsar:1.0-cuda12.8-r1` | [manual](docs/images/ml-qsar/manual.md) |
| ESM-2 protein language model container image (CUDA 12.8) | `firesimulations/esm:2-cuda12.8-r1` | [manual](docs/images/esm/manual.md) |
| GNINA 1.3.3 docking container image (CUDA 12.8) | `firesimulations/gnina:1.3.3-cuda12.8-r1` | [manual](docs/images/gnina/manual.md) |
| Foldseek release 10 container image (AVX2) | `firesimulations/foldseek:10-avx2-r1` | [manual](docs/images/foldseek/manual.md) |
| MMseqs2, MAFFT and IQ-TREE 2 container image | `firesimulations/phylo:1.0-r1` | [manual](docs/images/phylo/manual.md) |
| MMseqs2, MAFFT, IQ-TREE 2 and HMMER 3 container image | `firesimulations/phylo:1.0-hmmer-r1` | [manual](docs/images/phylo-hmmer/manual.md) |
<!-- END catalog -->

## Cite

**Primary reference:** the Zenodo record of the container image you used (the version DOI of your tag). **Secondary references:** the original publications of the programs inside the image. Ready-made references are in every manual and release note; see [How to cite](https://fly-lab.github.io/scientific-containers-docs/concepts/citing/).

## Licence

Text: CC BY 4.0 (`LICENSE`). Pipeline code and templates: MIT (`LICENSE-CODE`).
