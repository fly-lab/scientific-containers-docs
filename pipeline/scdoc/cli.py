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
    rel.add_argument("--refresh", action="store_true", help="re-render and re-upload the files of an unpublished draft (README, citation, manual, PDF, checksums)")
    rel.add_argument("--doc-revision", type=int, help="publish a corrected New version of an already released tag (same image, same digest); needs --reason")
    rel.add_argument("--reason", default="", help="with --doc-revision: what was corrected (stated in the record)")
    rel.add_argument("--yes-publish", action="store_true")
    rel.add_argument("--skip-scan", action="store_true")
    rel.add_argument("--push-docs", action="store_true", help="prod only: push the release commit and tag to origin")
    rel.add_argument("--label-suffix", default="", help="sandbox rehearsal only: appended to the Zenodo version field")
    dh = sub.add_parser("dockerhub", help="render Docker Hub overview texts; dry run unless --apply")
    dh.add_argument("--repo")
    dh.add_argument("--apply", action="store_true")
    dh.add_argument("--include-pending", action="store_true", help="dry run: also show tags without a published DOI")
    sub.add_parser("verify-published", help="every production release still resolves (DOI, digest, pages)")
    sr = sub.add_parser("source-record", help="deposit the upstream source archives of the GPL/LGPL programs as one Zenodo record")
    sr.add_argument("--env", choices=["sandbox", "prod"], default="sandbox")
    sr.add_argument("--yes-publish", action="store_true")
    sub.add_parser("cite", help="write the primary reference (the Zenodo record of the image) into every manual from the ledger")
    sub.add_parser("plan", help="per image line: published, draft or pending; warns when a published tag now has another digest")
    ex = sub.add_parser("export", help="write export/containers.json and containers.md: every image, tag, link, DOI and citation in one file")
    ex.add_argument("--out", help="output folder (default: export/ in the repository, not committed)")
    sub.add_parser("errata", help="write docs/errata.md from the ledger (documentation revisions)")
    gv = sub.add_parser("gpu-verify", help="coverage table of the GROMACS GPU result files per GPU (validation, 100 ps validation, benchmark, simultaneous runs, MPS, thread sweep)")
    gv.add_argument("--expect", nargs="*", default=[], help="GPUs that should be present, for example L40S A10G")
    sub.add_parser("gpu-bench-plots", help="draw the benchmark plots (needs the plots extra: uv run --project pipeline --extra plots ...)")
    sub.add_parser("gpu-docs", help="write docs/gpu-validation.md and the GPU block of the five GPU manuals from catalog/gpu-validation")
    bn = sub.add_parser("gpu-bench", help="GROMACS ns/day benchmark: local (GPU image with the GPU, CPU image without) or on Modal GPUs / a Modal CPU-only container")
    bn.add_argument("--local", action="store_true", help="run on this machine: GPU image with the local GPU and the CPU image without GPU")
    bn.add_argument("--modal", action="append", help="Modal GPU type (T4, L4, A100-40GB, H100, B200) or 'cpu' for a CPU-only container; repeat for several")
    bn.add_argument("--budget-usd", type=float, default=10.0)
    bn.add_argument("--require-gpu", default=None, help="only accept a Modal card whose name contains this text (for example SXM4-40GB); a wrong card is released at once and the job is retried")
    bn.add_argument("--max-attempts", type=int, default=8, help="with --require-gpu: number of tries")
    bn.add_argument("--concurrent", default="1 2 4 8", help="with --parallel: numbers of simultaneous runs, e.g. '1 2 4 8'")
    bn.add_argument("--threads", type=int, default=2, help="with --parallel: OpenMP threads per run")
    bn.add_argument("--systems", default=None, help="systems to run (default: S M L XL P; for --ntomp-sweep: P XL)")
    bn.add_argument("--mps", action="store_true", help="with --parallel: try NVIDIA MPS (stored in its own result directory)")
    bn.add_argument("--multidir", action="store_true", help="with --parallel: one mdrun process with -multidir (own result directory)")
    bn.add_argument("--ntomp-sweep", action="store_true", help="OpenMP thread sweep (1, 2, 4, 8, 16; pinning off and on) of a single GPU-resident run on P and XL; GPU image only")
    bn.add_argument("--mps-validate", action="store_true", help="CPU-vs-GPU numerical check while the GPU is shared with 3 other runs under NVIDIA MPS (stored under catalog/gpu-validation/gromacs-cuda-mps)")
    bn.add_argument("--study", default="", help="with --parallel: result directory suffix for side studies (threads, mps); default: the main series")
    bn.add_argument("--parallel", action="store_true", help="several simultaneous runs on one GPU (1, 2, 4, 8) instead of the single-run benchmark; GPU image only")
    gp = sub.add_parser("gpu", help="collect the GPU environment and run the CPU-vs-GPU comparison for GPU image lines (needs a GPU host)")
    gp.add_argument("lines", nargs="*", help="gromacs-cuda free-energy ml-qsar esm gnina (default: all)")
    gp.add_argument("--provider", default="local", help="where the GPU is: local, modal, community, ...")
    gp.add_argument("--extra", action="store_true", help="only the additional steps (100 ps GROMACS statistics, ESM weight checksums), merged into the existing result files")
    gp.add_argument("--budget-usd", type=float, default=12.0, help="with --provider modal: stop before the estimated spending would exceed this (default 12)")
    gp.add_argument("--require-gpu", default=None, help="with --provider modal: only accept a card whose name contains this text (for example SXM4-40GB); a wrong card is released at once and the job is retried")
    gp.add_argument("--max-attempts", type=int, default=8, help="with --require-gpu: number of tries")
    gp.add_argument("--modal-gpu", action="append", help="with --provider modal: Modal GPU type (T4, L4, A10G, A100-40GB, L40S, H100, B200); repeat for several")
    args = ap.parse_args(argv)
    if args.cmd == "release":
        from .release import run as rrun
        return rrun(args.line, env=args.env, tag=args.tag, stop_after=args.stop_after, yes_publish=args.yes_publish, skip_scan=args.skip_scan, label_suffix=args.label_suffix, push_docs=args.push_docs, refresh=args.refresh, doc_revision=args.doc_revision, reason=args.reason)
    if args.cmd == "dockerhub":
        from .dockerhub import run as drun
        return drun(args.repo, apply=args.apply, include_pending=args.include_pending)
    if args.cmd == "verify-published":
        from .verifypub import run as vrun
        return vrun()
    if args.cmd == "source-record":
        from .sources import run as srun
        return srun(args.env, yes_publish=args.yes_publish)
    if args.cmd == "cite":
        from .cite import run as crun
        return crun()
    if args.cmd == "plan":
        from .plan import run as prun
        return prun()
    if args.cmd == "export":
        from .export import run as xrun
        return xrun(args.out)
    if args.cmd == "errata":
        from .errata import run as erun
        return erun()
    if args.cmd == "gpu-bench":
        penv = {"BENCH_CONCURRENT": args.concurrent, "BENCH_THREADS": args.threads, "BENCH_SYSTEMS": args.systems or ("P XL" if args.ntomp_sweep else "S M L XL P"), **({"BENCH_MPS": 1} if args.mps else {}), **({"BENCH_MULTIDIR": 1} if args.multidir else {})}
        pdir = "parallel" + ("-" + args.study if args.study else "-multidir" if args.multidir else "-mps" if args.mps else "")
        side = "ntomp" if args.ntomp_sweep else "mps-validate" if args.mps_validate else None
        if args.local:
            from .gpuenv import bench_local
            for l in (("gromacs-cuda",) if args.parallel or side else ("gromacs-cuda", "gromacs-cpu")):
                bench_local(l, parallel=args.parallel, penv=penv, pdir=pdir, study=side)
        if args.modal:
            from .modalrun import run_bench_cmd
            return run_bench_cmd(args.modal, args.budget_usd, args.parallel, penv, pdir, side, args.require_gpu, args.max_attempts)
        return 0
    if args.cmd == "gpu-verify":
        from .gpuverify import run as gvrun
        return gvrun(args.expect)
    if args.cmd == "gpu-bench-plots":
        from . import benchplots
        return benchplots.run()
    if args.cmd == "gpu-docs":
        from .gpudocs import run as gdrun
        return gdrun()
    if args.cmd == "gpu":
        from .gpuenv import run_cmd as grun
        if args.provider == "modal":
            from .modalrun import run_cmd as mrun
            return mrun(args.lines, args.modal_gpu or ["T4"], args.budget_usd, args.extra, args.require_gpu, args.max_attempts)
        return grun(args.lines, args.provider, args.extra)
    if args.cmd == "doctor":
        from .doctor import run
    elif args.cmd == "check":
        from .check import run
    else:
        from .stubs import run
    return run()


if __name__ == "__main__":
    sys.exit(main())
