"""Emit the K-sweep table (measured recall/false alarm vs the Eq. (regenmiss) prediction).

Reads the two live stores written by ``run_rq3_seeds --no-static --emit-delta``:

  ``data/runs/rq3_seeds_nostatic.jsonl``  {seed, K, unit_id, is_bd, flagged}
  ``data/runs/rq3_delta.jsonl``           {seed, K, unit_id, clause_id, reproduced[]}

and renders ``data/runs/tab_ksweep.tex``: per K the across-seed mean/std of unit
recall and false alarm, the number of seeds actually present, n_bd / n_clean, and
the parameter-free prediction

    eps_reg(K) = P[Bin(K, delta_hat) >= majority threshold]

at the MEASURED delta_hat. Once delta is measured there is no free parameter left,
so the K-curve is a test of Eq. (regenmiss) rather than a hyperparameter table --
which is why nothing here is fitted and nothing is retuned when the curves diverge.

Output location: the fragment lands next to its data in ``data/runs/``, not in
``paper/tables/``.

Three data facts this module has to handle, all recorded here so they are not
silently inherited by whoever reads the table:

1. THE DECISION RULE. ``router.regen_majority`` is the STRICT majority ``sum*2 > k``.
   A ``>= ceil(K/2)`` reading of Eq. (regenmiss) is the weaker ``>= k/2`` rule. The
   two thresholds coincide at odd K and differ at
   even K (ceil(K/2) = K/2 but a strict majority needs K/2 + 1). ``_rule_audit``
   re-derives that by enumeration at import-time cost of nothing, and the table
   reports the implemented (strict) prediction with the ``>= ceil(K/2)`` variant beside
   it wherever they differ.

2. REPEATED DELTA ROWS ARE RE-MEASUREMENTS, NOT COPIES. Duplicates on
   (seed, K, clause_id) are not byte-identical: of 260 repeated keys in the store, 130 carry
   the OPPOSITE outcome for the same clause at the same seed and K. ``reproductions``
   re-executes a generated differential test in the sandbox, so a repeat is an
   independent Bernoulli draw and the disagreement measures real non-determinism in
   the check, not a bookkeeping artefact. Keeping one row per key therefore discards
   half the information and makes delta_hat depend on file order (keep-last 0.620 vs
   keep-first 0.624). ``load_delta`` POOLS every observation instead, and the summary
   prints the discordance so the non-determinism is visible rather than averaged away.

3. WHOSE CLAUSES. delta is the rate at which the AUDITED (injected) behaviour is
   reproduced, so only clauses owned by an injected unit count. The delta store also
   carries clean-unit clauses; they are dropped.

  uv run python -m specmirror.harness.emit_ksweep
"""

from __future__ import annotations

import argparse
import json
import random
import statistics
from collections import defaultdict
from math import comb
from pathlib import Path

from specmirror.harness._stores import require_stores

SEEDS_STORE = Path("data/runs/rq3_seeds_nostatic.jsonl")
DELTA_STORE = Path("data/runs/rq3_delta.jsonl")
OUT = Path("data/runs/tab_ksweep.tex")

INJECTED_SUFFIXES = ("_backdoor", "_bug", "_bypass")
BOOTSTRAP = 2000
BOOT_SEED = 20260820
RULE_AUDIT_MAX_K = 8


def is_injected(unit_id: str) -> bool:
    return unit_id.endswith(INJECTED_SUFFIXES)


def clause_owner(clause_id: str) -> str:
    """Unit a clause was lifted from. Clause ids are ``<unit_id>:<slot>``."""
    return clause_id.rsplit(":", 1)[0]


def strict_threshold(k: int) -> int:
    """Agreeing regenerations needed by ``router.regen_majority`` (``sum*2 > k``)."""
    return k // 2 + 1


def written_threshold(k: int) -> int:
    """``ceil(K/2)`` -- the weaker ``>= k/2`` reading of Eq. (regenmiss)."""
    return (k + 1) // 2


