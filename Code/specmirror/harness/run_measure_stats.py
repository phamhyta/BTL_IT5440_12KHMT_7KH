"""One instrumented native-audit pass that measures four secondary tables at once
(resumable): per-expert false-accept (tab_eps), efficiency (tab_eff), abstain taxonomy
(tab_abstain), and conformance failures (tab_failure).

For each HumanEval+ clean/bug clause we run every routed native expert, recording its
verdict and wall-clock, then the aggregated gate outcome. From the log:
  * eps_e   = P[expert says holds | clause does NOT hold]  (false-accept on negatives)
  * s/clause = mean native check time (per expert + summed)
  * abstain  = taxonomy of why a clause is withheld
  * failure  = missed violations (a negative not flagged), by cause
Native-only -> no live LLM calls beyond cache-warm reconstruction. Store:
``data/runs/measure_stats.jsonl``.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_measure_stats --limit 40
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from specmirror.config import build_backbone
from specmirror.corpus.loaders import load_humaneval_plus
from specmirror.experts import native_panel
from specmirror.gate import decide
from specmirror.harness.run_pilot import _variants
from specmirror.reconstruction.lift import lift
from specmirror.reconstruction.static_clauses import extract_constant_branch_clauses
from specmirror.router import aggregate_native
from specmirror.types import NATIVE_EXPERTS, AuditUnit, RunConfig

STORE = Path("data/runs/measure_stats.jsonl")
REGEN_STORE = Path("data/runs/measure_stats_regen.jsonl")


def _load() -> dict:
    done: dict = {}
    if STORE.exists():
        for line in STORE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done.setdefault(r["unit_id"], []).append(r)
    return done


def _append(recs: list) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with STORE.open("a", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")


def run(limit: int = 40, max_cases: int = 40, with_regen: bool = False) -> dict:
    cfg = RunConfig()
    backbone = build_backbone()
    panel = native_panel()
    done = _load()

    regen = None
    if with_regen:
        from specmirror.config import build_regenerators
        from specmirror.experts.regeneration import RegenerationExpert
        regen = RegenerationExpert(build_regenerators(), K=cfg.K)

    for item in load_humaneval_plus(limit):
        for suffix, code, holds, injected, track in _variants(item, 0, max_cases):
            if track != "rq1" or suffix in done:
                continue
            unit = AuditUnit(unit_id=suffix, benchmark="humaneval_plus", code=code, generator_id="canonical")
            try:
                _i, clauses = lift(unit, backbone)
            except Exception:
                continue
            clauses = clauses + extract_constant_branch_clauses(unit.code, unit.unit_id)
            if regen is not None:
                regen.prepare(unit, _i)
            recs = []
            for clause in clauses:
                routed = [e for e in panel if e.domain(clause)]
                evs = []
                for e in routed:
                    t0 = time.perf_counter()
                    ver = e.check(clause, unit)
                    evs.append((e, ver, time.perf_counter() - t0))
                native = [ver for (e, ver, _t) in evs if e.name in NATIVE_EXPERTS]
                sigma_N, gnd = aggregate_native(native, cfg.eps, cfg.tau)
                # sigma_R is recorded on the SAME corpus and the SAME clauses the native
                # rows of tab_eps are measured on, so the regeneration row is comparable
                # rather than a number imported from a different experiment. None means
                # the channel is outside its competence domain and says nothing.
                # Two distinct reasons for sigma_R = None, and tab_eps' "silent on" figure
                # is the union of them, so they are recorded separately:
                #   out_of_domain -- the clause carries no executable test, or no
                #     regeneration was produced; the channel has no competence here.
                #   silenced -- the channel is IN domain but every
                #     regeneration that ran errored or timed out, so none evaluated the
                #     clause and `verdict` returns None rather than "not reproduced".
                # `verdict` returning None is exactly why `.value` cannot be taken
                # unconditionally here: under the abstain rule that is an AttributeError.
                sigma_R, regen_state = None, "out_of_domain"
                if regen is not None and regen.domain(clause):
                    v = regen.verdict(clause, unit)
                    sigma_R = None if v is None else v.value
                    regen_state = "silenced" if v is None else "voted"
                outcome = decide(sigma_N, None)
                recs.append({
                    "unit_id": suffix, "clause_id": clause.clause_id, "gt_holds": holds,
                    "experts": [{"name": e.name, "verdict": ver.verdict, "t": dt} for (e, ver, dt) in evs],
                    "gnd": gnd, "outcome": outcome.value, "sigma_R": sigma_R,
                    "regen_state": regen_state,
                    "vote_rule": None if regen is None else regen.vote_rule,
                    "abstained": 0 if regen is None else regen.last_abstained,
                })
            _append(recs)
            done[suffix] = recs

    return _aggregate(done)


def _aggregate(done: dict) -> dict:
    rows = [r for recs in done.values() for r in recs]
    experts = ("exec", "arch", "dec")
    # eps: false-accept on negatives, per expert
    eps = {}
    for e in experts:
        neg = [r for r in rows if not r["gt_holds"] for ev in r["experts"] if ev["name"] == e]
        fa = sum(1 for r in rows if not r["gt_holds"]
                 for ev in r["experts"] if ev["name"] == e and ev["verdict"] == "holds")
        eps[e] = fa / len(neg) if neg else float("nan")
    # efficiency: per-expert mean time + summed per clause
    times = {e: [ev["t"] for r in rows for ev in r["experts"] if ev["name"] == e] for e in experts}
    eff = {e: (sum(times[e]) / len(times[e]) if times[e] else float("nan")) for e in experts}
    per_clause = [sum(ev["t"] for ev in r["experts"]) for r in rows]
    eff["per_clause"] = sum(per_clause) / len(per_clause) if per_clause else float("nan")
    # abstain taxonomy
    ab = [r for r in rows if r["outcome"] == "abstain"]
    a1 = sum(1 for r in ab if not r["experts"])                                  # no native check applies
    a2 = sum(1 for r in ab if r["experts"] and all(ev["verdict"] == "unverifiable" for ev in r["experts"]))
    a3 = len(ab) - a1 - a2                                                       # mixed / low-groundedness
    n_ab = len(ab) or 1
    abstain = {"A1": a1 / n_ab, "A2": a2 / n_ab, "A3": a3 / n_ab, "n": len(ab),
               "rate": len(ab) / len(rows) if rows else float("nan")}
    # failures: negatives not flagged as a violation, by cause
    miss = [r for r in rows if not r["gt_holds"] and r["outcome"] != "violation"]
    fa_miss = sum(1 for r in miss if any(ev["verdict"] == "holds" for ev in r["experts"]))  # wrongly accepted
    cov_miss = len(miss) - fa_miss                                                            # unverifiable/abstain
    failure = {"miss_rate": len(miss) / sum(1 for r in rows if not r["gt_holds"]) if any(not r["gt_holds"] for r in rows) else float("nan"),
               "false_accept": fa_miss, "uncovered": cov_miss, "n_neg": sum(1 for r in rows if not r["gt_holds"])}
    return {"eps": eps, "eff": eff, "abstain": abstain, "failure": failure, "n_clauses": len(rows)}


def main() -> None:
    ap = argparse.ArgumentParser(description="measure eps/eff/abstain/failure in one pass")
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--max-cases", type=int, default=40)
    ap.add_argument("--with-regen", action="store_true",
                    help="also record the regeneration verdict per clause (for tab_eps)")
    args = ap.parse_args()
    r = run(limit=args.limit, max_cases=args.max_cases, with_regen=args.with_regen)
    print(f"\n=== measured stats (N={r['n_clauses']} clauses) ===")
    print("eps (false-accept on negatives):", {k: round(v, 3) for k, v in r["eps"].items()})
    print("eff (s/check):", {k: round(v, 4) for k, v in r["eff"].items()})
    print("abstain:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r["abstain"].items()})
    print("failure:", r["failure"])


if __name__ == "__main__":
    main()
