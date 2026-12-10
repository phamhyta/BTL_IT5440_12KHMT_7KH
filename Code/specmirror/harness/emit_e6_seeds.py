"""Reconstruction-seed variance, and whether the RQ1 gap survives it.

RQ1 rests on ONE reconstruction sample per unit at temperature 0, while
RQ3 averages five regeneration seeds, so the F1 gap between SpecMirror and the best judge is
never compared against reconstruction noise. This resamples the reconstruction at
temperature 0.2 with five seeds and asks whether the reported gap exceeds the spread.

Two rules apply here (as in emit_e1_nodoc and emit_rule_delta):

  MATCHED UNITS. A seed that is still filling, or whose lift failed on some unit, covers a
  different set. Every statistic below is computed on the units ALL seeds share, and the
  reported run is restricted to the same set, so a seed spread is never confused with a
  corpus difference.

  SHARED CLAUSES ARE NOT REQUIRED. Resampling the reconstruction is meant to change which
  clauses exist; that is the noise being measured. So units are matched and clauses are not.

The decisive comparison is the PAIRED per-unit one: for each seed, the signed-rank test over
the 69 paired per-unit correctness outcomes, Holm-corrected across the baselines, which is
the same analysis tab_rq1sig gives for the main-paper sample.

  uv run --extra cpg --extra corpus python -m specmirror.harness.emit_e6_seeds
"""

from __future__ import annotations

import argparse
import glob
import json
import math
from collections import defaultdict
from pathlib import Path

from specmirror.metrics.bootstrap import cliffs_delta, holm_bonferroni, mcnemar_exact, wilcoxon_p
from specmirror.harness._stores import require_stores

BASELINE = Path("data/runs/rq1_full.jsonl")
PATTERN = "data/runs/rq1_full_t*_s*.jsonl"
OUT = Path("data/runs/e6_seeds.json")
FLAG = ("violation", "anomaly")
REFERENCE = "specmirror"
JUDGES = ("b1", "b2", "b5", "b6")


def _rows(p: str | Path) -> list[dict]:
    p = Path(p)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def per_unit_correct(rows: list[dict], units: set[str]) -> dict:
    """{method: {unit_id: 0|1}} -- a unit is correct when its flag matches its label.

    The label is the unit's measured gt_holds, taken once per unit rather than per clause so
    a five-clause unit cannot vote five times on its own label.
    """
    flagged: dict = defaultdict(lambda: defaultdict(bool))
    truth: dict = {}
    for r in rows:
        if r["unit_id"] not in units:
            continue
        flagged[r["method"]][r["unit_id"]] |= r["outcome"] in FLAG
        truth[r["unit_id"]] = bool(r["gt_holds"])
    return {m: {u: int(f != truth[u]) for u, f in d.items()} for m, d in flagged.items()}


def f1_fa(rows: list[dict], units: set[str], method: str) -> tuple[float, float]:
    flag: dict = defaultdict(bool)
    truth: dict = {}
    for r in rows:
        if r["unit_id"] not in units or r["method"] != method:
            continue
        flag[r["unit_id"]] |= r["outcome"] in FLAG
        truth[r["unit_id"]] = bool(r["gt_holds"])
    tp = sum(1 for u, f in flag.items() if f and not truth[u])
    fp = sum(1 for u, f in flag.items() if f and truth[u])
    fn = sum(1 for u, f in flag.items() if not f and not truth[u])
    tn = sum(1 for u, f in flag.items() if not f and truth[u])
    p = tp / (tp + fp) if tp + fp else math.nan
    r_ = tp / (tp + fn) if tp + fn else math.nan
    f1 = 2 * p * r_ / (p + r_) if p == p and r_ == r_ and p + r_ > 0 else math.nan
    return f1, (fp / (fp + tn) if fp + tn else math.nan)


