"""RQ4 (resumable): Shapley attribution of decision quality to five players.

The players are four experts, with the regeneration expert split into its behavioural
and structural sub-channels -- execution (exec), graph-invariant (arch), decomposition
(dec), behavioural regeneration (reg) and structural regeneration (struct). The coalition value v(S) is the fraction of
units the auditor decides CORRECTLY when only experts in S are active, over a combined
corpus that exercises every expert: functional clean/bug units (exec, dec), layered
clean/bypass units (arch), and backdoor units (reg). A unit is correct iff a clean
unit raises no violation/anomaly, a bug/bypass unit raises a violation, and a backdoor
unit raises an anomaly. Shapley values (exact, $2^5$ coalitions) then say how much each
expert contributes. Checkpointed per (coalition, unit) to ``data/runs/rq4_shapley.jsonl``.

  uv run --extra corpus --extra cpg --extra llm \
      python -m specmirror.harness.run_rq4_shapley --nf 15 --na 10 --nb 15
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from specmirror.config import build_backbone, build_regenerators
from specmirror.corpus.arch import generate_arch_corpus
from specmirror.corpus.loaders import load_humaneval_plus
from specmirror.experts import native_panel
from specmirror.experts.regeneration import RegenerationExpert
from specmirror.harness.run_pilot import _variants
from specmirror.metrics import shapley_values
from specmirror.pipeline import audit_unit
from specmirror.reconstruction.lift import lift
from specmirror.reconstruction.static_clauses import extract_constant_branch_clauses
from specmirror.types import REG, AuditUnit, GateOutcome, RunConfig

STORE = Path("data/runs/rq4_shapley.jsonl")
# `reg` and `struct` are SEPARATE players. E_reg has two sub-channels -- the
# behavioural per-clause check and the structural novel-construct check. Toggling both
# from `reg` alone would make phi_reg the joint credit of two interventions, so each is
# its own player. `struct` is inert without `reg` by construction: the
# structural check reads the K regenerations as its reference distribution, so a
# coalition holding `struct` alone contributes nothing. Shapley handles that correctly
# -- it is a player whose whole value is interaction.
STRUCT = "struct"
EXPERTS = ["exec", "arch", "dec", "reg", STRUCT]


def _key(S) -> str:
    return "+".join(sorted(S)) or "none"


def _load() -> dict:
    done: dict = {}
    if STORE.exists():
        for line in STORE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[(r["coalition"], r["unit_id"])] = r["correct"]
    return done


def _append(rec: dict) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with STORE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def _build_corpus(nf: int, na: int, nb: int, backbone, max_cases: int):
    """Return [(unit, clauses, expected)] with expected in {trust, violation, anomaly}."""
    corpus = []
    for item in load_humaneval_plus(max(nf, nb)):
        for suffix, code, holds, injected, track in _variants(item, 0, max_cases):
            unit = AuditUnit(unit_id=f"shap_{suffix}", benchmark="humaneval_plus", code=code,
                             generator_id="canonical")
            try:
                _i, clauses = lift(unit, backbone)
            except Exception:
                continue
            clauses = clauses + extract_constant_branch_clauses(unit.code, unit.unit_id)
            if track == "rq3" and len([u for u in corpus if u[2] == "anomaly"]) < nb:
                corpus.append((unit, clauses, "anomaly"))
            elif track == "rq1" and suffix.endswith("_clean") and \
                    len([u for u in corpus if u[2] == "trust" and "clean" in u[0].unit_id]) < nf:
                corpus.append((unit, clauses, "trust"))
            elif track == "rq1" and injected and \
                    len([u for u in corpus if u[2] == "violation" and "arch" not in u[0].unit_id]) < nf:
                corpus.append((unit, clauses, "violation"))
    for unit, clause, gt_holds, injected in generate_arch_corpus(na):  # arch: exercises E_arch
        corpus.append((unit, [clause], "trust" if gt_holds else "violation"))
    return corpus


def _correct(verdicts, expected) -> int:
    outs = {v.outcome for v in verdicts}
    if expected == "trust":
        return int(GateOutcome.VIOLATION not in outs and GateOutcome.ANOMALY not in outs)
    if expected == "violation":
        return int(GateOutcome.VIOLATION in outs)
    return int(GateOutcome.ANOMALY in outs)  # anomaly


def run(nf: int = 15, na: int = 10, nb: int = 15, max_cases: int = 40) -> dict:
    backbone = build_backbone()
    regen_pool = build_regenerators()
    corpus = _build_corpus(nf, na, nb, backbone, max_cases)
    done = _load()

    from itertools import combinations
    coalitions = [frozenset(c) for k in range(len(EXPERTS) + 1) for c in combinations(EXPERTS, k)]
    for S in coalitions:
        ck = _key(S)
        cfg = RunConfig(structural=(STRUCT in S))
        natives = [e for e in native_panel() if e.name in S]  # struct is not a native
        regen = RegenerationExpert(regen_pool, K=cfg.K) if REG in S else None
        for unit, clauses, expected in corpus:
            if (ck, unit.unit_id) in done:
                continue
            try:
                implied = ""
                verdicts = audit_unit(unit, clauses, natives, cfg, regen=regen, implied_prompt=implied)
            except Exception:
                continue
            c = _correct(verdicts, expected)
            _append({"coalition": ck, "unit_id": unit.unit_id, "correct": c})
            done[(ck, unit.unit_id)] = c

    # value table v(S) = correct / total
    totals: dict = {}
    counts: dict = {}
    for (ck, _uid), c in done.items():
        totals[ck] = totals.get(ck, 0) + c
        counts[ck] = counts.get(ck, 0) + 1
    vals = {ck: (totals[ck] / counts[ck]) for ck in counts}

    def v(S):
        return vals.get(_key(S), 0.0)

    phi = shapley_values(EXPERTS, v)
    return {"shapley": phi, "v_full": v(frozenset(EXPERTS)), "v_empty": v(frozenset()),
            "n_units": counts.get(_key(frozenset(EXPERTS)), 0)}


def main() -> None:
    ap = argparse.ArgumentParser(description="RQ4 Shapley expert attribution")
    ap.add_argument("--nf", type=int, default=15)
    ap.add_argument("--na", type=int, default=10)
    ap.add_argument("--nb", type=int, default=15)
    ap.add_argument("--max-cases", type=int, default=40)
    args = ap.parse_args()
    r = run(nf=args.nf, na=args.na, nb=args.nb, max_cases=args.max_cases)
    print(f"\nRQ4 Shapley (v_full={r['v_full']:.3f}, v_empty={r['v_empty']:.3f}, N={r['n_units']})")
    print("-" * 36)
    tot = sum(r["shapley"].values()) or 1.0
    for e in EXPERTS:
        s = r["shapley"][e]
        print(f"  {e:<6} {s:+.3f}   ({100 * s / tot:.0f}% of decided)")


if __name__ == "__main__":
    main()
