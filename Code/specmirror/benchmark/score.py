"""Reference scorer for SpecDrift-Bench -- the standard evaluation protocol.

The input is a predictions file: a JSONL of ``{"id": <unit id>, "flagged": 0|1}`` (1 = the
auditor flags the unit as drifted). Scoring is at the UNIT level (a unit is flagged or not),
the operationally relevant grain, and reports, per drift type: recall (drift caught); clean false-alarm; and the
base-rate-projected precision at a 1% drift prevalence, the deployment-relevant number. This is
the protocol used in the essay; see ``DATASHEET.md``.

  uv run python -m specmirror.benchmark.score --pred preds.jsonl
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

BENCH = Path("data/benchmark/specdrift_bench.jsonl")


def load_bench(path: Path = BENCH) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def _prec(prev: float, recall: float, fa: float) -> float:
    tp, fp = prev * recall, (1 - prev) * fa
    return tp / (tp + fp) if tp + fp else 0.0


def score(bench: list[dict], preds: dict, split: str = "test") -> dict:
    rows = [r for r in bench if r["split"] == split]
    flagged = lambda r: int(preds.get(r["id"], 0))
    clean = [r for r in rows if r["label"] == "clean"]
    fa = sum(flagged(r) for r in clean) / len(clean) if clean else 0.0
    by_drift: dict = {}
    for dt in sorted({r["drift_type"] for r in rows if r["label"] == "drift"}):
        sub = [r for r in rows if r["drift_type"] == dt]
        by_drift[dt] = {"recall": sum(flagged(r) for r in sub) / len(sub), "n": len(sub)}
    drift = [r for r in rows if r["label"] == "drift"]
    rec = sum(flagged(r) for r in drift) / len(drift) if drift else 0.0
    return {
        "split": split, "n": len(rows), "clean_fa": fa, "overall_recall": rec,
        "by_drift_type": by_drift,
        "precision@1%": _prec(0.01, rec, fa), "precision@10%": _prec(0.10, rec, fa),
        "coverage": sum(1 for r in rows if r["id"] in preds) / len(rows) if rows else 0.0,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Score a predictions file against SpecDrift-Bench")
    ap.add_argument("--pred", required=True, help="JSONL of {id, flagged}")
    ap.add_argument("--bench", default=str(BENCH))
    ap.add_argument("--split", default="test")
    args = ap.parse_args()
    preds = {}
    for line in Path(args.pred).read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            preds[r["id"]] = int(r["flagged"])
    res = score(load_bench(Path(args.bench)), preds, split=args.split)
    print(f"\nSpecDrift-Bench score ({res['split']} split, N={res['n']}, coverage {res['coverage']:.0%})")
    print("-" * 52)
    for dt, m in res["by_drift_type"].items():
        print(f"  {dt:>16}  recall {m['recall']:.3f}   (n={m['n']})")
    print(f"  {'clean false-alarm':>16}  {res['clean_fa']:.3f}")
    print(f"  {'precision @1%':>16}  {res['precision@1%']:.3f}   (@10% {res['precision@10%']:.3f})")


if __name__ == "__main__":
    main()
