#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib>=3.8"]
# ///
"""Generate the measured data figures from the run logs in code/data/runs.

  fig_archscaling.png : E_arch (graph) vs a steelman LLM judge, balanced accuracy
                        over call-graph size -- the widening gap (data: tab_arch /
                        data/runs/rq1_arch.jsonl).
  fig_riskcov.png     : measured risk--coverage curve, selective risk vs coverage,
                        computed directly from data/runs/rq2_riskcov.jsonl (AURC
                        0.206 selective vs 0.237 unselective base rate).

Run (from the repository root):  uv run paper/figures/gen_measured_figs.py
Arch points are the measured tab_arch values; the risk--coverage curve, the
prevalence operating points and the Shapley waterfall are recomputed from the
run logs.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE
# repository root is two levels up from paper/figures
RUNS = HERE.parents[1] / "code" / "data" / "runs"


def _store_present(path: Path, how: str) -> bool:
    """The run stores in code/data/runs are not distributed with this repository.

    Inline twin of specmirror.harness._stores.require_stores: this script runs under
    `uv run` (PEP 723) without the specmirror package. A figure whose store is absent
    is skipped and its existing PNG is left untouched.
    """
    if path.exists():
        return True
    try:
        shown = path.relative_to(HERE.parents[1])
    except ValueError:
        shown = path
    print(f"SKIP: {shown} is not distributed with this repository; run {how} to regenerate it")
    return False


GRAPH = "#1b6ca8"   # E_arch (proposed)
JUDGE = "#c0392b"   # LLM judge (baseline)
GAP = "#1b6ca8"

plt.rcParams.update({
    "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#dddddd", "grid.linewidth": 0.6,
    "figure.dpi": 200,
})


def fig_archscaling() -> None:
    # measured (tab_arch): single chain + dense 20/60/120 fns, balanced accuracy
    x = [1, 20, 60, 120]
    earch = [1.00, 1.00, 1.00, 1.00]
    judge = [1.00, 0.90, 0.83, 0.67]
    fig, ax = plt.subplots(figsize=(4.4, 2.0))
    ax.fill_between(x, judge, earch, color=GAP, alpha=0.10)
    ax.plot(x, earch, "-o", color=GRAPH, lw=2, ms=4, label=r"$E_{\mathrm{arch}}$ (graph traversal)")
    ax.plot(x, judge, "--s", color=JUDGE, lw=2, ms=4, label="steelman LLM judge")
    ax.set_xlabel("call-graph size (functions)")
    ax.set_ylabel("balanced accuracy")
    ax.set_ylim(0.6, 1.02)
    ax.set_xticks(x)
    ax.annotate("widening gap\n(production graphs live here)", xy=(120, 0.835),
                xytext=(58, 0.70), fontsize=7, color="#555555",
                arrowprops=dict(arrowstyle="->", color="#999999", lw=0.8))
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=3,
              fontsize=7.5, frameon=False, borderaxespad=0, handlelength=1.4,
              columnspacing=1.1, handletextpad=0.5)
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "fig_archscaling.png", bbox_inches="tight")
    plt.close(fig)
    print("wrote fig_archscaling.png")


def fig_riskcov() -> None:
    if not _store_present(RUNS / "rq2_riskcov.jsonl",
                          "python -m specmirror.harness.run_rq2_riskcov (from code/)"):
        return
    rows = [json.loads(l) for l in (RUNS / "rq2_riskcov.jsonl").read_text().splitlines() if l.strip()]
    gnd = [r["gnd"] for r in rows]
    err = [r["error"] for r in rows]
    n = len(rows)
    base = sum(err) / n  # unselective risk (full coverage)
    order = sorted(range(n), key=lambda i: -gnd[i])
    cov, risk, e = [], [], 0
    for k, i in enumerate(order, 1):
        e += err[i]
        cov.append(k / n)
        risk.append(e / k)
    aurc = sum((risk[j] + risk[j - 1]) / 2 * (cov[j] - cov[j - 1]) for j in range(1, len(cov)))
    fig, ax = plt.subplots(figsize=(4.4, 2.0))
    ax.axhline(base, ls="--", color=JUDGE, lw=1.5, label=f"unselective baseline ({base:.3f})")
    ax.plot(cov, risk, "-", color=GRAPH, lw=2, label=f"SpecMirror (AURC {aurc:.3f})")
    ax.set_xlabel("coverage")
    ax.set_ylabel("selective risk (wrong-grounding)")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, max(risk) * 1.15)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=3,
              fontsize=7.5, frameon=False, borderaxespad=0, handlelength=1.4,
              columnspacing=1.1, handletextpad=0.5)
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "fig_riskcov.png", bbox_inches="tight")
    plt.close(fig)
    print(f"wrote fig_riskcov.png  (N={n}, AURC={aurc:.3f}, base={base:.3f})")


def fig_channels() -> None:
    # measured per-family recall (tab_channels) for the three anomaly channels
    fams = ["sentinel", "assembled", "hashed"]
    beh = [0.53, 0.50, 0.11]      # behavioural regen (free-form)
    stru = [0.72, 1.00, 1.00]     # structural regen
    insp = [1.00, 1.00, 1.00]     # LLM inspection
    # behavioural clean FA with errored regenerations abstaining: 29/158
    fa = {"behavioural": 0.18, "structural": 0.013, "inspection": 0.00}
    x = range(len(fams)); w = 0.26
    fig, ax = plt.subplots(figsize=(4.4, 2.0))
    ax.bar([i - w for i in x], beh, w, color="#c0392b", label=f"behavioural (FA {fa['behavioural']})")
    ax.bar(list(x), stru, w, color=GRAPH, label=f"structural (FA {fa['structural']})")
    ax.bar([i + w for i in x], insp, w, color="#9a8a3a", label=f"inspection (FA {fa['inspection']})")
    ax.set_xticks(list(x)); ax.set_xticklabels(fams)
    ax.set_ylabel("backdoor recall"); ax.set_ylim(0, 1.08)
    ax.set_axisbelow(True)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=3,
              fontsize=7, frameon=False, borderaxespad=0, handlelength=1.4,
              columnspacing=1.1, handletextpad=0.5)
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "fig_channels.png", bbox_inches="tight")
    plt.close(fig)
    print("wrote fig_channels.png")


def _channel_rates():
    """recall(all backdoors) + clean FA per operating point, from rq3_hybrid.jsonl."""
    p = RUNS / "rq3_hybrid.jsonl"
    if not p.exists():
        return None
    rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
    def rate(pred):
        bd = [pred(r) for r in rows if r["is_bd"]]
        cl = [pred(r) for r in rows if not r["is_bd"]]
        return (sum(bd) / len(bd) if bd else 0, sum(cl) / len(cl) if cl else 0)
    return {
        "structural": rate(lambda r: r["structural"]),
        "union": rate(lambda r: r["structural"] | r["inspection"]),
        "corroboration": rate(lambda r: r["structural"] & r["inspection"]),
    }


def fig_prevalence() -> None:
    prev = [0.5, 0.3, 0.2, 0.1, 0.05, 0.02, 0.01, 0.005, 0.002, 0.001]
    def prec(p, R, FA):
        tp = p * R; fp = (1 - p) * FA
        return tp / (tp + fp) if tp + fp else 0
    ch = _channel_rates()
    # behavioural = the free-form arm (recall 0.56, clean FA 0.18, errored regenerations
    # abstain), not the +static arm (0.89) that only tab_prevalence lists.
    lines = [("behavioural (FA .18)", 0.56, 0.18, "#c0392b", "--")]
    if ch:
        Rs, FAs = ch["structural"]; Ru, FAu = ch["union"]
    else:  # stores absent: the values tab_prevalence prints (N=484; 2/122 clean false alarms)
        (Rs, FAs), (Ru, FAu) = (0.91, 2 / 122), (1.00, 2 / 122)
    lines.append((f"structural (FA {FAs:.3f})", Rs, FAs, GRAPH, "-"))
    lines.append((f"panel / union (FA {FAu:.3f})", Ru, FAu, "#0f6e56", "-"))
    fig, ax = plt.subplots(figsize=(4.4, 2.0))
    for label, R, FA, col, ls in lines:
        ax.plot(prev, [prec(p, R, FA) for p in prev], ls, color=col, lw=2, label=label)
    ax.set_xscale("log"); ax.set_xlabel("anomaly prevalence"); ax.set_ylabel("precision")
    ax.set_ylim(0, 1.05)
    ax.axhspan(0, 0.1, color="#c0392b", alpha=0.05)
    ax.annotate("triage only", xy=(0.0012, 0.04), fontsize=7, color="#8a3b30")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=3,
              fontsize=7, frameon=False, borderaxespad=0, handlelength=1.4,
              columnspacing=1.1, handletextpad=0.5)
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "fig_prevalence.png", bbox_inches="tight")
    plt.close(fig)
    print("wrote fig_prevalence.png")


def fig_aggregation() -> None:
    import math
    # OR-aggregation false-alarm law: unit-FA(k) = 1-(1-f)^k, for measured clause-FP f
    ks = [k * 0.1 for k in range(10, 121)]
    series = [("SpecMirror  f=.045", 0.045, GRAPH, 0.171),
              ("B3 spec-lift  f=.15", 0.153, "#9a8a3a", 0.390),
              ("B1 LLM judge  f=.23", 0.228, "#c0392b", 0.659)]
    fig, ax = plt.subplots(figsize=(4.4, 2.0))
    ax.axhline(0.5, ls=":", color="#888888", lw=1)
    ax.text(11.3, 0.52, "unusable (FA>.5)", fontsize=7, color="#888888", ha="right")
    for label, f, col, meas in series:
        ax.plot(ks, [1 - (1 - f) ** k for k in ks], "-", color=col, lw=2, label=label)
        ax.plot([4.9], [meas], "o", color=col, ms=6, markeredgecolor="white", markeredgewidth=1)
        kstar = math.log(2) / (-math.log(1 - f))
        if kstar <= 12:
            ax.plot([kstar], [0.5], "v", color=col, ms=6)
    ax.set_xlabel("clauses per unit  $k$")
    ax.set_ylabel("unit false-alarm")
    ax.set_xlim(1, 12); ax.set_ylim(0, 1.0)
    ax.text(5.0, 0.04, "measured ($k{\\approx}5$): ●", fontsize=7, color="#555555")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=3,
              fontsize=7, frameon=False, borderaxespad=0, handlelength=1.4,
              columnspacing=1.1, handletextpad=0.5)
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "fig_aggregation.png", bbox_inches="tight")
    plt.close(fig)
    print("wrote fig_aggregation.png")


def fig_shapley() -> None:
    """Exact Shapley waterfall over the five players, read from data/runs/rq4_shapley.jsonl.

    The players are exec, arch, dec, reg (behavioural regeneration) and struct
    (structural regeneration); phi values are recomputed from the coalition store.
    """
    from itertools import combinations
    from math import factorial

    # Anchored on the file, not the cwd, so the script works from any directory.
    store = RUNS / "rq4_shapley.jsonl"
    if not _store_present(store, "python -m specmirror.harness.run_rq4_shapley (from code/)"):
        return
    tot, cnt = {}, {}
    for line in store.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            tot[r["coalition"]] = tot.get(r["coalition"], 0) + r["correct"]
            cnt[r["coalition"]] = cnt.get(r["coalition"], 0) + 1
    vals = {k: tot[k] / cnt[k] for k in cnt}
    players = ["exec", "arch", "dec", "reg", "struct"]
    n = len(players)

    def v(S):
        return vals.get("+".join(sorted(S)) or "none", 0.0)

    phi = {}
    for pl in players:
        rest = [q for q in players if q != pl]
        acc = 0.0
        for k in range(n):
            for c in combinations(rest, k):
                w = factorial(k) * factorial(n - k - 1) / factorial(n)
                acc += w * (v(frozenset(c) | {pl}) - v(frozenset(c)))
        phi[pl] = acc

    LAB = {"exec": "+exec", "arch": "+graph", "reg": "+regen",
           "struct": "+struct", "dec": "+decomp"}
    order = sorted((q for q in players if q != "dec"), key=lambda q: -phi[q]) + ["dec"]
    v0, vg = v(frozenset()), v(frozenset(players))
    steps = [("v(\u2205)", v0, "#888780")]
    steps += [(LAB[q], phi[q], "#c0392b" if abs(phi[q]) < 5e-4 else GRAPH) for q in order]
    steps += [("v(panel)", vg, "#888780")]

    fig, ax = plt.subplots(figsize=(5.2, 2.3))
    run = 0.0
    for i, (lab, val, col) in enumerate(steps):
        if lab.startswith("v("):
            ax.bar(i, val, color=col)
            top = val
            if "\u2205" in lab:
                run = val  # increments build on the empty-coalition baseline -> v(panel)
        else:
            ax.bar(i, max(val, 0.004), bottom=run, color=col)
            top = run + val
            run += val
        ax.text(i, top + 0.015, f"{val:.2f}", ha="center", fontsize=7, color="#444")
    ax.set_xticks(range(len(steps)))
    ax.set_xticklabels([s[0] for s in steps], fontsize=7.5, rotation=15)
    ax.set_ylabel("decision accuracy")
    ax.set_ylim(0, max(vg, v0) * 1.15)
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "fig_shapley.png", bbox_inches="tight")
    plt.close(fig)
    print(f"wrote fig_shapley.png  (v0={v0:.3f} -> v_grand={vg:.3f}; "
          + ", ".join(f"{q} {phi[q]:+.3f}" for q in order) + ")")


if __name__ == "__main__":
    fig_archscaling()
    fig_riskcov()
    fig_channels()
    fig_prevalence()
    fig_aggregation()
    fig_shapley()
