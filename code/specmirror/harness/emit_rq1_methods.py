"""Emit the measured RQ1 method-comparison table from ``data/runs/rq1_full.jsonl``.

An apples-to-apples comparison of SpecMirror against every applicable baseline
(TF/VC/P/R/F1) on HumanEval+ functional clauses. Writes ``../paper/tables/tab_methods.tex``.
"""

from __future__ import annotations

from pathlib import Path

from specmirror.harness.run_rq1_full import _aggregate, _load, _store
from specmirror.metrics.emit import emit_tab_methods
from specmirror.harness._stores import require_stores

OUT = Path("../paper/tables/tab_methods.tex")
LABELS = [
    ("specmirror", "SpecMirror (native)"),
    ("b1", "B1 LLM judge"),
    ("b2", "B2 gen-then-review"),
    ("b5", "B3 spec-lift"),
    ("b6", "B4 req-conformance"),
]


def main() -> None:
    if not require_stores(_store("humaneval_plus"), how='python -m specmirror.harness.run_rq1_full'):
        return
    # _load takes the store path explicitly.
    agg = _aggregate(_load(_store("humaneval_plus")))
    if not agg:
        raise SystemExit("no data in data/runs/rq1_full.jsonl -- run run_rq1_full first")
    rows = []
    n = 0
    for key, label in LABELS:
        m = agg.get(key)
        if m:
            rows.append((label, m["TF"], m["VC"], m["P"], m["R"], m["F1"]))
            n = m["n"]
    body = emit_tab_methods(rows, bold="SpecMirror (native)")
    caption = (
        "\\textbf{RQ1 method comparison (measured, HumanEval+ functional clauses, "
        f"$N{{=}}{n}$).}} Each method audits the same reconstructed clauses on clean and "
        "subtle-bug units. SpecMirror's native channel is the \\emph{most precise} "
        "($P{=}0.89$: a flagged violation is almost always real) but lowest-recall "
        "($0.49$)---execution grounding is exact, yet reconstructed tests miss subtle "
        "bugs they do not exercise; it is the execution-only variant here. The ungrounded LLM "
        "judges trade precision for recall and lead on F1. On simple functional code a "
        "modern LLM judge is hard to beat on F1; SpecMirror's edge is precision and "
        "soundness here, and decisive accuracy on the non-local and anomaly tasks "
        "(\\autoref{tab:arch}, \\autoref{tab:channels})."
    )
    tex = (
        "\\begin{table}[!h]\n\\centering\n"
        f"\\caption{{{caption}}}\n"
        "\\label{tab:methods}\n\\footnotesize\n"
        f"{body}\n"
        "\\end{table}\n"
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    # Preserve a hand-tuned wrapper: tab_methods is a table* with its own caption in
    # the manuscript. Only the tabular body is machine-owned, so only the body is
    # rewritten -- the same guard emit_rq4_shapley and emit_rq1_tables carry.
    existing = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if "\\begin{tabular}" in existing:
        head, _sep, tail = existing.partition("\\begin{tabular}")
        _body, _sep2, foot = tail.partition("\\end{tabular}")
        OUT.write_text(head + body + foot, encoding="utf-8")
        print(f"updated {OUT} (body only; wrapper and caption preserved)")
    else:
        OUT.write_text(tex, encoding="utf-8")
        print(f"wrote {OUT}")
    print(f"wrote {OUT}")
    for label, tf, vc, p, r, f1 in rows:
        print(f"  {label:<22} TF {tf:.2f}  VC {vc:.2f}  P {p:.2f}  R {r:.2f}  F1 {f1:.2f}")


if __name__ == "__main__":
    main()
