# GROMACS benchmark: ns/day on GPUs and CPU

How fast does the GROMACS image run on different NVIDIA GPUs, and how much does a GPU gain over the CPU image? This page answers with short, reproducible measurements. They are for orientation: they are **not a ranking, not a purchase recommendation and not a statement about production runs**.

The RTX 3060 was measured locally in Docker Desktop with WSL2 (the same GPU drives the display); the other seven GPUs ran in Modal containers (gVisor sandbox, one driver version). A different host, CPU, driver or system can change the numbers by tens of percent.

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
| A10 | 2795 | 818 | 241 | 73 | 543 | 2.0x |
| A100-SXM4-40GB | 2011 | 836 | 350 | 107 | 616 | 2.2x |
| H100 80GB HBM3 | 2687 | 1109 | 470 | 160 | 884 | 3.1x |
| L40S | 3330 | 1408 | 582 | 185 | 962 | 3.7x |
| B200 | 3399 | 1426 | 608 | 209 | 1147 | 4.0x |

Mean speed relative to T4 is the geometric mean over the five systems; it summarises these systems only.

### Time to simulate 100 ns

Wall-clock time that the average speed above corresponds to (100 ns divided by ns/day, times 24). It shows what the differences mean in practice; the real time of a production run also depends on output, analysis and the host.

| GPU | S | M | L | XL | P |
| --- | --- | --- | --- | --- | --- |
| Tesla T4 | 1.1 h | 5.8 h | 23.2 h | 80.3 h | 9.1 h |
| RTX 3060 | 2.3 h | 5.3 h | 15.7 h | 50.8 h | 7.6 h |
| L4 | 1.1 h | 3.2 h | 10.7 h | 36.4 h | 5.1 h |
| A10 | 0.9 h | 2.9 h | 10.0 h | 33.1 h | 4.4 h |
| A100-SXM4-40GB | 1.2 h | 2.9 h | 6.9 h | 22.4 h | 3.9 h |
| H100 80GB HBM3 | 0.9 h | 2.2 h | 5.1 h | 15.0 h | 2.7 h |
| L40S | 0.7 h | 1.7 h | 4.1 h | 13.0 h | 2.5 h |
| B200 | 0.7 h | 1.7 h | 4.0 h | 11.5 h | 2.1 h |

### Time the benchmark itself took

Timed mdrun time summed over all runs on that host (the second half of each run, after `-resethway`), derived from the steps and the measured ns/day. Start-up, system preparation and container start are not included.

| Host | Timed mdrun time (minutes) |
| --- | --- |
| Tesla T4 | 2.4 |
| RTX 3060 | 2.0 |
| L4 | 1.3 |
| A10 | 1.1 |
| A100-SXM4-40GB | 0.9 |
| H100 80GB HBM3 | 0.7 |
| L40S | 0.6 |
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
| A10 (8.6) | S | 2782 | 2809 | 2792 | 252 |
| A10 (8.6) | M | 818 | 817 | 819 | 262 |
| A10 (8.6) | L | 242 | 241 | 240 | 296 |
| A10 (8.6) | XL | 73 | 73 | 72 | 394 |
| A10 (8.6) | P | 526 | 573 | 530 | 270 |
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
| L40S (8.9) | S | 3219* | 3527* | 3244* | 452 |
| L40S (8.9) | M | 1409 | 1415 | 1400 | 462 |
| L40S (8.9) | L | 584 | 580* | 582 | 496 |
| L40S (8.9) | XL | 185 | 185 | 184 | 594 |
| L40S (8.9) | P | 982 | 917* | 987 | 470 |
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

All seven Modal GPUs are within a factor of about 1.7 on the 3 nm box (about 2000 to 3400 ns/day): the step is so short that launch and synchronisation overhead, not arithmetic, set the speed. The differences open up with size.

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

Modal list prices per GPU hour at the time of the runs (T4 0.59, L4 0.80, A10G 1.10, A100-40GB 2.10, L40S 1.95, H100 3.95, B200 6.25 USD); GPU time only, ignoring container start, CPU and memory charges and any idle time. Prices change; use this as a method, not as a quote.

### Repeat spread

![spread of the repeats](assets/benchmark/repeat-spread.svg)

Spread of the three repeats (max minus min, percent of the median). Small systems on fast GPUs show the largest spread because a run lasts only a second or two.

## Several runs at once on one GPU

Does an idle large GPU become more efficient when several independent simulations run on it at the same time (separate processes, same system, same settings as variant A, 2 OpenMP threads each, no CPU pinning, no MPS)? The tables give the **sum** of the ns/day of all simultaneous runs (median of 3 repeats; 2 for the first A100-80GB series), with the gain in brackets **against the single run with 8 threads of the benchmark above**. That is the fair baseline: a single run with only 2 threads is often limited by the CPU, so comparing against it would credit the simultaneous runs with the extra CPU threads. Modal containers had 16 vCPUs, the local CPU has 16 cores and 24 threads.

