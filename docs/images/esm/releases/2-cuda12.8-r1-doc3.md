# ESM-2 protein language model container image (CUDA 12.8): 2-cuda12.8-r1+doc3

| Item | Value |
| --- | --- |
| Docker image | `firesimulations/esm:2-cuda12.8-r1` |
| Registry digest (linux/amd64) | `sha256:cc5a8ec771a3fd01d78d73fe1e2f660276d51b96cc958d8de11186d13d4fea5d` |
| Registry digest (image index) | `sha256:f212a2f6225c93cf929458c620b9302208d6c49fc5759ec1149f2a771c2d710b` |
| **Version DOI** | [10.5281/zenodo.24801077](https://doi.org/10.5281/zenodo.24801077) |
| Concept DOI (all versions) | [10.5281/zenodo.24617761](https://doi.org/10.5281/zenodo.24617761) |
| Released | 2026-12-04 |
| Manual | [manual](../manual.md) |
| Archive (Zenodo) | `esm_2-cuda12.8-r1.tar.gz`, SHA-256 `b17f15dd18348fd05741f1832a1427e4924ffefb7342c2bdfeba9f1a75456fcf` |

!!! note "Documentation revision 3"
    This record has the same image as the earlier record of this tag (same digest). It replaces the earlier version 10.5281/zenodo.24628467 (https://doi.org/10.5281/zenodo.24628467), whose documentation files contained mistakes: added the GPU environment record (gpu-environment.json: GPU, driver, CUDA runtime, compiled architectures, host), a per-image GPU environment and CPU-vs-GPU comparison section in the manual, and a link to the new GPU validation page

## Get exactly this release

```bash
docker pull firesimulations/esm@sha256:cc5a8ec771a3fd01d78d73fe1e2f660276d51b96cc958d8de11186d13d4fea5d
```

## Checks before release

Smoke test as image user: pass. As uid 4242 on a read-only root file system: pass.

## Cite

**Primary reference (this container image):**

Noor, D. H. (2026). *ESM-2 protein language model container image (CUDA 12.8)* (Version 2-cuda12.8-r1+doc3) [Computer software]. Zenodo. <https://doi.org/10.5281/zenodo.24801077>

```bibtex
@software{scdoc_esm_2_cuda12_8_r1_doc3,
  author    = {Noor, Dilwar Hossain},
  title     = {ESM-2 protein language model container image (CUDA 12.8)},
  version   = {2-cuda12.8-r1+doc3},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24801077}
}
```

**Secondary references:** please also cite the original publications of the programs you used.
