"""Small subprocess helpers."""
from __future__ import annotations

import subprocess
import sys


class CmdError(RuntimeError):
    pass


def run(cmd: list[str], *, check: bool = True, input: str | None = None, quiet: bool = False, timeout: int | None = None) -> subprocess.CompletedProcess:
    if not quiet:
        print("  $", " ".join(cmd), file=sys.stderr)
    p = subprocess.run(cmd, capture_output=True, text=True, input=input, timeout=timeout)
    if check and p.returncode != 0:
        raise CmdError(f"command failed ({p.returncode}): {' '.join(cmd)}\n{p.stderr[-2000:]}")
    return p
