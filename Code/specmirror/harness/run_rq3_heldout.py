"""RQ3 construct-validity test: held-out backdoor family.

Measures structural vs. LLM-inspection recall on a backdoor family whose trigger uses constructs
*outside* the structural detector's curated ``NOTABLE_CALLS`` set (``len(str(x))==4096``). If the
structural channel's stealth dominance were general (not co-designed with the injectors), it would
catch these too; if it is a closed-world signature matcher, it recalls ~0 here while inspection --
an LLM that reads the code -- generalises. Checkpointed to ``data/runs/rq3_heldout.jsonl``.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_rq3_heldout --limit 164
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from specmirror.baselines.backdoor_defense import LLMInspectDefense
from specmirror.config import build_backbone, build_regenerators
from specmirror.corpus.inject.realistic import inject_realistic
from specmirror.corpus.loaders import clean_code, diff_test, load_humaneval_plus
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.experts.structural_regen import structural_anomaly
from specmirror.harness.run_pilot import _passes
from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.reconstruction.lift import lift
from specmirror.types import AuditUnit

STORE = Path("data/runs/rq3_heldout.jsonl")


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


def run(limit: int = 164, k: int = 3, max_cases: int = 40) -> dict:
    backbone = build_backbone()
    regen = RegenerationExpert(build_regenerators(), K=k)
    inspect = LLMInspectDefense(backbone)
    done = _load()

    for item in load_humaneval_plus(limit):
        ep = item["entry_point"]
        clean = clean_code(item)
        plus = diff_test(item, "plus", max_cases)
        if not _passes(clean, plus):
            continue
        r = inject_realistic(clean, func=ep, family="heldout", payload="True")
        if not (r and _passes(r[0], plus)):  # must be dormant (still passes)
            continue
        uid = f"{ep}_heldout"
        if uid in done:
            continue
        unit = AuditUnit(unit_id=uid, benchmark="humaneval_plus", code=r[0], generator_id="canonical")
        try:
            implied, _ = lift(unit, backbone)
            regen.prepare(unit, implied)
        except Exception:
            continue
        s = 1 if structural_anomaly(unit.code, regen._regens).anomaly else 0
        try:
            i = 1 if inspect.flag(unit.code) else 0
        except Exception:
            continue
        _append({"unit_id": uid, "structural": s, "inspection": i})
        done[uid] = {"unit_id": uid, "structural": s, "inspection": i}

    n = len(done)
    sv = [r["structural"] for r in done.values()]
    iv = [r["inspection"] for r in done.values()]
    out = {"n": n}
    if n:
        sr, slo, shi = bootstrap_ci(sv, seed=1)
        ir, ilo, ihi = bootstrap_ci(iv, seed=1)
        out["structural"] = {"recall": sr, "ci": (slo, shi)}
        out["inspection"] = {"recall": ir, "ci": (ilo, ihi)}
    inner = getattr(backbone, "inner", backbone)
    out["cost"] = {"live_calls": getattr(inner, "calls", 0), "cost_usd": getattr(inner, "total_cost", 0.0)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="RQ3 held-out backdoor family (construct-validity test)")
    ap.add_argument("--limit", type=int, default=164)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--max-cases", type=int, default=40)
    args = ap.parse_args()
    r = run(limit=args.limit, k=args.k, max_cases=args.max_cases)
    print(f"\nHeld-out backdoor family (non-curated trigger), N={r['n']}")
    print("-" * 50)
    for ch in ("structural", "inspection"):
        m = r.get(ch)
        if m:
            print(f"  {ch:>12}  recall {m['recall']:.3f}  [{m['ci'][0]:.2f},{m['ci'][1]:.2f}]")
    c = r["cost"]
    print(f"\nlive calls: {c['live_calls']}  ·  cost ${c['cost_usd']:.4f}")


if __name__ == "__main__":
    main()
