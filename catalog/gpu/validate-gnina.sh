#!/usr/bin/env bash
# CPU vs GPU comparison for GNINA on the public complex PDB 3PTB (trypsin with benzamidine; run inside the gnina image with a GPU). Prints one JSON document.
set -eu
W=/tmp/gnval; rm -rf "$W"; mkdir -p "$W"; cd "$W"
grep -E '^ATOM' /v/data/3ptb.pdb > rec.pdb; echo END >> rec.pdb
grep -E '^HETATM.* BEN ' /v/data/3ptb.pdb > lig.pdb; echo END >> lig.pdb
val() { grep -A1 "^> <$2>" "$1" | grep -v -E '^(> <|--)' | head -${3:-1} | tr '\n' ' '; }
so() { gnina -r rec.pdb -l lig.pdb --score_only --cpu 4 "$@" -o "$OUT" > "$OUT.log" 2>&1 || { tail -5 "$OUT.log" >&2; return 1; }; }
OUT=so_gpu.sdf; so
OUT=so_cpu.sdf; so --no_gpu
dock() { gnina -r rec.pdb -l lig.pdb --autobox_ligand lig.pdb --seed 1 --exhaustiveness 8 --num_modes 3 --cpu 4 "${@:2}" -o "$1" > "$1.log" 2>&1 || { tail -5 "$1.log" >&2; return 1; }; }
dock d_gpu1.sdf; dock d_gpu2.sdf; dock d_cpu.sdf --no_gpu
printf '{"kind":"gnina_cpu_vs_gpu","system":"PDB 3PTB, trypsin with benzamidine (public)","gnina":"%s",' "$(gnina --version 2>&1 | head -1)"
printf '"score_only_crystal_pose":{"gpu":{"CNNscore":"%s","CNNaffinity":"%s","minimizedAffinity":"%s"},"cpu":{"CNNscore":"%s","CNNaffinity":"%s","minimizedAffinity":"%s"}},' \
  "$(val so_gpu.sdf CNNscore)" "$(val so_gpu.sdf CNNaffinity)" "$(val so_gpu.sdf minimizedAffinity)" "$(val so_cpu.sdf CNNscore)" "$(val so_cpu.sdf CNNaffinity)" "$(val so_cpu.sdf minimizedAffinity)"
printf '"docking_seed1_top3":{"gpu_run1":{"CNNscore":"%s","minimizedAffinity":"%s"},"gpu_run2":{"CNNscore":"%s","minimizedAffinity":"%s"},"cpu":{"CNNscore":"%s","minimizedAffinity":"%s"}}}\n' \
  "$(val d_gpu1.sdf CNNscore 3)" "$(val d_gpu1.sdf minimizedAffinity 3)" "$(val d_gpu2.sdf CNNscore 3)" "$(val d_gpu2.sdf minimizedAffinity 3)" "$(val d_cpu.sdf CNNscore 3)" "$(val d_cpu.sdf minimizedAffinity 3)"
