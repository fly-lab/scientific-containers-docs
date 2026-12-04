# Errata

On 28 November 2026 every image record was republished as a **documentation revision** (`<tag>+doc2`): a corrected New version of the same Zenodo record with the **same image and the same registry digest**. Zenodo files cannot be changed after publication, so corrected files need a new version.

## What was corrected

- **Primary and secondary references.** The record files now put the Zenodo record of the container image first (primary reference) and the original publications of the programs second. The author name is written as on the Zenodo page ("Noor, D. H."), and `MANUAL.pdf` was added to every record.
- **Concept DOI line (first three records only).** In the first versions of `foldseek`, `phylo` and `phylo-hmmer`, `README.md` and `CITATION.cff` showed the version DOI on the line "Concept DOI". It is correct in the revisions.

## Which DOI to use

Use the **newest version DOI** of a tag for new work (the corrected version DOI in the table below, or the one in the GPU table if the line has one). The earlier version DOIs stay valid and resolve; they identify the same image and are marked "superseded" in the release notes of this site. The concept DOI is the same for all versions of a line.

| Image line | Tag | Earlier version DOI (superseded) | Corrected version DOI (revision 2) | Concept DOI (all versions) |
| --- | --- | --- | --- | --- |
| gromacs-cpu | `2026.4-auto-r1` | [10.5281/zenodo.24615954](https://doi.org/10.5281/zenodo.24615954) | [10.5281/zenodo.24628429](https://doi.org/10.5281/zenodo.24628429) | [10.5281/zenodo.24615953](https://doi.org/10.5281/zenodo.24615953) |
| gromacs-cuda | `2026.4-cuda12.9.1-auto-r1` | [10.5281/zenodo.24616300](https://doi.org/10.5281/zenodo.24616300) | [10.5281/zenodo.24628435](https://doi.org/10.5281/zenodo.24628435) | [10.5281/zenodo.24616299](https://doi.org/10.5281/zenodo.24616299) |
| cp2k | `cp2k2026.2-r1` | [10.5281/zenodo.24615969](https://doi.org/10.5281/zenodo.24615969) | [10.5281/zenodo.24628446](https://doi.org/10.5281/zenodo.24628446) | [10.5281/zenodo.24615968](https://doi.org/10.5281/zenodo.24615968) |
| gromacs-cp2k | `2026.4-cp2k2026.2-r1` | [10.5281/zenodo.24615979](https://doi.org/10.5281/zenodo.24615979) | [10.5281/zenodo.24628466](https://doi.org/10.5281/zenodo.24628466) | [10.5281/zenodo.24615978](https://doi.org/10.5281/zenodo.24615978) |
| gmxapi | `gmxapi2026.4-r1` | [10.5281/zenodo.24615964](https://doi.org/10.5281/zenodo.24615964) | [10.5281/zenodo.24628486](https://doi.org/10.5281/zenodo.24628486) | [10.5281/zenodo.24615963](https://doi.org/10.5281/zenodo.24615963) |
| mmpbsa | `mmpbsa1.7.1-r1` | [10.5281/zenodo.24616390](https://doi.org/10.5281/zenodo.24616390) | [10.5281/zenodo.24628430](https://doi.org/10.5281/zenodo.24628430) | [10.5281/zenodo.24616389](https://doi.org/10.5281/zenodo.24616389) |
| cadd-prep | `26.0-r1` | [10.5281/zenodo.24617097](https://doi.org/10.5281/zenodo.24617097) | [10.5281/zenodo.24628449](https://doi.org/10.5281/zenodo.24628449) | [10.5281/zenodo.24617096](https://doi.org/10.5281/zenodo.24617096) |
| cadd-prep-adfr | `26.0-adfr-r1` | [10.5281/zenodo.24617102](https://doi.org/10.5281/zenodo.24617102) | [10.5281/zenodo.24628468](https://doi.org/10.5281/zenodo.24628468) | [10.5281/zenodo.24617101](https://doi.org/10.5281/zenodo.24617101) |
| cadd-prep-vinacarb | `26.0-vinacarb-r1` | [10.5281/zenodo.24617112](https://doi.org/10.5281/zenodo.24617112) | [10.5281/zenodo.24628487](https://doi.org/10.5281/zenodo.24628487) | [10.5281/zenodo.24617111](https://doi.org/10.5281/zenodo.24617111) |
| md-analysis | `2.11.0-r1` | [10.5281/zenodo.24616014](https://doi.org/10.5281/zenodo.24616014) | [10.5281/zenodo.24628522](https://doi.org/10.5281/zenodo.24628522) | [10.5281/zenodo.24616013](https://doi.org/10.5281/zenodo.24616013) |
| interaction-profiler | `3.0.1-r1` | [10.5281/zenodo.24616058](https://doi.org/10.5281/zenodo.24616058) | [10.5281/zenodo.24628531](https://doi.org/10.5281/zenodo.24628531) | [10.5281/zenodo.24616057](https://doi.org/10.5281/zenodo.24616057) |
| tunnel-analysis | `3.0.3-r1` | [10.5281/zenodo.24616131](https://doi.org/10.5281/zenodo.24616131) | [10.5281/zenodo.24628540](https://doi.org/10.5281/zenodo.24628540) | [10.5281/zenodo.24616130](https://doi.org/10.5281/zenodo.24616130) |
| qm-param | `1.11-r1` | [10.5281/zenodo.24617117](https://doi.org/10.5281/zenodo.24617117) | [10.5281/zenodo.24628519](https://doi.org/10.5281/zenodo.24628519) | [10.5281/zenodo.24617116](https://doi.org/10.5281/zenodo.24617116) |
| free-energy | `1.13.0-cuda11.8-r1` | [10.5281/zenodo.24616692](https://doi.org/10.5281/zenodo.24616692) | [10.5281/zenodo.24628445](https://doi.org/10.5281/zenodo.24628445) | [10.5281/zenodo.24616691](https://doi.org/10.5281/zenodo.24616691) |
| ml-qsar | `1.0-cuda12.8-r1` | [10.5281/zenodo.24617196](https://doi.org/10.5281/zenodo.24617196) | [10.5281/zenodo.24628442](https://doi.org/10.5281/zenodo.24628442) | [10.5281/zenodo.24617195](https://doi.org/10.5281/zenodo.24617195) |
| esm | `2-cuda12.8-r1` | [10.5281/zenodo.24617762](https://doi.org/10.5281/zenodo.24617762) | [10.5281/zenodo.24628467](https://doi.org/10.5281/zenodo.24628467) | [10.5281/zenodo.24617761](https://doi.org/10.5281/zenodo.24617761) |
| gnina | `1.3.3-cuda12.8-r1` | [10.5281/zenodo.24618631](https://doi.org/10.5281/zenodo.24618631) | [10.5281/zenodo.24628488](https://doi.org/10.5281/zenodo.24628488) | [10.5281/zenodo.24618630](https://doi.org/10.5281/zenodo.24618630) |
| foldseek | `10-avx2-r1` | [10.5281/zenodo.24615784](https://doi.org/10.5281/zenodo.24615784) | [10.5281/zenodo.24627992](https://doi.org/10.5281/zenodo.24627992) | [10.5281/zenodo.24615783](https://doi.org/10.5281/zenodo.24615783) |
| phylo | `1.0-r1` | [10.5281/zenodo.24615802](https://doi.org/10.5281/zenodo.24615802) | [10.5281/zenodo.24628031](https://doi.org/10.5281/zenodo.24628031) | [10.5281/zenodo.24615801](https://doi.org/10.5281/zenodo.24615801) |
| phylo-hmmer | `1.0-hmmer-r1` | [10.5281/zenodo.24615809](https://doi.org/10.5281/zenodo.24615809) | [10.5281/zenodo.24628087](https://doi.org/10.5281/zenodo.24628087) | [10.5281/zenodo.24615808](https://doi.org/10.5281/zenodo.24615808) |

The registry digest of every tag is unchanged. The release notes of each tag list all records.

## GPU environment records (documentation revision 3, 4 December 2026)

The five GPU images received a further documentation revision (`<tag>+doc3`; same image and digest) in reaction to a question about the CUDA and driver versions behind GPU results. Each now contains `gpu-environment.json` (GPU, driver, maximum CUDA of the driver, CUDA runtime and compiled architectures of the image, host system, CPU-vs-GPU comparison) and a GPU section in the manual; the matrix is on the [GPU validation page](gpu-validation.md). Use the newest version DOI:

| Image line | Tag | Previous version DOI (superseded) | Version DOI with GPU environment record |
| --- | --- | --- | --- |
| gromacs-cuda | `2026.4-cuda12.9.1-auto-r1` | [10.5281/zenodo.24628435](https://doi.org/10.5281/zenodo.24628435) | [10.5281/zenodo.24801035](https://doi.org/10.5281/zenodo.24801035) |
| free-energy | `1.13.0-cuda11.8-r1` | [10.5281/zenodo.24628445](https://doi.org/10.5281/zenodo.24628445) | [10.5281/zenodo.24801047](https://doi.org/10.5281/zenodo.24801047) |
| ml-qsar | `1.0-cuda12.8-r1` | [10.5281/zenodo.24628442](https://doi.org/10.5281/zenodo.24628442) | [10.5281/zenodo.24801062](https://doi.org/10.5281/zenodo.24801062) |
| esm | `2-cuda12.8-r1` | [10.5281/zenodo.24628467](https://doi.org/10.5281/zenodo.24628467) | [10.5281/zenodo.24801077](https://doi.org/10.5281/zenodo.24801077) |
| gnina | `1.3.3-cuda12.8-r1` | [10.5281/zenodo.24628488](https://doi.org/10.5281/zenodo.24628488) | [10.5281/zenodo.24801089](https://doi.org/10.5281/zenodo.24801089) |

## GPU environment records for six GPUs (documentation revision 4, 4 December 2026)

The `gpu-environment.json` of the five GPU images was extended from one tested GPU to **six** (Tesla T4, NVIDIA L4, A100 40 GB, RTX 3060, H100 and B200, compute capability 7.5 to 10.0; the Modal runs used driver 620.70.06, the local RTX 3060 driver 621.24), and the GPU section of each manual lists all hosts. The note on Blackwell GPUs in the free-energy manual was corrected: the data-centre B200 passed, consumer Blackwell (RTX 50 series) was not tested. Use the newest version DOI:

| Image line | Tag | Previous version DOI (superseded) | Newest version DOI (six GPUs) |
| --- | --- | --- | --- |
| gromacs-cuda | `2026.4-cuda12.9.1-auto-r1` | [10.5281/zenodo.24801035](https://doi.org/10.5281/zenodo.24801035) | [10.5281/zenodo.24808205](https://doi.org/10.5281/zenodo.24808205) |
| free-energy | `1.13.0-cuda11.8-r1` | [10.5281/zenodo.24801047](https://doi.org/10.5281/zenodo.24801047) | [10.5281/zenodo.24808261](https://doi.org/10.5281/zenodo.24808261) |
| ml-qsar | `1.0-cuda12.8-r1` | [10.5281/zenodo.24801062](https://doi.org/10.5281/zenodo.24801062) | [10.5281/zenodo.24808332](https://doi.org/10.5281/zenodo.24808332) |
| esm | `2-cuda12.8-r1` | [10.5281/zenodo.24801077](https://doi.org/10.5281/zenodo.24801077) | [10.5281/zenodo.24808381](https://doi.org/10.5281/zenodo.24808381) |
| gnina | `1.3.3-cuda12.8-r1` | [10.5281/zenodo.24801089](https://doi.org/10.5281/zenodo.24801089) | [10.5281/zenodo.24808410](https://doi.org/10.5281/zenodo.24808410) |

## GROMACS speed benchmark and extended validation (documentation revision 5, 4 December 2026)

`gromacs-cuda` received ns/day benchmarks on six GPUs, `gromacs-cpu` a CPU baseline, and `esm` the SHA-256 checksums of the ESM-2 weights used (see the [GPU validation page](gpu-validation.md)). Same images and digests. `gromacs-cuda` (revision 6) and `gromacs-cpu` (revision 4) were re-measured on an idle local GPU the same day, and `gromacs-cuda` (revision 7) also received the benchmark of several simultaneous runs on one GPU. **Revision 7 contained wrong multi-run claims** (gains of up to 1.8x on Modal and 3.2x locally: the baseline was a 2-thread run and the local GPU was shared with another job). `gromacs-cuda` revision 8 (4 December 2026) corrects them (the baseline is one run with 8 threads), adds NVIDIA MPS, the thread sweep, and eight GPU models; do not use the revision 7 multi-run numbers; use the newest version DOI:

| Image line | Tag | Previous version DOI (superseded) | Newest version DOI |
| --- | --- | --- | --- |
| gromacs-cpu | `2026.4-auto-r1` | [10.5281/zenodo.24628429](https://doi.org/10.5281/zenodo.24628429) | [10.5281/zenodo.24820501](https://doi.org/10.5281/zenodo.24820501) |
| gromacs-cuda | `2026.4-cuda12.9.1-auto-r1` | [10.5281/zenodo.24808205](https://doi.org/10.5281/zenodo.24808205) | [10.5281/zenodo.24839767](https://doi.org/10.5281/zenodo.24839767) |
| esm | `2-cuda12.8-r1` | [10.5281/zenodo.24808381](https://doi.org/10.5281/zenodo.24808381) | [10.5281/zenodo.24810635](https://doi.org/10.5281/zenodo.24810635) |
