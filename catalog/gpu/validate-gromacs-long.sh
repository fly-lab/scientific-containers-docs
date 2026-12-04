#!/usr/bin/env bash
# Longer CPU vs GPU statistical comparison for GROMACS: 100 ps (50 000 steps of 2 fs) NVT water box, 5 seeds per side; mean potential energy
# after discarding the first 20 percent, standard error over seeds. Run inside the CUDA image with a GPU. Prints one JSON document.
set -eu
export OMP_NUM_THREADS=8
W=/tmp/vlong; rm -rf "$W"; mkdir -p "$W"; cd "$W"
printf '#include "amber99sb.ff/forcefield.itp"\n#include "amber99sb.ff/tip3p.itp"\n\n[ system ]\nwater\n\n[ molecules ]\n' > topol.top
gmx solvate -cs spc216.gro -box 3 3 3 -o w0.gro -p topol.top > /dev/null 2>&1
printf 'integrator = steep\nnsteps = 500\nemtol = 100\ncutoff-scheme = Verlet\ncoulombtype = PME\nrcoulomb = 1.0\nrvdw = 1.0\npbc = xyz\nconstraints = h-bonds\n' > em.mdp
gmx grompp -f em.mdp -c w0.gro -p topol.top -o em.tpr -maxwarn 5 > /dev/null 2>&1; gmx mdrun -deffnm em -ntmpi 1 -ntomp 8 -nb cpu -pme cpu > /dev/null 2>&1
mk() { printf 'integrator = md\ndt = 0.002\nnsteps = %s\ncutoff-scheme = Verlet\ncoulombtype = PME\nrcoulomb = 1.0\nrvdw = 1.0\npbc = xyz\nconstraints = h-bonds\ntcoupl = v-rescale\ntc-grps = System\ntau-t = 0.1\nref-t = 300\ngen-vel = yes\ngen-temp = 300\ngen-seed = %s\nnstenergy = 100\n' "$1" "$2" > "$3.mdp"; }
mk 2500 11 eq; gmx grompp -f eq.mdp -c em.gro -p topol.top -o eq.tpr -maxwarn 5 > /dev/null 2>&1; gmx mdrun -deffnm eq -ntmpi 1 -ntomp 8 -nb cpu -pme cpu > /dev/null 2>&1
avg() { printf 'Potential\n' | gmx energy -f "$1.edr" -o "$1.xvg" > /dev/null 2>&1; awk '!/^[#@]/ {v[++n]=$2} END {s=int(n*0.2)+1; for(i=s;i<=n;i++){t+=v[i]; c++}; printf "%.3f", t/c}' "$1.xvg"; }
CPU=""; GPU=""
for s in 201 202 203 204 205; do
  mk 50000 $s p$s; gmx grompp -f p$s.mdp -c eq.gro -p topol.top -o p$s.tpr -maxwarn 5 > /dev/null 2>&1
  gmx mdrun -deffnm c$s -s p$s.tpr -ntmpi 1 -ntomp 8 -nb cpu -pme cpu > /dev/null 2>&1; CPU="$CPU $(avg c$s)"
  gmx mdrun -deffnm g$s -s p$s.tpr -ntmpi 1 -ntomp 8 -nb gpu -pme gpu -update gpu > /dev/null 2>&1; GPU="$GPU $(avg g$s)"
done
awk -v c="$CPU" -v g="$GPU" 'BEGIN { n=split(c,C," "); m=split(g,G," ");
  for(i=1;i<=n;i++)cm+=C[i]; cm/=n; for(i=1;i<=n;i++)cs+=(C[i]-cm)^2; cs=sqrt(cs/(n-1))/sqrt(n);
  for(i=1;i<=m;i++)gm+=G[i]; gm/=m; for(i=1;i<=m;i++)gs+=(G[i]-gm)^2; gs=sqrt(gs/(m-1))/sqrt(m);
  d=gm-cm; se=sqrt(cs*cs+gs*gs);
  printf "{\"kind\":\"gromacs_long_cpu_vs_gpu\",\"system\":\"water box 3 nm (amber99sb TIP3P-type, PME, 2 fs, v-rescale 300 K)\",\"length_ps\":100,\"seeds\":%d,\"cpu_means\":\"%s\",\"gpu_means\":\"%s\",\"cpu_mean\":%.2f,\"cpu_sem\":%.2f,\"gpu_mean\":%.2f,\"gpu_sem\":%.2f,\"difference_of_means\":%.2f,\"combined_sem\":%.2f,\"difference_in_combined_sem\":%.2f}\n", n, c, g, cm, cs, gm, gs, d, se, (se>0?(d<0?-d:d)/se:0) }'