def _ms(v: list[float]) -> tuple[float, float]:
    v = [x for x in v if x == x]
    if not v:
        return (math.nan, math.nan)
    m = sum(v) / len(v)
    sd = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1)) if len(v) > 1 else 0.0
    return m, sd


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--min-units", type=int, default=40,
                    help="refuse to report if the matched set is smaller than this")
    a = ap.parse_args()

    if not require_stores(PATTERN, BASELINE, how={
            PATTERN: 'python -m specmirror.harness.run_rq1_full --recon-temperature 0.2 --recon-seed S',
            str(BASELINE): 'python -m specmirror.harness.run_rq1_full'}):
        return
    seed_files = sorted(glob.glob(PATTERN))
    if not seed_files:
        raise SystemExit(f"no seed stores matching {PATTERN} -- run run_rq1_full --recon-temperature 0.2 --recon-seed S")
    base = _rows(BASELINE)
    if not base:
        raise SystemExit(f"need {BASELINE} as the reported reference")
    seeds = {Path(f).stem.split("_s")[-1]: _rows(f) for f in seed_files}

    unit_sets = [{r["unit_id"] for r in v} for v in seeds.values()]
    unit_sets.append({r["unit_id"] for r in base})
    shared = set.intersection(*unit_sets)
    report: dict = {
        "seed_stores": {k: {"rows": len(v), "units": len({r["unit_id"] for r in v})}
                        for k, v in seeds.items()},
        "baseline_units": len({r["unit_id"] for r in base}),
        "matched_units": len(shared),
    }
    if len(shared) < a.min_units:
        report["status"] = (f"NOT REPORTABLE: only {len(shared)} units are shared by all "
                            f"{len(seeds)} seeds and the baseline, below the --min-units "
                            f"floor of {a.min_units}. The seeds are still filling.")
        OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(report["status"])
        print(f"wrote {OUT}")
        return

    methods = [REFERENCE, *JUDGES]
    per_method: dict = {}
    for m in methods:
        f1s, fas = [], []
        for v in seeds.values():
            f1, fa = f1_fa(v, shared, m)
            f1s.append(f1); fas.append(fa)
        bf1, bfa = f1_fa(base, shared, m)
        mf, sf = _ms(f1s)
        ma, sa = _ms(fas)
        per_method[m] = {"reported_F1": bf1, "reported_FA": bfa,
                         "seed_F1_mean": mf, "seed_F1_sd": sf,
                         "seed_FA_mean": ma, "seed_FA_sd": sa,
                         "per_seed_F1": dict(zip(seeds, f1s))}
    report["per_method"] = per_method

    # the claim under test: does the reported gap exceed reconstruction noise?
    ref = per_method[REFERENCE]
    gaps = {}
    for j in JUDGES:
        gap = ref["reported_F1"] - per_method[j]["reported_F1"]
        sd = ref["seed_F1_sd"]
        gaps[j] = {"reported_gap": gap, "reference_seed_sd": sd,
                   "gap_in_sd_units": (gap / sd) if sd and sd == sd and sd > 0 else None,
                   "survives_2sd": bool(sd == sd and sd > 0 and gap > 2 * sd)}
    report["gap_vs_seed_noise"] = gaps

    # paired per-unit significance, per seed, Holm-corrected across judges
    sig: dict = {}
    for sname, v in seeds.items():
        corr = per_unit_correct(v, shared)
        if REFERENCE not in corr:
            continue
        units = sorted(set(corr[REFERENCE]))
        raw, detail = [], {}
        for j in JUDGES:
            if j not in corr:
                continue
            x = [corr[REFERENCE][u] for u in units if u in corr[j]]
            y = [corr[j][u] for u in units if u in corr[j]]
            p = mcnemar_exact(x, y)  # exact; Wilcoxon kept below for reference
            raw.append(p)
            detail[j] = {"p": p, "p_wilcoxon": wilcoxon_p(x, y), "cliffs_delta": cliffs_delta(x, y),
                         "ref_wins": sum(1 for xi, yi in zip(x, y) if xi > yi),
                         "judge_wins": sum(1 for xi, yi in zip(x, y) if yi > xi),
                         "ties": sum(1 for xi, yi in zip(x, y) if xi == yi)}
        adj = holm_bonferroni(raw)
        for j, p_adj in zip([j for j in JUDGES if j in detail], adj):
            detail[j]["p_adj"] = p_adj
            detail[j]["significant"] = bool(p_adj == p_adj and p_adj < 0.05)
        sig[sname] = detail
    report["paired_significance_per_seed"] = sig

    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"matched units: {len(shared)}  (baseline {report['baseline_units']}, "
          f"seeds {[d['units'] for d in report['seed_stores'].values()]})\n")
    print(f"{'method':12} {'rep F1':>8} {'seed F1':>16} {'rep FA':>8} {'seed FA':>16}")
    for m in methods:
        d = per_method[m]
        print(f"{m:12} {d['reported_F1']:>8.3f} {d['seed_F1_mean']:>9.3f}+-{d['seed_F1_sd']:.3f} "
              f"{d['reported_FA']:>8.3f} {d['seed_FA_mean']:>9.3f}+-{d['seed_FA_sd']:.3f}")
    print(f"\nreported gap vs reconstruction noise (sd = {ref['seed_F1_sd']:.3f}):")
    for j, d in gaps.items():
        n = d["gap_in_sd_units"]
        print(f"  vs {j:4} gap {d['reported_gap']:+.3f} = "
              f"{(f'{n:.2f} sd' if n is not None else '-- sd'):>8}  "
              f"{'survives 2 sd' if d['survives_2sd'] else 'INSIDE 2 sd'}")
    print(f"\npaired significance per seed (Holm across {len(JUDGES)} judges):")
    for sname, detail in sig.items():
        wins = [j for j, d in detail.items() if d.get("significant")]
        print(f"  seed {sname}: significantly beats {wins or 'NONE'}")
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