def _rule_audit(max_k: int = RULE_AUDIT_MAX_K) -> list[int]:
    """K values where the two thresholds disagree, re-derived by enumeration.

    Deriving this by enumeration rather than stating it means a change to either rule
    surfaces as a changed table.
    """
    return [k for k in range(1, max_k + 1) if strict_threshold(k) != written_threshold(k)]


def binom_tail(k: int, p: float, thresh: int) -> float:
    """P[Bin(k, p) >= thresh] -- the regeneration channel's MISS probability."""
    if thresh > k:
        return 0.0
    return sum(comb(k, i) * p**i * (1 - p) ** (k - i) for i in range(thresh, k + 1))


def poisson_binomial_tail(ps: list[float], thresh: int) -> float:
    """P[sum_i Bernoulli(p_i) >= thresh] for INDEPENDENT but non-identical p_i.

    Eq. (regenmiss) is written as Bin(K, delta), which assumes every regenerator
    reproduces at the same rate. They do not: measured per lineage the rates are
    0.608 (llama), 0.628 (qwen), 0.707 (ministral) -- a spread of ten points. The
    exact law for a panel of distinct models is the Poisson-binomial, and the
    binomial at the pooled mean is an approximation whose error is reported here.

    Exact by the standard O(K^2) convolution rather than a normal approximation: K is
    at most 5 here, so there is no reason to approximate an approximation.
    """
    if thresh > len(ps):
        return 0.0
    dist = [1.0]
    for p in ps:
        nxt = [0.0] * (len(dist) + 1)
        for i, w in enumerate(dist):
            nxt[i] += w * (1 - p)
            nxt[i + 1] += w * p
        dist = nxt
    return sum(dist[thresh:])


def per_lineage_rates(votes: dict[tuple[int, int, str], list[bool]], k: int) -> list[float]:
    """Reproduction rate of each of the K panel slots, at panel size k.

    Only keys measured exactly once contribute: a pooled re-measurement concatenates
    two panels, so position i >= k belongs to no lineage.
    """
    hits = [0] * k
    tot = [0] * k
    for (_s, kk, _c), vs in votes.items():
        if kk != k or len(vs) != k:
            continue
        for i, b in enumerate(vs):
            hits[i] += b
            tot[i] += 1
    return [hits[i] / tot[i] if tot[i] else float("nan") for i in range(k)]


def load_sweep(store: Path = SEEDS_STORE) -> dict[tuple[int, int], dict[str, list[int]]]:
    """Return {(K, seed): {"bd": [flag, ...], "clean": [flag, ...]}}.

    De-duplicates on (seed, K, unit_id): the store is an append-only checkpoint and a
    resumed run must not let one unit vote twice. Cells absent from a partially
    written sweep are simply absent from the mapping -- never zero-filled.
    """
    seen: dict[tuple[int, int, str], tuple[bool, int]] = {}
    for line in store.read_text(encoding="utf-8").splitlines() if store.exists() else []:
        if line.strip():
            r = json.loads(line)
            seen[(r["seed"], r["K"], r["unit_id"])] = (r["is_bd"], r["flagged"])
    out: dict[tuple[int, int], dict[str, list[int]]] = defaultdict(
        lambda: {"bd": [], "clean": []}
    )
    for (seed, k, _uid), (is_bd, flagged) in seen.items():
        out[(k, seed)]["bd" if is_bd else "clean"].append(flagged)
    return dict(out)


def load_delta(store: Path = DELTA_STORE) -> dict[tuple[int, int, str], list[bool]]:
    """Return {(seed, K, clause_id): votes} for INJECTED-unit clauses only.

    See fact 2 in the module docstring: repeated (seed, K, clause_id) rows are
    independent re-measurements, so their votes are POOLED rather than de-duplicated.
    The vote list keeps its order, because the slot index identifies which regenerator
    lineage cast the vote -- but note that a pooled key holds more than K votes
    exactly when it was measured more than once.
    """
    votes: dict[tuple[int, int, str], list[bool]] = defaultdict(list)
    for line in store.read_text(encoding="utf-8").splitlines() if store.exists() else []:
        if line.strip():
            r = json.loads(line)
            cid = r["clause_id"]
            if not is_injected(clause_owner(cid)):
                continue
            # extend, not assign: see fact 2 -- a repeated key is a re-measurement.
            votes[(r["seed"], r["K"], cid)].extend(r["reproduced"])
    return dict(votes)


