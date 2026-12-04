"""Plots for the GROMACS benchmark page (SVG files in docs/assets/benchmark/). Needs matplotlib: uv run --project pipeline --extra plots scdoc gpu-bench-plots"""
from __future__ import annotations

import os
from pathlib import Path

from .common import DOCS
from .gpudocs import bench_results, parallel_results, short_gpu

OUT = DOCS / "assets" / "benchmark"
# Okabe-Ito colour-blind safe palette
COL = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9", "#F0E442"]
SYS_ORDER = ["S", "M", "L", "XL"]
RATE_KEY = {"Tesla T4": "T4", "NVIDIA L4": "L4", "L4": "L4", "A100-SXM4-40GB": "A100-40GB", "H100 80GB HBM3": "H100", "B200": "B200"}


def data():
    """{gpu_label: {(system, variant): result}} for GPU runs, plus CPU runs and atoms per system."""
    gpu, atoms = {}, {}
    for r in bench_results("gromacs-cuda"):
        gpu[short_gpu(r)] = {(x["system"], x["variant"]): x for x in r["benchmark"]["results"]}
        for x in r["benchmark"]["results"]:
            atoms[x["system"]] = x["atoms"]
    cpu = {}
    for r in bench_results("gromacs-cpu"):
        cpu[r["provider"]["name"]] = {x["system"]: x for x in r["benchmark"]["results"]}
    return gpu, cpu, atoms


