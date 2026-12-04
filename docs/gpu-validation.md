# GPU validation and reproducibility

A container image fixes the software, including the CUDA runtime inside it. It does **not** fix the NVIDIA driver, the GPU architecture or the host system, which can change numerical behaviour. This page lists, for every GPU image, what is compiled into it, which host it was tested on, and how CPU and GPU results compare.

!!! note "Scope of the claims"
    Results on a CPU and a GPU are compared within stated differences. Bitwise identical results are **not** claimed, and molecular dynamics trajectories are chaotic: only statistics of observables are comparable. Only the GPUs listed in the tables were tested.

## Tested hosts

| GPU | Compute capability | Memory | Driver | Max CUDA of driver | Runtime | Docker engine | Container GPU support | Provider, date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tesla T4 | 7.5 | 15 GB | 620.70.06 | 13.5 | Modal container (GPU type T4) (kernel 4.19.0-gvisor) | n/a | Modal managed | modal, 2026-12-04 |
| NVIDIA A100-SXM4-40GB | 8.0 | 40 GB | 620.70.06 | 13.5 | Modal container (GPU type A100-40GB) (kernel 4.19.0-gvisor) | n/a | Modal managed | modal, 2026-12-04 |
| NVIDIA GeForce RTX 3060 | 8.6 | 12 GB | 621.24 | 13.5 | Docker Desktop with WSL2 (kernel 6.18.33.2-microsoft-standard-WSL2) | 29.3.1 | Docker Desktop built-in GPU support (no nvidia-ctk in the WSL distribution) | local, 2026-12-04 |
| NVIDIA L4 | 8.9 | 22 GB | 620.70.06 | 13.5 | Modal container (GPU type L4) (kernel 4.19.0-gvisor) | n/a | Modal managed | modal, 2026-12-04 |
| NVIDIA H100 80GB HBM3 | 9.0 | 79 GB | 620.70.06 | 13.5 | Modal container (GPU type H100) (kernel 4.19.0-gvisor) | n/a | Modal managed | modal, 2026-12-04 |
| NVIDIA B200 | 10.0 | 179 GB | 620.70.06 | 13.5 | Modal container (GPU type B200) (kernel 4.19.0-gvisor) | n/a | Modal managed | modal, 2026-12-04 |

## Images

### GROMACS 2026.4 CUDA 12.9.1 container image

`firesimulations/gromacs:2026.4-cuda12.9.1-auto-r1` · [manual](images/gromacs-cuda/manual.md)

