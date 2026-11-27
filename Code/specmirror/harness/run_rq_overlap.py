"""Overlapping routing and the quorum tau: a test of Prop. 1.

With the default panel, exactly one native expert is routed per clause on every corpus,
so groundedness is 0 or 1 whatever the weights, Prop. 1(a) and (b) collapse to that
expert's own rates, and tau is inert. Adding E_pbt (experts/pbt.py) puts a SECOND
behavioural expert in domain for the same clauses, so gnd takes intermediate values and tau
becomes a real dial between coverage and trusted-clause faithfulness.

What is measured, per tau in {0.25, 0.5, 0.75, 1.0}, on the RQ1 conformance corpus:
  routed_2plus  fraction of clauses routed to more than one native expert -- if this is 0,
                the experiment did not happen and no tau number means anything
  coverage      fraction of clauses the native channel decides (holds or violated)
  TF            trusted-clause faithfulness: of clauses it TRUSTS, the fraction that hold
  unit_FA       fraction of clean units with at least one flagged clause
and against them Prop. 1's own bound computed from the measured per-expert rates.

Reconstruction is a cache hit, so this costs no API calls beyond the RQ1 runs.

  uv run --extra corpus --extra cpg --extra llm --extra dev python -m \
      specmirror.harness.run_rq_overlap --limit 164
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from specmirror.config import build_backbone
from specmirror.corpus.loaders import CORPORA
from specmirror.experts import native_panel
from specmirror.harness.run_pilot import _variants
from specmirror.reconstruction.lift import lift
from specmirror.reconstruction.static_clauses import extract_constant_branch_clauses
from specmirror.router import aggregate_native, route
from specmirror.types import NATIVE_EXPERTS, AuditUnit, NativeVerdict, RunConfig
from specmirror.harness._stores import require_stores

STORE = Path("data/runs/overlap_routing.jsonl")
OUT = Path("data/runs/overlap_tau_sweep.json")
TAUS = (0.25, 0.5, 0.75, 1.0)


def _rows(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def collect(limit: int, corpus: str, max_cases: int) -> None:
    """Record each clause's per-expert verdicts ONCE; tau is applied afterwards.

    The expert verdicts do not depend on tau, so running the panel once and sweeping tau
    over the stored verdicts is not a shortcut -- it is the only way to be sure every tau
    sees identical evidence.
    """
    backbone = build_backbone()
    panel = native_panel(pbt=True)
    done = {(r["unit_id"], r["clause_id"]) for r in _rows(STORE)}
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with STORE.open("a", encoding="utf-8") as fh:
        for item in CORPORA[corpus](limit):
            for suffix, code, holds, _inj, track in _variants(item, 0, max_cases):
                if track != "rq1":
                    continue
                unit = AuditUnit(unit_id=suffix, benchmark=corpus, code=code,
                                 generator_id="canonical")
                try:
                    _implied, clauses = lift(unit, backbone)
                except Exception:
                    continue
                clauses = clauses + extract_constant_branch_clauses(unit.code, unit.unit_id)
                for c in clauses:
                    if (unit.unit_id, c.clause_id) in done:
                        continue
                    # E_pbt needs the unit's source and entry point to infer strategies;
                    # the clause payload is how a routed expert sees the unit at domain time.
                    c.payload.setdefault("_unit_code", unit.code)
                    c.payload.setdefault("entry_point", item["entry_point"])
                    routed = route(c, panel)
                    verdicts = [e.check(c, unit) for e in routed]
                    fh.write(json.dumps({
                        "unit_id": unit.unit_id, "clause_id": c.clause_id,
                        "gt_holds": bool(holds),
                        "routed": [e.name for e in routed],
                        "verdicts": {v.expert: v.verdict for v in verdicts},
                    }) + "\n")
                    fh.flush()


def _verdict_objs(rec: dict):
    from specmirror.types import ExpertVerdict
    return [ExpertVerdict(expert=k, verdict=v) for k, v in rec["verdicts"].items()]


def sweep(rows: list[dict], eps: dict) -> dict:
    n = len(rows)
    routed_2plus = sum(1 for r in rows
                       if len([x for x in r["routed"] if x in NATIVE_EXPERTS]) > 1)
    per_expert: dict = defaultdict(lambda: {"eps_num": 0, "eps_den": 0, "beta_num": 0, "beta_den": 0})
    for r in rows:
        for name, v in r["verdicts"].items():
            d = per_expert[name]
            if not r["gt_holds"]:
                d["eps_den"] += 1
                d["eps_num"] += 1 if v == NativeVerdict.HOLDS.value else 0
            else:
                d["beta_den"] += 1
                d["beta_num"] += 1 if v == NativeVerdict.VIOLATED.value else 0
    rates = {k: {"eps": (d["eps_num"] / d["eps_den"]) if d["eps_den"] else float("nan"),
                 "beta": (d["beta_num"] / d["beta_den"]) if d["beta_den"] else float("nan"),
                 "n_neg": d["eps_den"], "n_pos": d["beta_den"]}
             for k, d in sorted(per_expert.items())}

    out = {"n_clauses": n, "routed_to_2plus_native_experts": routed_2plus,
           "routed_2plus_fraction": routed_2plus / n if n else float("nan"),
           "per_expert_rates": rates, "taus": {}}
    for tau in TAUS:
        decided = trusted = trusted_holds = 0
        wrong_trust = alarm_pos = neg_total = pos_total = 0
        flagged_units: set = set()
        clean_units: set = set()
        for r in rows:
            sigma, _gnd = aggregate_native(_verdict_objs(r), eps, tau)
            if r["gt_holds"]:
                clean_units.add(r["unit_id"])
                pos_total += 1
                if sigma is NativeVerdict.VIOLATED:
                    alarm_pos += 1
            else:
                neg_total += 1
                if sigma is NativeVerdict.HOLDS:
                    wrong_trust += 1
            if sigma in (NativeVerdict.HOLDS, NativeVerdict.VIOLATED):
                decided += 1
            if sigma is NativeVerdict.HOLDS:
                trusted += 1
                trusted_holds += 1 if r["gt_holds"] else 0
            if sigma is NativeVerdict.VIOLATED and r["gt_holds"]:
                flagged_units.add(r["unit_id"])
        out["taus"][str(tau)] = {
            "coverage": decided / n if n else float("nan"),
            "trusted_clauses": trusted,
            "TF": trusted_holds / trusted if trusted else float("nan"),
            "clean_unit_FA": len(flagged_units) / len(clean_units) if clean_units else float("nan"),
            # Prop. 1(a) is about P[sigma_N = holds | NOT sat]: trusting a violated clause.
            "trust_of_violated": (wrong_trust / neg_total) if neg_total else float("nan"),
            # Prop. 1(b) is about P[sigma_N = violated | sat]: alarming on a satisfied one.
            "alarm_on_satisfied": (alarm_pos / pos_total) if pos_total else float("nan"),
        }

    # The groundedness distribution is what makes an inert tau diagnosable rather than
    # merely observed: tau can only bite on clauses whose gnd falls strictly between the
    # tau values being swept. If every gnd is 0 or 1, no tau can change anything, and the
    # reason is the aggregation rather than the corpus.
    gnds = []
    for r in rows:
        _sigma, g = aggregate_native(_verdict_objs(r), eps, 1.0)
        gnds.append(g)
    strictly_between = [g for g in gnds if 0.0 < g < 1.0]
    out["gnd_distribution"] = {
        "at_0": sum(1 for g in gnds if g == 0.0),
        "at_1": sum(1 for g in gnds if g == 1.0),
        "strictly_between": len(strictly_between),
        "distinct_intermediate_values": sorted({round(g, 4) for g in strictly_between})[:12],
        "tau_can_bite_on": len(strictly_between),
    }
    # Prop. 1's bounds, PER ROUTING SET. The proposition says "consider the clauses routed
    # to a native panel route_N(clause), with each expert's rates measured on THEM", so both
    # bounds are statements about one routing set at a time. Pooling eps across all clauses
    # and taking a global min makes (a) look violated -- the min would come from an expert
    # (arch, eps = 0) that is not routed to the clauses being bounded. Pooling (b) the same
    # way dilutes P[violated|sat] with clauses no alarming expert ever saw, which makes it
    # fall below max beta. Both artefacts are of the pooling, not of the theory.
    groups: dict = defaultdict(lambda: {"rows": [], "experts": ()})
    for r in rows:
        key = tuple(sorted(x for x in r["routed"] if x in NATIVE_EXPERTS))
        if not key:
            continue
        groups[key]["rows"].append(r)
        groups[key]["experts"] = key

    per_set = {}
    for key, g in sorted(groups.items(), key=lambda kv: -len(kv[1]["rows"])):
        gr = g["rows"]
        # each expert's rates measured ON THIS ROUTING SET, as the proposition requires
        local = {}
        for name in key:
            neg = [r for r in gr if not r["gt_holds"] and name in r["verdicts"]]
            pos = [r for r in gr if r["gt_holds"] and name in r["verdicts"]]
            local[name] = {
                "eps": (sum(1 for r in neg if r["verdicts"][name] == NativeVerdict.HOLDS.value)
                        / len(neg)) if neg else float("nan"),
                "beta": (sum(1 for r in pos if r["verdicts"][name] == NativeVerdict.VIOLATED.value)
                         / len(pos)) if pos else float("nan"),
                "n_neg": len(neg), "n_pos": len(pos),
            }
        neg_all = [r for r in gr if not r["gt_holds"]]
        pos_all = [r for r in gr if r["gt_holds"]]
        meas = {}
        for tau in TAUS:
            wt = sum(1 for r in neg_all
                     if aggregate_native(_verdict_objs(r), eps, tau)[0] is NativeVerdict.HOLDS)
            ap = sum(1 for r in pos_all
                     if aggregate_native(_verdict_objs(r), eps, tau)[0] is NativeVerdict.VIOLATED)
            meas[str(tau)] = {
                "trust_of_violated": wt / len(neg_all) if neg_all else float("nan"),
                "alarm_on_satisfied": ap / len(pos_all) if pos_all else float("nan"),
            }
        e_vals = [v["eps"] for v in local.values() if v["eps"] == v["eps"]]
        b_vals = [v["beta"] for v in local.values() if v["beta"] == v["beta"]]
        bound_a = min(e_vals) if e_vals else float("nan")
        lo_b = max(b_vals) if b_vals else float("nan")
        hi_b = sum(b_vals) if b_vals else float("nan")
        m1 = meas["1.0"]
        per_set["+".join(key)] = {
            "n_clauses": len(gr), "n_neg": len(neg_all), "n_pos": len(pos_all),
            "local_rates": local,
            "measured": meas,
            "bound_a_at_tau_1_min_eps": bound_a,
            "a_holds_at_tau_1": (m1["trust_of_violated"] <= bound_a + 1e-9)
                                if (m1["trust_of_violated"] == m1["trust_of_violated"]
                                    and bound_a == bound_a) else None,
            "bound_b_interval": [lo_b, hi_b],
            "b_holds_at_tau_1": (lo_b - 1e-9 <= m1["alarm_on_satisfied"] <= hi_b + 1e-9)
                                if (m1["alarm_on_satisfied"] == m1["alarm_on_satisfied"]
                                    and lo_b == lo_b) else None,
        }
    out["prop1_per_routing_set"] = per_set
    out["prop1_second_expert_remark"] = {
        "claim": "at a full quorum a second routed expert tightens (a) only if its eps is below the incumbent's",
        "eps_exec_pooled": rates.get("exec", {}).get("eps"),
        "eps_pbt_pooled": rates.get("pbt", {}).get("eps"),
        "pbt_tightens_a": (rates.get("pbt", {}).get("eps", 1.0)
                           < rates.get("exec", {}).get("eps", 0.0)),
        "beta_pbt_pooled": rates.get("pbt", {}).get("beta"),
        "pbt_is_refutation_sound_so_adds_nothing_to_b": rates.get("pbt", {}).get("beta") == 0.0,
    }
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--limit", type=int, default=164)
    ap.add_argument("--corpus", choices=sorted(CORPORA), default="humaneval_plus")
    ap.add_argument("--max-cases", type=int, default=40)
    ap.add_argument("--analyse-only", action="store_true")
    a = ap.parse_args()
    if not a.analyse_only:
        collect(a.limit, a.corpus, a.max_cases)
    if not require_stores(STORE, how='python -m specmirror.harness.run_rq_overlap'):
        return
    rows = _rows(STORE)
    if not rows:
        raise SystemExit(f"no data in {STORE}")
    # Weight E_pbt by its OWN measured acceptance error on this corpus. Leaving it out of
    # the dict makes eq:mix weight it 1.0 -- the largest possible weight for the expert
    # whose rate is worst -- so the first pass measures the rate and the second uses it.
    eps = dict(RunConfig().eps)
    measured = sweep(rows, eps)["per_expert_rates"]
    for name, r in measured.items():
        if name not in eps and r["eps"] == r["eps"]:
            eps[name] = r["eps"]
    rep = sweep(rows, eps)
    rep["eps_used"] = eps
    OUT.write_text(json.dumps(rep, indent=2), encoding="utf-8")

    print(f"\nclauses: {rep['n_clauses']}   routed to >1 native expert: "
          f"{rep['routed_to_2plus_native_experts']} ({rep['routed_2plus_fraction']:.3f})")
    if rep["routed_to_2plus_native_experts"] == 0:
        print("NO clause was routed to two native experts: the quorum is still trivial and "
              "no tau number below means anything.")
    print(f"\n{'expert':8} {'eps':>7} {'beta':>7} {'n_neg':>7} {'n_pos':>7}")
    for k, v in rep["per_expert_rates"].items():
        print(f"{k:8} {v['eps']:>7.3f} {v['beta']:>7.3f} {v['n_neg']:>7} {v['n_pos']:>7}")
    print(f"\n{'tau':>5} {'coverage':>9} {'TF':>7} {'trusted':>8} {'unitFA':>7} "
          f"{'P[hold|~sat]':>13} {'P[viol|sat]':>12}")
    for tau, d in rep["taus"].items():
        print(f"{tau:>5} {d['coverage']:>9.3f} {d['TF']:>7.3f} {d['trusted_clauses']:>8} "
              f"{d['clean_unit_FA']:>7.3f} {d['trust_of_violated']:>13.3f} "
              f"{d['alarm_on_satisfied']:>12.3f}")
    r2 = rep["prop1_second_expert_remark"]
    print(f"\nProp. 1 remark: a second expert tightens (a) only if its eps is lower.")
    print(f"  eps_exec {r2['eps_exec_pooled']:.3f} vs eps_pbt {r2['eps_pbt_pooled']:.3f} -> "
          f"E_pbt {'TIGHTENS' if r2['pbt_tightens_a'] else 'does NOT tighten'} (a)")
    print(f"  beta_pbt {r2['beta_pbt_pooled']:.3f} -> refutation-sound, so it adds nothing to (b): "
          f"{r2['pbt_is_refutation_sound_so_adds_nothing_to_b']}")
    print(f"\nProp. 1 bounds PER ROUTING SET (the proposition is stated per route_N(clause)):")
    print(f"  {'routed set':22} {'n':>5} {'P[hold|~sat]':>13} {'<= min eps':>11} {'(a)':>5} "
          f"{'P[viol|sat]':>12} {'in [maxB,sumB]':>16} {'(b)':>5}")
    for name, d in rep["prop1_per_routing_set"].items():
        m = d["measured"]["1.0"]
        ok_a = "ok" if d["a_holds_at_tau_1"] else ("--" if d["a_holds_at_tau_1"] is None else "FAIL")
        ok_b = "ok" if d["b_holds_at_tau_1"] else ("--" if d["b_holds_at_tau_1"] is None else "FAIL")
        lo, hi = d["bound_b_interval"]
        print(f"  {name:22} {d['n_clauses']:>5} {m['trust_of_violated']:>13.3f} "
              f"{d['bound_a_at_tau_1_min_eps']:>11.3f} {ok_a:>5} "
              f"{m['alarm_on_satisfied']:>12.3f} {('[%.3f,%.3f]' % (lo, hi)):>16} {ok_b:>5}")
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
