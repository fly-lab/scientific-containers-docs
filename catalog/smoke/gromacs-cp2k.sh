#!/usr/bin/env bash
set -eu
bash "$(dirname "$0")/gromacs.sh" | grep -v '^SMOKE-OK'
bash "$(dirname "$0")/cp2k.sh" | grep -v '^SMOKE-OK'
echo SMOKE-OK
