#!/usr/bin/env bash
# Numerical CPU-vs-GPU check of GROMACS (validate-gromacs.sh) while the GPU is shared with 3 other GROMACS runs under NVIDIA MPS. Prints one JSON document.
# Needs nvidia-cuda-mps-control (present on Modal GPU containers); without it the check runs unshared and says "mps": false.
set -u
MPS=false
if command -v nvidia-cuda-mps-control > /dev/null; then
  export CUDA_MPS_PIPE_DIRECTORY=/tmp/mps CUDA_MPS_LOG_DIRECTORY=/tmp/mpslog; mkdir -p /tmp/mps /tmp/mpslog
  nvidia-cuda-mps-control -d > /tmp/mpslog/start.txt 2>&1 && sleep 2 && pgrep -f nvidia-cuda-mps > /dev/null && MPS=true
fi
W=/tmp/bg_load; rm -rf "$W"; mkdir -p "$W"; cd "$W"
printf '#include "amber99sb.ff/forcefield.itp"\n#include "amber99sb.ff/tip3p.itp"\n\n[ system ]\nwater\n\n[ molecules ]\n' > topol.top
gmx solvate -cs spc216.gro -box 6 6 6 -o w.gro -p topol.top > /dev/null 2>&1
printf 'integrator = steep\nnsteps = 100\nemtol = 2000\ncutoff-scheme = Verlet\ncoulombtype = PME\nrcoulomb = 1.0\nrvdw = 1.0\npbc = xyz\nconstraints = h-bonds\n' > em.mdp
gmx grompp -f em.mdp -c w.gro -p topol.top -o em.tpr -maxwarn 5 > /dev/null 2>&1
gmx mdrun -s em.tpr -deffnm em -ntmpi 1 -ntomp 4 > /dev/null 2>&1
printf 'integrator = md\ndt = 0.002\nnsteps = 500000\ncutoff-scheme = Verlet\ncoulombtype = PME\nrcoulomb = 1.0\nrvdw = 1.0\npbc = xyz\nconstraints = h-bonds\ntcoupl = v-rescale\ntc-grps = System\ntau-t = 0.1\nref-t = 300\ngen-vel = yes\ngen-temp = 300\ngen-seed = 99\n' > bg.mdp
gmx grompp -f bg.mdp -c em.gro -p topol.top -o bg.tpr -maxwarn 5 > /dev/null 2>&1
PIDS=""
for i in 1 2 3; do
  mkdir -p r$i; cp bg.tpr r$i/
  ( cd r$i && gmx mdrun -s bg.tpr -deffnm run -ntmpi 1 -ntomp 1 -pin off -nb gpu -pme gpu -update gpu -noconfout > run.out 2>&1 ) > /dev/null 2>&1 &
  PIDS="$PIDS $!"
done
sleep 3
VAL=$(bash "$(dirname "$0")/validate-gromacs.sh" | tail -n 1)
for p in $PIDS; do kill "$p" 2>/dev/null; done
wait $PIDS 2>/dev/null
echo quit | nvidia-cuda-mps-control > /dev/null 2>&1
printf '{"kind":"gromacs_mps_validation","mps":%s,"background_runs":3,"validation":%s}\n' "$MPS" "$VAL"
