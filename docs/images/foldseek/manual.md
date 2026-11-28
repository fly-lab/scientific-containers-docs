# Foldseek release 10 container image (AVX2)

## 1. What this image is

`firesimulations/foldseek` packages **Foldseek release 10** (commit `4f5c00ccb5590f08a261b9144fd9a5d28a71fa0e`), the official static Linux **AVX2** binary of the structural alignment and structure-database search tool by the Steinegger lab. It is for researchers who want to search or align protein structures without installing anything. It needs a CPU with AVX2 and runs on `linux/amd64` only. It does not contain structure databases; you download those with `foldseek databases`.

## 2. Tags and versions

| Tag | Foldseek | Notes |
| --- | --- | --- |
| `10-avx2-r1` | release 10, commit `4f5c00c` | first release; see the [release notes](releases/index.md) for the digest and DOI |

Tag pattern: `<Foldseek release>-<SIMD>-r<N>`. A published tag never changes; a changed image gets the next `-rN` ([tags and revisions](../../concepts/tags-and-revisions.md)).

## 3. Get the image

```bash
docker pull firesimulations/foldseek:10-avx2-r1
docker pull firesimulations/foldseek@sha256:<digest of the release note>   # linux/amd64, byte-exact; preferred in papers
```

Without Docker Hub, download the archive from the Zenodo record of the tag and follow [load an image from Zenodo](../../getting-started/load-from-zenodo.md). See also [verify an image](../../getting-started/verify-an-image.md).

## 4. Quick start

```bash
docker run --rm firesimulations/foldseek:10-avx2-r1                      # prints the Foldseek commit
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/foldseek:10-avx2-r1 \
  foldseek easy-search query.pdb target.pdb result.m8 tmp
```

=== "Linux / WSL"

    ```bash
    docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/foldseek:10-avx2-r1 foldseek easy-search a.pdb b.pdb out.m8 tmp
    ```

=== "PowerShell"

    ```powershell
    docker run --rm -v "${PWD}:/workspace" firesimulations/foldseek:10-avx2-r1 foldseek easy-search a.pdb b.pdb out.m8 tmp
    ```

The image has no entrypoint: the command follows the image name. The working directory is `/workspace`. The image runs as root unless you pass `-u`, so use `-u "$(id -u):$(id -g)"` to get files that belong to you.

## 5. What is inside

| Component | Version | Source |
| --- | --- | --- |
| Foldseek (static AVX2 binary) | release 10, commit `4f5c00ccb5590f08a261b9144fd9a5d28a71fa0e` | https://mmseqs.com/foldseek/foldseek-linux-avx2.tar.gz |
| Operating system | Ubuntu 24.04 (noble) | base image |

The full package list is in `software-versions.txt` inside each Zenodo record; the SBOM is `sbom.spdx.json`. Foldseek lives in `/opt/foldseek` and is linked at `/usr/local/bin/foldseek`.

## 6. Usage guide

The main commands, as described by Foldseek itself (`foldseek -h`):

| Task | Command |
| --- | --- |
| search a query structure against another structure or a database | `foldseek easy-search <query> <target> <result.m8> <tmpdir>` |
| download a prebuilt database | `foldseek databases <name> <dbdir> <tmpdir>` |
| build your own structure database | `foldseek createdb <folder_or_files> <db>` |
| clustering | `foldseek easy-cluster <inputs> <prefix> <tmpdir>` |

Example that was run for this manual: PDB entry 3PTB (public structure) searched against itself:

```bash
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/foldseek:10-avx2-r1 \
  foldseek easy-search 3ptb.pdb 3ptb.pdb out.m8 tmp --threads 1
cat out.m8
# 3ptb  3ptb  1.000  223  0  0  1  223  1  223  4.760E-46  1973
```

The columns are the default m8 output: query, target, identity, alignment length, mismatches, gap openings, query start/end, target start/end, e-value, bit score. A structure compared with itself aligns over all 223 residues with identity 1.000.

Other commands in `foldseek -h` (database search, clustering, multimer search) follow the Foldseek documentation; they are not exercised by this image's tests.

