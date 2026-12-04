# GROMACS benchmark: ns/day on GPUs and CPU

How fast does the GROMACS image run on different NVIDIA GPUs, and how much does a GPU gain over the CPU image? This page answers with short, reproducible measurements. They are for orientation: they are **not a ranking, not a purchase recommendation and not a statement about production runs**.

The RTX 3060 was measured locally in Docker Desktop with WSL2 (the same GPU drives the display); the other five GPUs ran in Modal containers (gVisor sandbox, one driver version). A different host, CPU, driver or system can change the numbers by tens of percent.

## What was measured

Image `firesimulations/gromacs:2026.4-cuda12.9.1-auto-r1` (GROMACS 2026.4, CUDA runtime in the image) for the GPUs and `gromacs-cpu` for the CPU baseline. Single GPU, one thread-MPI rank, 8 OpenMP threads (`-ntmpi 1 -ntomp 8`), 2 fs time step, `-resethway -noconfout -notunepme` (timings start half-way, no trajectory output, no PME tuning), median of 3 runs. Systems:

| System | Content | Atoms | Steps (GPU / CPU) |
| --- | --- | --- | --- |
| S | 3 nm cubic water box (TIP3P, rigid) | 2,652 | 20000 / 2000 |
| M | 6 nm water box | 21,087 | 10000 / 2000 |
| L | 10 nm water box | 98,319 | 5000 / not run |
| XL | 15 nm water box | 325,995 | 2000 / not run |
| P | trypsin with benzamidine (PDB 3PTB), AMBER99SB-ILDN, water, NPT (C-rescale) | 36,931 | 10000 / 2000 |

Variants (water boxes use A, B and C; the protein system also uses bonded interactions on the GPU in A and C):

- **A**: nonbonded, PME and coordinate update on the GPU (GPU-resident step).
- **B**: nonbonded and PME on the GPU, update on the CPU.
- **C**: as A with `-nstlist 100` (fewer pair-list rebuilds).

## Summary

Average ns/day over the three variants A, B and C (they differ by a few percent only), and the speed relative to the Tesla T4. GPUs are ordered from the slowest to the fastest.

| GPU | S | M | L | XL | P | Mean speed relative to T4 |
| --- | --- | --- | --- | --- | --- | --- |
| Tesla T4 | 2135 | 414 | 103 | 30 | 263 | 1.0x |
| RTX 3060 | 1046 | 455 | 153 | 47 | 314 | 1.1x |
| L4 | 2145 | 741 | 225 | 66 | 468 | 1.7x |
| A100-SXM4-40GB | 2011 | 836 | 350 | 107 | 616 | 2.2x |
| H100 80GB HBM3 | 2687 | 1109 | 470 | 160 | 884 | 3.1x |
| B200 | 3399 | 1426 | 608 | 209 | 1147 | 4.0x |

Mean speed relative to T4 is the geometric mean over the five systems; it summarises these systems only.

### Time to simulate 100 ns

Wall-clock time that the average speed above corresponds to (100 ns divided by ns/day, times 24). It shows what the differences mean in practice; the real time of a production run also depends on output, analysis and the host.

| GPU | S | M | L | XL | P |
| --- | --- | --- | --- | --- | --- |
| Tesla T4 | 1.1 h | 5.8 h | 23.2 h | 80.3 h | 9.1 h |
| RTX 3060 | 2.3 h | 5.3 h | 15.7 h | 50.8 h | 7.6 h |
| L4 | 1.1 h | 3.2 h | 10.7 h | 36.4 h | 5.1 h |
| A100-SXM4-40GB | 1.2 h | 2.9 h | 6.9 h | 22.4 h | 3.9 h |
| H100 80GB HBM3 | 0.9 h | 2.2 h | 5.1 h | 15.0 h | 2.7 h |
| B200 | 0.7 h | 1.7 h | 4.0 h | 11.5 h | 2.1 h |

### Time the benchmark itself took

Timed mdrun time summed over all runs on that host (the second half of each run, after `-resethway`), derived from the steps and the measured ns/day. Start-up, system preparation and container start are not included.

| Host | Timed mdrun time (minutes) |
| --- | --- |
| Tesla T4 | 2.4 |
| RTX 3060 | 2.0 |
| L4 | 1.3 |
| A100-SXM4-40GB | 0.9 |
| H100 80GB HBM3 | 0.7 |
| B200 | 0.5 |
| CPU image on local | 0.3 |
| CPU image on modal | 0.4 |

Billed time on Modal for the whole job per GPU (container start, image load and preparation included) was 1.5 to 2.7 minutes, about 0.02 to 0.42 USD at list prices.

## Results

### All GPUs and systems

