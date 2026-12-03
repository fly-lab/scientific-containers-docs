#!/usr/bin/env bash
# CPU vs GPU comparison for GROMACS (run inside the CUDA image with a GPU): forces and energy of one frame, average potential energy of
# short NPT-free (NVT) runs with 3 seeds on CPU and GPU, and GPU run-to-run spread. Prints one JSON document.
set -eu
export OMP_NUM_THREADS=4
W=/tmp/val; rm -rf "$W"; mkdir -p "$W"; cd "$W"
printf '#include "amber99sb.ff/forcefield.itp"\n#include "amber99sb.ff/tip3p.itp"\n\n[ system ]\nwater\n\n[ molecules ]\n' > topol.top
gmx solvate -cs spc216.gro -box 3 3 3 -o w0.gro -p topol.top > /dev/null 2>&1
mk() { # name nsteps seed
cat > "$1.mdp" <<MDP
integrator = ${4:-md}
dt = 0.002
nsteps = $2
cutoff-scheme = Verlet
coulombtype = PME
rcoulomb = 1.0
rvdw = 1.0
pbc = xyz
constraints = h-bonds
tcoupl = v-rescale
tc-grps = System
tau-t = 0.1
ref-t = 300
gen-vel = yes
gen-temp = 300
gen-seed = $3
nstenergy = 20
nstfout = 1
nstcalcenergy = 1
MDP
}
# minimisation then equilibration shared by all runs
cat > em.mdp <<MDP
integrator = steep
nsteps = 500
emtol = 100
cutoff-scheme = Verlet
coulombtype = PME
rcoulomb = 1.0
rvdw = 1.0
pbc = xyz
constraints = h-bonds
MDP
gmx grompp -f em.mdp -c w0.gro -p topol.top -o em.tpr -maxwarn 5 > /dev/null 2>&1; gmx mdrun -deffnm em -ntmpi 1 -ntomp 4 -nb cpu -pme cpu > /dev/null 2>&1
mk eq 2500 11; gmx grompp -f eq.mdp -c em.gro -p topol.top -o eq.tpr -maxwarn 5 > /dev/null 2>&1; gmx mdrun -deffnm eq -ntmpi 1 -ntomp 4 -nb cpu -pme cpu > /dev/null 2>&1
# one frame: forces and potential energy, CPU vs GPU (rerun of the same coordinates)
mk rr 0 1; sed -i 's/^nsteps.*/nsteps = 0/' rr.mdp
gmx grompp -f rr.mdp -c eq.gro -p topol.top -o rr.tpr -maxwarn 5 > /dev/null 2>&1
gmx mdrun -s rr.tpr -rerun eq.gro -deffnm rr_cpu -ntmpi 1 -ntomp 4 -nb cpu -pme cpu > /dev/null 2>&1
gmx mdrun -s rr.tpr -rerun eq.gro -deffnm rr_gpu -ntmpi 1 -ntomp 4 -nb gpu -pme gpu > /dev/null 2>&1
dumpf() { gmx dump -f "$1.trr" 2>/dev/null | awk '/ f\[ *[0-9]+\]=\{/ {gsub(/[{},]/," "); n=split($0,a," "); print a[n-2], a[n-1], a[n]}'; }
dumpf rr_cpu > f_cpu.txt; dumpf rr_gpu > f_gpu.txt
pe() { printf 'Potential\n' | gmx energy -f "$1.edr" -o "$1_pot.xvg" > /dev/null 2>&1; awk '!/^[#@]/ {print $2; exit}' "$1_pot.xvg"; }
E_CPU=$(pe rr_cpu); E_GPU=$(pe rr_gpu)
FORCE_STATS=$(paste f_cpu.txt f_gpu.txt | awk '{for(i=1;i<=3;i++){d=$i-$(i+3); s+=d*d; r+=$i*$i; if(d<0)d=-d; if(d>m)m=d}} END {printf "%.6e %.6e %.6e", sqrt(s/NR), sqrt(r/NR), m}')
# production: 3 seeds on CPU and GPU, average potential energy after discarding the first 20 percent of frames
prod() { # label nbflags seed
  mk "p_$1_$3" 5000 "$3"; gmx grompp -f "p_$1_$3.mdp" -c eq.gro -p topol.top -o "p_$1_$3.tpr" -maxwarn 5 > /dev/null 2>&1
  gmx mdrun -deffnm "p_$1_$3" -ntmpi 1 -ntomp 4 $2 > /dev/null 2>&1
  printf 'Potential\n' | gmx energy -f "p_$1_$3.edr" -o "p_$1_$3.xvg" > /dev/null 2>&1
  awk '!/^[#@]/ {v[++n]=$2} END {s=int(n*0.2)+1; for(i=s;i<=n;i++){t+=v[i]; c++}; printf "%.4f", t/c}' "p_$1_$3.xvg"
}
CPU_AVG=""; GPU_AVG=""
for s in 101 102 103; do CPU_AVG="$CPU_AVG $(prod cpu '-nb cpu -pme cpu' $s)"; GPU_AVG="$GPU_AVG $(prod gpu '-nb gpu -pme gpu -update gpu' $s)"; done
# GPU run-to-run: same tpr three times, final potential energy
mk rep 2000 7; gmx grompp -f rep.mdp -c eq.gro -p topol.top -o rep.tpr -maxwarn 5 > /dev/null 2>&1
REP=""; for i in 1 2 3; do gmx mdrun -s rep.tpr -deffnm "rep$i" -ntmpi 1 -ntomp 4 -nb gpu -pme gpu -update gpu > /dev/null 2>&1; printf 'Potential\n' | gmx energy -f "rep$i.edr" -o "rep$i.xvg" > /dev/null 2>&1; REP="$REP $(awk '!/^[#@]/ {v=$2} END {printf "%.4f", v}' rep$i.xvg)"; done
python3 -c 1 2>/dev/null || true
awk -v ec="$E_CPU" -v eg="$E_GPU" -v fs="$FORCE_STATS" -v ca="$CPU_AVG" -v ga="$GPU_AVG" -v rp="$REP" 'BEGIN {
  split(fs, F, " "); n=split(ca, C, " "); m=split(ga, G, " "); r=split(rp, R, " ");
  for(i=1;i<=n;i++){cm+=C[i]}; cm/=n; for(i=1;i<=n;i++){cs+=(C[i]-cm)^2}; cs=sqrt(cs/(n-1))/sqrt(n)
  for(i=1;i<=m;i++){gm+=G[i]}; gm/=m; for(i=1;i<=m;i++){gs+=(G[i]-gm)^2}; gs=sqrt(gs/(m-1))/sqrt(m)
  rmin=R[1]; rmax=R[1]; for(i=1;i<=r;i++){if(R[i]<rmin)rmin=R[i]; if(R[i]>rmax)rmax=R[i]}
  printf "{\"kind\":\"gromacs_cpu_vs_gpu\",\"system\":\"SPC/TIP3P-type water box, 3 nm cube (spc216 solvated), amber99sb, PME, 2 fs, v-rescale 300 K\",\"single_frame\":{\"potential_cpu_kj_mol\":%s,\"potential_gpu_kj_mol\":%s,\"potential_rel_diff\":%.3e,\"force_rms_diff\":%s,\"force_rms\":%s,\"force_rms_diff_rel\":%.3e,\"force_max_abs_diff\":%s},\"average_potential_5000_steps_3_seeds\":{\"cpu_values\":\"%s\",\"gpu_values\":\"%s\",\"cpu_mean\":%.2f,\"cpu_sem\":%.2f,\"gpu_mean\":%.2f,\"gpu_sem\":%.2f,\"difference_of_means\":%.2f},\"gpu_repeat_same_tpr_final_potential\":{\"values\":\"%s\",\"spread\":%.4f}}\n", ec, eg, (ec>eg?ec-eg:eg-ec)/(ec<0?-ec:ec), F[1], F[2], F[1]/F[2], F[3], ca, ga, cm, cs, gm, gs, gm-cm, rp, rmax-rmin }'
