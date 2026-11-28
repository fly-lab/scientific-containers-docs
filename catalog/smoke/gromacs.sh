#!/usr/bin/env bash
# Water-box smoke test for GROMACS images: build, preprocess and run 20 steps. Prints SMOKE-OK when the run produced a final structure.
set -eu
export OMP_NUM_THREADS=2
mkdir -p /tmp/smk && cd /tmp/smk
printf '#include "amber99sb.ff/forcefield.itp"\n#include "amber99sb.ff/tip3p.itp"\n\n[ system ]\nwater\n\n[ molecules ]\n' > topol.top
printf 'integrator = md\ndt = 0.001\nnsteps = 20\ncutoff-scheme = Verlet\ncoulombtype = PME\nrcoulomb = 1.0\nrvdw = 1.0\npbc = xyz\nconstraints = h-bonds\n' > s.mdp
gmx --version 2>&1 | grep -E 'GROMACS version|SIMD instructions|GPU support'
gmx solvate -cs spc216.gro -box 3 3 3 -o w.gro -p topol.top > solv.log 2>&1
gmx grompp -f s.mdp -c w.gro -p topol.top -o s.tpr -maxwarn 5 > grompp.log 2>&1
flags="-nb cpu -pme cpu"
if [ "${SMOKE_GPU:-0}" = 1 ] && command -v nvidia-smi > /dev/null && nvidia-smi -L > /dev/null 2>&1; then flags="-nb gpu -pme gpu"; fi
gmx mdrun -s s.tpr -deffnm s -ntmpi 1 -ntomp 2 $flags > mdrun.log 2>&1 || { tail -20 mdrun.log; exit 1; }
test -s s.gro
echo SMOKE-OK
