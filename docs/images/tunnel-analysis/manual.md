# CAVER 3.0.3 tunnel analysis container image

## 1. What this image is

`firesimulations/tunnel-analysis:3.0.3-r1` is **CAVER 3.0.3** (command-line version) for tunnel and channel analysis of one structure or a folder of MD snapshots, on OpenJDK 17. It runs headless, CPU only, `linux/amd64` (0.37 GB compressed). Caver Analyst and the PyMOL plug-in are not included; use the output folders `pymol`, `data` and `analysis` with your own viewer.

## 2. Tags and versions

| Tag | Contents |
| --- | --- |
| `3.0.3-r1` | CAVER 3.0.3, OpenJDK 17.0.21.1 |

Tag pattern: `<CAVER release>-r<N>`.

A published tag never changes; a changed image gets the next `-rN` ([tags and revisions](../../concepts/tags-and-revisions.md)). Digests and DOIs: [release notes](releases/index.md).

## 3. Get the image

```bash
docker pull firesimulations/tunnel-analysis:3.0.3-r1
docker pull firesimulations/tunnel-analysis@sha256:<digest of the release note>   # byte-exact; preferred in papers
```

Without Docker Hub, download the archive from the Zenodo record of the tag and follow [load an image from Zenodo](../../getting-started/load-from-zenodo.md). See also [verify an image](../../getting-started/verify-an-image.md).

## 4. Quick start

```bash
docker run --rm firesimulations/tunnel-analysis:3.0.3-r1
```

=== "Linux / WSL"

    ```bash
    docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/tunnel-analysis:3.0.3-r1 caver -pdb structures -conf config.txt -out caver_out
    ```

=== "PowerShell"

    ```powershell
    docker run --rm -v "${PWD}:/workspace" firesimulations/tunnel-analysis:3.0.3-r1 caver -pdb structures -conf config.txt -out caver_out
    ```

There is no entrypoint: the command follows the image name. The working directory is `/workspace`. Pass `-u "$(id -u):$(id -g)"` so that files belong to you; caches and configuration go to `/tmp`, so any user id and a read-only root file system work. `caver` is a wrapper for `java -Xmx… -Djava.awt.headless=true -cp lib -jar caver.jar -home … <your arguments>`, the call used by the examples that ship with CAVER.

## 5. What is inside

| Component | Version |
| --- | --- |
| CAVER | 3.0.3, read-only in `/opt/caver` (`examples` and `user_guide` are in `/opt/caver/examples` and `/opt/caver/user_guide`) |
| OpenJDK | 17.0.21.1 (conda-forge) |

CAVER was downloaded from https://www.caver.cz/fil/download/caver30/303/caver_3.0.3.zip and verified against its SHA-256 `de9c4372d714c95bb135b4a9b65bd8399ec7e0c2148906a4304a13bc06b2f14a`.

The complete package list is `software-versions.txt` in each Zenodo record; the SBOM is `sbom.spdx.json`.

## 6. Usage guide

```bash
# a folder with the structure(s) (PDB files) and a config file
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" firesimulations/tunnel-analysis:3.0.3-r1 \
  caver -pdb structures -conf config.txt -out caver_out

# more memory for big systems (default 4g)
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" -e CAVER_MAX_MEMORY=12g firesimulations/tunnel-analysis:3.0.3-r1 caver -pdb snapshots -conf config.txt -out caver_out
```

Everything is written under the folder given with `-out`. The options of `config.txt` are described in the CAVER user guide inside the image.

The release check ran CAVER's shipped example **1AKD** (static structure, probe radius 0.6 Å, `seed 1`) and tested physical properties of the result table: at least 20 tunnels; every bottleneck radius at least the probe radius; throughput in (0, 1]; cost, length and curvature plausible.

## 7. Input and output conventions

| Item | Value |
| --- | --- |
| Working directory | `/workspace` |
| Memory | `CAVER_MAX_MEMORY` (default 4g) |
| Outputs | `<out>/analysis`, `<out>/data`, `<out>/pymol` |

