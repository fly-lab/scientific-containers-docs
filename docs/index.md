# Scientific Containers

Versioned, citable container images for molecular simulation, computer-aided drug design and related analysis, published on Docker Hub as `firesimulations/*` and archived on Zenodo with DOIs.

This site holds the **manuals, release notes and citation information** for every image. The images are public; the build recipes are not distributed (see [licences and source](concepts/licences-and-source.md)).

![Scientific Containers: 20 versioned, citable container images on Docker Hub (firesimulations/*), archived on Zenodo with DOIs, with manuals on GitHub Pages. Research domains: molecular dynamics, quantum chemistry and QM/MM, docking and CADD preparation, free energy, analysis and interaction profiling, ML/QSAR/ADMET, protein language models, structural bioinformatics and phylogeny.](assets/scientific-containers-infographic.png){ width="100%" loading="lazy" }

## Start here

1. Pick your image in the [image list](images/README.md).
2. Install Docker: [Linux](getting-started/install-docker-linux.md) or [Windows with WSL](getting-started/install-docker-windows-wsl.md); for GPU images also the [NVIDIA GPU setup](getting-started/nvidia-gpu-containers.md).
3. Pull the exact tag, [verify it](getting-started/verify-an-image.md), and follow the manual.
4. In your paper, [cite the Zenodo record](concepts/citing.md) (version DOI) of the tag you used as the primary reference, add the original programs as secondary references, and record the digest.

## Why tags, digests and DOIs

A tag names an image, a digest identifies its exact content, and a Zenodo DOI gives a permanent, citable archive. See [DOIs and versions](concepts/dois-and-versions.md) and [reproducibility](concepts/reproducibility.md).