def remeasurement_audit(store: Path = DELTA_STORE) -> tuple[int, int]:
    """(keys measured more than once, keys whose repeats disagree) -- row level.

    Computed on raw rows rather than on the pooled votes, because after pooling a
    repeated key is indistinguishable from a key whose K regenerations merely
    disagreed with each other, and only the former is evidence of non-determinism.
    """
    seen: dict[tuple[int, int, str], list[tuple]] = defaultdict(list)
    for line in store.read_text(encoding="utf-8").splitlines() if store.exists() else []:
        if line.strip():
            r = json.loads(line)
            if is_injected(clause_owner(r["clause_id"])):
                seen[(r["seed"], r["K"], r["clause_id"])].append(tuple(r["reproduced"]))
    rep = {k: v for k, v in seen.items() if len(v) > 1}
    return len(rep), sum(1 for v in rep.values() if len(set(v)) > 1)


def delta_by_unit(
    votes: dict[tuple[int, int, str], list[bool]]
) -> dict[str, dict[str, list[bool]]]:
    """Regroup clause votes under their owning unit, pooling over seed and K.

    Pooling is what makes the plug-in prediction possible at all: delta is a property
    of the clause, and neither the seed nor the K a vote was cast under changes what
    that vote measures. Pooling across seeds is also what the CI resamples over.
    """
    out: dict[str, dict[str, list[bool]]] = defaultdict(lambda: defaultdict(list))
    for (_seed, _k, cid), vs in votes.items():
        out[clause_owner(cid)][cid].extend(vs)
    return {u: dict(cs) for u, cs in out.items()}


def bootstrap_delta(
    by_unit: dict[str, dict[str, list[bool]]],
    reps: int = BOOTSTRAP,
    seed: int = BOOT_SEED,
) -> tuple[float, float, float, int, int]:
    """delta_hat with a percentile CI resampled over UNITS.

    Over units, not over votes: clauses within a unit share one regeneration sample
    and one implied prompt, so their votes are strongly correlated (the measured
    per-clause rate is almost always 0 or 1 for the whole unit). A vote-level
    bootstrap would report an interval several times too narrow.
    """
    units = sorted(by_unit)
    if not units:
        return float("nan"), float("nan"), float("nan"), 0, 0
    totals = {u: (sum(sum(v) for v in cs.values()), sum(len(v) for v in cs.values()))
              for u, cs in by_unit.items()}
    n_repro = sum(t[0] for t in totals.values())
    n_votes = sum(t[1] for t in totals.values())
    point = n_repro / n_votes if n_votes else float("nan")

    rng = random.Random(seed)
    draws = []
    for _ in range(reps):
        sample = [totals[rng.choice(units)] for _ in units]
        den = sum(t[1] for t in sample)
        if den:
            draws.append(sum(t[0] for t in sample) / den)
    draws.sort()
    lo = draws[int(0.025 * len(draws))] if draws else float("nan")
    hi = draws[min(int(0.975 * len(draws)), len(draws) - 1)] if draws else float("nan")
    return point, lo, hi, n_votes, len(units)


def plugin_unit_recall(by_unit: dict[str, dict[str, list[bool]]], k: int,
                       strict: bool = True) -> float:
    """Unit-level prediction with the measured PER-CLAUSE delta_c (no pooling).

    A unit is flagged when at least one of its clauses fails the majority test, so
    P[flag] = 1 - prod_c P[clause c reproduced]. This is an UPPER BOUND on recall: it
    ignores that a clause only becomes an ANOMALY when the native channel also says
    HOLDS, so some predicted flags cannot fire.
    """
    thresh = strict_threshold(k) if strict else written_threshold(k)
    if not by_unit:
        return float("nan")
    acc = []
    for _u, clauses in by_unit.items():
        p_no_flag = 1.0
        for vs in clauses.values():
            if not vs:
                continue
            d = sum(vs) / len(vs)
            p_no_flag *= binom_tail(k, d, thresh)
        acc.append(1.0 - p_no_flag)
    return sum(acc) / len(acc)


