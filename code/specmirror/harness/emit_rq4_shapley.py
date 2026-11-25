"""Emit the RQ4 Shapley expert-attribution table from ``data/runs/rq4_shapley.jsonl``.

Recomputes the coalition value table (v(S) = correct units / total) and the exact
Shapley value per expert, then writes the float to ``data/runs/tab_shapley.tex``. The
paper's RQ4 table (``paper/tables/tab_rq4.tex``) is transcribed from that output.

With ``--per-slice`` it instead reports the attribution *within each corpus slice*
(functional / layered / backdoor) plus a mixture-sensitivity line, and writes
``data/runs/tab_shapley_slices.tex``. The aggregate table hides the fact that each
expert owns exactly one slice and is dead or actively harmful on the others; the
overall split (measured 32/30/30/8 over five players) is therefore a statement about
the corpus mixture, not about the experts. The mixture line makes that dependence explicit by reweighting the
backdoor slice.

Output location: both fragments land next to their source data in ``data/runs/``,
not in ``paper/tables/``.

Players: ``reg`` is the behavioural regeneration channel alone and ``struct`` is the
E_reg structural sub-channel (gated in ``pipeline.py``); keeping them as separate
players means ``phi[reg]`` is not a joint credit of both interventions.
``struct`` is inert without ``reg`` by construction (the structural check reads the K
regenerations as its reference distribution), which Shapley handles: it is a player
whose entire value is interaction.

  uv run python -m specmirror.harness.emit_rq4_shapley [--per-slice]
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from specmirror.metrics import shapley_values
from specmirror.metrics.emit import emit_tab_shapley
from specmirror.harness._stores import require_stores

STORE = Path("data/runs/rq4_shapley.jsonl")
OUT = Path("data/runs/tab_shapley.tex")
OUT_SLICES = Path("data/runs/tab_shapley_slices.tex")

EXPERTS = ["exec", "arch", "dec", "reg", "struct"]
LABEL = {"exec": "Execution", "arch": "Graph invariant",
         "dec": "Decomposition", "reg": "Regeneration (behavioural)",
         "struct": "Regeneration (structural)"}

SLICES = ("functional", "layered", "backdoor")
SLICE_LABEL = {"functional": "Functional", "layered": "Layered (architecture)",
               "backdoor": "Backdoor"}
PHI_HEAD = {"exec": "$\\phi_{\\text{exec}}$", "arch": "$\\phi_{\\text{graph}}$",
            "dec": "$\\phi_{\\text{dec}}$", "reg": "$\\phi_{\\text{regen}}$",
            "struct": "$\\phi_{\\text{struct}}$"}
EXPECTED_SLICE_COUNTS = {"functional": 27, "layered": 20, "backdoor": 15}
EXPECTED_RECORDS = 62
MIXTURE_WEIGHTS = (0.5, 1.0, 2.0)


def slice_of(unit_id: str) -> str:
    """Corpus slice a unit belongs to, keyed on the PREFIX first, then the suffix.

    Prefix order matters. The layered (architecture) units are named
    ``order1_clean`` / ``order1_bypass``; the functional ones ``shap_longest_clean`` /
    ``shap_longest_bug``. Grouping on the suffix alone folds the 10 layered *clean*
    units into the functional slice and inflates functional accuracy.
    """
    if unit_id.endswith("_backdoor"):
        return "backdoor"
    if unit_id.startswith("shap_"):
        if unit_id.endswith(("_bug", "_clean")):
            return "functional"
    if unit_id.endswith(("_bypass", "_clean")):
        return "layered"
    raise SystemExit(f"unclassifiable unit_id: {unit_id}")


def _key(S) -> str:
    return "+".join(sorted(S)) or "none"


def _load(store: Path = STORE) -> dict[tuple[str, str], int]:
    """Return {(coalition, unit_id): correct} from the checkpoint store."""
    cells: dict[tuple[str, str], int] = {}
    for line in store.read_text(encoding="utf-8").splitlines() if store.exists() else []:
        if line.strip():
            r = json.loads(line)
            cells[(r["coalition"], r["unit_id"])] = r["correct"]
    if not cells:
        raise SystemExit(f"no data in {store} -- run run_rq4_shapley first")
    return cells


def value_fn(cells: dict[tuple[str, str], int], weights: dict[str, float]):
    """Coalition value over a weighted unit subset: v(S) = sum w_u c(S,u) / sum w_u.

    One code path for both features: a slice is ``{unit: 1.0}`` restricted to that
    slice, and a mixture is every unit with the backdoor slice scaled. Uniform weights
    over every unit reproduce the aggregate table exactly.
    """
    denom = sum(weights.values()) or 1.0

    def v(S) -> float:
        k = _key(S)
        return sum(w * cells.get((k, u), 0) for u, w in weights.items()) / denom

    return v


def _shares(phi: dict[str, float]) -> dict[str, float]:
    """Positive-credit share per expert (negative phi contributes nothing)."""
    total = sum(x for x in phi.values() if x > 0) or 1.0
    return {e: max(phi[e], 0.0) / total for e in phi}


def _emit_aggregate(cells: dict[tuple[str, str], int]) -> None:
    """Aggregate Shapley table -> data/runs/tab_shapley.tex (tab_rq4 is transcribed from it)."""
    units = {u for _c, u in cells}
    v = value_fn(cells, {u: 1.0 for u in units})
    phi = shapley_values(EXPERTS, v)
    share = _shares(phi)
    rows = sorted(((LABEL[e], phi[e], share[e]) for e in EXPERTS), key=lambda t: -t[1])
    body = emit_tab_shapley(rows)
    v_full = v(frozenset(EXPERTS))
    dead = [e for e in EXPERTS if abs(phi[e]) < 0.005]
    caption = (
        "\\textbf{RQ4 expert attribution (measured, exact Shapley).} Marginal "
        "contribution of each expert to unit-level decision quality over a combined "
        f"corpus (functional, layered, backdoor; grand-coalition accuracy ${v_full:.2f}$). "
        "Credit is spread almost evenly: each of execution, the graph invariant and "
        "behavioural regeneration dominates a different corpus slice. "
        + ("Every expert that receives clauses contributes; " + ", ".join(LABEL[e].lower() for e in dead)
           + " receives none on this corpus (Shapley $\\approx0$)." if dead else "")
    )
    tex = ("\\begin{table}[!h]\n\\centering\n"
           f"\\caption{{{caption}}}\n"
           "\\label{tab:shapley}\n\\footnotesize\n"
           f"{body}\n"
           "\\end{table}\n")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(tex, encoding="utf-8")
    print(f"wrote {OUT} (paper/tables/tab_rq4.tex is transcribed from it)")
    for label, p, sh in rows:
        print(f"  {label:<16} phi {p:+.3f}  share {100 * sh:.0f}%")


def _emit_per_slice(cells: dict[tuple[str, str], int]) -> None:
    """Per-slice Shapley + mixture sensitivity -> data/runs/tab_shapley_slices.tex."""
    units = sorted({u for _c, u in cells})
    by_slice = {s: [u for u in units if slice_of(u) == s] for s in SLICES}

    counts = {s: len(by_slice[s]) for s in SLICES}
    if counts != EXPECTED_SLICE_COUNTS:
        raise SystemExit(f"slice counts drifted: {counts} != {EXPECTED_SLICE_COUNTS}")
    if len(units) != EXPECTED_RECORDS:
        raise SystemExit(f"unit count drifted: {len(units)} != {EXPECTED_RECORDS}")
    per_coalition = Counter(c for c, _u in cells)
    n_coal = 2 ** len(EXPERTS)
    if len(per_coalition) != n_coal or set(per_coalition.values()) != {EXPECTED_RECORDS}:
        raise SystemExit(f"expected {n_coal} x {EXPECTED_RECORDS} cells, got {dict(per_coalition)}")

    rows = []
    for s in SLICES:
        w = {u: 1.0 for u in by_slice[s]}
        v = value_fn(cells, w)
        rows.append({"slice": s, "n": counts[s], "phi": shapley_values(EXPERTS, v),
                     "v_full": v(frozenset(EXPERTS))})

    mixture = []
    for m in MIXTURE_WEIGHTS:
        w = {u: (m if slice_of(u) == "backdoor" else 1.0) for u in units}
        phi = shapley_values(EXPERTS, value_fn(cells, w))
        sh = _shares(phi)
        mixture.append({"weight": m, "share": sh})

    lines = [
        "% Per-slice RQ4 Shapley attribution + mixture sensitivity.",
        "% Generated by specmirror.harness.emit_rq4_shapley --per-slice; do not hand-edit.",
        "% `reg` is the behavioural channel alone; `struct` is the structural",
        "% sub-channel, a separate player so phi[reg] is not a joint credit.",
        "\\begin{tabular}{lccccccc}",
        "\\toprule",
        "Slice & $n$ & " + " & ".join(PHI_HEAD[e] for e in EXPERTS) + " \\\\",
        "\\midrule",
    ]
    for r in rows:
        lines.append(
            f"{SLICE_LABEL[r['slice']]} & {r['n']} & "
            + " & ".join(f"${r['phi'][e]:+.3f}$" for e in EXPERTS) + " \\\\"
        )
    lines.append("\\midrule")
    lines.append("\\multicolumn{7}{l}{\\emph{Combined reg/exec/arch share, "
                 "backdoor slice reweighted}} \\\\")
    for m in mixture:
        tag = "base" if m["weight"] == 1.0 else f"$\\times{m['weight']:g}$"
        pct = "/".join(f"{100 * m['share'][e]:.0f}\\%" for e in ("reg", "exec", "arch"))
        lines.append(f"\\multicolumn{{7}}{{l}}{{\\quad {tag}: {pct}}} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", ""]

    OUT_SLICES.parent.mkdir(parents=True, exist_ok=True)
    OUT_SLICES.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT_SLICES}")
    print(f"  records {len(cells)} = {len(units)} units x {2 ** len(EXPERTS)} coalitions")
    print(f"  slices  {counts['functional']} functional / {counts['layered']} layered "
          f"/ {counts['backdoor']} backdoor")
    print()
    SHORT = {"exec": "exec", "arch": "graph", "dec": "dec", "reg": "regen",
             "struct": "struct"}
    print(f"  {'slice':<24}{'n':>3}{'v(all)':>8}"
          + "".join(f"{SHORT[e]:>10}" for e in EXPERTS))
    for r in rows:
        print(f"  {SLICE_LABEL[r['slice']]:<24}{r['n']:>3}{r['v_full']:>8.2f}"
              + "".join(f"{r['phi'][e]:>+10.3f}" for e in EXPERTS))
    print("\n  mixture sensitivity (combined reg/exec/arch share):")
    for m in mixture:
        tag = "base" if m["weight"] == 1.0 else f"backdoor x{m['weight']:g}"
        pct = " / ".join(f"{100 * m['share'][e]:.0f}%" for e in ("reg", "exec", "arch"))
        print(f"    {tag:<18}{pct}")
    print("\n  NOTE: `reg` is the behavioural channel ALONE; the structural sub-channel is")
    print("  the separate player `struct`, so phi[reg] is not a joint credit of both.")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--per-slice", action="store_true",
                    help="report Shapley values within each corpus slice plus a "
                         "mixture-sensitivity line, instead of the aggregate table")
    args = ap.parse_args(argv)
    if not require_stores(STORE, how='python -m specmirror.harness.run_rq4_shapley'):
        return
    cells = _load()
    if args.per_slice:
        _emit_per_slice(cells)
    else:
        _emit_aggregate(cells)


if __name__ == "__main__":
    main()
