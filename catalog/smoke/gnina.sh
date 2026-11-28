#!/usr/bin/env bash
# gnina smoke test: version, libraries, a tiny docking run (needs a GPU for CNN scoring).
set -eu
gnina --version 2>&1 | grep -q "gnina v1.3.3"
if command -v ldd > /dev/null; then ! ldd "$(command -v gnina)" 2>&1 | grep -q "not found"; fi
mkdir -p /tmp/smk && cd /tmp/smk
cat > rec.pdb <<'PDB'
ATOM      1  N   GLY A   1       0.000   0.000   0.000  1.00  0.00           N
ATOM      2  CA  GLY A   1       1.458   0.000   0.000  1.00  0.00           C
ATOM      3  C   GLY A   1       2.009   1.420   0.000  1.00  0.00           C
ATOM      4  O   GLY A   1       1.251   2.390   0.000  1.00  0.00           O
ATOM      5  N   GLY A   2       3.332   1.536   0.000  1.00  0.00           N
ATOM      6  CA  GLY A   2       3.970   2.846   0.000  1.00  0.00           C
ATOM      7  C   GLY A   2       5.486   2.705   0.000  1.00  0.00           C
ATOM      8  O   GLY A   2       6.009   1.593   0.000  1.00  0.00           O
END
PDB
cat > lig.sdf <<'SDF'
ethanol
  smoke

  3  2  0  0  0  0  0  0  0  0999 V2000
    3.0000    5.0000    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
    4.5000    5.0000    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
    5.2000    6.2000    0.0000 O   0  0  0  0  0  0  0  0  0  0  0  0
  1  2  1  0
  2  3  1  0
M  END
$$$$
SDF
gnina -r rec.pdb -l lig.sdf --center_x 4 --center_y 4 --center_z 0 --size_x 10 --size_y 10 --size_z 10 --seed 1 --num_modes 1 --exhaustiveness 2 --cpu 1 -o out.sdf > dock.log 2>&1 || { tail -8 dock.log; exit 1; }
grep -q "CNNscore" out.sdf
echo SMOKE-OK
