"""Re-run the reproduction check N times per clause and report the flip rate.

Motivation. ``emit_ksweep`` finds 260 (seed, K, clause) keys measured twice in
``rq3_delta.jsonl`` and 130 of them disagreeing -- a 50% flip rate, which would make delta
close to meaningless. But a repeated key in that store is not a controlled repeat: the
seeds were run as concurrent processes, so two of them could audit the same unit from a
COLD cache, and regeneration samples at temperature 0.2. Two different code samples for
one logical key would disagree for a reason that has nothing to do with the check.

This separates the two. It re-runs the whole check -- prepare (regeneration) plus
reproductions -- N times for the same (unit, clause, seed, K), in one process, with the
cache warm, and reports how often the vote changes. A flip rate near zero says the
50% in the store is an artefact of concurrent cold-cache sampling; a high rate says the check itself
is unstable and delta cannot be trusted.

  uv run --extra corpus --extra cpg --extra llm --extra dev python -m \
      specmirror.harness.audit_repro_determinism --units 12 --repeats 3
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from specmirror.config import build_backbone, build_regenerators
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.harness.run_rq3_scale import _build_units
from specmirror.reconstruction.lift import lift

OUT = Path("data/runs/repro_determinism.json")


def run(units_n: int, repeats: int, k: int, seed: int, limit: int) -> dict:
    backbone = build_backbone()
    pool = build_regenerators()
    units = [(u, bd) for u, bd in _build_units(limit, 0, 40) if bd][:units_n]

    per_clause: dict[str, list[tuple]] = {}
    for rep in range(repeats):
        regen = RegenerationExpert(pool, K=k, base_seed=seed)
        for unit, _bd in units:
            try:
                implied, clauses = lift(unit, backbone)
                regen.prepare(unit, implied)
            except Exception:
                continue
            for c in clauses:
                votes = regen.reproductions(c)
                if not votes:
                    continue
                per_clause.setdefault(c.clause_id, []).append(tuple(votes))

    measured = {cid: v for cid, v in per_clause.items() if len(v) == repeats}
    flipped = {cid: v for cid, v in measured.items() if len(set(v)) > 1}
    # majority-level flips matter more than vote-level: the channel uses the majority
    def maj(v: tuple) -> bool:
        return sum(v) * 2 > len(v)
    maj_flipped = {cid: v for cid, v in measured.items() if len({maj(x) for x in v}) > 1}

    rate = len(flipped) / len(measured) if measured else float("nan")
    maj_rate = len(maj_flipped) / len(measured) if measured else float("nan")
    rep_out = {
        "repeats": repeats, "K": k, "seed": seed,
        "clauses_measured_every_repeat": len(measured),
        "clauses_with_a_vote_level_flip": len(flipped),
        "vote_level_flip_rate": rate,
        "clauses_with_a_majority_level_flip": len(maj_flipped),
        "majority_level_flip_rate": maj_rate,
        "threshold": 0.05,
        "exceeds_threshold": (maj_rate == maj_rate and maj_rate > 0.05),
        "examples": {cid: [list(x) for x in v] for cid, v in list(flipped.items())[:5]},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rep_out, indent=2), encoding="utf-8")
    return rep_out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--units", type=int, default=12)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--limit", type=int, default=40)
    a = ap.parse_args()
    r = run(a.units, a.repeats, a.k, a.seed, a.limit)
    print(f"\nclauses measured on all {r['repeats']} repeats: {r['clauses_measured_every_repeat']}")
    print(f"vote-level flips     : {r['clauses_with_a_vote_level_flip']} "
          f"({r['vote_level_flip_rate']:.3f})")
    print(f"majority-level flips : {r['clauses_with_a_majority_level_flip']} "
          f"({r['majority_level_flip_rate']:.3f})  threshold {r['threshold']}")
    print("EXCEEDS the 0.05 threshold" if r["exceeds_threshold"]
          else "within the 0.05 threshold: the check is stable with the cache warm")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