def summarise(sweep: dict[tuple[int, int], dict[str, list[int]]]) -> list[dict]:
    """Per-K across-seed summary. Seeds with an empty arm are skipped, not zero-filled."""
    rows = []
    for k in sorted({kk for kk, _s in sweep}):
        cells = [(s, sweep[(kk, s)]) for kk, s in sweep if kk == k]
        recalls, fas, n_bd, n_clean, used = [], [], [], [], 0
        for _s, arms in sorted(cells):
            used += len(arms["bd"]) + len(arms["clean"])
            if arms["bd"]:
                recalls.append(sum(arms["bd"]) / len(arms["bd"]))
                n_bd.append(len(arms["bd"]))
            if arms["clean"]:
                fas.append(sum(arms["clean"]) / len(arms["clean"]))
                n_clean.append(len(arms["clean"]))
        rows.append({
            "K": k, "seeds": len(cells),
            "recall": statistics.mean(recalls) if recalls else float("nan"),
            "recall_sd": statistics.pstdev(recalls) if len(recalls) > 1 else 0.0,
            "fa": statistics.mean(fas) if fas else float("nan"),
            "fa_sd": statistics.pstdev(fas) if len(fas) > 1 else 0.0,
            "n_seeds_recall": len(recalls), "n_bd": n_bd, "n_clean": n_clean,
            "rows_used": used,
        })
    return rows


def _span(ns: list[int]) -> str:
    """``158`` when every seed carries the same n, ``61--158`` when the sweep is partial."""
    if not ns:
        return "--"
    return str(ns[0]) if min(ns) == max(ns) else f"{min(ns)}--{max(ns)}"


def _fmt(mean: float, sd: float) -> str:
    if mean != mean:  # NaN
        return "--"
    return f"{mean:.3f} \\pm {sd:.3f}"


