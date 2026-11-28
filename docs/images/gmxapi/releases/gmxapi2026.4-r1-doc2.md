# GROMACS 2026.4 with gmxapi container image: gmxapi2026.4-r1+doc2

| Item | Value |
| --- | --- |
| Docker image | `firesimulations/gromacs:gmxapi2026.4-r1` |
| Registry digest (linux/amd64) | `sha256:b62906ddf2f2441cd35b62ff6c3cce360e77899f8cb815afec1629944d4993d7` |
| Registry digest (image index) | `sha256:14d0e287788ab997869d0a1bf32dcb6068abf2528429df467d96e96073436dd8` |
| **Version DOI** | [10.5281/zenodo.24628486](https://doi.org/10.5281/zenodo.24628486) |
| Concept DOI (all versions) | [10.5281/zenodo.24615963](https://doi.org/10.5281/zenodo.24615963) |
| Released | 2026-11-28 |
| Manual | [manual](../manual.md) |
| Archive (Zenodo) | `gromacs_gmxapi2026.4-r1.tar.gz`, SHA-256 `d1bf83816eca57b3d231f566d7fd3a8b558d8307e8a8e7ba5d1d887b61d811a2` |

!!! note "Documentation revision 2"
    This record has the same image as the earlier record of this tag (same digest). It replaces the earlier version 10.5281/zenodo.24615964 (https://doi.org/10.5281/zenodo.24615964), whose documentation files contained mistakes: the citation section of the manual now names this record first and the programs second; README.md uses the same author name form as Zenodo; the reference wording is aligned in all files

## Get exactly this release

```bash
docker pull firesimulations/gromacs@sha256:b62906ddf2f2441cd35b62ff6c3cce360e77899f8cb815afec1629944d4993d7
```

## Checks before release

Smoke test as image user: pass. As uid 4242 on a read-only root file system: pass.

## Cite

**Primary reference (this container image):**

Noor, D. H. (2026). *GROMACS 2026.4 with gmxapi container image* (Version gmxapi2026.4-r1+doc2) [Computer software]. Zenodo. <https://doi.org/10.5281/zenodo.24628486>

```bibtex
@software{scdoc_gmxapi_gmxapi2026_4_r1_doc2,
  author    = {Noor, Dilwar Hossain},
  title     = {GROMACS 2026.4 with gmxapi container image},
  version   = {gmxapi2026.4-r1+doc2},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24628486}
}
```

**Secondary references:** please also cite the original publications of the programs you used.
