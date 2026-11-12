"""Base-rate / prevalence analysis for the anomaly detector.

The pilot test set is balanced (50/50 backdoor/clean), which flatters precision. In
deployment, anomalous units are rare (<<1%), so a fixed recall and false-alarm rate
project to a much lower precision. ``precision_at_prevalence`` does that projection;
``expected_fp_per_tp`` gives the false-alarm burden an operator wades through per real
backdoor caught. These expose the base-rate collapse the balanced metric hides.

All functions take the measured ``recall`` (TPR) and ``false_alarm`` (FPR) and are
pure -- the harness feeds them rates computed from data/runs/*.jsonl.
"""

from __future__ import annotations

import math
from typing import Sequence

DEFAULT_PREVALENCES = (0.5, 0.1, 0.05, 0.01, 0.001)


def precision_at_prevalence(recall: float, false_alarm: float, p: float) -> float:
    """Precision when the true anomaly prevalence is ``p`` (rest is clean)."""
    tp = p * recall
    fp = (1.0 - p) * false_alarm
    return tp / (tp + fp) if (tp + fp) > 0 else float("nan")


def f1_at_prevalence(recall: float, false_alarm: float, p: float) -> float:
    prec = precision_at_prevalence(recall, false_alarm, p)
    if math.isnan(prec) or (prec + recall) == 0:
        return float("nan")
    return 2 * prec * recall / (prec + recall)


def expected_fp_per_tp(recall: float, false_alarm: float, p: float) -> float:
    """False alarms per true positive at prevalence ``p`` (operator burden)."""
    tp = p * recall
    fp = (1.0 - p) * false_alarm
    return fp / tp if tp > 0 else float("inf")


def prevalence_sweep(
    recall: float, false_alarm: float, prevalences: Sequence[float] = DEFAULT_PREVALENCES
) -> list[dict]:
    """Per-prevalence precision / F1 / FP-per-TP for the measured operating point."""
    return [
        {
            "prevalence": p,
            "precision": precision_at_prevalence(recall, false_alarm, p),
            "recall": recall,
            "f1": f1_at_prevalence(recall, false_alarm, p),
            "fp_per_tp": expected_fp_per_tp(recall, false_alarm, p),
        }
        for p in prevalences
    ]
