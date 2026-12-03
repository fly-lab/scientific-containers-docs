#!/usr/bin/env bash
# Prints the CUDA-related lines of `gmx --version` as JSON (run inside a GROMACS CUDA image with a GPU).
set -eu
v=$(gmx --version 2>&1)
get() { printf '%s\n' "$v" | grep -m1 -E "^$1:" | sed -E "s/^$1:[[:space:]]*//"; }
printf '{"kind":"gromacs","gromacs_version":"%s","gpu_support":"%s","cuda_compiler":"%s","cuda_targets":"%s","cuda_driver":"%s","cuda_runtime":"%s","gpu_fft_library":"%s","precision":"%s"}\n' \
  "$(get 'GROMACS version')" "$(get 'GPU support')" "$(get 'CUDA compiler')" "$(get 'CUDA targets')" "$(get 'CUDA driver')" "$(get 'CUDA runtime')" "$(get 'GPU FFT library')" "$(get 'Precision')"