## 7. Input and output conventions

| Item | Value |
| --- | --- |
| Working directory | `/workspace` (mount your project here) |
| Inputs | PDB or mmCIF files, or Foldseek databases |
| Default output | tab-separated `m8` file |
| Exit status | non-zero if Foldseek fails |
| Temporary files | the `<tmpdir>` argument; remove it afterwards |

## 8. Performance and resources

Use `--threads N` to set the number of threads. Search against large databases needs memory proportional to the database; see the Foldseek documentation. The binary is the AVX2 build and will not run on CPUs without AVX2.

## 9. Verification

Inside the image, the version command must print the recorded commit:

```bash
docker run --rm firesimulations/foldseek:10-avx2-r1 foldseek version
# 4f5c00ccb5590f08a261b9144fd9a5d28a71fa0e
```

The release pipeline also ran the check as an unprivileged user (uid 4242) on a read-only root file system, and scanned the image for known fixable critical or high vulnerabilities (none found) and for embedded secrets (none found).

## 10. Reproducibility checklist for a paper

Record: the tag `10-avx2-r1`, the digest (section 3), the version DOI of the release note, the exact command line, the database name and its download date, and the SHA-256 of your input files.

## 11. How to cite

<!-- BEGIN cite -->
**Primary reference: this container image.** If you use this image, cite its Zenodo record (the version DOI of the tag you used):

> Noor, D. H. (2026). *Foldseek release 10 container image (AVX2)* (Version 10-avx2-r1+doc2) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24627992

```bibtex
@software{scdoc_foldseek_10_avx2_r1_doc2,
  author    = {Noor, Dilwar Hossain},
  title     = {Foldseek release 10 container image (AVX2)},
  version   = {10-avx2-r1+doc2},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24627992},
  url       = {https://doi.org/10.5281/zenodo.24627992}
}
```

All versions of this image line: concept DOI [10.5281/zenodo.24615783](https://doi.org/10.5281/zenodo.24615783). Each Zenodo record also contains `CITATION.cff` and `CITATION.bib`; the [release notes](releases/index.md) list every tag.
<!-- END cite -->

**Secondary references: the programs inside this image.** Please also cite the original publications of the programs you used:

> van Kempen, M., Kim, S. S., Tumescheit, C., Mirdita, M., Lee, J., Gilchrist, C. L. M., Söding, J., & Steinegger, M. (2024). Fast and accurate protein structure search with Foldseek. *Nature Biotechnology*, 42, 243–246. https://doi.org/10.1038/s41587-023-01773-0

## 12. Licences and source offer

Foldseek is licensed under **GPL-3.0**. This image contains the **unmodified upstream binary**; the image's Ubuntu packages carry their own licences (copyright files inside the image and in `THIRD_PARTY_LICENSES.txt` of the Zenodo record).

| Item | Value |
| --- | --- |
| Upstream project and source | https://github.com/steineggerlab/foldseek |
| Binary used | https://mmseqs.com/foldseek/foldseek-linux-avx2.tar.gz |
| SHA-256 of the tarball | `fd942cf05f922600f20c9a56d2f63c5bf41810106039752c5f806f922b342e84` |
| Commit | `4f5c00ccb5590f08a261b9144fd9a5d28a71fa0e` |

Source offer: the corresponding source of the Foldseek commit above is available from the upstream repository. On request to the maintainer, the same source will be provided for three years from the release date. The build recipe of this image is not distributed; the image only repackages the upstream binary, and the steps are visible in the layer history of the image.

## 13. Known limits and troubleshooting

| Symptom | Reason and fix |
| --- | --- |
| `Illegal instruction` | the CPU has no AVX2; use a machine with AVX2 |
| Files in the output folder belong to root | add `-u "$(id -u):$(id -g)"` |
| Database search is slow | raise `--threads`; make sure the database is on a fast disk |

## 14. Changelog

| Tag | Date | Change |
| --- | --- | --- |
| `10-avx2-r1` | 2026-11-28 | first release |