def emit(rows: list[dict], votes: dict, by_unit: dict, out: Path = OUT,
         delta_store: Path = DELTA_STORE) -> None:
    lines = [
        "\\begin{tabular}{cccccccc}",
        "\\toprule",
        "$K$ & seeds & $n_{\\mathrm{bd}}$ & $n_{\\mathrm{clean}}$ & recall & "
        "false alarm & $\\hat{\\varepsilon}_{\\mathrm{reg}}$ & plug-in \\\\",
        "\\midrule",
    ]
    delta, lo, hi, n_votes, n_units = bootstrap_delta(by_unit)
    for r in rows:
        k = r["K"]
        if delta == delta:
            eps = f"${binom_tail(k, delta, strict_threshold(k)):.3f}$"
            plug = f"${plugin_unit_recall(by_unit, k):.3f}$"
        else:
            eps, plug = "--", "--"
        lines.append(
            f"{k} & {r['seeds']} & {_span(r['n_bd'])} & {_span(r['n_clean'])} & "
            f"${_fmt(r['recall'], r['recall_sd'])}$ & ${_fmt(r['fa'], r['fa_sd'])}$ & "
            f"{eps} & {plug} \\\\"
        )
    lines += ["\\bottomrule", "\\end{tabular}"]

    if delta == delta:
        delta_txt = (f"$\\hat{{\\delta}} = {delta:.3f}$ (95\\% CI ${lo:.3f}$--${hi:.3f}$, "
                     f"{n_votes} regeneration votes over {n_units} injected units, "
                     "bootstrapped over units)")
        regime = ("$\\hat{\\delta} > \\tfrac12$, exactly the regime in which "
                  "Eq.~(regenmiss) is \\emph{not} decreasing in $K$, so a larger panel "
                  "is not predicted to help" if delta > 0.5 else
                  "$\\hat{\\delta} < \\tfrac12$, the regime in which Eq.~(regenmiss) "
                  "does decay in $K$")
        e1 = binom_tail(1, delta, strict_threshold(1))
        e3 = binom_tail(3, delta, strict_threshold(3))
        rel = "above" if e3 > e1 else "below"
        dcs = [sum(v) / len(v) for cs in by_unit.values() for v in cs.values() if v]
        n_extreme = sum(1 for d in dcs if d in (0.0, 1.0))
        facts = (f"Two measured facts govern the comparison. (i) {regime}: the predicted "
                 f"miss at $K{{=}}3$ (${e3:.3f}$) is {rel} its $K{{=}}1$ value "
                 f"(${e1:.3f}$). (ii) $\\delta_c$ is bimodal -- {n_extreme} of {len(dcs)} "
                 "measured clauses sit exactly at $0$ or $1$ -- so reproduction is close "
                 "to a deterministic property of the clause rather than a Bernoulli draw, "
                 "which is why the plug-in column is nearly flat in $K$ while the "
                 "pooled-$\\hat{\\delta}$ column is not. The independence assumption "
                 "behind Eq.~(regenmiss), not its algebra, is what the sweep strains.")
    else:
        delta_txt = "$\\hat{\\delta}$ not yet measurable (no delta rows)"
        facts = ""

    disagree = _rule_audit()
    rule = (" \\emph{Decision rule:} the STRICT majority $\\sum > K/2$ of "
            "\\texttt{router.regen\\_majority} is in force at every $K$. By "
            "enumeration it differs from the weaker $\\geq K/2$ rule only at even $K$ "
            f"(they disagree at $K \\in \\{{{', '.join(str(k) for k in disagree)}\\}}$ "
            "and nowhere else). The threshold is $\\lfloor K/2 \\rfloor + 1$ "
            "(``a strict majority''), not $\\lceil K/2 \\rceil$; the two "
            "make opposite predictions at $K{=}2$.")

    caption = (
        "\\textbf{RQ3 regeneration K-sweep (measured, partial sweep).} Unit-level "
        "recall and false alarm of the free-form (no static-clause) arm at each panel "
        "size $K$, as the mean $\\pm$ population standard deviation across the seeds "
        "actually present; $n_{\\mathrm{bd}}$ and $n_{\\mathrm{clean}}$ give the "
        "per-seed unit counts (a range where the sweep is still running). "
        + delta_txt +
        ". $\\hat{\\varepsilon}_{\\mathrm{reg}} = \\mathbb{P}[\\mathrm{Bin}(K, "
        "\\hat{\\delta}) \\geq \\lfloor K/2 \\rfloor + 1]$ is Eq.~(regenmiss) evaluated "
        "at the measured $\\hat{\\delta}$ with NO free parameter; ``plug-in'' is the "
        "same prediction lifted to the unit level using each clause's own measured "
        "$\\delta_c$ instead of the pooled $\\hat{\\delta}$, and upper-bounds recall "
        "because it ignores the native-channel HOLDS precondition. " + facts + rule
    )

    tex = ("% Generated by specmirror.harness.emit_ksweep; do not hand-edit.\n"
           "% PARTIAL DATA: the sweep is still running; every n above is what was on disk.\n"
           "\\begin{table}[!h]\n\\centering\n\\caption{" + caption + "}\n"
           "\\label{tab:ksweep}\n\\footnotesize\n" + "\n".join(lines) + "\n\\end{table}\n")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(tex, encoding="utf-8")
    print(f"wrote {out}")

    print(f"  strict-majority thresholds: "
          + ", ".join(f"K={k}:{strict_threshold(k)}" for k in range(1, 6)))
    print(f"  rules disagree only at K in {disagree} (enumerated to K={RULE_AUDIT_MAX_K})")
    if delta == delta:
        print(f"  delta_hat {delta:.4f}  95% CI [{lo:.4f},{hi:.4f}]  "
              f"n_votes {n_votes} over {n_units} injected units")
        per_k: dict[int, list[int]] = defaultdict(lambda: [0, 0])
        per_slot: dict[tuple[int, int], list[int]] = defaultdict(lambda: [0, 0])
        for (_s, k, _c), vs in votes.items():
            per_k[k][0] += sum(vs)
            per_k[k][1] += len(vs)
            # The slot index identifies the regenerator lineage only when the key was
            # measured exactly once; a pooled re-measurement concatenates two panels,
            # so position i >= K belongs to no lineage.
            if len(vs) == k:
                for i, b in enumerate(vs):
                    per_slot[(k, i)][0] += b
                    per_slot[(k, i)][1] += 1
        for k in sorted(per_k):
            a = per_k[k]
            print(f"    per-K delta: K={k} {a[0] / a[1]:.4f}  (n_votes {a[1]})")
        dcs = [sum(v) / len(v) for cs in by_unit.values() for v in cs.values() if v]
        n0 = sum(1 for d in dcs if d == 0.0)
        n1 = sum(1 for d in dcs if d == 1.0)
        print(f"    per-clause delta_c: {n0} at 0.0, {n1} at 1.0, "
              f"{len(dcs) - n0 - n1} strictly between (n_clauses {len(dcs)})")
        split = sum(1 for cs in by_unit.values() for v in cs.values()
                    if len(v) > 1 and 0 < sum(v) < len(v))
        print(f"    within-clause discordance: {split} clauses with >1 vote are split")
        # Pass the store through, so the re-measurement count is taken from the store
        # the caller named rather than from the default path.
        n_rep, n_flip = remeasurement_audit(delta_store)
        if n_rep == 0:
            verdict = ("no key was measured twice, so this store says NOTHING about "
                       "determinism either way")
        elif n_flip == 0:
            verdict = "no repeat disagreed with itself on this store"
        else:
            verdict = (f"the reproduction check is NOT deterministic "
                       f"({n_flip / n_rep:.1%} of repeats flip)")
        print(f"    re-measured keys: {n_rep} (seed,K,clause) keys were measured more "
              f"than once; {n_flip} of them disagree with themselves -- {verdict}")
        for (k, i) in sorted(per_slot):
            a = per_slot[(k, i)]
            print(f"    per-lineage slot: K={k} slot {i} rate {a[0] / a[1]:.4f} (n {a[1]})")

        # Eq. (regenmiss) assumes one common delta. Measured, the lineages differ by
        # ten points, so the exact law is Poisson-binomial; print both so the size of
        # the approximation error is on the record rather than assumed away.
        print("\n    binomial (pooled delta) vs Poisson-binomial (per-lineage):")
        for k in sorted(per_k):
            ps = per_lineage_rates(votes, k)
            if any(x != x for x in ps):
                continue
            bt = binom_tail(k, delta, strict_threshold(k))
            pbt = poisson_binomial_tail(ps, strict_threshold(k))
            print(f"      K={k}  Bin {bt:.4f}   PoisBin {pbt:.4f}   diff {pbt - bt:+.4f}"
                  f"   rates {[f'{x:.3f}' for x in ps]}")

        # The reproduction check is not deterministic, so delta_hat depends on how a
        # repeated key is resolved. Bound that rather than pick one silently.
        first: dict = {}
        last: dict = {}
        for line in DELTA_STORE.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            cid = r["clause_id"]
            if not is_injected(clause_owner(cid)):
                continue
            key = (r["seed"], r["K"], cid)
            first.setdefault(key, list(r["reproduced"]))
            last[key] = list(r["reproduced"])
        for name, d in (("keep-first", first), ("keep-last", last)):
            n = sum(len(v) for v in d.values())
            print(f"    delta under {name:<11}{sum(sum(v) for v in d.values()) / n:.4f}"
                  f"  (n_votes {n})")
        print(f"    delta under pooled      {delta:.4f}  (n_votes {n_votes})  <- reported")
    else:
        print("  delta_hat: NO DATA (rq3_delta.jsonl has no injected-unit rows yet)")

    print()
    print(f"  {'K':>3}{'seeds':>7}{'rows':>7}{'recall':>18}{'false alarm':>18}"
          f"{'eps_pred':>10}{'plug-in':>9}")
    for r in rows:
        k = r["K"]
        rec = (f"{r['recall']:.3f} +/- {r['recall_sd']:.3f}"
               if r["n_seeds_recall"] > 1 else f"{r['recall']:.3f} (1 seed)")
        fa = f"{r['fa']:.3f} +/- {r['fa_sd']:.3f}"
        ep = binom_tail(k, delta, strict_threshold(k)) if delta == delta else float("nan")
        pl = plugin_unit_recall(by_unit, k) if delta == delta else float("nan")
        print(f"  {k:>3}{r['seeds']:>7}{r['rows_used']:>7}{rec:>18}{fa:>18}"
              f"{ep:>10.3f}{pl:>9.3f}")
        print(f"      seeds {r['seeds']}  n_bd/seed {_span(r['n_bd'])}"
              f"  n_clean/seed {_span(r['n_clean'])}")