- Registry digest (linux/amd64): `sha256:f0753ed09ec9b8f9ec05698449e24b2192512e8e18de39020c296bfa4c310332`
- CUDA runtime 12.90, compiler NVIDIA 12.9.86, CUDA driver reported by GROMACS 13.50 (the host's), GPU FFT cuFFT, precision mixed, compiled architectures 50;60;70;75;80;86;89;90;100;120;120-virtual
- Host: Tesla T4, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** SPC/TIP3P-type water box, 3 nm cube (spc216 solvated), amber99sb, PME, 2 fs, v-rescale 300 K.
- **CPU vs GPU:** One frame (same coordinates, `-rerun`): potential energy CPU -35112.41 and GPU -35112.44 kJ/mol (relative difference 8.9e-07); force RMS difference 2.2e-06 of the force RMS (1.02e+03 kJ/mol/nm).
- **CPU vs GPU:** Average potential over 5000 steps, 3 seeds each: CPU -35003 ± 31 kJ/mol, GPU -35065 ± 10 kJ/mol (standard errors); difference of means -62 kJ/mol.
- **CPU vs GPU:** GPU run-to-run: the same input run three times on the GPU ended with potential energies spread over 32 kJ/mol: GPU trajectories are not bitwise reproducible, only their statistics are comparable.

- Registry digest (linux/amd64): `sha256:f0753ed09ec9b8f9ec05698449e24b2192512e8e18de39020c296bfa4c310332`
- CUDA runtime 12.90, compiler NVIDIA 12.9.86, CUDA driver reported by GROMACS 13.50 (the host's), GPU FFT cuFFT, precision mixed, compiled architectures 50;60;70;75;80;86;89;90;100;120;120-virtual
- Host: NVIDIA A100-SXM4-40GB, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** SPC/TIP3P-type water box, 3 nm cube (spc216 solvated), amber99sb, PME, 2 fs, v-rescale 300 K.
- **CPU vs GPU:** One frame (same coordinates, `-rerun`): potential energy CPU -35060.22 and GPU -35060.14 kJ/mol (relative difference 2.2e-06); force RMS difference 2.44e-06 of the force RMS (1.01e+03 kJ/mol/nm).
- **CPU vs GPU:** Average potential over 5000 steps, 3 seeds each: CPU -35018 ± 37 kJ/mol, GPU -35044 ± 58 kJ/mol (standard errors); difference of means -27 kJ/mol.
- **CPU vs GPU:** GPU run-to-run: the same input run three times on the GPU ended with potential energies spread over 84 kJ/mol: GPU trajectories are not bitwise reproducible, only their statistics are comparable.

- Registry digest (linux/amd64): `sha256:f0753ed09ec9b8f9ec05698449e24b2192512e8e18de39020c296bfa4c310332`
- CUDA runtime 12.90, compiler NVIDIA 12.9.86, CUDA driver reported by GROMACS 13.50 (the host's), GPU FFT cuFFT, precision mixed, compiled architectures 50;60;70;75;80;86;89;90;100;120;120-virtual
- Host: NVIDIA GeForce RTX 3060, driver 621.24 (local, 2026-12-04)
- **CPU vs GPU:** SPC/TIP3P-type water box, 3 nm cube (spc216 solvated), amber99sb, PME, 2 fs, v-rescale 300 K.
- **CPU vs GPU:** One frame (same coordinates, `-rerun`): potential energy CPU -35286.56 and GPU -35286.38 kJ/mol (relative difference 5.1e-06); force RMS difference 1.92e-06 of the force RMS (1.02e+03 kJ/mol/nm).
- **CPU vs GPU:** Average potential over 5000 steps, 3 seeds each: CPU -35000 ± 19 kJ/mol, GPU -35012 ± 20 kJ/mol (standard errors); difference of means -12 kJ/mol.
- **CPU vs GPU:** GPU run-to-run: the same input run three times on the GPU ended with potential energies spread over 377 kJ/mol: GPU trajectories are not bitwise reproducible, only their statistics are comparable.

- Registry digest (linux/amd64): `sha256:f0753ed09ec9b8f9ec05698449e24b2192512e8e18de39020c296bfa4c310332`
- CUDA runtime 12.90, compiler NVIDIA 12.9.86, CUDA driver reported by GROMACS 13.50 (the host's), GPU FFT cuFFT, precision mixed, compiled architectures 50;60;70;75;80;86;89;90;100;120;120-virtual
- Host: NVIDIA L4, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** SPC/TIP3P-type water box, 3 nm cube (spc216 solvated), amber99sb, PME, 2 fs, v-rescale 300 K.
- **CPU vs GPU:** One frame (same coordinates, `-rerun`): potential energy CPU -34904.69 and GPU -34904.58 kJ/mol (relative difference 3.0e-06); force RMS difference 2.16e-06 of the force RMS (1.01e+03 kJ/mol/nm).
- **CPU vs GPU:** Average potential over 5000 steps, 3 seeds each: CPU -35059 ± 44 kJ/mol, GPU -35045 ± 63 kJ/mol (standard errors); difference of means 14 kJ/mol.
- **CPU vs GPU:** GPU run-to-run: the same input run three times on the GPU ended with potential energies spread over 466 kJ/mol: GPU trajectories are not bitwise reproducible, only their statistics are comparable.

- Registry digest (linux/amd64): `sha256:f0753ed09ec9b8f9ec05698449e24b2192512e8e18de39020c296bfa4c310332`
- CUDA runtime 12.90, compiler NVIDIA 12.9.86, CUDA driver reported by GROMACS 13.50 (the host's), GPU FFT cuFFT, precision mixed, compiled architectures 50;60;70;75;80;86;89;90;100;120;120-virtual
- Host: NVIDIA H100 80GB HBM3, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** SPC/TIP3P-type water box, 3 nm cube (spc216 solvated), amber99sb, PME, 2 fs, v-rescale 300 K.
- **CPU vs GPU:** One frame (same coordinates, `-rerun`): potential energy CPU -35292.12 and GPU -35292.07 kJ/mol (relative difference 1.7e-06); force RMS difference 2.04e-06 of the force RMS (1.01e+03 kJ/mol/nm).
- **CPU vs GPU:** Average potential over 5000 steps, 3 seeds each: CPU -34993 ± 14 kJ/mol, GPU -35027 ± 9 kJ/mol (standard errors); difference of means -33 kJ/mol.
- **CPU vs GPU:** GPU run-to-run: the same input run three times on the GPU ended with potential energies spread over 225 kJ/mol: GPU trajectories are not bitwise reproducible, only their statistics are comparable.

- Registry digest (linux/amd64): `sha256:f0753ed09ec9b8f9ec05698449e24b2192512e8e18de39020c296bfa4c310332`
- CUDA runtime 12.90, compiler NVIDIA 12.9.86, CUDA driver reported by GROMACS 13.50 (the host's), GPU FFT cuFFT, precision mixed, compiled architectures 50;60;70;75;80;86;89;90;100;120;120-virtual
- Host: NVIDIA B200, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** SPC/TIP3P-type water box, 3 nm cube (spc216 solvated), amber99sb, PME, 2 fs, v-rescale 300 K.
- **CPU vs GPU:** One frame (same coordinates, `-rerun`): potential energy CPU -35286.66 and GPU -35286.59 kJ/mol (relative difference 2.2e-06); force RMS difference 2.13e-06 of the force RMS (1.03e+03 kJ/mol/nm).
- **CPU vs GPU:** Average potential over 5000 steps, 3 seeds each: CPU -35076 ± 12 kJ/mol, GPU -35027 ± 24 kJ/mol (standard errors); difference of means 49 kJ/mol.
- **CPU vs GPU:** GPU run-to-run: the same input run three times on the GPU ended with potential energies spread over 162 kJ/mol: GPU trajectories are not bitwise reproducible, only their statistics are comparable.

### OpenFE 1.13.0 free-energy container image (CUDA 11.8)

`firesimulations/free-energy:1.13.0-cuda11.8-r1` · [manual](images/free-energy/manual.md)

- Registry digest (linux/amd64): `sha256:41d62c797c3272ad89d8da2a62cf11903193b4ca04529f2fc0c36f8912e182d0`
- OpenMM 8.2.0.dev-5377094, platforms Reference, CPU, CUDA, CUDA default precision single
- Host: Tesla T4, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** TIP3P water box, 1503 particles, PME, cutoff 0.9 nm; energy -1606.997 kJ/mol on the Reference platform.
- **CPU vs GPU:** Force RMS difference relative to Reference (RMS force 1.11e+04 kJ/mol/nm): CPU 6.44e-06, CUDA_single 6.97e-06, CUDA_mixed 6.97e-06, CUDA_double 5.08e-06.
- **CPU vs GPU:** Energy relative difference to Reference: CPU 3.0e-05, CUDA_single 5.2e-05, CUDA_mixed 5.1e-05, CUDA_double 2.8e-05.
- **CPU vs GPU:** CUDA mixed precision repeated on the same input: energy differs by 4.85e-05 kJ/mol, largest force component by 0.000175 kJ/mol/nm.

- Registry digest (linux/amd64): `sha256:41d62c797c3272ad89d8da2a62cf11903193b4ca04529f2fc0c36f8912e182d0`
- OpenMM 8.2.0.dev-5377094, platforms Reference, CPU, CUDA, CUDA default precision single
- Host: NVIDIA A100-SXM4-40GB, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** TIP3P water box, 1503 particles, PME, cutoff 0.9 nm; energy -1606.997 kJ/mol on the Reference platform.
- **CPU vs GPU:** Force RMS difference relative to Reference (RMS force 1.11e+04 kJ/mol/nm): CPU 6.44e-06, CUDA_single 6.97e-06, CUDA_mixed 6.97e-06, CUDA_double 5.08e-06.
- **CPU vs GPU:** Energy relative difference to Reference: CPU 3.0e-05, CUDA_single 5.4e-05, CUDA_mixed 5.1e-05, CUDA_double 2.8e-05.
- **CPU vs GPU:** CUDA mixed precision repeated on the same input: energy differs by 5.37e-05 kJ/mol, largest force component by 0.000183 kJ/mol/nm.

- Registry digest (linux/amd64): `sha256:41d62c797c3272ad89d8da2a62cf11903193b4ca04529f2fc0c36f8912e182d0`
- OpenMM 8.2.0.dev-5377094, platforms Reference, CPU, CUDA, CUDA default precision single
- Host: NVIDIA GeForce RTX 3060, driver 621.24 (local, 2026-12-04)
- **CPU vs GPU:** TIP3P water box, 1503 particles, PME, cutoff 0.9 nm; energy -1606.997 kJ/mol on the Reference platform.
- **CPU vs GPU:** Force RMS difference relative to Reference (RMS force 1.11e+04 kJ/mol/nm): CPU 6.43e-06, CUDA_single 6.97e-06, CUDA_mixed 6.97e-06, CUDA_double 5.08e-06.
- **CPU vs GPU:** Energy relative difference to Reference: CPU 3.0e-05, CUDA_single 5.2e-05, CUDA_mixed 5.1e-05, CUDA_double 2.8e-05.
- **CPU vs GPU:** CUDA mixed precision repeated on the same input: energy differs by 1.46e-06 kJ/mol, largest force component by 0.000259 kJ/mol/nm.

- Registry digest (linux/amd64): `sha256:41d62c797c3272ad89d8da2a62cf11903193b4ca04529f2fc0c36f8912e182d0`
- OpenMM 8.2.0.dev-5377094, platforms Reference, CPU, CUDA, CUDA default precision single
- Host: NVIDIA L4, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** TIP3P water box, 1503 particles, PME, cutoff 0.9 nm; energy -1606.997 kJ/mol on the Reference platform.
- **CPU vs GPU:** Force RMS difference relative to Reference (RMS force 1.11e+04 kJ/mol/nm): CPU 6.46e-06, CUDA_single 6.97e-06, CUDA_mixed 6.97e-06, CUDA_double 5.08e-06.
- **CPU vs GPU:** Energy relative difference to Reference: CPU 3.0e-05, CUDA_single 5.2e-05, CUDA_mixed 5.1e-05, CUDA_double 2.8e-05.
- **CPU vs GPU:** CUDA mixed precision repeated on the same input: energy differs by -3.1e-05 kJ/mol, largest force component by 0.000183 kJ/mol/nm.

- Registry digest (linux/amd64): `sha256:41d62c797c3272ad89d8da2a62cf11903193b4ca04529f2fc0c36f8912e182d0`
- OpenMM 8.2.0.dev-5377094, platforms Reference, CPU, CUDA, CUDA default precision single
- Host: NVIDIA H100 80GB HBM3, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** TIP3P water box, 1503 particles, PME, cutoff 0.9 nm; energy -1606.997 kJ/mol on the Reference platform.
- **CPU vs GPU:** Force RMS difference relative to Reference (RMS force 1.11e+04 kJ/mol/nm): CPU 6.45e-06, CUDA_single 6.97e-06, CUDA_mixed 6.97e-06, CUDA_double 5.08e-06.
- **CPU vs GPU:** Energy relative difference to Reference: CPU 3.0e-05, CUDA_single 5.0e-05, CUDA_mixed 5.1e-05, CUDA_double 2.8e-05.
- **CPU vs GPU:** CUDA mixed precision repeated on the same input: energy differs by 5.67e-06 kJ/mol, largest force component by 0.000168 kJ/mol/nm.

- Registry digest (linux/amd64): `sha256:41d62c797c3272ad89d8da2a62cf11903193b4ca04529f2fc0c36f8912e182d0`
- OpenMM 8.2.0.dev-5377094, platforms Reference, CPU, CUDA, CUDA default precision single
- Host: NVIDIA B200, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** TIP3P water box, 1503 particles, PME, cutoff 0.9 nm; energy -1606.997 kJ/mol on the Reference platform.
- **CPU vs GPU:** Force RMS difference relative to Reference (RMS force 1.11e+04 kJ/mol/nm): CPU 6.44e-06, CUDA_single 6.97e-06, CUDA_mixed 6.97e-06, CUDA_double 5.08e-06.
- **CPU vs GPU:** Energy relative difference to Reference: CPU 3.0e-05, CUDA_single 5.3e-05, CUDA_mixed 5.1e-05, CUDA_double 2.8e-05.
- **CPU vs GPU:** CUDA mixed precision repeated on the same input: energy differs by -3.78e-05 kJ/mol, largest force component by 0.000153 kJ/mol/nm.

### Machine-learning QSAR and ADMET container image (CUDA 12.8)

`firesimulations/ml-qsar:1.0-cuda12.8-r1` · [manual](images/ml-qsar/manual.md)

- Registry digest (linux/amd64): `sha256:e4f1d80dba4985e35b02800c6f31115022d6882f32f0379650f29b03558828d7`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Host: Tesla T4, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** ADMET-AI predictions for 10 molecules and 41 endpoints, CPU (cpu) vs GPU (cuda): maximum absolute difference 1.53e-05, mean 2.66e-07.

- Registry digest (linux/amd64): `sha256:e4f1d80dba4985e35b02800c6f31115022d6882f32f0379650f29b03558828d7`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Host: NVIDIA A100-SXM4-40GB, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** ADMET-AI predictions for 10 molecules and 41 endpoints, CPU (cpu) vs GPU (cuda): maximum absolute difference 3.05e-05, mean 4.29e-07.

- Registry digest (linux/amd64): `sha256:e4f1d80dba4985e35b02800c6f31115022d6882f32f0379650f29b03558828d7`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Host: NVIDIA GeForce RTX 3060, driver 621.24 (local, 2026-12-04)
- **CPU vs GPU:** ADMET-AI predictions for 10 molecules and 41 endpoints, CPU (cpu) vs GPU (cuda): maximum absolute difference 1.53e-05, mean 3.22e-07.

- Registry digest (linux/amd64): `sha256:e4f1d80dba4985e35b02800c6f31115022d6882f32f0379650f29b03558828d7`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Host: NVIDIA L4, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** ADMET-AI predictions for 10 molecules and 41 endpoints, CPU (cpu) vs GPU (cuda): maximum absolute difference 1.53e-05, mean 2.31e-07.

- Registry digest (linux/amd64): `sha256:e4f1d80dba4985e35b02800c6f31115022d6882f32f0379650f29b03558828d7`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Host: NVIDIA H100 80GB HBM3, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** ADMET-AI predictions for 10 molecules and 41 endpoints, CPU (cpu) vs GPU (cuda): maximum absolute difference 1.53e-05, mean 2.75e-07.

- Registry digest (linux/amd64): `sha256:e4f1d80dba4985e35b02800c6f31115022d6882f32f0379650f29b03558828d7`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Host: NVIDIA B200, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** ADMET-AI predictions for 10 molecules and 41 endpoints, CPU (cpu) vs GPU (cuda): maximum absolute difference 1.53e-05, mean 2.37e-07.

### ESM-2 protein language model container image (CUDA 12.8)

`firesimulations/esm:2-cuda12.8-r1` · [manual](images/esm/manual.md)

- Registry digest (linux/amd64): `sha256:cc5a8ec771a3fd01d78d73fe1e2f660276d51b96cc958d8de11186d13d4fea5d`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Host: Tesla T4, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** ESM-2 last-layer embeddings in float32 (TF32 off), 5 sequences, CPU vs GPU: esm2_t12_35M_UR50D: max absolute difference 3.34e-06 (embedding values up to 6.7), minimum cosine similarity per token 0.9999995; esm2_t33_650M_UR50D: max absolute difference 1.72e-05 (embedding values up to 9.3), minimum cosine similarity per token 0.9999996.

- Registry digest (linux/amd64): `sha256:cc5a8ec771a3fd01d78d73fe1e2f660276d51b96cc958d8de11186d13d4fea5d`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Host: NVIDIA A100-SXM4-40GB, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** ESM-2 last-layer embeddings in float32 (TF32 off), 5 sequences, CPU vs GPU: esm2_t12_35M_UR50D: max absolute difference 3.34e-06 (embedding values up to 6.7), minimum cosine similarity per token 0.9999996; esm2_t33_650M_UR50D: max absolute difference 1.43e-05 (embedding values up to 9.3), minimum cosine similarity per token 0.9999996.

- Registry digest (linux/amd64): `sha256:cc5a8ec771a3fd01d78d73fe1e2f660276d51b96cc958d8de11186d13d4fea5d`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Host: NVIDIA GeForce RTX 3060, driver 621.24 (local, 2026-12-04)
- **CPU vs GPU:** ESM-2 last-layer embeddings in float32 (TF32 off), 5 sequences, CPU vs GPU: esm2_t12_35M_UR50D: max absolute difference 3.34e-06 (embedding values up to 6.7), minimum cosine similarity per token 0.9999995; esm2_t33_650M_UR50D: max absolute difference 1.03e-05 (embedding values up to 9.3), minimum cosine similarity per token 0.9999997.

- Registry digest (linux/amd64): `sha256:cc5a8ec771a3fd01d78d73fe1e2f660276d51b96cc958d8de11186d13d4fea5d`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Host: NVIDIA L4, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** ESM-2 last-layer embeddings in float32 (TF32 off), 5 sequences, CPU vs GPU: esm2_t12_35M_UR50D: max absolute difference 3.81e-06 (embedding values up to 6.7), minimum cosine similarity per token 0.9999995; esm2_t33_650M_UR50D: max absolute difference 2.43e-05 (embedding values up to 9.3), minimum cosine similarity per token 0.9999996.

- Registry digest (linux/amd64): `sha256:cc5a8ec771a3fd01d78d73fe1e2f660276d51b96cc958d8de11186d13d4fea5d`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Host: NVIDIA H100 80GB HBM3, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** ESM-2 last-layer embeddings in float32 (TF32 off), 5 sequences, CPU vs GPU: esm2_t12_35M_UR50D: max absolute difference 4.77e-06 (embedding values up to 6.7), minimum cosine similarity per token 0.9999995; esm2_t33_650M_UR50D: max absolute difference 2.93e-05 (embedding values up to 9.3), minimum cosine similarity per token 0.9999996.

- Registry digest (linux/amd64): `sha256:cc5a8ec771a3fd01d78d73fe1e2f660276d51b96cc958d8de11186d13d4fea5d`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- Host: NVIDIA B200, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** ESM-2 last-layer embeddings in float32 (TF32 off), 5 sequences, CPU vs GPU: esm2_t12_35M_UR50D: max absolute difference 3.81e-06 (embedding values up to 6.7), minimum cosine similarity per token 0.9999995; esm2_t33_650M_UR50D: max absolute difference 3.29e-05 (embedding values up to 9.3), minimum cosine similarity per token 0.9999996.

### GNINA 1.3.3 docking container image (CUDA 12.8)

`firesimulations/gnina:1.3.3-cuda12.8-r1` · [manual](images/gnina/manual.md)

- Registry digest (linux/amd64): `sha256:38d09ba953346fa2e2f375723fe3e581aa9cc77091603b91b5172a560c616078`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- gnina v1.3.3 master:6fe1ce2 (CUDA 12.8 executable)
- Host: Tesla T4, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** PDB 3PTB, trypsin with benzamidine (public).
- **CPU vs GPU:** Scoring the crystal pose: CNN score GPU 0.963402 vs CPU 0.963401; CNN affinity GPU 3.66241 vs CPU 3.66241; minimised affinity GPU -5.80642 vs CPU -5.80642.
- **CPU vs GPU:** Docking with seed 1 (top 3 poses): minimised affinities GPU -6.20468 -6.20508 -5.75778 and CPU -6.20468 -6.20508 -5.75778; CNN scores GPU 0.9811676145 0.9811102748 0.9488848448 vs CPU 0.9811676145 0.9811102748 0.9488849044; two GPU runs with the same seed gave identical results.

- Registry digest (linux/amd64): `sha256:38d09ba953346fa2e2f375723fe3e581aa9cc77091603b91b5172a560c616078`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- gnina v1.3.3 master:6fe1ce2 (CUDA 12.8 executable)
- Host: NVIDIA A100-SXM4-40GB, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** PDB 3PTB, trypsin with benzamidine (public).
- **CPU vs GPU:** Scoring the crystal pose: CNN score GPU 0.963367 vs CPU 0.963402; CNN affinity GPU 3.66229 vs CPU 3.66241; minimised affinity GPU -5.80642 vs CPU -5.80642.
- **CPU vs GPU:** Docking with seed 1 (top 3 poses): minimised affinities GPU -6.20468 -6.20508 -5.75778 and CPU -6.20468 -6.20508 -5.75778; CNN scores GPU 0.9811326861 0.9810761213 0.9488064647 vs CPU 0.9811676145 0.9811102748 0.9488850236; two GPU runs with the same seed gave identical results.

- Registry digest (linux/amd64): `sha256:38d09ba953346fa2e2f375723fe3e581aa9cc77091603b91b5172a560c616078`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- gnina v1.3.3 master:6fe1ce2 (CUDA 12.8 executable)
- Host: NVIDIA GeForce RTX 3060, driver 621.24 (local, 2026-12-04)
- **CPU vs GPU:** PDB 3PTB, trypsin with benzamidine (public).
- **CPU vs GPU:** Scoring the crystal pose: CNN score GPU 0.963388 vs CPU 0.963402; CNN affinity GPU 3.66232 vs CPU 3.66241; minimised affinity GPU -5.80642 vs CPU -5.80642.
- **CPU vs GPU:** Docking with seed 1 (top 3 poses): minimised affinities GPU -6.20468 -6.20508 -5.75778 and CPU -6.20468 -6.20508 -5.75778; CNN scores GPU 0.9811563492 0.9810936451 0.9488507509 vs CPU 0.9811676145 0.9811102748 0.9488850236; two GPU runs with the same seed gave identical results.

- Registry digest (linux/amd64): `sha256:38d09ba953346fa2e2f375723fe3e581aa9cc77091603b91b5172a560c616078`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- gnina v1.3.3 master:6fe1ce2 (CUDA 12.8 executable)
- Host: NVIDIA L4, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** PDB 3PTB, trypsin with benzamidine (public).
- **CPU vs GPU:** Scoring the crystal pose: CNN score GPU 0.963388 vs CPU 0.963401; CNN affinity GPU 3.66228 vs CPU 3.66241; minimised affinity GPU -5.80642 vs CPU -5.80642.
- **CPU vs GPU:** Docking with seed 1 (top 3 poses): minimised affinities GPU -6.20468 -6.20508 -5.75778 and CPU -6.20468 -6.20508 -5.75778; CNN scores GPU 0.9811562300 0.9810935259 0.9488422275 vs CPU 0.9811676145 0.9811102748 0.9488849044; two GPU runs with the same seed gave identical results.

- Registry digest (linux/amd64): `sha256:38d09ba953346fa2e2f375723fe3e581aa9cc77091603b91b5172a560c616078`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- gnina v1.3.3 master:6fe1ce2 (CUDA 12.8 executable)
- Host: NVIDIA H100 80GB HBM3, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** PDB 3PTB, trypsin with benzamidine (public).
- **CPU vs GPU:** Scoring the crystal pose: CNN score GPU 0.963365 vs CPU 0.963402; CNN affinity GPU 3.66226 vs CPU 3.66241; minimised affinity GPU -5.80642 vs CPU -5.80642.
- **CPU vs GPU:** Docking with seed 1 (top 3 poses): minimised affinities GPU -6.20468 -6.20508 -5.75778 and CPU -6.20468 -6.20508 -5.75778; CNN scores GPU 0.9811336994 0.9810773730 0.9488184452 vs CPU 0.9811676145 0.9811102748 0.9488850236; two GPU runs with the same seed gave identical results.

- Registry digest (linux/amd64): `sha256:38d09ba953346fa2e2f375723fe3e581aa9cc77091603b91b5172a560c616078`
- PyTorch 2.8.0+cu128 (CUDA build 12.8, cuDNN 9.10.2), compiled architectures sm_70, sm_75, sm_80, sm_86, sm_90, sm_100, sm_120
- gnina v1.3.3 master:6fe1ce2 (CUDA 12.8 executable)
- Host: NVIDIA B200, driver 620.70.06 (modal, 2026-12-04)
- **CPU vs GPU:** PDB 3PTB, trypsin with benzamidine (public).
- **CPU vs GPU:** Scoring the crystal pose: CNN score GPU 0.963371 vs CPU 0.963402; CNN affinity GPU 3.66228 vs CPU 3.66241; minimised affinity GPU -5.80642 vs CPU -5.80642.
- **CPU vs GPU:** Docking with seed 1 (top 3 poses): minimised affinities GPU -6.20468 -6.20508 -5.75778 and CPU -6.20468 -6.20508 -5.75778; CNN scores GPU 0.9811340570 0.9810769558 0.9488047361 vs CPU 0.9811676145 0.9811102748 0.9488849044; two GPU runs with the same seed gave identical results.

## What is not covered

- GPU architectures and driver versions other than the tested hosts above.
- The minimum driver per CUDA version and operating system: it is defined by NVIDIA, see [CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/).
- Multi-GPU runs and long production simulations.

## Add your GPU

Results from other GPUs are welcome. On a machine with an NVIDIA GPU, Docker with GPU support, `git` and [`uv`](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/fly-lab/scientific-containers-docs
cd scientific-containers-docs
uv run --project pipeline scdoc gpu esm --provider community      # or gromacs-cuda, free-energy, ml-qsar, gnina
```

The command writes a JSON file under `catalog/gpu-validation/`. Open an issue in the repository and attach it; results are added with their provenance.