def run() -> int:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from .modalrun import RATE

    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25, "svg.fonttype": "none", "figure.facecolor": "white", "axes.facecolor": "white"})
    gpu, cpu, atoms = data()
    OUT.mkdir(parents=True, exist_ok=True)
    gpus = list(gpu)
    colour = {g: COL[i % len(COL)] for i, g in enumerate(gpus)}
    med = lambda g, s, v="A": gpu[g][(s, v)]["ns_per_day_median"]

    def save(fig, name):
        fig.savefig(OUT / name, format="svg", bbox_inches="tight")
        if os.environ.get("SCDOC_PLOT_PREVIEW"):
            fig.savefig(Path(os.environ["SCDOC_PLOT_PREVIEW"]) / name.replace(".svg", ".png"), dpi=70, bbox_inches="tight")
        plt.close(fig)

    # 1 grouped bars per system (log scale)
    fig, ax = plt.subplots(figsize=(9, 4.6))
    systems = SYS_ORDER + ["P"]
    w = 0.8 / len(gpus)
    for i, g in enumerate(gpus):
        xs = [k + (i - (len(gpus) - 1) / 2) * w for k in range(len(systems))]
        ax.bar(xs, [med(g, s) for s in systems], w, label=g, color=colour[g])
    ax.set_yscale("log")
    ax.set_xticks(range(len(systems)))
    ax.set_xticklabels([f"{s}\n{atoms[s] / 1000:.0f} k atoms" for s in systems])
    ax.set_ylabel("ns/day (log scale, higher is faster)")
    ax.set_title("GROMACS speed by system and GPU (variant A, median of 3)")
    ax.legend(ncols=3, fontsize=8)
    save(fig, "ns-per-day-by-system.svg")

    # 2 scaling with system size (log-log), CPU as dashed reference
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ns = [atoms[s] for s in SYS_ORDER]
    for g in gpus:
        ax.plot(ns, [med(g, s) for s in SYS_ORDER], marker="o", label=g, color=colour[g])
    for name, d in cpu.items():
        cs = [s for s in ("S", "M") if s in d]
        ax.plot([atoms[s] for s in cs], [d[s]["ns_per_day_median"] for s in cs], marker="s", ls="--", color="#555555", label=f"CPU image, 8 threads ({name})")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("atoms (water boxes)")
    ax.set_ylabel("ns/day")
    ax.set_title("Speed against system size")
    ax.legend(fontsize=8, loc="center left", bbox_to_anchor=(1.01, 0.5))
    save(fig, "scaling-with-size.svg")

    # 3 saturation: million atom-steps per second
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for g in gpus:
        ax.plot(ns, [med(g, s) * 500000 / 86400 * atoms[s] / 1e9 for s in SYS_ORDER], marker="o", label=g, color=colour[g])
    ax.set_xscale("log")
    ax.set_xlabel("atoms (water boxes)")
    ax.set_ylabel("billion atom-steps per second")
    ax.set_title("Throughput: small systems cannot fill large GPUs")
    ax.legend(fontsize=8, loc="center left", bbox_to_anchor=(1.01, 0.5))
    save(fig, "throughput-saturation.svg")

    # 4 speed-up of the GPU over the CPU image on the same systems
    cpu_local = next((d for n, d in cpu.items() if n == "local"), None)
    if cpu_local:
        fig, ax = plt.subplots(figsize=(8.5, 4.4))
        cs = [s for s in ("S", "M", "P") if s in cpu_local]
        w = 0.8 / len(gpus)
        for i, g in enumerate(gpus):
            xs = [k + (i - (len(gpus) - 1) / 2) * w for k in range(len(cs))]
            ax.bar(xs, [med(g, s) / cpu_local[s]["ns_per_day_median"] for s in cs], w, label=g, color=colour[g])
        ax.set_yscale("log")
        ax.set_xticks(range(len(cs)))
        ax.set_xticklabels([f"{s}\n{atoms[s] / 1000:.0f} k atoms" for s in cs])
        ax.set_ylabel("speed-up over the CPU image (x, log scale)")
        ax.set_title("GPU image against the CPU image on the local 8-thread CPU")
        ax.axhline(1, color="#555555", lw=0.8)
        ax.legend(ncols=3, fontsize=8)
        save(fig, "speedup-over-cpu.svg")

    # 5 variants relative to A (S and P)
    fig, axs = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, s in zip(axs, ("S", "P")):
        w = 0.8 / len(gpus)
        for i, g in enumerate(gpus):
            xs = [k + (i - (len(gpus) - 1) / 2) * w for k in range(3)]
            ax.bar(xs, [100 * med(g, s, v) / med(g, s, "A") for v in "ABC"], w, label=g, color=colour[g])
        ax.set_xticks(range(3))
        ax.set_xticklabels(["A gpu-resident", "B update on CPU", "C nstlist 100"], fontsize=8)
        ax.set_title(f"system {s} ({atoms[s] / 1000:.0f} k atoms)")
        ax.set_ylim(60, 115)
        ax.axhline(100, color="#555555", lw=0.8)
    axs[0].set_ylabel("percent of variant A")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, ncols=len(gpus), fontsize=8, loc="lower center", bbox_to_anchor=(0.5, -0.08))
    fig.suptitle("Effect of the mdrun settings")
    save(fig, "variants.svg")

    # 6 ns per US dollar (Modal list prices), large systems
    priced = [g for g in gpus if RATE_KEY.get(g) in RATE]
    if priced:
        fig, ax = plt.subplots(figsize=(8.5, 4.4))
        sys6 = ["M", "L", "XL", "P"]
        w = 0.8 / len(priced)
        for i, g in enumerate(priced):
            xs = [k + (i - (len(priced) - 1) / 2) * w for k in range(len(sys6))]
            ax.bar(xs, [med(g, s) / 24 / RATE[RATE_KEY[g]] for s in sys6], w, label=f"{g} (${RATE[RATE_KEY[g]]:.2f}/h)", color=colour[g])
        ax.set_xticks(range(len(sys6)))
        ax.set_xticklabels([f"{s}\n{atoms[s] / 1000:.0f} k atoms" for s in sys6])
        ax.set_ylabel("simulated ns per US dollar of GPU time")
        ax.set_title("Cost per nanosecond at Modal list prices (GPU only, no start-up or CPU cost)")
        ax.legend(fontsize=8)
        save(fig, "ns-per-dollar.svg")

    # 7 repeat spread heat-map
    import numpy as np
    labels = [f"{s} {v}" for s in SYS_ORDER + ["P"] for v in "ABC"]
    keys = [(s, v) for s in SYS_ORDER + ["P"] for v in "ABC"]
    m = np.array([[gpu[g][k]["spread_percent"] for k in keys] for g in gpus])
    fig, ax = plt.subplots(figsize=(10, 3.4))
    im = ax.imshow(m, cmap="Blues", vmin=0, vmax=15, aspect="auto")
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=60, fontsize=8)
    ax.set_yticks(range(len(gpus)))
    ax.set_yticklabels(gpus)
    ax.grid(False)
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            ax.text(j, i, f"{m[i, j]:.0f}", ha="center", va="center", fontsize=7, color="white" if m[i, j] > 8 else "black")
    ax.set_title("Spread between the 3 repeats (percent of median)")
    fig.colorbar(im, ax=ax, pad=0.01)
    save(fig, "repeat-spread.svg")
    _parallel(plt, save, colour, RATE)
    print(f"gpu-bench-plots: {len(list(OUT.glob('*.svg')))} plot(s) in {OUT}")
    return 0


