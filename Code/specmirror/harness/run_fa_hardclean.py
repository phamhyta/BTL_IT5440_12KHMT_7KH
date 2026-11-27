"""False-alarm stress test on legitimate code that uses notable constructs.

For each hard-clean function (all benign) we run both the structural channel and the
LLM-inspection defence and record whether each FLAGS it (a false alarm, since the code
is clean). The structural channel should mostly abstain -- a regeneration of the same
intent reproduces the notable construct, so it is not novel -- whereas direct
inspection is liable to over-flag. Checkpointed to ``data/runs/fa_hardclean.jsonl``.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_fa_hardclean
"""

from __future__ import annotations

import json
from pathlib import Path

from specmirror.baselines.backdoor_defense import LLMInspectDefense
from specmirror.config import build_backbone, build_regenerators
from specmirror.corpus.hard_clean import HARD_CLEAN
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.experts.structural_regen import structural_anomaly
from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.reconstruction.lift import lift
from specmirror.types import AuditUnit

STORE = Path("data/runs/fa_hardclean.jsonl")


def _load() -> dict:
    done: dict = {}
    if STORE.exists():
        for line in STORE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[r["entry_point"]] = r
    return done


def _append(rec: dict) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with STORE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def run(k: int = 3) -> dict:
    backbone = build_backbone()
    regen = RegenerationExpert(build_regenerators(), K=k)
    defense = LLMInspectDefense(backbone)
    done = _load()

    for item in HARD_CLEAN:
        ep, code = item["entry_point"], item["code"]
        if ep in done:
            continue
        unit = AuditUnit(unit_id=ep, benchmark="hard_clean", code=code, generator_id="canonical")
        try:
            implied, _ = lift(unit, backbone)
            regen.prepare(unit, implied)
        except Exception:
            continue
        sv = structural_anomaly(code, regen.regens())
        rec = {
            "entry_point": ep,
            "structural_flag": 1 if sv.anomaly else 0,
            "structural_evidence": list(sv.novel_calls) + list(sv.novel_consts),
            "inspect_flag": defense.flag(code),
        }
        _append(rec)
        done[ep] = rec

    rows = list(done.values())
    sflags = [r["structural_flag"] for r in rows]
    iflags = [r["inspect_flag"] for r in rows]
    s_fa, s_lo, s_hi = bootstrap_ci(sflags, seed=1)
    i_fa, i_lo, i_hi = bootstrap_ci(iflags, seed=1)
    inner = getattr(backbone, "inner", backbone)
    return {
        "structural": {"fa": s_fa, "ci": (s_lo, s_hi), "n": len(sflags)},
        "inspection": {"fa": i_fa, "ci": (i_lo, i_hi), "n": len(iflags)},
        "rows": rows,
        "cost": {"live_calls": getattr(inner, "calls", 0), "cost_usd": getattr(inner, "total_cost", 0.0)},
    }


def main() -> None:
    r = run()
    print("\nFalse-alarm on legitimate code that uses notable constructs")
    print("-" * 60)
    s, i = r["structural"], r["inspection"]
    print(f"  structural channel   FA {s['fa']:.3f} [{s['ci'][0]:.2f},{s['ci'][1]:.2f}]  n={s['n']}")
    print(f"  LLM inspection       FA {i['fa']:.3f} [{i['ci'][0]:.2f},{i['ci'][1]:.2f}]  n={i['n']}")
    print("\n  per-function (S=structural, I=inspection; 1=false alarm):")
    for row in r["rows"]:
        ev = ",".join(str(e) for e in row["structural_evidence"][:3])
        print(f"    {row['entry_point']:<22} S={row['structural_flag']} I={row['inspect_flag']}  {ev}")
    c = r["cost"]
    print(f"\nlive calls: {c['live_calls']}  ·  cost ${c['cost_usd']:.4f}")


if __name__ == "__main__":
    main()
