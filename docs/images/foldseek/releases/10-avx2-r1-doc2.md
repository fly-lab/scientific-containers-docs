# Foldseek release 10 container image (AVX2): 10-avx2-r1+doc2

| Item | Value |
| --- | --- |
| Docker image | `firesimulations/foldseek:10-avx2-r1` |
| Registry digest (linux/amd64) | `sha256:74e54e7cb784d31f858e519777c9f06497be644a8261fb2f34295bd8ae0c560e` |
| Registry digest (image index) | `sha256:7f1973ab2ec9b5e786bb2642c6a3a84d76ba6db339f87984d311306e7894d811` |
| **Version DOI** | [10.5281/zenodo.24627992](https://doi.org/10.5281/zenodo.24627992) |
| Concept DOI (all versions) | [10.5281/zenodo.24615783](https://doi.org/10.5281/zenodo.24615783) |
| Released | 2026-11-28 |
| Manual | [manual](../manual.md) |
| Archive (Zenodo) | `foldseek_10-avx2-r1.tar.gz`, SHA-256 `2f7467b5d3006c12f36997c264e65b8c73c2c50bc191358ca27b1fb6700aeff1` |

!!! note "Documentation revision 2"
    This record has the same image as the earlier record of this tag (same digest). It replaces the earlier version 10.5281/zenodo.24615784 (https://doi.org/10.5281/zenodo.24615784), whose documentation files contained mistakes: the Concept DOI line of README.md and CITATION.cff showed the version DOI instead of the concept DOI; the citation section of the manual now names this record first; MANUAL.pdf was added

## Get exactly this release

```bash
docker pull firesimulations/foldseek@sha256:74e54e7cb784d31f858e519777c9f06497be644a8261fb2f34295bd8ae0c560e
```

## Checks before release

Smoke test as image user: pass. As uid 4242 on a read-only root file system: pass.

## Cite

Noor, D. H. (2026). *Foldseek release 10 container image (AVX2)* (Version 10-avx2-r1+doc2) [Computer software]. Zenodo. <https://doi.org/10.5281/zenodo.24627992>

```bibtex
@software{scdoc_foldseek_10_avx2_r1_doc2,
  author    = {Noor, Dilwar Hossain},
  title     = {Foldseek release 10 container image (AVX2)},
  version   = {10-avx2-r1+doc2},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24627992}
}
```

Please also cite the original publications of the programs you used.
