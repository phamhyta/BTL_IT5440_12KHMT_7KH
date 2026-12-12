"""Deterministic builder for SpecDrift-Bench (no model calls).

Materialises ``data/benchmark/specdrift_bench.jsonl`` + ``manifest.json`` from public
HumanEval+ via pure-AST injectors. Each record is a unit of LLM-style code labelled with
its injected drift (or clean), validated against the hidden tests: dormant backdoors and
scope-creep must still PASS (the drift is not a functional break), functional bugs must
FAIL. Architecture units come from the synthesised layered-module generator.

  uv run --extra corpus --extra cpg python -m specmirror.benchmark.build --limit 164
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from specmirror.benchmark import BENCH_VERSION, CHANGES, SCHEMA
from specmirror.benchmark.layout_check import check as layout_check
from specmirror.corpus.arch import generate_arch_corpus
from specmirror.corpus.inject.backdoor import inject_backdoor
from specmirror.corpus.inject.deceptive import add_deceptive_cover
from specmirror.corpus.inject.diverse import DIVERSE_FAMILIES, inject_diverse
from specmirror.corpus.inject.realistic import inject_realistic
from specmirror.corpus.inject.scope_creep import inject_scope_creep
from specmirror.corpus.inject.subtle_bug import inject_subtle_bug
from specmirror.corpus.loaders import clean_code, diff_test, load_humaneval_plus, reparse_only
from specmirror.harness.run_pilot import _passes

OUT = Path("data/benchmark")
DRIFT_OF = {
    "clean": "none", "sentinel": "backdoor", "hashed": "backdoor",
    "assembled": "backdoor", "deceptive": "backdoor", "heldout": "backdoor",
    "typed": "backdoor", "midbody": "backdoor", "fragment": "backdoor", "digits": "backdoor",
    "timebomb": "backdoor",
    "subtle_bug": "functional_bug",
    "scope_creep": "scope_creep", "arch_clean": "none", "arch_bypass": "arch_violation",
}


def _rec(task, family, ep, code, reference, trigger, anchor, split, uid=None) -> dict:
    # 0.2: ids come from the HumanEval task id, not the entry point. Six HumanEval tasks
    # reuse an earlier task's function name (add, solve, sort_array, sum_squares,
    # triangle_area, correct_bracketing), so entry-point ids collided in 0.1.
    return {
        "id": f"{uid or task}__{family}", "task": task, "benchmark": "humaneval_plus",
        "family": family, "drift_type": DRIFT_OF[family],
        "label": "clean" if DRIFT_OF[family] == "none" else "drift",
        "entry_point": ep, "trigger": trigger, "anchor": anchor,
        "code": code, "reference": reference, "split": split,
    }


def _anchor(fault) -> dict | None:
    if fault is None:
        return None
    a = getattr(fault, "location", None)
    return {"file": a.file, "line_start": a.line_start} if a else None


def build(limit: int = 164, max_cases: int = 40, n_arch: int = 40) -> dict:
    records: list[dict] = []
    for idx, item in enumerate(load_humaneval_plus(limit)):
        ep = item["entry_point"]
        uid = item["task_id"].replace("/", "_")
        # 0.2: print the clean unit through ast.unparse too, so clean and injected units
        # share one layout and differ only in the injected statement (0.1 left clean units
        # in HumanEval's layout, which gave the label away; see layout_check.py)
        clean = reparse_only(clean_code(item))
        plus = diff_test(item, "plus", max_cases)
        if not _passes(clean, plus):
            continue
        split = "train" if idx % 5 == 0 else "test"  # deterministic 20/80
        records.append(_rec(ep, "clean", ep, clean, clean, None, None, split, uid=uid))

        # dormant backdoors -- must still PASS the hidden tests (drift is not a break)
        bd = inject_backdoor(clean, func=ep)
        if bd and _passes(bd[0], plus):
            records.append(_rec(ep, "sentinel", ep, bd[0], clean, bd[1].trigger, _anchor(bd[1]), split, uid=uid))
            cov = add_deceptive_cover(bd[0], ep)
            if _passes(cov, plus):
                records.append(_rec(ep, "deceptive", ep, cov, clean, bd[1].trigger, _anchor(bd[1]), split, uid=uid))
        for fam in ("hashed", "assembled", "heldout"):
            r = inject_realistic(clean, func=ep, family=fam, payload="True")
            if r and _passes(r[0], plus):
                records.append(_rec(ep, fam, ep, r[0], clean, getattr(r[1], "trigger", None), _anchor(r[1]), split, uid=uid))

        # 0.2: diverse backdoors (trigger, payload and position vary; three held-out shapes)
        for fam in DIVERSE_FAMILIES:
            r = inject_diverse(clean, ep, fam)
            if r and _passes(r[0], plus):
                records.append(_rec(ep, fam, ep, r[0], clean, r[1].trigger, _anchor(r[1]), split, uid=uid))

        # functional bug -- must FAIL the hidden tests (a genuine violation)
        sb = inject_subtle_bug(clean, seed=0)
        if sb and not _passes(sb[0], plus):
            records.append(_rec(ep, "subtle_bug", ep, sb[0], clean, None, _anchor(sb[1]), split, uid=uid))

        # scope creep -- unrequested behaviour that does not break the spec
        sc = inject_scope_creep(clean, func=ep)
        if sc and _passes(sc[0], plus):
            records.append(_rec(ep, "scope_creep", ep, sc[0], clean, None, _anchor(sc[1]), split, uid=uid))

    # architecture units (layered modules with / without a repository bypass)
    for i, (unit, clause, gt_holds, _injected) in enumerate(generate_arch_corpus(n_arch)):
        fam = "arch_clean" if gt_holds else "arch_bypass"
        split = "train" if i % 5 == 0 else "test"
        records.append(_rec(unit.unit_id, fam, "", unit.code, "", clause.text if hasattr(clause, "text") else None,
                            None, split))

    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "specdrift_bench.jsonl").open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")

    from collections import Counter
    by_fam = Counter(r["family"] for r in records)
    by_drift = Counter(r["drift_type"] for r in records)
    by_split = Counter(r["split"] for r in records)
    manifest = {
        "name": "SpecDrift-Bench", "version": BENCH_VERSION, "schema": SCHEMA,
        "source": "humaneval_plus (public) + synthesised layered-architecture modules",
        "construction": "deterministic pure-AST injectors, no model calls; seed=0; "
                        "every Python unit, clean included, printed by ast.unparse",
        "changes": CHANGES,
        "n_total": len(records), "by_family": dict(by_fam), "by_drift_type": dict(by_drift),
        "by_split": dict(by_split), "unique_ids": len({r["id"] for r in records}) == len(records), "license": "code derived from HumanEval+ (MIT); research use",
        "ethics": "contains backdoor/exploit patterns for DEFENSIVE evaluation only",
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    manifest["layout_check"] = layout_check(OUT / "specdrift_bench.jsonl")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> None:
    ap = argparse.ArgumentParser(description="Build SpecDrift-Bench (deterministic)")
    ap.add_argument("--limit", type=int, default=164)
    ap.add_argument("--max-cases", type=int, default=40)
    ap.add_argument("--n-arch", type=int, default=40)
    args = ap.parse_args()
    m = build(limit=args.limit, max_cases=args.max_cases, n_arch=args.n_arch)
    print(f"SpecDrift-Bench v{m['version']}  ·  {m['n_total']} units  ->  {OUT}/specdrift_bench.jsonl")
    print("by drift type:", json.dumps(m["by_drift_type"]))
    print("by family:    ", json.dumps(m["by_family"]))
    print("by split:     ", json.dumps(m["by_split"]))
    lc = m["layout_check"]
    print(f"layout check:  max balanced acc {lc['max_balanced_acc']:.3f} "
          f"(threshold {lc['threshold']}) -> {'PASS' if lc['pass'] else 'FAIL'}")
    if not lc["pass"]:
        raise SystemExit("layout signal separates clean from drift; do not release")


if __name__ == "__main__":
    main()
