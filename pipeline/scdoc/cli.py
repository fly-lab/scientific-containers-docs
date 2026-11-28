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
    rel = sub.add_parser("release", help="run the release pipeline for one image line")
    rel.add_argument("line")
    rel.add_argument("--env", choices=["sandbox", "prod"], default="sandbox")
    rel.add_argument("--tag")
    rel.add_argument("--stop-after", choices=["resolve", "verify", "package", "draft", "render", "upload"])
    rel.add_argument("--yes-publish", action="store_true")
    rel.add_argument("--skip-scan", action="store_true")
    rel.add_argument("--push-docs", action="store_true", help="prod only: push the release commit and tag to origin")
    rel.add_argument("--label-suffix", default="", help="sandbox rehearsal only: appended to the Zenodo version field")
    args = ap.parse_args(argv)
    if args.cmd == "release":
        from .release import run as rrun
        return rrun(args.line, env=args.env, tag=args.tag, stop_after=args.stop_after, yes_publish=args.yes_publish, skip_scan=args.skip_scan, label_suffix=args.label_suffix, push_docs=args.push_docs)
    if args.cmd == "doctor":
        from .doctor import run
    elif args.cmd == "check":
        from .check import run
    else:
        from .stubs import run
    return run()


if __name__ == "__main__":
    sys.exit(main())