**Short answer:** without NVIDIA MPS, no. Compared with one well-configured run, running several at once gave at most 1.31x (L40S, system L); in 30 of 44 GPU and system combinations the gain is below 5 percent, and for several small systems the total is lower than a single run. The gain exists on the fastest GPUs and the largest systems, where a single run cannot use all of the GPU. **With NVIDIA MPS the picture is different**: see [With NVIDIA MPS](#with-nvidia-mps) below, where the H100 and B200 reach 1.5x to 2.7x of a single run, and the L4 3x on the smallest system but little on large ones.

### System S (3 k atoms)

Sum of ns/day (gain over one run with 8 threads).

| GPU | 1 run, 8 threads | 1 at once | 2 at once | 3 at once | 4 at once | 6 at once | 8 at once | 12 at once |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tesla T4 | 2146 | 2031 (0.95x) | 1804 (0.84x) | 1796 (0.84x) | 1796 (0.84x) | 1792 (0.84x) | 1812 (0.84x) | n/a |
| RTX 3060 | 1085 | 1045 (0.96x) | 545 (0.50x) | 542 (0.50x) | 543 (0.50x) | 535 (0.49x) | 558 (0.51x) | 586 (0.54x) |
| L4 | 2239 | 1969 (0.88x) | 2353 (1.05x) | 2403 (1.07x) | 2421 (1.08x) | 2445 (1.09x) | 2459 (1.10x) | n/a |
| A10 | 2782 | 2636 (0.95x) | 2268 (0.82x) | 2286 (0.82x) | 2294 (0.82x) | 2283 (0.82x) | 2271 (0.82x) | n/a |
| A100-SXM4-40GB | 2022 | 1865 (0.92x) | 1516 (0.75x) | 1541 (0.76x) | 1558 (0.77x) | 1559 (0.77x) | 1564 (0.77x) | n/a |
| A100-SXM4-80GB | 2022 | 2054 (1.02x) | 1586 (0.78x) | n/a | 1601 (0.79x) | n/a | 1632 (0.81x) | n/a |
| H100 80GB HBM3 | 2680 | 2485 (0.93x) | 1930 (0.72x) | 1950 (0.73x) | 1954 (0.73x) | 2007 (0.75x) | 1993 (0.74x) | n/a |
| L40S | 3219 | 3167 (0.98x) | 2914 (0.91x) | 2974 (0.92x) | 2997 (0.93x) | 3028 (0.94x) | 3050 (0.95x) | n/a |
| B200 | 3435 | 2643 (0.77x) | 2459 (0.72x) | 2472 (0.72x) | 2530 (0.74x) | 2511 (0.73x) | 2588 (0.75x) | n/a |

### System M (21 k atoms)

Sum of ns/day (gain over one run with 8 threads).

| GPU | 1 run, 8 threads | 1 at once | 2 at once | 3 at once | 4 at once | 6 at once | 8 at once | 12 at once |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tesla T4 | 417 | 404 (0.97x) | 419 (1.00x) | 418 (1.00x) | 420 (1.01x) | 421 (1.01x) | 420 (1.01x) | n/a |
| RTX 3060 | 448 | 411 (0.92x) | 327 (0.73x) | 339 (0.76x) | 335 (0.75x) | 326 (0.73x) | 337 (0.75x) | 338 (0.76x) |
| L4 | 744 | 657 (0.88x) | 777 (1.04x) | 793 (1.07x) | 794 (1.07x) | 790 (1.06x) | 788 (1.06x) | n/a |
| A10 | 818 | 719 (0.88x) | 819 (1.00x) | 819 (1.00x) | 819 (1.00x) | 819 (1.00x) | 818 (1.00x) | n/a |
| A100-SXM4-40GB | 842 | 697 (0.83x) | 815 (0.97x) | 799 (0.95x) | 812 (0.96x) | 818 (0.97x) | 823 (0.98x) | n/a |
| A100-SXM4-80GB | 842 | 748 (0.89x) | 844 (1.00x) | n/a | 823 (0.98x) | n/a | 841 (1.00x) | n/a |
| H100 80GB HBM3 | 1100 | 954 (0.87x) | 1077 (0.98x) | 1104 (1.00x) | 1113 (1.01x) | 1122 (1.02x) | 1138 (1.03x) | n/a |
| L40S | 1409 | 1096 (0.78x) | 1450 (1.03x) | 1510 (1.07x) | 1511 (1.07x) | 1518 (1.08x) | 1535 (1.09x) | n/a |
| B200 | 1430 | 1100 (0.77x) | 1364 (0.95x) | 1357 (0.95x) | 1377 (0.96x) | 1384 (0.97x) | 1429 (1.00x) | n/a |

### System L (98 k atoms)

Sum of ns/day (gain over one run with 8 threads).

| GPU | 1 run, 8 threads | 1 at once | 2 at once | 3 at once | 4 at once | 6 at once | 8 at once | 12 at once |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tesla T4 | 104 | 102 (0.98x) | 104 (1.00x) | 106 (1.02x) | 106 (1.02x) | 106 (1.02x) | 106 (1.02x) | n/a |
| RTX 3060 | 155 | 129 (0.83x) | 115 (0.74x) | 116 (0.75x) | 112 (0.73x) | 117 (0.76x) | 116 (0.75x) | 116 (0.75x) |
| L4 | 225 | 189 (0.84x) | 222 (0.99x) | 221 (0.98x) | 219 (0.97x) | 220 (0.98x) | 220 (0.98x) | n/a |
| A10 | 242 | 211 (0.87x) | 241 (1.00x) | 241 (1.00x) | 241 (1.00x) | 242 (1.00x) | 242 (1.00x) | n/a |
| A100-SXM4-40GB | 348 | 255 (0.73x) | 361 (1.04x) | 380 (1.09x) | 384 (1.10x) | 383 (1.10x) | 390 (1.12x) | n/a |
| A100-SXM4-80GB | 348 | 286 (0.82x) | 355 (1.02x) | n/a | 385 (1.11x) | n/a | 400 (1.15x) | n/a |
| H100 80GB HBM3 | 458 | 344 (0.75x) | 505 (1.10x) | 533 (1.16x) | 541 (1.18x) | 550 (1.20x) | 560 (1.22x) | n/a |
| L40S | 584 | 387 (0.66x) | 669 (1.15x) | 759 (1.30x) | 766 (1.31x) | 751 (1.29x) | 755 (1.29x) | n/a |
| B200 | 610 | 384 (0.63x) | 631 (1.03x) | 671 (1.10x) | 686 (1.13x) | 719 (1.18x) | 710 (1.16x) | n/a |

### System XL (326 k atoms)

Sum of ns/day (gain over one run with 8 threads).

| GPU | 1 run, 8 threads | 1 at once | 2 at once | 3 at once | 4 at once | 6 at once | 8 at once | 12 at once |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tesla T4 | 30 | 29 (0.97x) | 30 (0.99x) | 31 (1.02x) | 30 (1.02x) | 30 (1.02x) | 30 (1.01x) | n/a |
| RTX 3060 | 48 | 41 (0.87x) | 34 (0.70x) | 33 (0.70x) | 34 (0.72x) | 34 (0.71x) | 33 (0.70x) | 34 (0.71x) |
| L4 | 66 | 55 (0.83x) | 63 (0.96x) | 63 (0.96x) | 63 (0.96x) | 63 (0.96x) | 64 (0.96x) | n/a |
| A10 | 73 | 63 (0.86x) | 70 (0.96x) | 72 (0.99x) | 72 (0.99x) | 72 (0.99x) | 72 (0.99x) | n/a |
| A100-SXM4-40GB | 107 | 84 (0.79x) | 111 (1.04x) | 120 (1.13x) | 124 (1.16x) | 123 (1.16x) | 124 (1.17x) | n/a |
| A100-SXM4-80GB | 107 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| H100 80GB HBM3 | 161 | 113 (0.70x) | 172 (1.06x) | 191 (1.18x) | 197 (1.22x) | 204 (1.27x) | 208 (1.29x) | n/a |
| L40S | 185 | 124 (0.67x) | 175 (0.94x) | 229 (1.24x) | 234 (1.26x) | 238 (1.28x) | 243 (1.31x) | n/a |
| B200 | 209 | 128 (0.61x) | 196 (0.94x) | 239 (1.14x) | 248 (1.19x) | 252 (1.20x) | 263 (1.26x) | n/a |

### System P (37 k atoms)

Sum of ns/day (gain over one run with 8 threads).

| GPU | 1 run, 8 threads | 1 at once | 2 at once | 3 at once | 4 at once | 6 at once | 8 at once | 12 at once |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tesla T4 | 260 | 249 (0.96x) | 271 (1.04x) | 271 (1.04x) | 271 (1.04x) | 269 (1.03x) | 270 (1.04x) | n/a |
| RTX 3060 | 314 | 293 (0.93x) | 281 (0.89x) | 270 (0.86x) | 281 (0.89x) | 270 (0.86x) | 271 (0.86x) | 264 (0.84x) |
| L4 | 464 | 394 (0.85x) | 488 (1.05x) | 498 (1.07x) | 495 (1.07x) | 487 (1.05x) | 486 (1.05x) | n/a |
| A10 | 526 | 424 (0.81x) | 532 (1.01x) | 535 (1.02x) | 533 (1.01x) | 535 (1.02x) | 533 (1.01x) | n/a |
| A100-SXM4-40GB | 627 | 473 (0.76x) | 589 (0.94x) | 582 (0.93x) | 592 (0.94x) | 578 (0.92x) | 604 (0.96x) | n/a |
| A100-SXM4-80GB | 627 | 521 (0.83x) | 605 (0.97x) | n/a | 587 (0.94x) | n/a | 602 (0.96x) | n/a |
| H100 80GB HBM3 | 920 | 656 (0.71x) | 846 (0.92x) | 824 (0.90x) | 820 (0.89x) | 830 (0.90x) | 821 (0.89x) | n/a |
| L40S | 982 | 684 (0.70x) | 1035 (1.05x) | 1086 (1.11x) | 1082 (1.10x) | 1075 (1.09x) | 1102 (1.12x) | n/a |
| B200 | 1182 | 737 (0.62x) | 1003 (0.85x) | 1020 (0.86x) | 1050 (0.89x) | 1042 (0.88x) | 1061 (0.90x) | n/a |

The A100 appears twice because Modal gave an 80 GB card in the first series (2 repeats, 1, 2, 4, 8 runs) and the 40 GB card in the second; the single-run table above used the 40 GB card for both. The RTX 3060 was measured on an idle GPU (an earlier series on a busy GPU was replaced and is not used).

### Plots

![aggregate ns/day with simultaneous runs](assets/benchmark/parallel-aggregate.svg)

Aggregate speed against the number of simultaneous runs; the star marks the single run with 8 threads. A line that stays below the star means that the extra runs do not pay off.

![gain heat maps](assets/benchmark/parallel-gain-heatmaps.svg)

Best total speed over 1 to 8 simultaneous runs, divided by a single run with 2 threads (left) and with 8 threads (right). The left map mixes two effects: sharing the GPU and using more CPU threads in total. The right map is the practical gain.

![speed of each run](assets/benchmark/parallel-per-run.svg)

What each individual simulation gets: its own ns/day relative to a single run with the same 2 threads. With n runs at once, each run takes at least n times as long to finish unless the total speed rises. Time to the first result gets worse when the GPU is already full.

![fairness](assets/benchmark/parallel-fairness.svg)

Slowest run divided by fastest run among the 8 simultaneous runs (1.0 means all runs are equally fast). Values clearly above 1 mean that the GPU scheduler favours some processes.

![ns per dollar with simultaneous runs](assets/benchmark/parallel-ns-per-dollar.svg)

Simulated ns per US dollar of GPU time (Modal list prices, GPU time only) against the number of simultaneous runs; the star is the single run with 8 threads.

![campaign time and cost](assets/benchmark/parallel-campaign.svg)

A practical case: 16 independent replicas of 10 ns each of the protein system (160 ns in total). Time to finish all replicas, and the GPU cost on Modal, with the single 8-thread run one after another and with the best number of simultaneous runs.

| GPU | One after another (8 threads): hours | Best simultaneous (2 threads each): hours | Best number at once | Cost one after another (USD) | Cost best simultaneous (USD) |
| --- | --- | --- | --- | --- | --- |
| Tesla T4 | 14.7 | 14.2 | 2 | 8.70 | 8.35 |
| RTX 3060 | 12.2 | 13.1 | 1 | - | - |
| L4 | 8.3 | 7.7 | 3 | 6.62 | 6.17 |
| A10 | 7.3 | 7.2 | 3 | 8.04 | 7.90 |
| A100-SXM4-40GB | 6.1 | 6.4 | 8 | 12.87 | 13.35 |
| A100-SXM4-80GB | 6.1 | 6.4 | 2 | 12.87 | 13.34 |
| H100 80GB HBM3 | 4.2 | 4.5 | 2 | 16.49 | 17.94 |
| L40S | 3.9 | 3.5 | 8 | 7.62 | 6.79 |
| B200 | 3.2 | 3.6 | 8 | 20.31 | 22.61 |

### With NVIDIA MPS

NVIDIA MPS (multi-process service) lets kernels of several processes run on the GPU at the same time instead of being time-sliced. The benchmark script starts the MPS daemon inside the container (`nvidia-cuda-mps-control -d`) and records whether it started (`"mps": true` in the result files); it started on all GPUs tested. Everything else is as above: separate processes, 2 threads each, 3 repeats. Tested on Tesla T4, L4, A10, A100-SXM4-40GB, A100-SXM4-80GB, H100 80GB HBM3, L40S, B200 (all Modal). Numbers in brackets are the gain over one run with 8 threads without MPS.

#### System S (3 k atoms), MPS

| GPU | 1 run, 8 threads | 1 at once | 2 at once | 3 at once | 4 at once | 6 at once | 8 at once |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tesla T4 | 2146 | 2077 (0.97x) | 2784 (1.30x) | 3212 (1.50x) | 3392 (1.58x) | 3338 (1.56x) | 3339 (1.56x) |
| L4 | 2239 | 2143 (0.96x) | 3853 (1.72x) | n/a | 5438 (2.43x) | n/a | 6658 (2.97x) |
| A10 | 2782 | 2724 (0.98x) | 4318 (1.55x) | 5331 (1.92x) | 6031 (2.17x) | 6748 (2.43x) | 7029 (2.53x) |
| A100-SXM4-40GB | 2022 | 2093 (1.03x) | 3319 (1.64x) | 4253 (2.10x) | 5099 (2.52x) | 5850 (2.89x) | 6275 (3.10x) |
| A100-SXM4-80GB | 2022 | 2060 (1.02x) | 3331 (1.65x) | 4163 (2.06x) | 4790 (2.37x) | 5241 (2.59x) | 5214 (2.58x) |
| H100 80GB HBM3 | 2680 | 2489 (0.93x) | 4231 (1.58x) | n/a | 6196 (2.31x) | n/a | 7216 (2.69x) |
| L40S | 3219 | 2882 (0.90x) | 5688 (1.77x) | 7585 (2.36x) | 9088 (2.82x) | 11052 (3.43x) | 12122 (3.77x) |
| B200 | 3435 | 2488 (0.72x) | 4814 (1.40x) | n/a | 7936 (2.31x) | n/a | 9057 (2.64x) |

#### System M (21 k atoms), MPS

| GPU | 1 run, 8 threads | 1 at once | 2 at once | 3 at once | 4 at once | 6 at once | 8 at once |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tesla T4 | 417 | 388 (0.93x) | 442 (1.06x) | 447 (1.07x) | 444 (1.06x) | 442 (1.06x) | 438 (1.05x) |
| L4 | 744 | 686 (0.92x) | 917 (1.23x) | n/a | 994 (1.34x) | n/a | 924 (1.24x) |
| A10 | 818 | 749 (0.92x) | 962 (1.18x) | 1035 (1.27x) | 1056 (1.29x) | 1059 (1.30x) | 1059 (1.29x) |
| A100-SXM4-40GB | 842 | 761 (0.90x) | 1166 (1.38x) | 1422 (1.69x) | 1555 (1.85x) | 1646 (1.95x) | 1677 (1.99x) |
| A100-SXM4-80GB | 842 | 735 (0.87x) | 1148 (1.36x) | 1367 (1.62x) | 1502 (1.78x) | 1623 (1.93x) | 1669 (1.98x) |
| H100 80GB HBM3 | 1100 | 1007 (0.92x) | 1551 (1.41x) | n/a | 2138 (1.94x) | n/a | 2365 (2.15x) |
| L40S | 1409 | 1156 (0.82x) | 1932 (1.37x) | 2368 (1.68x) | 2765 (1.96x) | 3059 (2.17x) | 3131 (2.22x) |
| B200 | 1430 | 1067 (0.75x) | 1809 (1.27x) | n/a | 2637 (1.84x) | n/a | 2984 (2.09x) |

#### System L (98 k atoms), MPS

| GPU | 1 run, 8 threads | 1 at once | 2 at once | 3 at once | 4 at once | 6 at once | 8 at once |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tesla T4 | 104 | 97 (0.93x) | 110 (1.05x) | 114 (1.09x) | 114 (1.09x) | 113 (1.09x) | 113 (1.08x) |
| L4 | 225 | 190 (0.85x) | 242 (1.08x) | n/a | 245 (1.09x) | n/a | 237 (1.05x) |
| A10 | 242 | 208 (0.86x) | 245 (1.01x) | 270 (1.12x) | 272 (1.13x) | 272 (1.12x) | 270 (1.12x) |
| A100-SXM4-40GB | 348 | 261 (0.75x) | 381 (1.10x) | 445 (1.28x) | 494 (1.42x) | 508 (1.46x) | 507 (1.46x) |
| A100-SXM4-80GB | 348 | 244 (0.70x) | 347 (1.00x) | 449 (1.29x) | 483 (1.39x) | 504 (1.45x) | 507 (1.46x) |
| H100 80GB HBM3 | 458 | 353 (0.77x) | 555 (1.21x) | n/a | 720 (1.57x) | n/a | 757 (1.65x) |
| L40S | 584 | 375 (0.64x) | 671 (1.15x) | 781 (1.34x) | 847 (1.45x) | 873 (1.49x) | 852 (1.46x) |
| B200 | 610 | 387 (0.64x) | 633 (1.04x) | n/a | 844 (1.38x) | n/a | 901 (1.48x) |

#### System XL (326 k atoms), MPS

| GPU | 1 run, 8 threads | 1 at once | 2 at once | 3 at once | 4 at once | 6 at once | 8 at once |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tesla T4 | 30 | 28 (0.93x) | 32 (1.07x) | 32 (1.08x) | 32 (1.08x) | 32 (1.08x) | 32 (1.08x) |
| L4 | 66 | 54 (0.82x) | 68 (1.03x) | n/a | 72 (1.09x) | n/a | 71 (1.08x) |
| A10 | 73 | 60 (0.83x) | 77 (1.05x) | 79 (1.09x) | 79 (1.09x) | 79 (1.09x) | 79 (1.09x) |
| A100-SXM4-40GB | 107 | 85 (0.80x) | 128 (1.20x) | 147 (1.38x) | 152 (1.42x) | 153 (1.44x) | 154 (1.44x) |
| A100-SXM4-80GB | 107 | 76 (0.71x) | 113 (1.06x) | 145 (1.36x) | 148 (1.39x) | 155 (1.45x) | 155 (1.46x) |
| H100 80GB HBM3 | 161 | 112 (0.70x) | 177 (1.10x) | n/a | 246 (1.52x) | n/a | 258 (1.60x) |
| L40S | 185 | 124 (0.67x) | 183 (0.99x) | 232 (1.25x) | 258 (1.39x) | 255 (1.38x) | 256 (1.38x) |
| B200 | 209 | 128 (0.61x) | 212 (1.01x) | n/a | 289 (1.38x) | n/a | 307 (1.46x) |

#### System P (37 k atoms), MPS

| GPU | 1 run, 8 threads | 1 at once | 2 at once | 3 at once | 4 at once | 6 at once | 8 at once |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tesla T4 | 260 | 237 (0.91x) | 285 (1.10x) | 300 (1.15x) | 298 (1.14x) | 296 (1.14x) | 297 (1.14x) |
| L4 | 464 | 401 (0.86x) | 560 (1.21x) | n/a | 638 (1.38x) | n/a | 598 (1.29x) |
| A10 | 526 | 419 (0.80x) | 598 (1.14x) | 652 (1.24x) | 665 (1.27x) | 687 (1.31x) | 690 (1.31x) |
| A100-SXM4-40GB | 627 | 468 (0.75x) | 766 (1.22x) | 936 (1.49x) | 1029 (1.64x) | 1089 (1.74x) | 1109 (1.77x) |
| A100-SXM4-80GB | 627 | 451 (0.72x) | 711 (1.13x) | 904 (1.44x) | 992 (1.58x) | 1080 (1.72x) | 1095 (1.75x) |
| H100 80GB HBM3 | 920 | 702 (0.76x) | 1170 (1.27x) | n/a | 1679 (1.82x) | n/a | 2001 (2.18x) |
| L40S | 982 | 682 (0.69x) | 1180 (1.20x) | 1519 (1.55x) | 1765 (1.80x) | 2003 (2.04x) | 2121 (2.16x) |
| B200 | 1182 | 724 (0.61x) | 1301 (1.10x) | n/a | 2022 (1.71x) | n/a | 2545 (2.15x) |

![MPS against no MPS](assets/benchmark/mps-aggregate.svg)

Total speed with MPS (solid) and without MPS (dashed, separate processes as in the previous section); the star is the single run with 8 threads.

![MPS gain](assets/benchmark/mps-gain-heatmap.svg)

Best total speed with MPS over 1 to 8 simultaneous runs divided by a single run with 8 threads (left) and by the best total without MPS (right).

![MPS cost and campaign](assets/benchmark/mps-campaign.svg)

The 16 replicas of 10 ns of the protein system (P) again: time to finish and GPU cost on Modal with the single 8-thread run one after another, with the best number of simultaneous runs without MPS, and with MPS (best of 1 to 8 at once).

| GPU | One after another (h) | Best without MPS (h) | Best with MPS (h) | Cost: one after another (USD) | Cost: with MPS (USD) |
| --- | --- | --- | --- | --- | --- |
| Tesla T4 | 14.7 | 14.2 | 12.8 | 8.70 | 7.56 |
| L4 | 8.3 | 7.7 | 6.0 | 6.62 | 4.81 |
| A10 | 7.3 | 7.2 | 5.6 | 8.04 | 6.12 |
| A100-SXM4-40GB | 6.1 | 6.4 | 3.5 | 12.87 | 7.27 |
| A100-SXM4-80GB | 6.1 | 6.4 | 3.5 | 12.87 | 7.36 |
| H100 80GB HBM3 | 4.2 | 4.5 | 1.9 | 16.49 | 7.58 |
| L40S | 3.9 | 3.5 | 1.8 | 7.62 | 3.53 |
| B200 | 3.2 | 3.6 | 1.5 | 20.31 | 9.43 |

MPS needs the daemon to be started by whoever controls the GPU; inside the Modal container it was possible. We did not test it on the local WSL2 setup. The simulations are the same; MPS changes only how the GPU is shared, and the results were not checked for numerical equivalence beyond the ns/day measurement.

### With `gmx_mpi -multidir` (one MPI job, no MPS)

GROMACS can also run several simulations in one MPI job (`mpirun -np N gmx_mpi mdrun -multidir ...`), all sharing one GPU. Local RTX 3060 (WSL2, no MPS), 2 threads per simulation; the result for one simulation is not available because the MPI job does not start with a single directory. Sum of ns/day (gain over one run with 8 threads):

| System | 1 run, 8 threads | 2 at once | 4 at once | 8 at once |
| --- | --- | --- | --- | --- |
| S | 1085 | 555 (0.51x) | 563 (0.52x) | 570 (0.52x) |
| M | 448 | 353 (0.79x) | 326 (0.73x) | 322 (0.72x) |
| L | 155 | 110 (0.71x) | 117 (0.76x) | 115 (0.74x) |
| XL | 48 | 34 (0.72x) | 34 (0.71x) | 34 (0.71x) |
| P | 314 | 281 (0.89x) | 268 (0.85x) | 264 (0.84x) |

It gives the same totals as separate processes, so the time-slicing limit is in how the GPU is shared, not in the number of processes; one MPI job does not replace MPS.

### Are results under MPS still correct?

The CPU-vs-GPU check of the GROMACS image (`validate-gromacs.sh`) was repeated while three other GROMACS runs shared the GPU under MPS. Same measures as on the [GPU validation](gpu-validation.md) page: single-frame force RMS difference and potential-energy relative difference against the CPU, and the difference of the mean potential over 5000 steps and 3 seeds in units of the combined standard error.

| GPU | Force RMS difference | Potential energy difference | Mean potential difference (kJ/mol) | Difference / combined SEM |
| --- | --- | --- | --- | --- |
| L4 | 2.05e-06 | 6.70e-07 | 48.0 | 1.29 |
| H100 80GB HBM3 | 2.14e-06 | 4.48e-07 | 52.2 | 0.84 |

The values are of the same size as without MPS (force differences about 2e-6, differences of the mean within 2 combined standard errors); MPS did not change the numerical agreement within what this test can resolve.

### OpenMP threads of a single GPU-resident run

Why a single run with 2 threads is slower than one with 8 threads even though everything runs on the GPU: the host thread still launches kernels and does the remaining CPU work. A clean sweep (variant A, 1, 2, 4, 8 and 16 threads, pinning off and on, median of 3 repeats):

| GPU | System | 1 threads | 2 threads | 4 threads | 8 threads | 16 threads |
| --- | --- | --- | --- | --- | --- | --- |
| L4 | P | 301 (66%) | 383 (83%) | 431 (94%) | 460 (100%) | 475 (103%) |
| L4 | XL | 43 (65%) | 53 (81%) | 61 (94%) | 65 (100%) | 67 (103%) |
| B200 | P | 523 (48%) | 742 (68%) | 937 (86%) | 1096 (100%) | 1200 (109%) |
| B200 | XL | 88 (46%) | 127 (67%) | 161 (85%) | 190 (100%) | 168 (88%) |

ns/day with pinning off; the percentage is relative to 8 threads.

![thread sweep](assets/benchmark/ntomp-sweep.svg)

The same sweep with `-pin on` (solid) and `-pin off` (dashed). The two agree within the run-to-run spread, so pinning does not explain the thread dependence; the faster GPU loses more when threads are taken away (B200 on P: 2 threads give 68 percent of the 8-thread speed, L4: 83 percent). Going to 16 threads adds at most 10 percent.


### How many threads per run? (local RTX 3060)

![threads study](assets/benchmark/parallel-threads.svg)

Four simultaneous runs against one run, with 1, 2, 4 and 6 OpenMP threads per run (systems S, M, P): total ns/day of 4 runs relative to the single run with the same thread count.

| Threads per run | S: 1 run / 4 runs | M: 1 run / 4 runs | P: 1 run / 4 runs |
| --- | --- | --- | --- |
| 1 | 1071 / 544 (0.51x) | 370 / 348 (0.94x) | 269 / 262 (0.97x) |
| 2 | 1076 / 558 (0.52x) | 384 / 337 (0.88x) | 288 / 244 (0.85x) |
| 4 | 942 / 590 (0.63x) | 430 / 329 (0.76x) | 266 / 271 (1.02x) |
| 6 | 950 / 183 (0.19x) | 377 / 169 (0.45x) | 265 / 92 (0.35x) |

### What it shows

- **Without MPS there is no general gain.** Against one well-configured run (8 threads), the total of several simultaneous runs is within about 10 percent of it for most GPU and system combinations. The totals are roughly flat from 2 to 8 runs, so each individual run gets about 1/n of the speed (10 to 19 percent of a single run with 8 runs at once, ideal sharing is 12.5 percent), and the GPU is shared evenly (slowest and fastest run differ by 2 to 10 percent). Only the fastest GPUs gain on the largest systems (L and XL): H100 1.2x to 1.3x, B200 1.2x to 1.3x, L40S 1.3x, A100 up to 1.17x; the L40S also gains 1.1x on M and P.
- **Where it does not help without MPS.** On small systems (S, M) and the protein system (P) the total is at best equal to a single run and often lower (S on the B200 0.77x, P on the H100 0.92x). The idle RTX 3060 loses in every system: with two runs at once the total falls to about half on S (1045 to 545 ns/day) and by 4 to 20 percent on the others.
- **With NVIDIA MPS it does help (all seven Modal GPUs, most on the fastest).** The total of up to 8 simultaneous runs is 1.5x to 2.7x that of a single 8-thread run on the H100 and B200 (S 2.6x and 2.7x, M 2.1x and 2.2x, P 2.2x, L and XL 1.5x to 1.7x) and 1.4x to 3.1x on the A100 (SXM4-40GB; an SXM4-80GB card gave the same within noise except 2.6x on S), 1.4x to 3.8x on the L40S (S 3.8x, M 2.2x, P 2.2x, L 1.5x, XL 1.4x) . Most of the gain is there with 4 runs; 8 runs add another 10 to 25 percent on the small systems. The L4 gains 3.0x on S but only 1.1x on L and XL and 1.3x to 1.4x on M and P, and saturates at 2 to 4 runs. The A10 behaves like the L4 (S 2.5x, M and P 1.3x, L and XL 1.1x) and the T4 gains 1.6x on S and only 1.1x to 1.15x on the others: a GPU that is already full with one run has nothing left to share. Each simulation then takes about 2 to 3 times longer than alone, but the GPU finishes several of them in that time.
- **Why.** Without MPS the kernels of different processes are time-sliced on one GPU instead of running side by side. This is consistent with the flat totals, with the loss on small systems, and with the MPS result; we did not look inside the GPU scheduler. Putting several simulations into one MPI job with `gmx_mpi -multidir` gave the same totals as separate processes on the RTX 3060, so it does not replace MPS.
- **Threads matter (single run).** A clean thread sweep shows that a GPU-resident run still depends on the CPU: with 2 instead of 8 threads the B200 keeps 68 percent of its speed on the protein system and 67 percent on XL, the L4 83 and 81 percent; pinning makes no difference. Hence the 2-thread single run used as a first baseline understated what one run can do.
- **Threads matter (simultaneous runs).** On the RTX 3060, four simultaneous runs with 1, 2 or 4 threads each give 0.5 to 1.0 times the total of a single run, and with 6 threads each (24 threads on a CPU with 24 logical processors) the total collapses to 0.2 to 0.45 times: never oversubscribe the CPU.
- **Campaign view (16 replicas of 10 ns of the protein system).** Without MPS, simultaneous runs change the time and cost of the whole campaign by 12 percent or less on every GPU. With MPS the L40S finishes in 1.8 hours instead of 3.9, the H100 in 1.9 instead of 4.2, the A100 in 3.5 instead of 6.1 and the B200 in 1.5 instead of 3.2, and the cost of GPU time at Modal list prices falls by 43 to 55 percent (L40S 7.6 to 3.5 USD, H100 16.5 to 7.6 USD, A100 12.9 to 7.3 USD, B200 20.3 to 9.4 USD); the T4 saves 13 percent and the A10 24 percent. Without MPS the L4 is the cheapest (6.6 USD, 8.3 hours). With MPS the **L40S is both the cheapest and among the fastest** (3.5 USD in 1.8 hours), ahead of the L4 (4.8 USD, 6.0 hours) and the H100 (7.6 USD, 1.9 hours).
- **Practical rule.** One simulation per GPU with enough CPU threads (8 here) is the right default when MPS is not available. When you control the GPU server and can start MPS, run 4 to 8 independent simulations at once on an L40S, H100, A100 or B200 (the L40S gives the lowest cost per ns in this study); on a T4, L4 or A10 MPS helps only the smallest systems, and without MPS there is nothing to gain on any of them. Never run more simulations than the CPU can feed.
- **Limits.** MPS was tested on seven GPUs in Modal containers, with one protein and four water systems, one GROMACS build, 2 threads per run and up to 8 runs; MPS was not tested on the local WSL2 setup. The numerical check under MPS (below) covers the H100 and the L4. The `A10G` request returned a card that `nvidia-smi` reports as `NVIDIA A10` (compute capability 8.6, 24 GB); it is listed under that name.
- **Correction.** The first version of this section (4 December) reported gains of up to 1.8x on Modal and up to 3.2x on the local GPU without MPS. It compared against a single run with 2 threads only, which is CPU-limited on large systems, and the local run overlapped with another job on the GPU. Both are corrected here; the old data is replaced by the series above.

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
