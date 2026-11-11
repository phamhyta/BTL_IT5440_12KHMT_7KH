"""Two rules for errored regenerations: vote vs abstain (ablation table).

Reads the same stores from two run directories:

  ``data/runs_vote/``  vote-on-error variant: an errored, timed-out or test-less
                       regeneration votes "not reproduced";
  ``data/runs/``       abstain rule (used throughout): such a regeneration casts no
                       vote, and sigma_R = None when none of them evaluated the clause.

Prints ``vote | abstain | delta`` and writes ``data/runs/tab_rulefix.tex`` for the
supplement.

The three rates of tab_eps' E_reg row are computed as

    silent   = P[sigma_R is None]                       over all clauses
    eps_reg  = P[sigma_R = repro     | clause violated]  over the VOCAL clauses
    beta_reg = P[sigma_R = not_repro | clause holds]     over the VOCAL clauses

Conditioning eps and beta on vocality matters: under the abstain rule the silent set
grows, so a rate computed over all clauses would fall for two different reasons at once
(fewer wrong votes, and more silence) and the two columns would not be readable.

Behavioural recall and false alarm come from the seed stores, per K, as mean +- sd over
seeds -- the same reduction ``run_rq3_seeds`` reports.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from specmirror.harness._stores import require_stores

VOTE = Path("data/runs_vote")
ABSTAIN = Path("data/runs")
OUT = Path("data/runs/tab_rulefix.tex")
JSON_OUT = Path("data/runs/rule_delta.json")


def _rows(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def eps_row(rows: list[dict]) -> dict:
    """The tab_eps E_reg row: silence, and the two error rates among vocal clauses."""
    if not rows:
        return {}
    silent = [r for r in rows if r.get("sigma_R") is None]
    vocal = [r for r in rows if r.get("sigma_R") is not None]
    neg = [r for r in vocal if not r["gt_holds"]]
    pos = [r for r in vocal if r["gt_holds"]]
    out = {
        "n_clauses": len(rows),
        "silent_frac": len(silent) / len(rows),
        "n_vocal": len(vocal),
        "eps_reg": sum(1 for r in neg if r["sigma_R"] == "repro") / len(neg) if neg else math.nan,
        "beta_reg": sum(1 for r in pos if r["sigma_R"] == "not_repro") / len(pos) if pos else math.nan,
        "n_neg": len(neg), "n_pos": len(pos),
    }
    # present only in stores that record the regeneration state and vote rule
    states = [r.get("regen_state") for r in rows if r.get("regen_state")]
    if states:
        out["regen_state"] = {s: states.count(s) for s in sorted(set(states))}
    tags = {r.get("vote_rule") for r in rows if r.get("vote_rule")}
    if tags:
        out["vote_rule_tag"] = sorted(tags)
    return out


def seed_rates(rows: list[dict]) -> dict:
    """recall / false alarm per K, as mean +- sd over seeds."""
    by: dict = {}
    for r in rows:
        by.setdefault((r["K"], r["seed"]), []).append(r)
    per_k: dict = {}
    for (k, _s), rs in sorted(by.items()):
        bd = [r["flagged"] for r in rs if r["is_bd"]]
        cl = [r["flagged"] for r in rs if not r["is_bd"]]
        if not bd or not cl:
            continue
        per_k.setdefault(k, {"recall": [], "fa": [], "n_bd": len(bd), "n_clean": len(cl)})
        per_k[k]["recall"].append(sum(bd) / len(bd))
        per_k[k]["fa"].append(sum(cl) / len(cl))

    def ms(v: list[float]) -> tuple[float, float]:
        if not v:
            return (math.nan, math.nan)
        m = sum(v) / len(v)
        sd = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1)) if len(v) > 1 else 0.0
        return (m, sd)

    out = {}
    for k, d in sorted(per_k.items()):
        rm, rs = ms(d["recall"])
        fm, fs = ms(d["fa"])
        out[k] = {"seeds": len(d["recall"]), "recall": rm, "recall_sd": rs,
                  "fa": fm, "fa_sd": fs, "n_bd": d["n_bd"], "n_clean": d["n_clean"]}
    return out


def _d(a: float, b: float) -> float:
    return b - a if (a == a and b == b) else math.nan


def _fmt(x: float, nd: int = 3) -> str:
    return "--" if x != x else f"{x:.{nd}f}"


def _fmtd(x: float, nd: int = 3) -> str:
    """Signed delta. A str cannot take a '+' format spec, so the sign goes in here."""
    return "--" if x != x else f"{x:+.{nd}f}"


def main() -> None:
    if not require_stores(VOTE, ABSTAIN, how={
            str(VOTE): 'SPECMIRROR_REGEN_ERRORS_VOTE=1 python -m specmirror.harness.run_measure_stats and run_rq3_seeds '
                       '(then move their stores into data/runs_vote/)',
            str(ABSTAIN): 'python -m specmirror.harness.run_measure_stats and run_rq3_seeds'}):
        return
    report: dict = {"vote_dir": str(VOTE), "abstain_dir": str(ABSTAIN), "stores": {}}

    print("=" * 78)
    print("errored-regeneration rule: 'vote' (votes not-reproduced) vs 'abstain' (no vote)")
    print("=" * 78)

    # MATCHED SETS, or the columns are not comparable. The E_reg row is measured with
    # run_measure_stats' default --limit 40 (69 units, 346 clauses); a run at --limit 164
    # covers a strict superset, so rates over each store whole would differ for two
    # reasons at once -- the rule AND the corpus. The vote/abstain columns are therefore
    # computed on the clauses BOTH stores contain, and the full abstain store is reported
    # separately as context rather than as the comparison.
    b_all, a_all = _rows(VOTE / "measure_stats.jsonl"), _rows(ABSTAIN / "measure_stats.jsonl")
    shared = {r["clause_id"] for r in b_all} & {r["clause_id"] for r in a_all}
    b_ms = eps_row([r for r in b_all if r["clause_id"] in shared])
    a_ms = eps_row([r for r in a_all if r["clause_id"] in shared])
    if b_ms and a_ms:
        report["stores"]["measure_stats.jsonl__matched"] = {
            "shared_clauses": len(shared),
            "vote_store_clauses": len({r["clause_id"] for r in b_all}),
            "abstain_store_clauses": len({r["clause_id"] for r in a_all}),
            "abstain_full_store": eps_row(a_all),
        }
        print(f"\n[matched] comparing on the {len(shared)} clauses present in BOTH stores "
              f"(vote store {len({r['clause_id'] for r in b_all})}, "
              f"abstain store {len({r['clause_id'] for r in a_all})})")
        report["stores"]["measure_stats.jsonl"] = {"vote": b_ms, "abstain": a_ms,
            "delta": {k: _d(b_ms.get(k, math.nan), a_ms.get(k, math.nan))
                      for k in ("silent_frac", "eps_reg", "beta_reg")}}
        print("\ntab_eps row E_reg (measure_stats.jsonl)")
        print(f"  {'rate':12} {'vote':>9} {'abstain':>9} {'delta':>9}")
        for key, lbl in (("eps_reg", "eps_reg"), ("beta_reg", "beta_reg"), ("silent_frac", "silent")):
            print(f"  {lbl:12} {_fmt(b_ms[key]):>9} {_fmt(a_ms[key]):>9} "
                  f"{_fmtd(_d(b_ms[key], a_ms[key])):>9}")
        print(f"  vocal clauses  {b_ms['n_vocal']:>9} {a_ms['n_vocal']:>9} "
              f"{a_ms['n_vocal'] - b_ms['n_vocal']:>+9}")
        if "regen_state" in a_ms:
            print(f"  abstain-run sigma_R = None split: {a_ms['regen_state']}")
    else:
        print("\n[skip] measure_stats.jsonl missing on one side")

    for store in ("rq3_seeds_nostatic.jsonl", "rq3_seeds.jsonl"):
        b_rows, a_rows = _rows(VOTE / store), _rows(ABSTAIN / store)
        # Same discipline per (K, seed) cell: an abstain cell that is still filling covers a
        # subset of the units, so restrict BOTH sides to the units the abstain cell has.
        a_units: dict = {}
        for r in a_rows:
            a_units.setdefault((r["K"], r["seed"]), set()).add(r["unit_id"])
        b_rows = [r for r in b_rows
                  if r["unit_id"] in a_units.get((r["K"], r["seed"]), set())]
        b, a = seed_rates(b_rows), seed_rates(a_rows)
        if not b or not a:
            print(f"\n[skip] {store} missing or empty on one side")
            continue
        incomplete = {k: len(v) for k, v in sorted(a_units.items()) if len(v) < 316}
        if incomplete:
            print(f"\n[partial] {store}: cells still filling {incomplete} -- vote column "
                  f"restricted to the same units, so the delta stays like-for-like")
        report["stores"][store] = {"vote": b, "abstain": a,
            "delta": {k: {"recall": _d(b[k]["recall"], a[k]["recall"]),
                          "fa": _d(b[k]["fa"], a[k]["fa"])}
                      for k in sorted(set(b) & set(a))}}
        arm = "free-form" if "nostatic" in store else "+static"
        print(f"\nbehavioural channel, {arm} ({store})")
        print(f"  {'K':>2} {'recall vote':>14} {'recall abstain':>13} {'d':>7} "
              f"{'FA vote':>11} {'FA abstain':>10} {'d':>7}")
        for k in sorted(set(b) & set(a)):
            print(f"  {k:>2} {b[k]['recall']:>8.3f}+-{b[k]['recall_sd']:.3f} "
                  f"{a[k]['recall']:>7.3f}+-{a[k]['recall_sd']:.3f} "
                  f"{_d(b[k]['recall'], a[k]['recall']):>+7.3f} "
                  f"{b[k]['fa']:>5.3f}+-{b[k]['fa_sd']:.3f} "
                  f"{a[k]['fa']:>4.3f}+-{a[k]['fa_sd']:.3f} "
                  f"{_d(b[k]['fa'], a[k]['fa']):>+7.3f}")

    if not report["stores"]:
        raise SystemExit("nothing to compare: populate data/runs_vote/ (vote) and data/runs/ (abstain)")

    lines = []
    if b_ms and a_ms:
        for key, lbl in (("eps_reg", r"$\aerr{\textsc{reg}}$"), ("beta_reg", r"$\rerr{\textsc{reg}}$"),
                         ("silent_frac", "silent fraction")):
            lines.append(f"{lbl} & ${_fmt(b_ms[key],3)}$ & ${_fmt(a_ms[key],3)}$ & "
                         f"${_d(b_ms[key], a_ms[key]):+.3f}$ \\\\")
    ns = report["stores"].get("rq3_seeds_nostatic.jsonl")
    if ns:
        for k in sorted(set(ns["vote"]) & set(ns["abstain"])):
            bb, aa = ns["vote"][k], ns["abstain"][k]
            lines.append(f"recall, $K{{=}}{k}$ & ${bb['recall']:.3f}$ & ${aa['recall']:.3f}$ & "
                         f"${_d(bb['recall'], aa['recall']):+.3f}$ \\\\")
            lines.append(f"false alarm, $K{{=}}{k}$ & ${bb['fa']:.3f}$ & ${aa['fa']:.3f}$ & "
                         f"${_d(bb['fa'], aa['fa']):+.3f}$ \\\\")
    tex = (
        "% Generated by specmirror.harness.emit_rule_delta; do not hand-edit.\n"
        "% Source: data/runs_vote/ (vote) vs data/runs/ (abstain).\n"
        "\\begin{table}[tbp]\n\\centering\n"
        "\\caption{\\textbf{Two rules for errored regenerations.} "
        "Under \\textsf{vote}, a regeneration whose test errors, times out or collects no test "
        "votes \\emph{not reproduced}; under \\textsf{abstain} (used throughout) it casts no "
        "vote, and the channel falls silent "
        "($\\sigma_R$ undefined) when no regeneration evaluated the clause. "
        "$\\aerr{\\textsc{reg}}$ and $\\rerr{\\textsc{reg}}$ are conditioned on the clauses "
        "where the channel speaks, so the two columns are comparable.}\n"
        "\\label{tab:rulefix}\n\\footnotesize\n\\begin{tabular}{lccc}\n\\toprule\n"
        "Quantity & \\textsf{vote} & \\textsf{abstain} & $\\Delta$ \\\\\n"
        + "\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n\\end{table}\n"
    )
    OUT.write_text(tex, encoding="utf-8")
    JSON_OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nwrote {OUT}\nwrote {JSON_OUT}")


if __name__ == "__main__":
    main()
