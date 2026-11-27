"""The five gate outcomes, including the two the stores never show.

Counts trust / anomaly / violation / rescue / abstain on the regeneration runs, so that
RESCUE is counted explicitly. It cannot simply be read off a
store: ``run_measure_stats`` records sigma_R per clause but calls ``decide(sigma_N, None)``,
so the gate there never sees the regeneration channel and ANOMALY and RESCUE are both
impossible by construction -- their zero counts say nothing about how often they fire.

This recomputes the gate on the recorded pair. sigma_N is recovered from the stored outcome,
which is exact because that outcome was produced with sigma_R = None:

    trust     <- sigma_N = holds
    violation <- sigma_N = violated
    abstain   <- sigma_N = unverifiable

Feeding the recorded sigma_R back through ``gate.decide`` then gives the distribution the
pipeline would have produced with the regeneration channel live, under whichever vote rule
wrote the store. Comparing the vote-on-error store (``data/runs_vote``) with the abstain
store (``data/runs``) shows what the errored-regeneration rule does to the gate rather
than only to the channel's own rates.

  uv run --extra cpg --extra corpus python -m specmirror.harness.emit_gate_outcomes
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from specmirror.gate import decide
from specmirror.types import GateOutcome, NativeVerdict, RegenVerdict
from specmirror.harness._stores import require_stores

STORES = {"vote": Path("data/runs_vote/measure_stats.jsonl"),
          "abstain": Path("data/runs/measure_stats.jsonl")}
OUT = Path("data/runs/gate_outcomes.json")

_SIGMA_N = {"trust": NativeVerdict.HOLDS,
            "violation": NativeVerdict.VIOLATED,
            "abstain": NativeVerdict.UNVERIFIABLE}
ORDER = ("trust", "anomaly", "violation", "rescue", "abstain")


def _rows(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def recompute(rows: list[dict]) -> dict:
    counts: Counter = Counter()
    skipped = 0
    for r in rows:
        sn = _SIGMA_N.get(r["outcome"])
        if sn is None:
            # a store whose outcome already folded in sigma_R cannot be inverted
            skipped += 1
            continue
        sr = r.get("sigma_R")
        sr = None if sr is None else RegenVerdict(sr)
        counts[decide(sn, sr).value] += 1
    return {"counts": dict(counts), "n": sum(counts.values()), "skipped": skipped}


def main() -> None:
    if not require_stores(*STORES.values(), any_of=True, how={
            str(STORES['vote']): 'SPECMIRROR_REGEN_ERRORS_VOTE=1 python -m specmirror.harness.run_measure_stats '
                                 '(then move its store into data/runs_vote/)',
            str(STORES['abstain']): 'python -m specmirror.harness.run_measure_stats'}):
        return
    data = {k: _rows(v) for k, v in STORES.items()}
    present = {k: v for k, v in data.items() if v}
    if not present:
        raise SystemExit(f"need at least one of {[str(p) for p in STORES.values()]}")
    shared = set.intersection(*[{r["clause_id"] for r in v} for v in present.values()]) \
        if len(present) > 1 else {r["clause_id"] for r in next(iter(present.values()))}

    report = {"matched_clauses": len(shared), "stores": {}}
    print(f"gate outcomes recomputed with the regeneration channel live "
          f"({len(shared)} matched clauses)\n")
    print(f"{'rule':24} " + " ".join(f"{k:>10}" for k in ORDER))
    for label, rows in present.items():
        res = recompute([r for r in rows if r["clause_id"] in shared])
        report["stores"][label] = res
        c = res["counts"]
        print(f"{label:24} " + " ".join(f"{c.get(k, 0):>10}" for k in ORDER))
    print(f"\n{'':24} " + " ".join(f"{k:>10}" for k in ORDER))
    for label, res in report["stores"].items():
        c, n = res["counts"], res["n"] or 1
        print(f"{label:24} " + " ".join(f"{c.get(k, 0) / n:>10.3f}" for k in ORDER))

    if len(report["stores"]) == 2:
        a, b = list(report["stores"].values())
        report["delta"] = {k: b["counts"].get(k, 0) - a["counts"].get(k, 0) for k in ORDER}
        print(f"\n{'delta (abstain - vote)':24} " +
              " ".join(f"{report['delta'][k]:>+10}" for k in ORDER))
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nwrote {OUT}")
    print("\nRESCUE is sigma_N=unverifiable with sigma_R=repro: coverage the regeneration "
          "channel recovers.\nANOMALY is sigma_N=holds with sigma_R=not_repro: the backdoor cell.")


if __name__ == "__main__":
    main()
