#!/usr/bin/env bash
# cadd-prep smoke test (all variants): tool inventory and one real AmberTools call.
set -eu
cadd versions | python -c "import json,sys; d=json.load(sys.stdin); assert d['packages']['ambertools']=='26.0', d['packages']; print('ambertools', d['packages']['ambertools'], 'rdkit', d['packages']['rdkit'])"
antechamber -h 2>&1 | head -3
tleap -h 2>&1 | head -2
if [ -x /opt/cadd/bin/vina-carb ]; then /opt/cadd/bin/vina-carb --version 2>&1 | head -2; fi
if [ -x /opt/cadd/bin/prepare_receptor ]; then echo "adfr prepare_receptor present"; fi
echo SMOKE-OK
