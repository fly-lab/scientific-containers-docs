# Errata

## Concept DOI line in the first three records

The first three Zenodo records, published on 28 November 2026, state the **version DOI** where their `README.md` and `CITATION.cff` say "Concept DOI". Zenodo files cannot be changed after publication.

| Record | Version DOI (correct everywhere) | Concept DOI (correct value) |
| --- | --- | --- |
| foldseek `10-avx2-r1` | [10.5281/zenodo.24615784](https://doi.org/10.5281/zenodo.24615784) | [10.5281/zenodo.24615783](https://doi.org/10.5281/zenodo.24615783) |
| phylo `1.0-r1` | [10.5281/zenodo.24615802](https://doi.org/10.5281/zenodo.24615802) | [10.5281/zenodo.24615801](https://doi.org/10.5281/zenodo.24615801) |
| phylo `1.0-hmmer-r1` | [10.5281/zenodo.24615809](https://doi.org/10.5281/zenodo.24615809) | [10.5281/zenodo.24615808](https://doi.org/10.5281/zenodo.24615808) |

The Zenodo record pages, the DataCite metadata, the release notes on this site and the Docker Hub text show the correct concept DOI. Cite the **version DOI** in papers; it is correct in every place. The pipeline now takes the concept DOI from the Zenodo draft itself, and all later records are written correctly.
