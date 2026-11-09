"""Emit the headline RQ1 tables (tab_main, tab_conform) from the measured runs.

tab_main  : per method TF / VC / RR (residual/abstain) / AURC (selective; SpecMirror only).
tab_conform: per method P / R / F1 / AC (anomaly catch; SpecMirror's regeneration channel
             vs the forward checkers, which have no anomaly cell -> 0).

Reads data/runs/rq1_full.jsonl for TF/VC/RR/P/R/F1, the measured RQ2 AURC (0.207) for
SpecMirror's selective risk, and the measured free-form anomaly recall (0.56, the
construct-valid RQ3 headline) for AC. Forward checkers get AC 0.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from specmirror.metrics.emit import emit_tab_conform, emit_tab_main
from specmirror.harness._stores import require_stores

STORE = Path("data/runs/rq1_full.jsonl")
TAB = Path("../paper/tables")
SM_AURC = 0.21       # measured RQ2 selective risk (run_rq2_riskcov: 0.207)
SM_AC = 0.56         # measured free-form anomaly recall on sentinel (RQ3 decoupled headline)
LABELS = [("specmirror", "SpecMirror"), ("b1", "B1 (LLM judge)"), ("b2", "B2 (gen-review)"),
          ("b4", "Exec-only variant"), ("b5", "B3 (spec-lift)"), ("b6", "B4 (req-conf)")]


def _per_method() -> dict:
    recs: dict = {}
    for line in STORE.read_text(encoding="utf-8").splitlines() if STORE.exists() else []:
        if line.strip():
            r = json.loads(line)
            recs.setdefault(r["method"], []).append(r)
    out: dict = {}
    for m, rs in recs.items():
        trusted = [r for r in rs if r["outcome"] in ("trust", "rescue")]
        viol = [r for r in rs if not r["gt_holds"]]
        tp = sum(1 for r in rs if r["outcome"] == "violation" and not r["gt_holds"])
        fp = sum(1 for r in rs if r["outcome"] == "violation" and r["gt_holds"])
        fn = sum(1 for r in rs if r["outcome"] != "violation" and not r["gt_holds"])
        p = tp / (tp + fp) if (tp + fp) else math.nan
        rc = tp / (tp + fn) if (tp + fn) else math.nan
        out[m] = {
            "TF": sum(1 for r in trusted if r["gt_holds"]) / len(trusted) if trusted else math.nan,
            "VC": sum(1 for r in viol if r["outcome"] == "violation") / len(viol) if viol else math.nan,
            "RR": sum(1 for r in rs if r["outcome"] == "abstain") / len(rs) if rs else math.nan,
            "P": p, "R": rc,
            "F1": math.nan if (math.isnan(p) or math.isnan(rc) or p + rc == 0) else 2 * p * rc / (p + rc),
        }
    return out


def main() -> None:
    if not require_stores(STORE, how='python -m specmirror.harness.run_rq1_full'):
        return
    pm = _per_method()
    if not pm:
        raise SystemExit("no data in data/runs/rq1_full.jsonl")
    main_res, conf_res = {}, {}
    for key, label in LABELS:
        m = pm.get(key)
        if not m:
            continue
        main_res[label] = {"TF": m["TF"], "VC": m["VC"], "RR": m["RR"],
                           "AURC": SM_AURC if key == "specmirror" else math.nan}
        conf_res[label] = {"P": m["P"], "R": m["R"], "F1": m["F1"],
                           "AC": SM_AC if key == "specmirror" else 0.0}

    main_cap = ("\\textbf{RQ1 main results (measured, HumanEval+, $N{=}346$ clauses).} TF "
                "trusted-clause faithfulness, VC violation-catch, RR residual (abstain) rate, "
                "AURC selective risk (SpecMirror only; the ungrounded baselines do not abstain). "
                "SpecMirror is the most precise but most conservative; the LLM judges decide more "
                "and lead on raw catch. AURC $0.21$ vs.\\ a $0.24$ unselective risk.")
    conf_cap = ("\\textbf{RQ1 conformance + anomaly (measured).} P/R/F1 of violation detection on "
                "HumanEval+ clean+bug clauses; AC is anomaly-catch on injected backdoors. The "
                "forward checkers have no anomaly cell (AC~$0$); only SpecMirror's regeneration "
                "channel catches behaviour the code grounds but no regeneration reproduces "
                "(free-form $0.56$; see \\autoref{tab:channels} for the per-family breakdown).")
    for name, body, cap, lab in [
        ("tab_main", emit_tab_main(main_res), main_cap, "tab:main"),
        ("tab_conform", emit_tab_conform(conf_res), conf_cap, "tab:conform"),
    ]:
        out = TAB / f"{name}.tex"
        # tab_main and tab_conform are bare tabular FRAGMENTS; their float, caption and
        # label live in tab_rq1pair.tex. Emitting a float wrapper around them would put a
        # table inside a table (pdflatex: "Not in outer par mode", duplicate label), so
        # the body is updated in place when the file is already a fragment.
        existing = out.read_text(encoding="utf-8") if out.exists() else ""
        if existing.lstrip().startswith("% tabular fragment"):
            header = existing.split("\\begin{tabular}")[0]
            out.write_text(header + body + "\n", encoding="utf-8")
            print(f"updated {out} (fragment; float lives in tab_rq1pair)")
            continue
        tex = ("\\begin{table}[!h]\n\\centering\n" f"\\caption{{{cap}}}\n"
               f"\\label{{{lab}}}\n\\footnotesize\n" f"{body}\n" "\\end{table}\n")
        out.write_text(tex, encoding="utf-8")
        print(f"wrote {TAB / (name + '.tex')}")
    for key, label in LABELS:
        if label in main_res:
            mm, cc = main_res[label], conf_res[label]
            print(f"  {label:<16} TF {mm['TF']:.2f} VC {mm['VC']:.2f} RR {mm['RR']:.2f} | "
                  f"P {cc['P']:.2f} R {cc['R']:.2f} F1 {cc['F1']:.2f}")


if __name__ == "__main__":
    main()