## 8. Performance and resources

Memory is set by `CAVER_MAX_MEMORY`; many snapshots or a large probe grid need more. CPU only.

## 9. Verification

```bash
docker run --rm firesimulations/tunnel-analysis:3.0.3-r1 bash /opt/tests/smoke.sh
```

The built-in smoke test (9 checks): Java 17, CAVER files, the licence text, the wrapper starts CAVER, the 1AKD example runs and its result is physically consistent. Maintainers' results before release (19 Nov 2026): 9 of 9 as the image user and as uid 4242 on a read-only root file system; no fixable critical or high vulnerabilities.

**Why the check is not "same numbers as the shipped results".** The results shipped with CAVER 3.0.3 come from an older build (47 tunnels for 1AKD), and CAVER 3.0.1 and 3.0.3 changed the start-point optimisation. Runs with the same `seed 1` gave 59, 60 and 57 tunnels in three trials: CAVER is not exactly repeatable. Compare tunnels by cluster and bottleneck radius, not by tunnel number.

The release pipeline additionally ran the image's smoke test as the image user and as uid 4242 on a read-only root file system, scanned the image for fixable critical or high vulnerabilities and for embedded secrets, and recorded the results in the release note and in `smoke-test-report.txt` of the Zenodo record.

## 10. Reproducibility checklist for a paper

Record: the tag, the digest and the version DOI of the release note; the exact command lines; the SHA-256 of every input file; the full `config.txt`, the seed, the input structures' hashes, and `CAVER_MAX_MEMORY`. Report cluster-level results, because individual tunnel numbering varies between runs.

## 11. How to cite

<!-- BEGIN cite -->
**Primary reference: this container image.** If you use this image, cite its Zenodo record (the version DOI of the tag you used):

> Noor, D. H. (2026). *CAVER 3.0.3 tunnel analysis container image* (Version 3.0.3-r1+doc2) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24628540

```bibtex
@software{scdoc_tunnel_analysis_3_0_3_r1_doc2,
  author    = {Noor, Dilwar Hossain},
  title     = {CAVER 3.0.3 tunnel analysis container image},
  version   = {3.0.3-r1+doc2},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24628540},
  url       = {https://doi.org/10.5281/zenodo.24628540}
}
```

All versions of this image line: concept DOI [10.5281/zenodo.24616130](https://doi.org/10.5281/zenodo.24616130). Each Zenodo record also contains `CITATION.cff` and `CITATION.bib`; the [release notes](releases/index.md) list every tag.
<!-- END cite -->

**Secondary references: the programs inside this image.** Please also cite the original publications of the programs you used:

- **CAVER 3.0:** Chovancova, E. et al. (2012). CAVER 3.0: A tool for the analysis of transport pathways in dynamic protein structures. *PLoS Comput. Biol.* 8, e1002708. https://doi.org/10.1371/journal.pcbi.1002708

## 12. Licences and source offer

CAVER 3.0.3 is licensed by Masaryk University under the **GNU GPL version 3** (`kd.jar` LGPL-3.0, `ml.jar`/Weka 3.6.5 GPL-3.0). OpenJDK is GPL-2.0 with the Classpath Exception. The licence texts are in the image (`/usr/share/doc/tunnel-analysis/`).

**Source offer.** CAVER 3.0 source: https://www.caver.cz/ ; OpenJDK source: https://openjdk.org/ (the conda-forge build is recorded in `software-versions.txt`). CAVER is installed unmodified. On request to the maintainer, the corresponding source will be provided for three years from the release date. The build recipe is not distributed.

## 13. Known limits and troubleshooting

- CAVER results vary between runs even with a fixed seed; see section 9.
- Java 17 is the lowest long-term-support version that passed the example run.
- Caver Analyst and the PyMOL plug-in are not included.

## 14. Changelog

| Tag | Date | Change |
| --- | --- | --- |
| `3.0.3-r1` | 2026-11-28 | first release |
