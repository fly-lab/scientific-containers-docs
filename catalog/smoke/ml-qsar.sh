#!/usr/bin/env bash
# ml-qsar smoke test: needs an NVIDIA GPU (the image's own test asserts CUDA).
set -eu
export HOME=/tmp NUMBA_CACHE_DIR=/tmp/numba MPLCONFIGDIR=/tmp/mpl XDG_CACHE_HOME=/tmp/.cache
f=/opt/tests/smoke.py; [ -f "$f" ] || f=/opt/lablab/smoke.py
OMP_NUM_THREADS=2 python "$f" | tee /tmp/ml.out
grep -q "Local ADMET smoke passed" /tmp/ml.out
echo SMOKE-OK
