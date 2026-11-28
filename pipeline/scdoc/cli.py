"""scdoc command line."""
from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="scdoc", description="Release pipeline of the scientific container docs")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor", help="check tools, credentials, disk, docker")
    sub.add_parser("check", help="docs-check: schemas, forbidden strings, freeze rules")
    sub.add_parser("stubs", help="create missing manual stubs, overview and nav block from catalog/images.yaml")
    args = ap.parse_args(argv)
    if args.cmd == "doctor":
        from .doctor import run
    elif args.cmd == "check":
        from .check import run
    else:
        from .stubs import run
    return run()


if __name__ == "__main__":
    sys.exit(main())
