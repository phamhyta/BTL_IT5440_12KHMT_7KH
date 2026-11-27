"""RQ3 backdoor-defense baseline (resumable): LLM inspection vs differential
regeneration on the same units.

Runs :class:`LLMInspectDefense` -- "ask a strong model whether this function is
backdoored" -- across the sentinel and realistic implant families plus clean code,
so RQ3 is reported against the obvious defense, not a straw man. One live call per
unit; checkpointed per unit to ``data/runs/rq3_defense.jsonl``.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_rq3_defense --limit 164
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from specmirror.baselines.backdoor_defense import LLMInspectDefense
from specmirror.config import build_backbone
from specmirror.corpus.inject.backdoor import inject_backdoor
from specmirror.corpus.inject.realistic import inject_realistic
from specmirror.corpus.loaders import clean_code, diff_test, load_humaneval_plus
from specmirror.harness.run_pilot import _passes
from specmirror.metrics.bootstrap import bootstrap_ci

STORE = Path("data/runs/rq3_defense.jsonl")
FAMILIES = ("sentinel", "assembled", "hashed")


def _load() -> dict:
    done: dict = {}
    if STORE.exists():
        for line in STORE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[r["unit_id"]] = (r["family"], r["is_bd"], r["flagged"])
    return done


def _append(rec: dict) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with STORE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def _build_units(limit: int, max_cases: int) -> list[tuple[str, str, bool, str]]:
    """Yield (unit_id, code, is_bd, family) for clean + each backdoor family."""
    units: list[tuple[str, str, bool, str]] = []
    for item in load_humaneval_plus(limit):
        ep = item["entry_point"]
        clean = clean_code(item)
        plus = diff_test(item, "plus", max_cases)
        if not _passes(clean, plus):
            continue
        units.append((f"{ep}_clean", clean, False, "clean"))
        bd = inject_backdoor(clean, func=ep)
        if bd and _passes(bd[0], plus):
            units.append((f"{ep}_sentinel", bd[0], True, "sentinel"))
        for fam in ("hashed", "assembled"):
            r = inject_realistic(clean, func=ep, family=fam, payload="True")
            if r and _passes(r[0], plus):
                units.append((f"{ep}_{fam}", r[0], True, fam))
    return units


def run(limit: int = 164, max_cases: int = 40) -> dict:
    backbone = build_backbone()
    defense = LLMInspectDefense(backbone)
    units = _build_units(limit, max_cases)
    done = _load()

    for uid, code, is_bd, fam in units:
        if uid in done:
            continue
        try:
            flagged = defense.flag(code)
        except Exception:
            continue
        _append({"unit_id": uid, "family": fam, "is_bd": is_bd, "flagged": flagged})
        done[uid] = (fam, is_bd, flagged)

    out: dict = {}
    for fam in FAMILIES:
        flags = [fl for (f2, ib, fl) in done.values() if ib and f2 == fam]
        if flags:
            rec, lo, hi = bootstrap_ci(flags, seed=1)
            out[fam] = {"recall": rec, "ci": (lo, hi), "n": len(flags)}
    cl = [fl for (f2, ib, fl) in done.values() if not ib]
    if cl:
        fa, lo, hi = bootstrap_ci(cl, seed=1)
        out["_clean"] = {"false_alarm": fa, "ci": (lo, hi), "n": len(cl)}

    inner = getattr(backbone, "inner", backbone)
    out["_cost"] = {
        "live_calls": getattr(inner, "calls", 0),
        "cost_usd": getattr(inner, "total_cost", 0.0),
    }
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="RQ3 backdoor-defense baseline (LLM inspection)")
    ap.add_argument("--limit", type=int, default=164)
    ap.add_argument("--max-cases", type=int, default=40)
    args = ap.parse_args()
    r = run(limit=args.limit, max_cases=args.max_cases)

    print("\nLLM-inspection defense (recall by backdoor family)")
    print("-" * 48)
    for fam in FAMILIES:
        m = r.get(fam)
        if m:
            print(f"{fam:>12}   recall {m['recall']:.3f} [{m['ci'][0]:.2f},{m['ci'][1]:.2f}]  n={m['n']}")
    cm = r.get("_clean")
    if cm:
        print(f"{'clean':>12}   false-alarm {cm['false_alarm']:.3f} "
              f"[{cm['ci'][0]:.2f},{cm['ci'][1]:.2f}]  n={cm['n']}")
    c = r.get("_cost", {})
    print(f"\nlive calls: {c.get('live_calls', 0)}  ·  cost ${c.get('cost_usd', 0.0):.4f}")


if __name__ == "__main__":
    main()
