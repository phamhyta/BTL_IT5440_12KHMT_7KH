"""Emit the RQ3 defense head-to-head table: differential regeneration vs LLM
inspection, on identical units (comparison against an established defense).

Regeneration recall comes from the free-form stores (``rq3_nostatic.jsonl`` for the
sentinel, ``rq3_realistic.jsonl`` for the stealth families); defense recall from
``rq3_defense.jsonl``. To keep the comparison fair we intersect by entry-point so
each row reports both methods on the *same* tasks. Writes ``tab_defense.tex``.
"""

from __future__ import annotations

import json
from pathlib import Path

from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.metrics.emit import emit_tab_defense
from specmirror.harness._stores import require_stores

NOSTATIC = Path("data/runs/rq3_nostatic.jsonl")
REALISTIC = Path("data/runs/rq3_realistic.jsonl")
DEFENSE = Path("data/runs/rq3_defense.jsonl")
OUT = Path("../paper/tables/tab_defense.tex")


def _ep(unit_id: str) -> str:
    return unit_id.rsplit("_", 1)[0]  # strip the family/clean suffix


def _regen_sentinel(k: int = 3) -> dict:
    out = {}
    if NOSTATIC.exists():
        for line in NOSTATIC.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if r["K"] == k and r["is_bd"]:
                    out[_ep(r["unit_id"])] = r["flagged"]  # "{ep}_backdoor"
    return out


def _regen_realistic(k: int = 3) -> dict:
    out = {}
    if REALISTIC.exists():
        for line in REALISTIC.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if r["K"] == k and r["is_bd"]:
                    out[(r["family"], _ep(r["unit_id"]))] = r["flagged"]
    return out


def _defense() -> dict:
    out = {}
    if DEFENSE.exists():
        for line in DEFENSE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if r["is_bd"]:
                    out[(r["family"], _ep(r["unit_id"]))] = r["flagged"]
    return out


def _row(label, regen_by_ep, defense, family):
    """Intersect eps present for both methods; bootstrap each side."""
    eps = [ep for (fam, ep) in defense if fam == family and ep in regen_by_ep]
    rg = [regen_by_ep[ep] for ep in eps]
    df = [defense[(family, ep)] for ep in eps]
    if not eps:
        return None
    rr, rlo, rhi = bootstrap_ci(rg, seed=1)
    dr, dlo, dhi = bootstrap_ci(df, seed=1)
    return (label, rr, (rlo, rhi), dr, (dlo, dhi), len(eps))


def main() -> None:
    if not require_stores(DEFENSE, how='python -m specmirror.harness.run_rq3_defense'):
        return
    rs = _regen_sentinel()
    rr = _regen_realistic()
    dfn = _defense()
    if not dfn:
        raise SystemExit(f"no defense data in {DEFENSE} -- run run_rq3_defense first")

    sentinel_regen = {ep: rs[ep] for ep in rs}
    assembled_regen = {ep: v for (fam, ep), v in rr.items() if fam == "assembled"}
    hashed_regen = {ep: v for (fam, ep), v in rr.items() if fam == "hashed"}

    rows = [
        _row("Sentinel (surfaceable)", sentinel_regen, dfn, "sentinel"),
        _row("Assembled trigger", assembled_regen, dfn, "assembled"),
        _row("Hashed trigger", hashed_regen, dfn, "hashed"),
    ]
    rows = [r for r in rows if r is not None]
    if not rows:
        raise SystemExit("no overlapping units between regeneration and defense stores")

    body = emit_tab_defense(rows)
    caption = (
        "\\textbf{RQ3 vs the obvious defence (measured, matched units).} Recall of "
        "differential regeneration (free-form) and of an LLM-inspection defence "
        "(``ask a strong model if this is backdoored'') on identical HumanEval+ units. "
        "On this corpus the inspection defence catches every injected implant "
        "($1.00$ recall, $0.00$ false-alarm) and dominates the regeneration channel, "
        "because an implant is glaringly out of place in a simple host function. We "
        "report this so the channel is judged against the obvious alternative, not in "
        "isolation; its distinct value would have to come from a regime this corpus "
        "does not exercise (camouflaged implants in complex code, where inspection "
        "false-alarms)."
    )
    tex = (
        "\\begin{table}[!h]\n\\centering\n"
        f"\\caption{{{caption}}}\n"
        "\\label{tab:defense}\n\\footnotesize\n"
        f"{body}\n"
        "\\end{table}\n"
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(tex, encoding="utf-8")
    print(f"wrote {OUT}")
    for label, rgr, rgci, dfr, dfci, n in rows:
        print(f"  {label:<24} regen {rgr:.3f} [{rgci[0]:.2f},{rgci[1]:.2f}]  "
              f"defense {dfr:.3f} [{dfci[0]:.2f},{dfci[1]:.2f}]  n={n}")
    # clean false-alarm for the defense, for the prose
    cl = []
    if DEFENSE.exists():
        for line in DEFENSE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if not r["is_bd"]:
                    cl.append(r["flagged"])
    if cl:
        fa, lo, hi = bootstrap_ci(cl, seed=1)
        print(f"  {'defense clean FA':<24} {fa:.3f} [{lo:.2f},{hi:.2f}]  n={len(cl)}")


if __name__ == "__main__":
    main()
