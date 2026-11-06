"""Measure per-expert false-accept rates eps_e against a hand-labelled oracle.

  eps_e = P[ chk_e(clause) = holds | clause is NOT satisfied by the code ]   (def:panel)

These measured rates become the router's reliability weights w_e = 1 - eps_e
(eq:mix) -- that is what makes the router *training-free*: its only parameters
are measured, not learned.

Oracle = a JSONL file of records, each::

    {"unit_id": "...", "code": "<source>", "true_holds": false,
     "clause": { ...full Clause fields... }, "hidden_test": "<optional>"}

``true_holds`` is the human label: does the clause ACTUALLY hold on the code?
A genuine eps_e measurement needs negatives (true_holds=false) -- cases where the
clause does not hold -- to see how often an expert wrongly accepts them.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence

from specmirror.types import AuditUnit, Clause, NativeVerdict


def load_oracle(path: str | Path) -> list[dict]:
    records: list[dict] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            records.append(json.loads(line))
    return records


def _unit_of(rec: dict) -> AuditUnit:
    return AuditUnit(
        unit_id=rec.get("unit_id", "oracle"),
        benchmark="oracle",
        code=rec["code"],
        hidden_test=rec.get("hidden_test"),
    )


def measure_eps(records: Sequence[dict], experts: Sequence) -> dict[str, float]:
    """Per applicable expert, the false-accept rate over the oracle's negatives.

    Returns ``{expert_name: eps}``; an expert with no negatives in its domain maps
    to 0.0 (and should be flagged as under-measured by the caller)."""
    false_accept = {e.name: 0 for e in experts}
    negatives = {e.name: 0 for e in experts}
    for rec in records:
        clause = Clause.model_validate(rec["clause"])
        unit = _unit_of(rec)
        for e in experts:
            if not e.domain(clause):
                continue
            if rec.get("true_holds") is not False:
                continue  # eps is conditioned on NON-satisfaction
            negatives[e.name] += 1
            if e.check(clause, unit).verdict == NativeVerdict.HOLDS.value:
                false_accept[e.name] += 1
    return {
        e.name: (false_accept[e.name] / negatives[e.name]) if negatives[e.name] else 0.0
        for e in experts
    }


def measure_foundation(records: Sequence[dict], experts: Sequence) -> dict[str, dict]:
    """Per expert, a fuller confusion summary over the oracle (for tab_foundation):
    accuracy on positives/negatives plus the eps used in eq:mix."""
    summary: dict[str, dict] = {}
    for e in experts:
        tp = fp = tn = fn = applicable = 0
        for rec in records:
            clause = Clause.model_validate(rec["clause"])
            if not e.domain(clause):
                continue
            applicable += 1
            holds = e.check(clause, _unit_of(rec)).verdict == NativeVerdict.HOLDS.value
            true_holds = rec.get("true_holds") is True
            if true_holds and holds:
                tp += 1
            elif true_holds and not holds:
                fn += 1
            elif (not true_holds) and holds:
                fp += 1
            else:
                tn += 1
        neg = fp + tn
        summary[e.name] = {
            "applicable": applicable,
            "eps": (fp / neg) if neg else 0.0,  # false-accept rate
            "accuracy": ((tp + tn) / applicable) if applicable else 0.0,
            "tp": tp,
            "fp": fp,
            "tn": tn,
            "fn": fn,
        }
    return summary