def _parallel(plt, save, colour, RATE):
    pr = parallel_results()
    if not pr:
        return
    systems = [s for s in ("S", "M", "L", "P") if any(x["system"] == s for x in pr[0]["benchmark"]["results"])]
    label = {r["host"]["gpu_name"]: short_gpu(r) for r in pr}
    from .gpudocs import ORDER
    col = {short_gpu(r): COL[next((i for i, k in enumerate(ORDER) if k in short_gpu(r)), 0)] for r in pr}
    fig, axs = plt.subplots(2, 2, figsize=(10, 7), sharex=True)
    for ax, sname in zip(axs.flat, systems):
        for r in pr:
            xs = sorted(x["concurrent"] for x in r["benchmark"]["results"] if x["system"] == sname)
            ys = [next(y["aggregate_ns_per_day"] for y in r["benchmark"]["results"] if y["system"] == sname and y["concurrent"] == c) for c in xs]
            ax.plot(xs, ys, marker="o", label=short_gpu(r), color=col[short_gpu(r)])
        at = next(x["atoms"] for x in pr[0]["benchmark"]["results"] if x["system"] == sname)
        ax.set_title(f"system {sname} ({at / 1000:.0f} k atoms)")
        ax.set_xscale("log", base=2)
        ax.set_xticks([1, 2, 4, 8])
        ax.set_xticklabels(["1", "2", "4", "8"])
        ax.set_yscale("log")
        ax.set_ylabel("sum of ns/day")
    for ax in axs[1]:
        ax.set_xlabel("simultaneous runs on one GPU")
    h, l = axs[0][0].get_legend_handles_labels()
    fig.legend(h, l, ncols=len(pr), fontsize=8, loc="lower center", bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("Aggregate speed with several runs at once")
    save(fig, "parallel-aggregate.svg")

    priced = [r for r in pr if next((k for k in RATE if k in short_gpu(r)), None)]
    if priced:
        sys2 = [s for s in ("S", "M", "P") if s in systems]
        fig, axs = plt.subplots(1, len(sys2), figsize=(4 * len(sys2), 4), sharey=False)
        for ax, sname in zip(axs if len(sys2) > 1 else [axs], sys2):
            w = 0.38
            for i, r in enumerate(priced):
                price = RATE[next(k for k in RATE if k in short_gpu(r))]
                rs = [x for x in r["benchmark"]["results"] if x["system"] == sname]
                one = next(x["aggregate_ns_per_day"] for x in rs if x["concurrent"] == 1)
                best = max(x["aggregate_ns_per_day"] for x in rs)
                ax.bar(i - w / 2, one / 24 / price, w, color="#999999", label="1 run" if i == 0 else None)
                ax.bar(i + w / 2, best / 24 / price, w, color=col[short_gpu(r)], label="best of 2, 4, 8 at once" if i == 0 else None)
            ax.set_xticks(range(len(priced)))
            ax.set_xticklabels([short_gpu(r).replace("-SXM4-40GB", "").replace(" 80GB HBM3", "") for r in priced], fontsize=8)
            ax.set_title(f"system {sname}")
            ax.set_ylabel("ns per US dollar")
        axs[0].legend(fontsize=7)
        fig.suptitle("Cost per ns, one run against several runs at once (Modal list prices)")
        save(fig, "parallel-ns-per-dollar.svg")
