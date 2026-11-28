#!/usr/bin/env bash
set -eu
bash "$(dirname "$0")/gromacs.sh" | grep -v '^SMOKE-OK'
python -c "import gmxapi, sys; print('gmxapi', gmxapi.__version__)"
echo SMOKE-OK
