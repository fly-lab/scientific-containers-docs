# Reproducibility

| Identifier | What it fixes |
| --- | --- |
| Docker tag | a human-readable name for one image |
| Registry digest (`sha256:…`) | the exact image content on Docker Hub |
| Archive SHA-256 | the integrity of the downloaded Zenodo archive |
| Version DOI | the permanent scholarly record of the release |

For a paper record: the tag, the digest, the version DOI, the exact command lines, and the hashes of your input files. An executable image reproduces the *run*; it does not by itself prove the scientific result. GPU model, driver and CPU can still change numerical details.
