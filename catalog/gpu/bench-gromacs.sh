#!/usr/bin/env bash
# Short GROMACS performance benchmark (ns/day), GPU image or CPU image. Prints one JSON document.
#   BENCH_MODE=gpu|cpu   BENCH_THREADS=8   QUICK=1 (tiny run for testing)   BENCH_SYSTEMS="S M L XL P"
# Systems: S/M/L/XL = cubic TIP3P-type water boxes of 3/6/10/15 nm (amber99sb), P = PDB 3PTB trypsin in water (amber99sb-ildn, NPT).
set -u
MODE=${BENCH_MODE:-gpu}; T=${BENCH_THREADS:-8}; QUICK=${QUICK:-0}
SYSTEMS=${BENCH_SYSTEMS:-S M L XL P}
export OMP_NUM_THREADS=$T
W=/tmp/bench; rm -rf "$W"; mkdir -p "$W"; cd "$W"
steps() { # system -> number of steps (GPU), fewer for the CPU image
  if [ "$QUICK" = 1 ]; then echo 2000; return; fi
  if [ "$MODE" = cpu ]; then echo 2000; return; fi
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
printf '{"kind":"gromacs_benchmark","mode":"%s","threads":%s,"quick":%s,"gromacs":"%s","gpu_lines":"%s","results":[' "$MODE" "$T" "$QUICK" "$(gmx --version 2>&1 | grep -m1 'GROMACS version' | sed -E 's/.*: *//')" "$(gmx --version 2>&1 | grep -E 'CUDA (driver|runtime)|GPU support' | sed -E 's/ +/ /g' | paste -sd';')"
for S in $SYSTEMS; do
  case $S in S) build_water S 3;; M) build_water M 6;; L) build_water L 10;; XL) build_water XL 15;; P) build_protein || continue;; esac
  N=$(steps $S); NA=$(natoms $S)
  BD="-bonded_gpu_"; [ "$S" != P ] && BD=""   # rigid water has no bonded interactions that could run on the GPU
  if [ "$MODE" = gpu ]; then VARIANTS="A:-nb_gpu_-pme_gpu_${BD}-update_gpu B:-nb_gpu_-pme_gpu C:-nb_gpu_-pme_gpu_${BD}-update_gpu_-nstlist_100"; else VARIANTS="cpu:-nb_cpu_-pme_cpu"; fi
  case $S in S|M|P) ;; *) [ "$MODE" = cpu ] && continue;; esac
  for V in $VARIANTS; do
    NAME=${V%%:*}; FLAGS=$(echo "${V#*:}" | tr '_' ' ')
    RUNS=""; MEMPEAK=0
    for r in 1 2 3; do
      ( cd $S; if [ "$MODE" = gpu ] && command -v nvidia-smi > /dev/null; then ( while true; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | head -1; sleep 1; done > mem.txt & echo $! > mem.pid ); fi
        gmx mdrun -s bench.tpr -deffnm run -ntmpi 1 -ntomp "$T" $FLAGS -nsteps "$N" -resethway -noconfout -notunepme > run.out 2>&1 || true
        [ -f mem.pid ] && kill "$(cat mem.pid)" 2>/dev/null; true ) > /dev/null 2>&1
      P=$(grep -m1 '^Performance:' "$S/run.log" 2>/dev/null | awk '{print $2}')
      [ -n "${P:-}" ] && RUNS="$RUNS $P"
      if [ -f "$S/mem.txt" ]; then M=$(sort -n "$S/mem.txt" | tail -1); [ -n "$M" ] && [ "$M" -gt "$MEMPEAK" ] && MEMPEAK=$M; fi
    done
    [ $FIRST = 1 ] && FIRST=0 || printf ','
    echo "$RUNS" | awk -v s="$S" -v a="$NA" -v v="$NAME" -v n="$N" -v mem="$MEMPEAK" -v fl="$FLAGS" 'BEGIN{printf "{\"system\":\"%s\",\"atoms\":%s,\"variant\":\"%s\",\"flags\":\"%s\",\"steps\":%s,\"gpu_memory_peak_mib\":%s,",s,a,v,fl,n,mem} {m=NF; for(i=1;i<=m;i++){x[i]=$i}; for(i=1;i<=m;i++)for(j=i+1;j<=m;j++)if(x[j]<x[i]){t=x[i];x[i]=x[j];x[j]=t}; med=(m==0)?0:((m%2)?x[(m+1)/2]:(x[m/2]+x[m/2+1])/2); lo=(m?x[1]:0); hi=(m?x[m]:0); sp=(med>0)?100*(hi-lo)/med:0; printf "\"ns_per_day_runs\":["; for(i=1;i<=NF;i++){printf "%s%s",(i>1?",":""),$i}; printf "],\"ns_per_day_median\":%.2f,\"min\":%.2f,\"max\":%.2f,\"spread_percent\":%.1f}", med, lo, hi, sp}'
  done
done
printf ']}\n'
