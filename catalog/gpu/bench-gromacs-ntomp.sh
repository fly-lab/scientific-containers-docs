#!/usr/bin/env bash
# OpenMP thread-count sweep of a single GPU-resident GROMACS run (GPU image only). Prints one JSON document.
#   BENCH_NTOMP="1 2 4 8 16"   BENCH_SYSTEMS="P XL"   BENCH_PIN="off on"   QUICK=1
# Same systems and mdrun flags as bench-gromacs.sh variant A; the sweep isolates the CPU-thread dependence of a GPU-resident run, with and without pinning.
set -u
MODE=gpu; T=8; QUICK=${QUICK:-0}
SYSTEMS=${BENCH_SYSTEMS:-P XL}; NTOMP=${BENCH_NTOMP:-1 2 4 8 16}; PINS=${BENCH_PIN:-off on}
W=/tmp/benchntomp; rm -rf "$W"; mkdir -p "$W"; cd "$W"
steps() {
  if [ "$QUICK" = 1 ]; then echo 2000; return; fi
  case $1 in S) echo 20000;; M) echo 10000;; L) echo 5000;; XL) echo 2000;; P) echo 10000;; esac
}
mdp() { # name coupling
cat > "$1.mdp" <<MDP
integrator = md
dt = 0.002
nsteps = 1000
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
$( [ "$2" = npt ] && printf 'pcoupl = C-rescale\npcoupltype = isotropic\ntau-p = 2.0\nref-p = 1.0\ncompressibility = 4.5e-5\n' )
gen-vel = yes
gen-temp = 300
gen-seed = 42
nstcalcenergy = 100
nstenergy = 1000
nstlog = 1000
MDP
}
cat > em.mdp <<MDP
integrator = steep
nsteps = 100
emtol = 2000
cutoff-scheme = Verlet
coulombtype = PME
rcoulomb = 1.0
rvdw = 1.0
pbc = xyz
constraints = h-bonds
MDP
build_water() { # name boxnm
  mkdir -p "$1"; cd "$1"
  printf '#include "amber99sb.ff/forcefield.itp"\n#include "amber99sb.ff/tip3p.itp"\n\n[ system ]\nwater\n\n[ molecules ]\n' > topol.top
  gmx solvate -cs spc216.gro -box "$2" "$2" "$2" -o w.gro -p topol.top > solv.log 2>&1
  gmx grompp -f ../em.mdp -c w.gro -p topol.top -o em.tpr -maxwarn 5 > g1.log 2>&1
  gmx mdrun -s em.tpr -deffnm em -ntmpi 1 -ntomp "$T" > em.log 2>&1
  mdp bench nvt
  gmx grompp -f bench.mdp -c em.gro -p topol.top -o bench.tpr -maxwarn 5 > g2.log 2>&1
  cd ..
}
build_protein() {
  mkdir -p P; cd P
  grep -E '^ATOM' /v/data/3ptb.pdb > prot.pdb; echo END >> prot.pdb
  gmx pdb2gmx -f prot.pdb -o p.gro -p topol.top -ff amber99sb-ildn -water tip3p -ignh > pdb2gmx.log 2>&1 || { tail -5 pdb2gmx.log >&2; cd ..; return 1; }
  gmx editconf -f p.gro -o b.gro -c -d 1.0 -bt cubic > edit.log 2>&1
  gmx solvate -cp b.gro -cs spc216.gro -o s.gro -p topol.top > solv.log 2>&1
  printf 'integrator = steep\nnsteps = 10\ncutoff-scheme = Verlet\ncoulombtype = PME\nrcoulomb = 1.0\nrvdw = 1.0\npbc = xyz\n' > ions.mdp
  gmx grompp -f ions.mdp -c s.gro -p topol.top -o ions.tpr -maxwarn 5 > g0.log 2>&1
  printf 'SOL\n' | gmx genion -s ions.tpr -o si.gro -p topol.top -pname NA -nname CL -neutral > genion.log 2>&1
  gmx grompp -f ../em.mdp -c si.gro -p topol.top -o em.tpr -maxwarn 5 > g1.log 2>&1
  gmx mdrun -s em.tpr -deffnm em -ntmpi 1 -ntomp "$T" > em.log 2>&1
  mdp bench npt
  gmx grompp -f bench.mdp -c em.gro -p topol.top -o bench.tpr -maxwarn 5 > g2.log 2>&1
  cd ..
}
natoms() { head -2 "$1/em.gro" | tail -1 | tr -d ' '; }
FIRST=1
printf '{"kind":"gromacs_ntomp_sweep","gromacs":"%s","gpu_lines":"%s","results":[' "$(gmx --version 2>&1 | grep -m1 'GROMACS version' | sed -E 's/.*: *//')" "$(gmx --version 2>&1 | grep -E 'CUDA (driver|runtime)|GPU support' | sed -E 's/ +/ /g' | paste -sd';')"
for S in $SYSTEMS; do
  export OMP_NUM_THREADS=$T   # GROMACS refuses OMP_NUM_THREADS that differs from -ntomp
  case $S in S) build_water S 3;; M) build_water M 6;; L) build_water L 10;; XL) build_water XL 15;; P) build_protein || continue;; esac
  N=$(steps $S); NA=$(natoms $S)
  BD="-bonded gpu"; [ "$S" != P ] && BD=""
  for TH in $NTOMP; do
    for PIN in $PINS; do
      RUNS=""
      for r in 1 2 3; do
        export OMP_NUM_THREADS=$TH
        ( cd $S && rm -f run.log && gmx mdrun -s bench.tpr -deffnm run -ntmpi 1 -ntomp "$TH" -pin "$PIN" -nb gpu -pme gpu $BD -update gpu -nsteps "$N" -resethway -noconfout -notunepme > run.out 2>&1 ) > /dev/null 2>&1
        P=$(grep -m1 '^Performance:' "$S/run.log" 2>/dev/null | awk '{print $2}')
        [ -n "${P:-}" ] && RUNS="$RUNS $P"
      done
      [ $FIRST = 1 ] && FIRST=0 || printf ','
      echo "$RUNS" | awk -v s="$S" -v a="$NA" -v t="$TH" -v pin="$PIN" -v n="$N" '{m=NF; for(i=1;i<=m;i++)x[i]=$i; for(i=1;i<=m;i++)for(j=i+1;j<=m;j++)if(x[j]<x[i]){tmp=x[i];x[i]=x[j];x[j]=tmp}; med=(m==0)?0:((m%2)?x[(m+1)/2]:(x[m/2]+x[m/2+1])/2); lo=(m?x[1]:0); hi=(m?x[m]:0); sp=(med>0)?100*(hi-lo)/med:0; printf "{\"system\":\"%s\",\"atoms\":%s,\"threads\":%s,\"pin\":\"%s\",\"steps\":%s,\"ns_per_day_runs\":[",s,a,t,pin,n; for(i=1;i<=NF;i++)printf "%s%s",(i>1?",":""),$i; printf "],\"ns_per_day_median\":%.2f,\"min\":%.2f,\"max\":%.2f,\"spread_percent\":%.1f}", med, lo, hi, sp}'
    done
  done
done
printf ']}\n'
