#!/usr/bin/env bash
set -eu
gmx_MMPBSA --version 2>&1 | head -2
gmx --version 2>&1 | grep -E 'GROMACS version'
command -v tleap > /dev/null && echo "tleap present"
echo SMOKE-OK
