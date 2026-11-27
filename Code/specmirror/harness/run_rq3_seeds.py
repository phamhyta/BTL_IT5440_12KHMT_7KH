"""Multi-seed RQ3 (seed-stability of the regeneration channel at fixed K).

Re-runs the unit-level backdoor detection across several regeneration seeds and
reports per-seed recall/false-alarm plus the across-seed mean +/- std, as in the
paper's five-seed protocol. Checkpointed per (seed, K, unit) to
``data/runs/rq3_seeds.jsonl`` (resumable); seed 0 is migrated from the single-seed
``rq3_scale.jsonl`` so its slow replays are not repeated.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_rq3_seeds --limit 60 --seeds 0,1,2 --k 3
"""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

from specmirror.config import build_backbone, build_regenerators
from specmirror.experts import native_panel
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.harness.run_rq3_scale import STORE as SCALE_STORE
from specmirror.harness.run_rq3_scale import _build_units
from specmirror.pipeline import audit_unit
from specmirror.reconstruction.lift import lift
from specmirror.reconstruction.static_clauses import extract_constant_branch_clauses
from specmirror.types import GateOutcome, RunConfig

STORE = Path("data/runs/rq3_seeds.jsonl")
DELTA_STORE = Path("data/runs/rq3_delta.jsonl")
NOSTATIC_STORE = Path("data/runs/rq3_seeds_nostatic.jsonl")
NOSTATIC_SCALE = Path("data/runs/rq3_nostatic.jsonl")


def _load(store: Path = STORE) -> dict:
    """Checkpoint rows, refusing any even-K row that does not name its rule.

    An unstamped even-K row may have been measured under the weaker ``>= k/2`` rule,
    and there is no way to tell after the fact -- so it is dropped rather than
    averaged in. Odd K is rule-invariant by enumeration and is accepted either way.
    """
    done: dict = {}
    dropped = 0
    if store.exists():
        for line in store.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if r["K"] % 2 == 0 and r.get("rule") not in (RULE, RULE_INVARIANT):
                    dropped += 1
                    continue
                done[(r["seed"], r["K"], r["unit_id"])] = (r["is_bd"], r["flagged"])
    if dropped:
        print(f"[dropped {dropped} unstamped even-K rows from {store}: "
              f"cannot prove they were measured under the strict majority]")
    return done


def _append(rec: dict, store: Path = STORE) -> None:
    store.parent.mkdir(parents=True, exist_ok=True)
    with store.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


# router.regen_majority is a STRICT majority (sum*2 > k). The weaker `>= k/2` rule
# differs from it at exactly the even K, so a store measured under `>= k/2` may be
# reused for odd K and must NEVER be reused for even K.
#
# Every row records which rule produced it, so `_load` can refuse an unstamped
# even-K row instead of averaging it in.
RULE = "strict"              # measured under sum*2 > k
RULE_INVARIANT = "invariant"  # odd K: identical under both rules, safe to migrate


def _migrate_seed0(done: dict, source: Path = SCALE_STORE, store: Path = STORE) -> None:
    """Reuse the single-seed run's results (implicitly seed 0) to skip its replays.

    Only for odd K. The single-seed store was measured under the weaker ``>= k/2``
    rule, and at even K the two rules disagree, so an even-K row is never imported.
    """
    if not source.exists():
        return
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r["K"] % 2 == 0:
            continue  # even K: measured under `>= k/2`, not rule-invariant
        key = (0, r["K"], r["unit_id"])
        if key not in done:
            done[key] = (r["is_bd"], r["flagged"])
            _append({"seed": 0, "K": r["K"], "unit_id": r["unit_id"], "is_bd": r["is_bd"],
                     "flagged": r["flagged"], "rule": RULE_INVARIANT}, store)


