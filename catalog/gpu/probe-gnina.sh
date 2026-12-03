#!/usr/bin/env bash
# gnina version and, through the PyTorch wheels it uses, the CUDA libraries of the image
set -eu
v=$(gnina --version 2>&1 | head -1)
printf '{"kind":"gnina","gnina":"%s"}\n' "$v"
