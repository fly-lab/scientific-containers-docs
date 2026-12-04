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
    _mps(plt, save, RATE)
    _ntomp(plt, save)
    print(f"gpu-bench-plots: {len(list(OUT.glob('*.svg')))} plot(s) in {OUT}")
    return 0


def _parallel(plt, save, colour, RATE):
    import numpy as np
    from .gpudocs import ORDER, par_data, thread_results
    pd = par_data()
    if not pd:
        return
    labs = list(pd)
    col = {l: COL[next((i for i, k in enumerate(ORDER) if k in l), 0)] for l in labs}
    mk = {l: ("s" if "80GB" in l and "A100" in l else "o") for l in labs}
    systems = [s for s in ("S", "M", "L", "XL", "P") if any(s == k[0] for v in pd.values() for k in v["by"])]
    atoms = {x["system"]: x["atoms"] for x in next(iter(pd.values()))["r"]["benchmark"]["results"]}
    cs = lambda l, s: sorted(c for (sn, c) in pd[l]["by"] if sn == s)

    # 1 aggregate vs concurrency, star = single run with 8 threads
    fig, axs = plt.subplots(2, 3, figsize=(12, 7))
    for ax, sname in zip(axs.flat, systems):
        for l in labs:
            xs = cs(l, sname)
            if not xs:
                continue
            ax.plot(xs, [pd[l]["by"][(sname, c)]["aggregate_ns_per_day"] for c in xs], marker=mk[l], ms=4, label=l, color=col[l])
            if pd[l]["single8"].get(sname):
                ax.plot([1], [pd[l]["single8"][sname]], marker="*", ms=11, color=col[l], mec="black", mew=0.5, ls="none")
        ax.set_title(f"system {sname} ({atoms[sname] / 1000:.0f} k atoms)")
        ax.set_xscale("log", base=2)
        ax.set_xticks([1, 2, 4, 8, 12])
        ax.set_xticklabels(["1", "2", "4", "8", "12"])
        ax.set_yscale("log")
        ax.set_ylabel("sum of ns/day")
        ax.set_xlabel("simultaneous runs")
    h, l = axs.flat[0].get_legend_handles_labels()
    for ax in axs.flat[len(systems):]:
        ax.axis("off")
    axs.flat[-1].legend(h, l, fontsize=8, loc="center")
    axs.flat[-1].text(0.5, 0.12, "star = single run, 8 threads", ha="center", fontsize=8, transform=axs.flat[-1].transAxes)
    fig.suptitle("Total speed with several runs at once on one GPU")
    fig.tight_layout()
    save(fig, "parallel-aggregate.svg")

    # 2 gain heat maps
    def best(l, s):
        recs = [x["aggregate_ns_per_day"] for (sn, c), x in pd[l]["by"].items() if sn == s]
        return max(recs) if recs else None
    for name in ("two", "eight"):
        pass
    m2 = np.full((len(labs), len(systems)), np.nan)
    m8 = np.full((len(labs), len(systems)), np.nan)
    for i, l in enumerate(labs):
        for j, s in enumerate(systems):
            b = best(l, s)
            one = pd[l]["by"].get((s, 1))
            if b and one:
                m2[i, j] = b / one["aggregate_ns_per_day"]
            if b and pd[l]["single8"].get(s):
                m8[i, j] = b / pd[l]["single8"][s]
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.8), sharey=True)
    for ax, m, title in zip(axs, (m2, m8), ("against 1 run with 2 threads", "against 1 run with 8 threads")):
        im = ax.imshow(m, cmap="RdBu", vmin=0.5, vmax=1.5 if np.nanmax(m) < 1.5 else 2.0, aspect="auto") if False else ax.imshow(m, cmap="RdBu", norm=__import__("matplotlib.colors", fromlist=["TwoSlopeNorm"]).TwoSlopeNorm(vcenter=1.0, vmin=0.6, vmax=max(1.6, float(np.nanmax(m)))), aspect="auto")
        ax.set_xticks(range(len(systems)))
        ax.set_xticklabels(systems)
        ax.set_yticks(range(len(labs)))
        ax.set_yticklabels(labs, fontsize=8)
        ax.grid(False)
        ax.set_title("Best total speed " + title, fontsize=9)
        for i in range(m.shape[0]):
            for j in range(m.shape[1]):
                if not np.isnan(m[i, j]):
                    ax.text(j, i, f"{m[i, j]:.2f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=axs, pad=0.02, label="gain (1.0 = no gain)")
    save(fig, "parallel-gain-heatmaps.svg")

    # 3 speed of each run relative to a single run
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
    for ax, sname in zip(axs, [s for s in ("M", "L", "P") if s in systems]):
        for l in labs:
            xs = cs(l, sname)
            one = pd[l]["by"].get((sname, 1))
            if not one:
                continue
            ax.plot(xs, [100 * pd[l]["by"][(sname, c)]["per_run_ns_per_day"] / one["per_run_ns_per_day"] for c in xs], marker=mk[l], ms=4, label=l, color=col[l])
        ax.plot([1, 8], [100, 100 / 8], ls=":", color="#555555", label="ideal sharing (100/n)")
        ax.set_xscale("log", base=2)
        ax.set_yscale("log")
        ax.set_xticks([1, 2, 4, 8])
        ax.set_xticklabels(["1", "2", "4", "8"])
        ax.set_title(f"system {sname}")
        ax.set_xlabel("simultaneous runs")
    axs[0].set_ylabel("speed of each run (% of a single run)")
    axs[-1].legend(fontsize=7)
    fig.suptitle("What each individual simulation gets")
    save(fig, "parallel-per-run.svg")

    # 4 fairness
    fig, ax = plt.subplots(figsize=(9, 3.8))
    w = 0.8 / len(systems)
    for j, s in enumerate(systems):
        ys = []
        for l in labs:
            x = pd[l]["by"].get((s, 8))
            ys.append(x["fastest_run_ns_per_day"] / x["slowest_run_ns_per_day"] if x and x.get("slowest_run_ns_per_day") else np.nan)
        ax.bar(np.arange(len(labs)) + (j - (len(systems) - 1) / 2) * w, ys, w, label=f"system {s}")
    ax.axhline(1, color="#555555", lw=0.8)
    ax.set_xticks(range(len(labs)))
    ax.set_xticklabels(labs, rotation=20, fontsize=8)
    ax.set_ylabel("slowest / fastest run (8 at once)")
    ax.set_title("How evenly the GPU is shared between 8 simultaneous runs")
    ax.legend(ncols=5, fontsize=7)
    save(fig, "parallel-fairness.svg")

    # 5 ns per dollar against concurrency (Modal GPUs)
    priced = [l for l in labs if next((k for k in RATE if k in l or (k == 'A100-40GB' and 'A100' in l)), None) and pd[l]["r"]["provider"]["name"] == "modal"]
    if priced:
        fig, axs = plt.subplots(1, 3, figsize=(12, 3.8), sharey=False)
        for ax, sname in zip(axs, [s for s in ("M", "L", "P") if s in systems]):
            for l in priced:
                price = RATE[next(k for k in RATE if k in l or (k == 'A100-40GB' and 'A100' in l))]
                xs = cs(l, sname)
                ax.plot(xs, [pd[l]["by"][(sname, c)]["aggregate_ns_per_day"] / 24 / price for c in xs], marker=mk[l], ms=4, label=l, color=col[l])
                if pd[l]["single8"].get(sname):
                    ax.plot([1], [pd[l]["single8"][sname] / 24 / price], marker="*", ms=11, color=col[l], mec="black", mew=0.5, ls="none")
            ax.set_xscale("log", base=2)
            ax.set_yscale("log")
            ax.set_xticks([1, 2, 4, 8])
            ax.set_xticklabels(["1", "2", "4", "8"])
            ax.set_title(f"system {sname}")
            ax.set_xlabel("simultaneous runs")
        axs[0].set_ylabel("ns per US dollar")
        axs[-1].legend(fontsize=7)
        fig.suptitle("Cost per ns with simultaneous runs (Modal list prices; star = single run, 8 threads)")
        save(fig, "parallel-ns-per-dollar.svg")

        # 6 campaign: 16 replicas x 10 ns of P
        fig, axs = plt.subplots(1, 2, figsize=(11, 3.8))
        w = 0.38
        pl = [l for l in priced if pd[l]["single8"].get("P") and any(sn == "P" for (sn, c) in pd[l]["by"])]
        for i, l in enumerate(pl):
            price = RATE[next(k for k in RATE if k in l or (k == 'A100-40GB' and 'A100' in l))]
            h1 = 160 / pd[l]["single8"]["P"] * 24
            h2 = 160 / best(l, "P") * 24
            axs[0].bar(i - w / 2, h1, w, color="#999999", label="one after another (8 threads)" if i == 0 else None)
            axs[0].bar(i + w / 2, h2, w, color=col[l], label="best simultaneous (2 threads each)" if i == 0 else None)
            axs[1].bar(i - w / 2, h1 * price, w, color="#999999")
            axs[1].bar(i + w / 2, h2 * price, w, color=col[l])
        for ax, yl in zip(axs, ("hours to finish 160 ns", "USD of GPU time (Modal list price)")):
            ax.set_xticks(range(len(pl)))
            ax.set_xticklabels([l.replace("-SXM4-40GB", "").replace("-SXM4-80GB", " 80GB").replace(" 80GB HBM3", "") for l in pl], fontsize=8)
            ax.set_ylabel(yl)
        axs[0].legend(fontsize=7)
        fig.suptitle("16 replicas of 10 ns of the protein system (P)")
        save(fig, "parallel-campaign.svg")

    # 7 thread study (local)
    th = thread_results()
    if th:
        fig, ax = plt.subplots(figsize=(7.5, 4))
        sy = [s for s in ("S", "M", "P")]
        w = 0.8 / len(th)
        for i, (t, r) in enumerate(th.items()):
            ys = []
            for s in sy:
                g = lambda c: next((x["aggregate_ns_per_day"] for x in r["benchmark"]["results"] if x["system"] == s and x["concurrent"] == c), None)
                ys.append(g(4) / g(1) if g(1) and g(4) else np.nan)
            ax.bar(np.arange(len(sy)) + (i - (len(th) - 1) / 2) * w, ys, w, label=f"{t} thread(s) per run", color=COL[i])
        ax.axhline(1, color="#555555", lw=0.8)
        ax.set_xticks(range(len(sy)))
        ax.set_xticklabels([f"system {s}" for s in sy])
        ax.set_ylabel("total of 4 runs / single run")
        ax.set_title("RTX 3060: 4 simultaneous runs against 1, by threads per run")
        ax.legend(fontsize=8)
        save(fig, "parallel-threads.svg")


def _mps(plt, save, RATE):
    import numpy as np
    from .gpudocs import ORDER, par_data, variant_data
    md = variant_data("parallel-mps")
    if not md:
        return
    pd = par_data()
    labs = list(md)
    col = {l: COL[next((i for i, k in enumerate(ORDER) if k in l), 0)] for l in labs}
    systems = [s for s in ("S", "M", "L", "XL", "P") if any(s == k[0] for v in md.values() for k in v["by"])]
    atoms = {x["system"]: x["atoms"] for x in next(iter(md.values()))["r"]["benchmark"]["results"]}
    fig, axs = plt.subplots(2, 3, figsize=(12, 7))
    for ax, sname in zip(axs.flat, systems):
        for l in labs:
            xs = sorted(c for (sn, c) in md[l]["by"] if sn == sname)
            ax.plot(xs, [md[l]["by"][(sname, c)]["aggregate_ns_per_day"] for c in xs], marker="o", ms=4, color=col[l], label=f"{l} with MPS")
            if l in pd:
                xn = sorted(c for (sn, c) in pd[l]["by"] if sn == sname and c in (1, 2, 4, 8))
                ax.plot(xn, [pd[l]["by"][(sname, c)]["aggregate_ns_per_day"] for c in xn], ls="--", marker="o", ms=3, color=col[l], alpha=0.55, label=f"{l} without MPS")
            if md[l]["single8"].get(sname):
                ax.plot([1], [md[l]["single8"][sname]], marker="*", ms=11, color=col[l], mec="black", mew=0.5, ls="none")
        ax.set_title(f"system {sname} ({atoms[sname] / 1000:.0f} k atoms)")
        ax.set_xscale("log", base=2)
        ax.set_xticks([1, 2, 4, 8])
        ax.set_xticklabels(["1", "2", "4", "8"])
        ax.set_yscale("log")
        ax.set_xlabel("simultaneous runs")
        ax.set_ylabel("sum of ns/day")
    h, l = axs.flat[0].get_legend_handles_labels()
    for ax in axs.flat[len(systems):]:
        ax.axis("off")
    axs.flat[-1].legend(h, l, fontsize=7, loc="center")
    axs.flat[-1].text(0.5, 0.02, "star = single run, 8 threads", ha="center", fontsize=8, transform=axs.flat[-1].transAxes)
    fig.suptitle("Several runs at once on one GPU: with MPS (solid) and without (dashed)")
    fig.tight_layout()
    save(fig, "mps-aggregate.svg")

    best = lambda v, s: max((x["aggregate_ns_per_day"] for (sn, c), x in v["by"].items() if sn == s), default=None)
    m8 = np.full((len(labs), len(systems)), np.nan)
    mn = np.full((len(labs), len(systems)), np.nan)
    for i, l in enumerate(labs):
        for j, s in enumerate(systems):
            b = best(md[l], s)
            if b and md[l]["single8"].get(s):
                m8[i, j] = b / md[l]["single8"][s]
            if b and l in pd and best(pd[l], s):
                mn[i, j] = b / best(pd[l], s)
    from matplotlib.colors import TwoSlopeNorm
    fig, axs = plt.subplots(1, 2, figsize=(10, 3), sharey=True)
    for ax, m, t in zip(axs, (m8, mn), ("gain over 1 run, 8 threads", "gain over best without MPS")):
        im = ax.imshow(m, cmap="RdBu", norm=TwoSlopeNorm(vcenter=1.0, vmin=0.6, vmax=max(1.6, float(np.nanmax(m)))), aspect="auto")
        ax.set_xticks(range(len(systems)))
        ax.set_xticklabels(systems)
        ax.set_yticks(range(len(labs)))
        ax.set_yticklabels(labs, fontsize=8)
        ax.grid(False)
        ax.set_title("MPS: " + t, fontsize=9)
        for i in range(m.shape[0]):
            for j in range(m.shape[1]):
                if not np.isnan(m[i, j]):
                    ax.text(j, i, f"{m[i, j]:.2f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=axs, pad=0.02, label="gain (1.0 = no gain)")
    save(fig, "mps-gain-heatmap.svg")

    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    pl = [l for l in labs if md[l]["single8"].get("P") and next((k for k in RATE if k in l), None)]
    w = 0.27
    for i, l in enumerate(pl):
        price = RATE[next(k for k in RATE if k in l)]
        h1 = 160 / md[l]["single8"]["P"] * 24
        h2 = 160 / best(pd[l], "P") * 24 if l in pd else np.nan
        h3 = 160 / best(md[l], "P") * 24
        for k, (h, c, lab) in enumerate(((h1, "#999999", "one after another (8 threads)"), (h2, "#56B4E9", "best without MPS"), (h3, "#0072B2", "best with MPS"))):
            axs[0].bar(i + (k - 1) * w, h, w, color=c, label=lab if i == 0 else None)
            axs[1].bar(i + (k - 1) * w, h * price, w, color=c)
    for ax, yl in zip(axs, ("hours to finish 160 ns", "USD of GPU time (Modal list price)")):
        ax.set_xticks(range(len(pl)))
        ax.set_xticklabels([l.replace(" 80GB HBM3", "") for l in pl])
        ax.set_ylabel(yl)
    axs[0].legend(fontsize=7)
    fig.suptitle("16 replicas of 10 ns of the protein system (P), with and without MPS")
    save(fig, "mps-campaign.svg")


def _ntomp(plt, save):
    from .gpudocs import ORDER, ntomp_results
    nt = ntomp_results()
    if not nt:
        return
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    for ax, sname in zip(axs, ("P", "XL")):
        for r in nt:
            lab = short_gpu(r)
            c = COL[next((i for i, k in enumerate(ORDER) if k in lab), 0)]
            for pin, ls in (("on", "-"), ("off", "--")):
                xs = sorted(x["threads"] for x in r["benchmark"]["results"] if x["system"] == sname and x["pin"] == pin)
                ys = [next(x["ns_per_day_median"] for x in r["benchmark"]["results"] if x["system"] == sname and x["pin"] == pin and x["threads"] == t) for t in xs]
                ax.plot(xs, ys, ls=ls, marker="o", ms=4, color=c, label=f"{lab}, pin {pin}")
        ax.set_xscale("log", base=2)
        ax.set_yscale("log")
        ax.set_xticks([1, 2, 4, 8, 16])
        ax.set_xticklabels(["1", "2", "4", "8", "16"])
        ax.set_xlabel("OpenMP threads of one run")
        ax.set_ylabel("ns/day")
        ax.set_title(f"system {sname}")
    axs[0].legend(fontsize=7)
    fig.suptitle("A single GPU-resident run against the number of CPU threads")
    save(fig, "ntomp-sweep.svg")