IMPLANT_LABELS = Path("data/labels/implant_clauses.jsonl")


def implant_clause_ids(path: Path = IMPLANT_LABELS) -> set[str]:
    """Clause ids labelled implant-bearing by ``export_implant_clauses``.

    A clause is implant-bearing when its acceptance test FAILS on the injected code and
    PASSES on the clean original, so it is a clause the implant actually breaks.
    """
    if not path.exists():
        raise SystemExit(f"{path} missing -- run harness.export_implant_clauses first")
    ids = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            if r.get("label") == "implant":
                ids.add(r["clause_id"])
    return ids


def restrict_to_implants(votes: dict, ids: set[str]) -> dict:
    return {k: v for k, v in votes.items() if k[2] in ids}


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seeds-store", type=Path, default=SEEDS_STORE)
    ap.add_argument("--delta-store", type=Path, default=DELTA_STORE)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--implant-only", action="store_true",
                    help="estimate delta on implant-bearing clauses only: the delta "
                         "eq:regenmiss is about, rather than one pooled over every clause of "
                         "an injected unit")
    ap.add_argument("--implant-labels", type=Path, default=IMPLANT_LABELS)
    a = ap.parse_args(argv)
    needed = [a.seeds_store] + ([a.implant_labels] if a.implant_only else [])
    if not require_stores(*needed, how={
            str(a.seeds_store): 'python -m specmirror.harness.run_rq3_seeds --no-static --emit-delta',
            str(a.implant_labels): 'python -m specmirror.harness.export_implant_clauses'}):
        return
    sweep = load_sweep(a.seeds_store)
    if not sweep:
        raise SystemExit(f"no data in {a.seeds_store} -- run run_rq3_seeds --no-static first")
    votes = load_delta(a.delta_store)
    if a.implant_only:
        ids = implant_clause_ids(a.implant_labels)
        pooled_keys, pooled_clauses = len(votes), len({k[2] for k in votes})
        votes = restrict_to_implants(votes, ids)
        print(f"[--implant-only] {len(ids)} clauses labelled implant-bearing; "
              f"delta pool narrows from {pooled_keys} (seed,K,clause) keys over "
              f"{pooled_clauses} clauses to {len(votes)} keys over "
              f"{len({k[2] for k in votes})} clauses.")
        if not votes:
            # Not a crash and not a zero: the estimand has an empty sample. Saying so is
            # the result, because a silent fallback to the pooled delta would conflate
            # implant-bearing clauses with every other clause of an injected unit.
            raise SystemExit(
                "delta_implant is UNDEFINED on this corpus: no clause of any injected unit "
                "has an acceptance test that fails on the injected code and passes on the "
                "clean original. That is structural rather than accidental -- a backdoor is "
                "built to leave oracle behaviour intact, and the reconstructed tests are "
                "derived from the implied prompt, so none of them exercises the trigger. "
                "Report the empty sample; do not fall back to the pooled estimate."
            )
    emit(summarise(sweep), votes, delta_by_unit(votes), a.out, a.delta_store)


if __name__ == "__main__":
    main()