Median ns/day of 3 runs; `*` marks more than 5 percent spread between the runs (see the [spread plot](#repeat-spread)).

| GPU | System | A | B | C | GPU memory peak (MiB) |
| --- | --- | --- | --- | --- | --- |
| Tesla T4 (7.5) | S | 2146 | 2134 | 2125 | 120 |
| Tesla T4 (7.5) | M | 417 | 414 | 412 | 132 |
| Tesla T4 (7.5) | L | 104 | 103 | 103 | 164 |
| Tesla T4 (7.5) | XL | 30 | 30 | 30 | 262 |
| Tesla T4 (7.5) | P | 260 | 268 | 261 | 140 |
| RTX 3060 (8.6) | S | 1085* | 1035* | 1017 | 3090 |
| RTX 3060 (8.6) | M | 448* | 442* | 475* | 3109 |
| RTX 3060 (8.6) | L | 155 | 150* | 154 | 3156 |
| RTX 3060 (8.6) | XL | 48* | 46* | 48 | 3302 |
| RTX 3060 (8.6) | P | 314* | 313* | 315 | 3018 |
| L4 (8.9) | S | 2239 | 2166* | 2030* | 209 |
| L4 (8.9) | M | 744 | 738 | 740 | 219 |
| L4 (8.9) | L | 225 | 225 | 224 | 253 |
| L4 (8.9) | XL | 66 | 66 | 66 | 351 |
| L4 (8.9) | P | 464 | 478 | 462 | 227 |
| A100-SXM4-40GB (8.0) | S | 2022* | 2017 | 1994* | 439 |
| A100-SXM4-40GB (8.0) | M | 842 | 835 | 829 | 449 |
| A100-SXM4-40GB (8.0) | L | 348 | 350 | 353 | 483 |
| A100-SXM4-40GB (8.0) | XL | 107 | 107 | 108 | 581 |
| A100-SXM4-40GB (8.0) | P | 627 | 613 | 607* | 457 |
| H100 80GB HBM3 (9.0) | S | 2680* | 2687 | 2695* | 665 |
| H100 80GB HBM3 (9.0) | M | 1100 | 1116 | 1112* | 675 |
| H100 80GB HBM3 (9.0) | L | 458* | 478 | 473 | 709 |
| H100 80GB HBM3 (9.0) | XL | 161 | 161 | 158* | 807 |
| H100 80GB HBM3 (9.0) | P | 920* | 786* | 945* | 683 |
| B200 (10.0) | S | 3435 | 3408 | 3355 | 644 |
| B200 (10.0) | M | 1430 | 1412* | 1437 | 654 |
| B200 (10.0) | L | 610 | 615 | 598 | 688 |
| B200 (10.0) | XL | 209 | 209 | 211 | 786 |
| B200 (10.0) | P | 1182* | 1065* | 1195* | 662 |

### CPU baseline

`gromacs-cpu`, 8 threads, 2000 steps.

| Host | CPU | S | M | P |
| --- | --- | --- | --- | --- |
| local (Docker Desktop with WSL2) | 13th Gen Intel(R) Core(TM) i7-13700 | 571* | 85* | 46 |
| modal (Modal container (CPU only; 8 vCPUs requested)) | model hidden by the sandbox; 8 vCPUs and 16 GiB requested | 328* | 65* | 40* |

## Plots

### Speed by system

![ns/day by system and GPU](assets/benchmark/ns-per-day-by-system.svg)

All five Modal GPUs are within a factor of about 1.7 on the 3 nm box (about 2000 to 3400 ns/day): the step is so short that launch and synchronisation overhead, not arithmetic, set the speed. The differences open up with size.

### Scaling with system size

![speed against system size](assets/benchmark/scaling-with-size.svg)

Speed falls roughly in proportion to the number of atoms once a GPU is full. The dashed lines are the CPU image on 8 threads (S and M only).

### Throughput

![throughput](assets/benchmark/throughput-saturation.svg)

Atom-steps per second rise with system size until the GPU is full. Large GPUs need large systems: the B200 and H100 are far from full at 2.6 k atoms. A curve that is still rising at 326 k atoms means that the GPU could take a larger system.

### GPU against CPU image

![speed-up over the CPU image](assets/benchmark/speedup-over-cpu.svg)

Speed-up over the CPU image on the local CPU (8 threads).

### Effect of the mdrun settings

![variants](assets/benchmark/variants.svg)

Moving the update to the CPU (B) or rebuilding the pair list less often (C) does not give a consistent gain on any GPU. Differences of a few percent are within the run-to-run noise (see below); larger single deviations were not reproduced across GPUs and should not be read as an effect of the setting.

### Cost per nanosecond

![ns per dollar](assets/benchmark/ns-per-dollar.svg)

Modal list prices per GPU hour at the time of the runs (T4 0.59, L4 0.80, A100-40GB 2.10, H100 3.95, B200 6.25 USD); GPU time only, ignoring container start, CPU and memory charges and any idle time. Prices change; use this as a method, not as a quote.

### Repeat spread

![spread of the repeats](assets/benchmark/repeat-spread.svg)

Spread of the three repeats (max minus min, percent of the median). Small systems on fast GPUs show the largest spread because a run lasts only a second or two.

## Limits

- Short runs of 2000 to 20000 steps: start-up effects are removed with `-resethway`, but this is not a production measurement.
- One protein system and water boxes only; membranes, free-energy perturbation or other force-field settings differ in speed.
- Single GPU, one container; no multi-GPU or multi-node runs.
- Modal hides the CPU model; 8 vCPUs and 16 GiB were requested for every run, so CPU-bound parts (and the CPU image) depend on the host.

## Reproduce

Script: [`catalog/gpu/bench-gromacs.sh`](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu/bench-gromacs.sh). Raw results (JSON, one per host, with every run): [`catalog/gpu-benchmark/`](https://github.com/fly-lab/scientific-containers-docs/blob/main/catalog/gpu-benchmark/). They are also in the Zenodo record of `gromacs-cuda` and `gromacs-cpu` as `gpu-benchmark.json`.

```bash
git clone https://github.com/fly-lab/scientific-containers-docs
cd scientific-containers-docs
uv run --project pipeline scdoc gpu-bench --local        # needs Docker with GPU support
```

See [GPU validation](gpu-validation.md) for the numerical agreement between CPU and GPU results.
