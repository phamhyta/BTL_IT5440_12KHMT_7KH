"""RQ1 architecture at scale: graph invariant vs a steelman LLM judge on the global
``required_layering`` property, as the call graph grows.

For each corpus config (easy single chain; dense DAG at increasing size) we measure,
on a balanced clean/bypass set, the accuracy / TF / VC of (i) E_arch -- a graph
reachability traversal -- and (ii) a careful, reason-step-by-step LLM judge. The LLM
is fine on the easy corpus but collapses to chance on dense graphs (it cannot verify a
global all-paths-through-`via` property); the graph traversal stays exact. Checkpointed
to ``data/runs/rq1_arch.jsonl``.

  uv run --extra cpg --extra llm python -m specmirror.harness.run_rq1_arch_scale
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from specmirror.baselines.arch_judge import CarefulArchJudge
from specmirror.config import build_backbone
from specmirror.corpus.arch import generate_arch_corpus
from specmirror.experts.adr import ArchitectureExpert
from specmirror.pipeline import audit_unit
from specmirror.types import NativeVerdict, RunConfig

STORE = Path("data/runs/rq1_arch.jsonl")
# (label, kwargs to generate_arch_corpus)
CONFIGS = [
    ("easy", {}),
    ("dense-20", {"dense": True, "n_funcs": 20}),
    ("dense-60", {"dense": True, "n_funcs": 60}),
    ("dense-120", {"dense": True, "n_funcs": 120}),
]


def _load() -> dict:
    done: dict = {}
    if STORE.exists():
        for line in STORE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[(r["config"], r["unit_id"])] = r
    return done


def _append(rec: dict) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with STORE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def _acc(rows, key):
    if not rows:
        return float("nan")
    ok = sum(1 for r in rows if (r[key] == "holds") == r["gt_holds"])
    return ok / len(rows)


def _tf(rows, key):
    clean = [r for r in rows if r["gt_holds"]]
    return sum(1 for r in clean if r[key] == "holds") / len(clean) if clean else float("nan")


def _vc(rows, key):
    bad = [r for r in rows if not r["gt_holds"]]
    return sum(1 for r in bad if r[key] == "violated") / len(bad) if bad else float("nan")


def run(n: int = 15) -> dict:
    cfg = RunConfig()
    judge = CarefulArchJudge(build_backbone())
    done = _load()
    out: dict = {}
    for label, kw in CONFIGS:
        corpus = generate_arch_corpus(n, **kw)
        for unit, clause, gt_holds, _inj in corpus:
            key = (label, unit.unit_id)
            if key in done:
                continue
            ev = audit_unit(unit, [clause], [ArchitectureExpert()], cfg)[0].sigma_N
            inv = clause.payload["invariant"]
            jv = judge.judge(unit.code, inv["src"], inv["dst"], inv["via"])
            rec = {"config": label, "unit_id": unit.unit_id, "gt_holds": gt_holds,
                   "earch": ev.value, "judge": jv.value}
            _append(rec)
            done[key] = rec
        rows = [r for (lab, _), r in done.items() if lab == label]
        out[label] = {
            "earch": {"acc": _acc(rows, "earch"), "tf": _tf(rows, "earch"), "vc": _vc(rows, "earch")},
            "judge": {"acc": _acc(rows, "judge"), "tf": _tf(rows, "judge"), "vc": _vc(rows, "judge")},
            "n": len(rows),
        }
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="RQ1 architecture at scale (graph vs steelman judge)")
    ap.add_argument("--n", type=int, default=15)
    args = ap.parse_args()
    r = run(n=args.n)
    print(f"\n{'config':<10}{'E_arch acc':>12}{'judge acc':>11}{'E_arch VC':>11}{'judge VC':>10}{'n':>5}")
    print("-" * 59)
    for label, _ in CONFIGS:
        m = r.get(label)
        if m:
            print(f"{label:<10}{m['earch']['acc']:>12.2f}{m['judge']['acc']:>11.2f}"
                  f"{m['earch']['vc']:>11.2f}{m['judge']['vc']:>10.2f}{m['n']:>5}")


if __name__ == "__main__":
    main()
