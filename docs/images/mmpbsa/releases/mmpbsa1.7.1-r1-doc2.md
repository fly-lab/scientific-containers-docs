# gmx_MMPBSA 1.7.1 container image: mmpbsa1.7.1-r1+doc2

| Item | Value |
| --- | --- |
| Docker image | `firesimulations/gromacs:mmpbsa1.7.1-r1` |
| Registry digest (linux/amd64) | `sha256:6826c7843b2bfe8d30b5528ede566269e9e9187cc6afdd32a2c8e8681d756058` |
| Registry digest (image index) | `sha256:a91119ad83bd185df3c1a6715090245fe3ad879e8fdd3ccb955d7179ff3ad5d2` |
| **Version DOI** | [10.5281/zenodo.24628430](https://doi.org/10.5281/zenodo.24628430) |
| Concept DOI (all versions) | [10.5281/zenodo.24616389](https://doi.org/10.5281/zenodo.24616389) |
| Released | 2026-11-28 |
| Manual | [manual](../manual.md) |
| Archive (Zenodo) | `gromacs_mmpbsa1.7.1-r1.tar.gz`, SHA-256 `edf1824415088840e197f28c7e9546496c7d591a5c557739308e85e621f2f26c` |

!!! note "Documentation revision 2"
    This record has the same image as the earlier record of this tag (same digest). It replaces the earlier version 10.5281/zenodo.24616390 (https://doi.org/10.5281/zenodo.24616390), whose documentation files contained mistakes: the citation section of the manual now names this record first and the programs second; README.md uses the same author name form as Zenodo; the reference wording is aligned in all files

## Get exactly this release

```bash
docker pull firesimulations/gromacs@sha256:6826c7843b2bfe8d30b5528ede566269e9e9187cc6afdd32a2c8e8681d756058
```

## Checks before release

Smoke test as image user: pass. As uid 4242 on a read-only root file system: pass.

## Cite

**Primary reference (this container image):**

Noor, D. H. (2026). *gmx_MMPBSA 1.7.1 container image* (Version mmpbsa1.7.1-r1+doc2) [Computer software]. Zenodo. <https://doi.org/10.5281/zenodo.24628430>

```bibtex
@software{scdoc_mmpbsa_mmpbsa1_7_1_r1_doc2,
  author    = {Noor, Dilwar Hossain},
  title     = {gmx_MMPBSA 1.7.1 container image},
  version   = {mmpbsa1.7.1-r1+doc2},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24628430}
}
```

**Secondary references:** please also cite the original publications of the programs you used.