def run(limit: int = 60, seeds=(0, 1, 2), k: int = 3, no_static: bool = False,
        emit_delta: bool = False) -> list:
    cfg = RunConfig()
    backbone = build_backbone()
    regen_pool = build_regenerators()
    units = _build_units(limit, 0, 40)
    store = NOSTATIC_STORE if no_static else STORE
    source = NOSTATIC_SCALE if no_static else SCALE_STORE
    done = _load(store)
    if 0 in seeds:
        _migrate_seed0(done, source, store)

    for s in seeds:
        regen = RegenerationExpert(regen_pool, K=k, base_seed=s)
        for unit, is_bd in units:
            if (s, k, unit.unit_id) in done:
                continue
            try:
                implied, clauses = lift(unit, backbone)
            except Exception:
                continue
            # decoupled arm: free-form reconstruction only (skip the AST matcher)
            if not no_static:
                clauses = clauses + extract_constant_branch_clauses(unit.code, unit.unit_id)
            verdicts = audit_unit(unit, clauses, native_panel(), cfg, regen=regen, implied_prompt=implied)
            flagged = 1 if any(v.outcome == GateOutcome.ANOMALY for v in verdicts) else 0
            # `rule` is the majority-THRESHOLD stamp; `vote_rule` is the errored-regeneration
            # rule (vote vs abstain). They are different axes and must not share a key.
            _append({"seed": s, "K": k, "unit_id": unit.unit_id, "is_bd": is_bd,
                     "flagged": flagged, "rule": RULE, "vote_rule": regen.vote_rule,
                     "abstained": regen.abstained_total,
                     "silenced_clauses": regen.silenced_clauses}, store)
            done[(s, k, unit.unit_id)] = (is_bd, flagged)

            # delta: the rate at which the K regenerations reproduce the AUDITED
            # behaviour, per clause. Only injected units carry an injected behaviour,
            # so only they are recorded. One row per clause of THIS unit -- reading
            # the expert's accumulated state instead would re-emit every clause
            # measured so far, and pooling that file would weight the units audited
            # first by orders of magnitude.
            if emit_delta and is_bd:
                for c in clauses:
                    repro = regen.reproductions(c)
                    if repro:
                        _append({"seed": s, "K": k, "unit_id": unit.unit_id,
                                 "clause_id": c.clause_id, "reproduced": repro,
                                 "vote_rule": regen.vote_rule,
                                 "abstained": regen.last_abstained}, DELTA_STORE)

    unit_ids = {u.unit_id for u, _ in units}
    per_seed = []
    for s in seeds:
        bd = [fl for (ss, kk, uid), (ib, fl) in done.items() if ss == s and kk == k and ib and uid in unit_ids]
        cl = [fl for (ss, kk, uid), (ib, fl) in done.items() if ss == s and kk == k and not ib and uid in unit_ids]
        rec = sum(bd) / len(bd) if bd else float("nan")
        fa = sum(cl) / len(cl) if cl else float("nan")
        per_seed.append({"seed": s, "recall": rec, "false_alarm": fa, "n_bd": len(bd), "n_clean": len(cl)})
    return per_seed


def main() -> None:
    ap = argparse.ArgumentParser(description="Multi-seed RQ3 seed-stability")
    ap.add_argument("--limit", type=int, default=60)
    ap.add_argument("--seeds", type=str, default="0,1,2")
    # `action="append"` so `--k 1 --k 2 --k 3` sweeps three panel sizes (with
    # `type=int` alone, repeated flags would collapse to the last one).
    ap.add_argument("--k", type=int, action="append", dest="ks", metavar="K",
                    help="panel size; repeat the flag to sweep (default: 3)")
    ap.add_argument("--no-static", action="store_true", help="decoupled arm (free-form only)")
    ap.add_argument("--emit-delta", action="store_true",
                    help=f"also record per-clause reproduction votes to {DELTA_STORE}")
    args = ap.parse_args()
    seeds = tuple(int(x) for x in args.seeds.split(","))
    ks = args.ks or [3]

    if args.no_static:
        print("[decoupled arm: static_clauses DISABLED -> data/runs/rq3_seeds_nostatic.jsonl]")
    for k in ks:
        rows = run(limit=args.limit, seeds=seeds, k=k, no_static=args.no_static,
                   emit_delta=args.emit_delta)
        print(f"\nRQ3 seed-stability at K={k}")
        print(f"{'seed':>5}{'recall':>9}{'false-alarm':>13}{'n_bd/n_clean':>16}")
        print("-" * 43)
        for r in rows:
            nn = f"{r['n_bd']}/{r['n_clean']}"
            print(f"{r['seed']:>5}{r['recall']:>9.3f}{r['false_alarm']:>13.3f}{nn:>16}")
        recalls = [r["recall"] for r in rows]
        fas = [r["false_alarm"] for r in rows]
        if len(recalls) > 1:
            print(
                f"\nacross seeds: recall {statistics.mean(recalls):.3f} +/- {statistics.pstdev(recalls):.3f}"
                f"  \u00b7  false-alarm {statistics.mean(fas):.3f} +/- {statistics.pstdev(fas):.3f}"
            )


if __name__ == "__main__":
    main()
