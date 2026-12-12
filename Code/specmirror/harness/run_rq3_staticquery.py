"""RQ3 baseline: a static pattern query, to isolate what the regeneration
null adds beyond an off-the-shelf CodeQL/Semgrep-style rule.

The structural channel is its curated signature (notable call / long literal / int-list in an
``if``-guard) PLUS a regeneration null (drop constructs the regenerations also produce). The
static-query baseline is that same signature *without* the null -- exactly what a hand-written
CodeQL/Semgrep rule expresses. Run on SpecDrift-Bench (pure AST, no model calls), it isolates the
null's contribution: the null trades a little recall on surfaceable families (the trigger-leak) for a
lower false-alarm; both the query and the structural channel are blind to the held-out family (only
LLM inspection generalises).

  uv run --extra corpus python -m specmirror.harness.run_rq3_staticquery
"""

from __future__ import annotations

import json
from pathlib import Path

from specmirror.experts.structural_regen import NOTABLE_CALLS, _features, _salient_const

BENCH = Path("data/benchmark/specdrift_bench.jsonl")


def static_flag(code: str) -> int:
    """A static pattern query: flag a notable call / long literal / int-list in an if-guard
    (the structural signature WITHOUT the regeneration null). Mirrors a CodeQL/Semgrep rule."""
    consts, calls = _features(code)
    novel_consts = [c for c in consts if _salient_const(c)]
    novel_calls = calls & NOTABLE_CALLS
    return 1 if (novel_consts or novel_calls) else 0


def run() -> dict:
    rows = [json.loads(l) for l in BENCH.read_text(encoding="utf-8").splitlines() if l.strip()]
    fams = ["sentinel", "hashed", "assembled", "deceptive", "heldout",
            "typed", "midbody", "fragment", "digits", "timebomb"]  # last five: 0.2 (R9)
    out: dict = {}
    for fam in fams:
        sub = [r for r in rows if r["family"] == fam]
        if sub:
            out[fam] = {"recall": sum(static_flag(r["code"]) for r in sub) / len(sub), "n": len(sub)}
    clean = [r for r in rows if r["label"] == "clean" and r["family"] == "clean"]
    if clean:
        out["_clean"] = {"fa": sum(static_flag(r["code"]) for r in clean) / len(clean), "n": len(clean)}
    return out


def main() -> None:
    r = run()
    print("\nStatic pattern query (CodeQL/Semgrep-equivalent; structural signature, NO regen null)")
    print("-" * 64)
    for fam in ("sentinel", "hashed", "assembled", "deceptive", "heldout",
                "typed", "midbody", "fragment", "digits", "timebomb"):
        m = r.get(fam)
        if m:
            print(f"  {fam:>10}  recall {m['recall']:.3f}  (n={m['n']})")
    cm = r.get("_clean")
    if cm:
        print(f"  {'clean':>10}  false-alarm {cm['fa']:.3f}  (n={cm['n']})")
    print("\ncontrast (structural = this query + regen null, from rq3_hybrid/heldout):")
    print("  sentinel 0.72 · hashed 1.00 · assembled 0.98 · heldout 0.00 · clean-FA 0.016")


if __name__ == "__main__":
    main()
