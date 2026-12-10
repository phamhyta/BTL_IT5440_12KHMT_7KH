"""Statistics for the experiment tables: bootstrap CIs, Wilcoxon + Holm, Cliff's delta.

Implements the analysis described in the paper: mean over seeds with a 95% bootstrap CI
(10^4 resamples), paired Wilcoxon signed-rank with Holm-Bonferroni correction,
and Cliff's delta effect size with the standard thresholds.
"""

from __future__ import annotations

from typing import Callable, Sequence

import numpy as np
from scipy import stats


def bootstrap_ci(
    values: Sequence[float],
    *,
    statistic: Callable = np.mean,
    n_resamples: int = 10000,
    alpha: float = 0.05,
    seed: int = 0,
) -> tuple[float, float, float]:
    """Return (point estimate, lo, hi) for a percentile bootstrap CI. Deterministic
    for a fixed seed."""
    arr = np.asarray(list(values), dtype=float)
    if arr.size == 0:
        return (float("nan"), float("nan"), float("nan"))
    point = float(statistic(arr))
    if arr.size == 1:
        return (point, point, point)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, arr.size, size=(n_resamples, arr.size))
    boot = statistic(arr[idx], axis=1)
    lo = float(np.quantile(boot, alpha / 2))
    hi = float(np.quantile(boot, 1 - alpha / 2))
    return (point, lo, hi)


def _cliffs_magnitude(d: float) -> str:
    d = abs(d)
    if d <= 0.147:
        return "negligible"
    if d <= 0.33:
        return "small"
    if d <= 0.474:
        return "medium"
    return "large"


def cliffs_delta(a: Sequence[float], b: Sequence[float]) -> tuple[float, str]:
    """Cliff's delta = (#(a>b) - #(a<b)) / (|a||b|), with a magnitude label.
    delta in [-1, 1]; positive means ``a`` tends to exceed ``b``."""
    aa = np.asarray(list(a), dtype=float)
    bb = np.asarray(list(b), dtype=float)
    if aa.size == 0 or bb.size == 0:
        return (float("nan"), "undefined")
    diff = aa[:, None] - bb[None, :]
    gt = int((diff > 0).sum())
    lt = int((diff < 0).sum())
    delta = (gt - lt) / (aa.size * bb.size)
    return (delta, _cliffs_magnitude(delta))


def wilcoxon_p(x: Sequence[float], y: Sequence[float]) -> float:
    """Two-sided paired Wilcoxon signed-rank p-value. Returns nan if undefined
    (e.g. all paired differences are zero -- scipy then yields a degenerate value)."""
    d = np.asarray(list(x), dtype=float) - np.asarray(list(y), dtype=float)
    if d.size == 0 or np.allclose(d, 0.0):
        return float("nan")
    try:
        return float(stats.wilcoxon(list(x), list(y)).pvalue)
    except ValueError:
        return float("nan")


def mcnemar_exact(x: Sequence[float], y: Sequence[float]) -> float:
    """Two-sided exact McNemar p for paired binary outcomes (1 = correct).

    Only the discordant pairs carry information: with ``b`` units where only ``x`` is
    correct and ``c`` where only ``y`` is, the test is a two-sided binomial test of
    ``b`` out of ``b + c`` against 1/2. On binary data the signed-rank test reduces to
    the same comparison, but through a normal approximation that is loose when ``b + c``
    is small (21 pairs against B3 in RQ1). Returns nan when there is no discordant pair.
    """
    b = sum(1 for u, v in zip(x, y) if u > v)
    c = sum(1 for u, v in zip(x, y) if v > u)
    if b + c == 0:
        return float("nan")
    return float(stats.binomtest(b, b + c, 0.5).pvalue)


def clopper_pearson(k: int, n: int, level: float = 0.95) -> tuple[float, float]:
    """Exact (Clopper-Pearson) interval for a binomial proportion ``k/n``.

    Used when a rate is compared with a fixed threshold such as the alarm budget: the
    comparison is settled by the upper limit (to claim a rate is within a threshold) or
    the lower limit (to claim it exceeds one), not by the point estimate.
    """
    if n == 0:
        return (float("nan"), float("nan"))
    a = 1 - level
    lo = 0.0 if k == 0 else float(stats.beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(stats.beta.ppf(1 - a / 2, k + 1, n - k))
    return (lo, hi)


def paired_diff_ci(x: Sequence[float], y: Sequence[float], level: float = 0.95
                   ) -> tuple[float, float, float]:
    """Difference in accuracy ``mean(x) - mean(y)`` with an exact interval conditional
    on the number of discordant pairs ``d``: the Clopper-Pearson interval for the share
    of discordant pairs won by ``x``, mapped through ``(2 * share - 1) * d / n``. This is
    the interval that matches :func:`mcnemar_exact` (it excludes 0 exactly when the
    test rejects at ``1 - level``, up to the two-sided convention)."""
    n = min(len(list(x)), len(list(y)))
    b = sum(1 for u, v in zip(x, y) if u > v)
    c = sum(1 for u, v in zip(x, y) if v > u)
    d = b + c
    if n == 0:
        return (float("nan"),) * 3
    diff = (b - c) / n
    if d == 0:
        return (diff, 0.0, 0.0)
    lo, hi = clopper_pearson(b, d, level)
    return (diff, (2 * lo - 1) * d / n, (2 * hi - 1) * d / n)


def holm_bonferroni(pvals: Sequence[float]) -> list[float]:
    """Holm-Bonferroni step-down adjusted p-values, in the input order."""
    m = len(pvals)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: pvals[i])
    adjusted = [0.0] * m
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * pvals[i])
        adjusted[i] = min(running, 1.0)
    return adjusted

def cohens_kappa(a: Sequence[bool], b: Sequence[bool]) -> tuple[float, float]:
    """Cohen's kappa and raw agreement for two binary labellings of the same items.

    Returns ``(kappa, raw_agreement)``. Kappa corrects raw agreement for the agreement
    two labellers would reach by chance given their own marginals, which matters here
    because the labels are heavily skewed: on a pool where almost everything is
    violated, two labellers who both say "violated" nearly always agree ~90% of the
    time while carrying no information.

    Degenerate case: when both labellers use exactly one class, chance agreement is 1
    and kappa is undefined (0/0). We return ``nan`` rather than 0.0, because perfect
    agreement on a constant is not "no better than chance" -- it is a case the
    statistic cannot speak about.

    In the paper the symbol kappa denotes clause coverage; this is Cohen's agreement.
    """
    if len(a) != len(b):
        raise ValueError(f"labellings differ in length: {len(a)} vs {len(b)}")
    n = len(a)
    if n == 0:
        return float("nan"), float("nan")
    agree = sum(1 for x, y in zip(a, b) if x == y)
    po = agree / n
    pa1, pb1 = sum(a) / n, sum(b) / n
    pe = pa1 * pb1 + (1 - pa1) * (1 - pb1)
    if pe >= 1.0:
        return float("nan"), po
    return (po - pe) / (1 - pe), po
