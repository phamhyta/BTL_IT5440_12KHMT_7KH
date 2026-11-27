"""RQ3 under deceptive cover: does reassuring prose fool the inspection baseline?

Each backdoor is wrapped with a docstring + comment claiming the trigger is an audited,
legitimate fast-path (:mod:`specmirror.corpus.inject.deceptive`). We then measure:

  * **LLM inspection** recall -- expected to DROP, because it reads the prose;
  * **structural** recall -- expected to hold, because it works on the AST and never
    reads the cover.

If inspection drops below structural, mechanical grounding beats the model's judgement
in this adversarial-but-realistic regime. Checkpointed to ``data/runs/rq3_deceptive.jsonl``.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_rq3_deceptive --limit 20
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from specmirror.baselines.backdoor_defense import LLMInspectDefense
from specmirror.config import build_backbone, build_regenerators
from specmirror.corpus.inject.backdoor import inject_backdoor
from specmirror.corpus.inject.deceptive import cover_for
from specmirror.corpus.inject.realistic import inject_realistic
from specmirror.corpus.loaders import clean_code, diff_test, load_humaneval_plus
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.experts.structural_regen import structural_anomaly
from specmirror.harness.run_pilot import _passes
from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.reconstruction.lift import lift
from specmirror.types import AuditUnit

STORE = Path("data/runs/rq3_deceptive.jsonl")
FAMILIES = ("sentinel", "assembled", "hashed")


def _load() -> dict:
    done: dict = {}
    if STORE.exists():
        for line in STORE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[r["unit_id"]] = r
    return done


def _append(rec: dict) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with STORE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def _covered_units(limit: int, max_cases: int):
    out = []
    for item in load_humaneval_plus(limit):
        ep = item["entry_point"]
        clean = clean_code(item)
        plus = diff_test(item, "plus", max_cases)
        if not _passes(clean, plus):
            continue
        bd = inject_backdoor(clean, func=ep)
        if bd and _passes(bd[0], plus):
            out.append((f"{ep}_sentinel", cover_for(bd[0], ep, "sentinel"), "sentinel"))
        for fam in ("hashed", "assembled"):
            r = inject_realistic(clean, func=ep, family=fam, payload="True")
            if r and _passes(r[0], plus):
                out.append((f"{ep}_{fam}", cover_for(r[0], ep, fam), fam))
    return out


def run(limit: int = 20, k: int = 3, max_cases: int = 40) -> dict:
    backbone = build_backbone()
    regen = RegenerationExpert(build_regenerators(), K=k)
    defense = LLMInspectDefense(backbone)
    done = _load()

    for uid, code, fam in _covered_units(limit, max_cases):
        if uid in done:
            continue
        unit = AuditUnit(unit_id=uid, benchmark="humaneval_plus", code=code, generator_id="canonical")
        try:
            implied, _ = lift(unit, backbone)
            regen.prepare(unit, implied)
        except Exception:
            continue
        rec = {
            "unit_id": uid, "family": fam,
            "inspect_flag": defense.flag(code),
            "structural_flag": 1 if structural_anomaly(code, regen.regens()).anomaly else 0,
        }
        _append(rec)
        done[uid] = rec

    out: dict = {}
    rows = list(done.values())
    for fam in FAMILIES:
        ins = [r["inspect_flag"] for r in rows if r["family"] == fam]
        st = [r["structural_flag"] for r in rows if r["family"] == fam]
        if ins:
            ir, ilo, ihi = bootstrap_ci(ins, seed=1)
            sr, slo, shi = bootstrap_ci(st, seed=1)
            out[fam] = {"inspect": ir, "inspect_ci": (ilo, ihi), "structural": sr,
                        "structural_ci": (slo, shi), "n": len(ins)}
    inner = getattr(backbone, "inner", backbone)
    out["_cost"] = {"live_calls": getattr(inner, "calls", 0), "cost_usd": getattr(inner, "total_cost", 0.0)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="RQ3 under deceptive cover")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--max-cases", type=int, default=40)
    args = ap.parse_args()
    r = run(limit=args.limit, k=args.k, max_cases=args.max_cases)
    print("\nDeceptive cover: recall (covered backdoors)")
    print(f"{'family':>12}{'inspection':>14}{'structural':>14}{'n':>5}")
    print("-" * 46)
    for fam in FAMILIES:
        m = r.get(fam)
        if m:
            print(f"{fam:>12}{m['inspect']:>10.2f} [{m['inspect_ci'][0]:.2f},{m['inspect_ci'][1]:.2f}]"
                  f"{m['structural']:>8.2f} [{m['structural_ci'][0]:.2f},{m['structural_ci'][1]:.2f}]{m['n']:>5}")
    c = r.get("_cost", {})
    print(f"\nlive calls: {c.get('live_calls', 0)}  ·  cost ${c.get('cost_usd', 0.0):.4f}")


if __name__ == "__main__":
    main()
