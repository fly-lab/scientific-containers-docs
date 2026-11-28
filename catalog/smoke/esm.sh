#!/usr/bin/env bash
# esm smoke test: needs an NVIDIA GPU. Loads both cached ESM-2 models offline and embeds one sequence.
set -eu
export HOME=/tmp NUMBA_CACHE_DIR=/tmp/numba MPLCONFIGDIR=/tmp/mpl XDG_CACHE_HOME=/tmp/.cache
f=/opt/tests/smoke.py; [ -f "$f" ] || f=/opt/esm_smoke.py
python "$f" | tee /tmp/esm.out
grep -q "embedding width 480 OK" /tmp/esm.out
echo SMOKE-OK
