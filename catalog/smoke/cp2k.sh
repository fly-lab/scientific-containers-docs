#!/usr/bin/env bash
# CP2K smoke test: H2 molecule, PBE/SZV energy. Prints SMOKE-OK when an energy was computed.
set -eu
mkdir -p /tmp/smk && cd /tmp/smk
cat > h2.inp <<'INP'
&GLOBAL
  PROJECT h2
  RUN_TYPE ENERGY
&END GLOBAL
&FORCE_EVAL
  METHOD Quickstep
  &DFT
    BASIS_SET_FILE_NAME BASIS_MOLOPT
    POTENTIAL_FILE_NAME GTH_POTENTIALS
    &QS
      EPS_DEFAULT 1.0E-10
    &END QS
    &SCF
      EPS_SCF 1.0E-6
      MAX_SCF 30
    &END SCF
    &XC
      &XC_FUNCTIONAL PBE
      &END XC_FUNCTIONAL
    &END XC
  &END DFT
  &SUBSYS
    &CELL
      ABC 6.0 6.0 6.0
    &END CELL
    &COORD
      H 0.0 0.0 0.0
      H 0.0 0.0 0.74
    &END COORD
    &KIND H
      BASIS_SET SZV-MOLOPT-GTH
      POTENTIAL GTH-PBE-q1
    &END KIND
  &END SUBSYS
&END FORCE_EVAL
INP
cp2k.psmp --version 2>&1 | head -3 || true
OMP_NUM_THREADS=1 cp2k.psmp -i h2.inp -o h2.out > run.log 2>&1 || { tail -20 run.log; tail -20 h2.out; exit 1; }
grep -E "ENERGY\| Total FORCE_EVAL" h2.out
echo SMOKE-OK
