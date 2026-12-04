#!/usr/bin/env bash
# Several independent GROMACS runs at the same time on ONE GPU (GPU image only). Prints one JSON document.
#   BENCH_MULTIDIR=1 (one MPI job with gmx_mpi -multidir instead of separate processes)   BENCH_MPS=1 (try NVIDIA MPS)   BENCH_THREADS=2 (OpenMP threads per run)   BENCH_CONCURRENT="1 2 4 8"   BENCH_SYSTEMS="S M L P"   BENCH_REPEATS=2   QUICK=1
# The systems and mdrun flags are those of bench-gromacs.sh variant A (everything on the GPU); each process has its own directory and no CPU pinning.
set -u
MODE=gpu; T=${BENCH_THREADS:-2}; QUICK=${QUICK:-0}
SYSTEMS=${BENCH_SYSTEMS:-S M L XL P}; CONC=${BENCH_CONCURRENT:-1 2 4 8}; REPEATS=${BENCH_REPEATS:-3}
export OMP_NUM_THREADS=$T
W=/tmp/benchpar; rm -rf "$W"; mkdir -p "$W"; cd "$W"
MPS=false
if [ "${BENCH_MPS:-0}" = 1 ] && command -v nvidia-cuda-mps-control > /dev/null; then
  export CUDA_MPS_PIPE_DIRECTORY=/tmp/mps CUDA_MPS_LOG_DIRECTORY=/tmp/mpslog; mkdir -p /tmp/mps /tmp/mpslog
  nvidia-cuda-mps-control -d > /tmp/mpslog/start.txt 2>&1 && sleep 2 && pgrep -f nvidia-cuda-mps > /dev/null && MPS=true
fi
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
printf '{"kind":"gromacs_parallel","multidir":%s,"mps":%s,"threads_per_run":%s,"repeats":%s,"quick":%s,"gromacs":"%s","gpu_lines":"%s","results":[' "$([ "${BENCH_MULTIDIR:-0}" = 1 ] && echo true || echo false)" "$MPS" "$T" "$REPEATS" "$QUICK" "$(gmx --version 2>&1 | grep -m1 'GROMACS version' | sed -E 's/.*: *//')" "$(gmx --version 2>&1 | grep -E 'CUDA (driver|runtime)|GPU support' | sed -E 's/ +/ /g' | paste -sd';')"
for S in $SYSTEMS; do
  case $S in S) build_water S 3;; M) build_water M 6;; L) build_water L 10;; XL) build_water XL 15;; P) build_protein || continue;; esac
  N=$(steps $S); NA=$(natoms $S)
  BD="-bonded gpu"; [ "$S" != P ] && BD=""
  FLAGS="-nb gpu -pme gpu $BD -update gpu"
  for C in $CONC; do
    AGG=""; MEAN=""; OK=1; MINS=""; MAXS=""
    for r in $(seq 1 "$REPEATS"); do
      pids=""; DIRS=""
      for i in $(seq 1 "$C"); do mkdir -p "$S/c$i"; cp "$S/bench.tpr" "$S/c$i/"; rm -f "$S/c$i/run.log"; DIRS="$DIRS c$i"; done
      if [ "${BENCH_MULTIDIR:-0}" = 1 ]; then
        ( cd "$S" && mpirun --allow-run-as-root --oversubscribe -np "$C" -x OMP_NUM_THREADS gmx_mpi mdrun -multidir $DIRS -s bench.tpr -deffnm run -ntomp "$T" -pin off -gpu_id 0 $FLAGS -nsteps "$N" -resethway -noconfout -notunepme > multi.out 2>&1 )
      else
        for i in $(seq 1 "$C"); do
          ( cd "$S/c$i" && gmx mdrun -s bench.tpr -deffnm run -ntmpi 1 -ntomp "$T" -pin off $FLAGS -nsteps "$N" -resethway -noconfout -notunepme > run.out 2>&1 ) &
          pids="$pids $!"
        done
        wait $pids
      fi
      SUM=0; CNT=0; PMIN=""; PMAX=""
      for i in $(seq 1 "$C"); do
        P=$(grep -m1 '^Performance:' "$S/c$i/run.log" 2>/dev/null | awk '{print $2}')
        if [ -n "${P:-}" ]; then SUM=$(awk -v a="$SUM" -v b="$P" 'BEGIN{print a+b}'); CNT=$((CNT+1)); PMIN=$(awk -v a="$PMIN" -v b="$P" 'BEGIN{print (a==""||b<a)?b:a}'); PMAX=$(awk -v a="$PMAX" -v b="$P" 'BEGIN{print (a==""||b>a)?b:a}'); else OK=0; fi
      done
      MINS="${MINS:-} ${PMIN:-0}"; MAXS="${MAXS:-} ${PMAX:-0}"; AGG="$AGG $SUM"; MEAN="$MEAN $(awk -v s="$SUM" -v c="$C" 'BEGIN{print s/c}')"
    done
    [ $FIRST = 1 ] && FIRST=0 || printf ','
    printf '{"system":"%s","atoms":%s,"concurrent":%s,"steps":%s,"all_runs_finished":%s,' "$S" "$NA" "$C" "$N" "$([ $OK = 1 ] && echo true || echo false)"
    echo "$AGG|$MEAN|$MINS|$MAXS" | awk -F'|' '{n=split($1,a," "); split($2,b," "); split($3,lo," "); split($4,hi," "); ma=0; mb=0; mlo=1e12; mhi=0; for(i=1;i<=n;i++){ma+=a[i]; mb+=b[i]; if(lo[i]<mlo)mlo=lo[i]; if(hi[i]>mhi)mhi=hi[i]}; printf "\"aggregate_ns_per_day_repeats\":["; for(i=1;i<=n;i++)printf "%s%s",(i>1?",":""),a[i]; printf "],\"aggregate_ns_per_day\":%.2f,\"per_run_ns_per_day\":%.2f,\"slowest_run_ns_per_day\":%.2f,\"fastest_run_ns_per_day\":%.2f}", ma/n, mb/n, mlo, mhi}'
  done
done
printf ']}\n'
