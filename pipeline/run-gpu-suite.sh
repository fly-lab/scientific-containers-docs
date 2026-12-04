#!/usr/bin/env bash
# Extended GROMACS GPU measurement suite on Modal (costs money). Usage:
#   pipeline/run-gpu-suite.sh list                      show the tracks and their estimated cost
#   pipeline/run-gpu-suite.sh <track>... --yes          run tracks in parallel (each track = one or more `scdoc` commands)
#   pipeline/run-gpu-suite.sh verify                    coverage table of the result files (no cost)
# Tracks: val-long-a100  ntomp  mps-a100-t4  mps-validate  l40s  a10g  (or: tier1 = the first four, tier2 = l40s a10g, all)
# Estimated costs are upper bounds (list prices x 1.4 safety, from earlier runs); check the real balance on the Modal billing page first.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$ROOT" || exit 1
LOG="$ROOT/state/logs"; mkdir -p "$LOG"
SC="uv run --project pipeline scdoc"
declare -A EST=( [val-long-a100]="0.3" [ntomp]="0.7" [mps-a100-t4]="1.5" [mps-validate]="0.3" [l40s]="3.3" [a10g]="2.0" )
declare -A DESC=(
  [val-long-a100]="100 ps CPU-vs-GPU validation on A100-40GB (writes the base result too if Modal gives another A100 card)"
  [ntomp]="OpenMP thread sweep 1,2,4,8,16 (pin off/on) on L4 and B200, systems P and XL"
  [mps-a100-t4]="simultaneous runs with NVIDIA MPS (1,2,3,4,6,8) on A100-40GB and T4"
  [mps-validate]="CPU-vs-GPU numerical check while sharing the GPU under MPS on L4 and H100"
  [l40s]="L40S: validation, 100 ps validation, single-run benchmark, simultaneous runs without and with MPS"
  [a10g]="A10G: same as l40s" )
track_cmds() {
  case "$1" in
    val-long-a100) echo "$SC gpu gromacs-cuda --provider modal --modal-gpu A100-40GB --extra --budget-usd 3" ;;
    ntomp) echo "$SC gpu-bench --modal L4 --ntomp-sweep --budget-usd 2"; echo "$SC gpu-bench --modal B200 --ntomp-sweep --budget-usd 4" ;;
    mps-a100-t4) echo "$SC gpu-bench --modal A100-40GB --parallel --mps --concurrent '1 2 3 4 6 8' --budget-usd 3.5"; echo "$SC gpu-bench --modal T4 --parallel --mps --concurrent '1 2 3 4 6 8' --budget-usd 2" ;;
    mps-validate) echo "$SC gpu-bench --modal L4 --mps-validate --budget-usd 2"; echo "$SC gpu-bench --modal H100 --mps-validate --budget-usd 3" ;;
    l40s|a10g)
      G=$(echo "$1" | tr a-z A-Z)
      echo "$SC gpu gromacs-cuda --provider modal --modal-gpu $G --budget-usd 3"
      echo "$SC gpu gromacs-cuda --provider modal --modal-gpu $G --extra --budget-usd 3"
      echo "$SC gpu-bench --modal $G --budget-usd 3"
      echo "$SC gpu-bench --modal $G --parallel --concurrent '1 2 3 4 6 8' --budget-usd 4"
      echo "$SC gpu-bench --modal $G --parallel --mps --concurrent '1 2 3 4 6 8' --budget-usd 4" ;;
  esac
}
CMD="${1:-list}"; shift || true
case "$CMD" in
  list|"")
    total=0; for t in val-long-a100 ntomp mps-a100-t4 mps-validate l40s a10g; do printf '%-14s ~%4s USD  %s\n' "$t" "${EST[$t]}" "${DESC[$t]}"; total=$(awk -v a=$total -v b=${EST[$t]} 'BEGIN{print a+b}'); done
    echo "all tracks: ~$total USD (upper bound)"; exit 0 ;;
  verify) $SC gpu-verify --expect L40S A10G; exit $? ;;
esac
YES=0; TRACKS=()
for a in "$CMD" "$@"; do
  case "$a" in
    --yes) YES=1 ;;
    tier1) TRACKS+=(val-long-a100 ntomp mps-a100-t4 mps-validate) ;;
    tier2) TRACKS+=(l40s a10g) ;;
    all) TRACKS+=(val-long-a100 ntomp mps-a100-t4 mps-validate l40s a10g) ;;
    *) [ -n "${EST[$a]:-}" ] && TRACKS+=("$a") || { echo "unknown track: $a"; exit 2; } ;;
  esac
done
est=0; for t in "${TRACKS[@]}"; do est=$(awk -v a=$est -v b=${EST[$t]} 'BEGIN{print a+b}'); done
echo "tracks: ${TRACKS[*]}  estimated cost ~$est USD (upper bound)"
[ $YES = 1 ] || { echo "Nothing started. Add --yes to run (this spends Modal credit)."; exit 0; }
PIDS=(); NAMES=()
for t in "${TRACKS[@]}"; do
  ( while read -r c; do echo "+ $c"; bash -c "$c" || exit 1; done < <(track_cmds "$t") ) > "$LOG/suite_$t.log" 2>&1 &
  PIDS+=($!); NAMES+=("$t"); echo "[START] $t -> $LOG/suite_$t.log"
done
fail=0; for i in "${!PIDS[@]}"; do wait "${PIDS[$i]}" && echo "[OK]   ${NAMES[$i]}" || { echo "[FAIL] ${NAMES[$i]} (see $LOG/suite_${NAMES[$i]}.log)"; fail=1; }; done
$SC gpu-verify --expect L40S A10G
exit $fail
