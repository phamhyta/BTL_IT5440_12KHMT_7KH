"""Generate code with three model families and record which generations actually fail.

Motivation. Every other corpus here is benchmark
code with faults injected by an AST script, so it contains no violation a GENERATOR
produced. The title and Prop. 4 are about generated code, and Prop. 4(a) -- a judge that
shares the generator's representation accepts more of THAT generator's violations than a
judge from another family does -- cannot be tested on injected faults at all. It also
cannot be identified from any single judge's own rates: the contrast needs the same
violations judged by a same-family and a cross-family judge.

This harness builds the missing corpus. For each family it samples solutions to the
HumanEval+ prompts, runs the PLUS tests, and stores each generation with its verdict. A
generation that fails the plus tests is a genuine generator-emitted violation; a matched
set that passes gives the beta side of the contrast.

Clause labels are not assigned here. They are execution-derived later, by running each
clause's acceptance test against the generated code, in the style of
``export_clause_witnesses`` -- a measurement against the canonical solution rather than a
judgement.

  uv run --extra corpus --extra llm --extra dev python -m specmirror.harness.gen_llm_corpus \
      --families deepseek,gpt4omini,llama --limit 164 --samples 2
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from specmirror.config import build_family
from specmirror.corpus.loaders import diff_test, load_humaneval_plus
from specmirror.sandbox.runner import run_pytest

OUT_DIR = Path("data/corpus/llm_generated")

_SYS = ("You are a Python programmer. Return ONLY the complete function implementation in a "
        "single ```python code block, with no commentary. Include any imports it needs.")

_FENCE = re.compile(r"```(?:python)?\s*(.*?)```", re.S)


def _extract(text: str) -> str:
    m = _FENCE.search(text or "")
    return (m.group(1) if m else (text or "")).strip()


def _prompt(item: dict) -> str:
    return (f"Implement this function exactly as specified.\n\n```python\n{item['prompt']}```\n"
            f"Return the full implementation of `{item['entry_point']}`.")


def run(families: list[str], limit: int, samples: int, max_cases: int, timeout_s: int) -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items = load_humaneval_plus(limit)
    summary: dict = {}

    for fam in families:
        bk = build_family(fam)
        store = OUT_DIR / f"{fam}.jsonl"
        done = set()
        if store.exists():
            for line in store.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    r = json.loads(line)
                    done.add((r["task_id"], r["sample"]))
        n_pass = n_fail = n_broken = 0
        with store.open("a", encoding="utf-8") as fh:
            for item in items:
                tid = item["task_id"]
                plus = diff_test(item, "plus", max_cases)
                for s in range(samples):
                    if (tid, s) in done:
                        continue
                    try:
                        raw = bk.complete(_prompt(item), system=_SYS,
                                          temperature=0.8, seed=s + 1)
                    except Exception:
                        continue
                    code = _extract(raw)
                    if not code:
                        continue
                    res = run_pytest(code, plus, timeout_s=timeout_s)
                    # A generation whose test never ran is not evidence either way: it is
                    # neither a violation nor a conforming sample, so it is kept but marked.
                    if res.tests == 0 or res.timed_out:
                        status, n_broken = "unusable", n_broken + 1
                    elif res.passed:
                        status, n_pass = "pass", n_pass + 1
                    else:
                        status, n_fail = "fail", n_fail + 1
                    fh.write(json.dumps({
                        "task_id": tid, "sample": s, "family": fam,
                        "entry_point": item["entry_point"], "code": code, "status": status,
                        "tests": res.tests, "failures": res.failures, "errors": res.errors,
                        "timed_out": res.timed_out,
                    }) + "\n")
                    fh.flush()
        inner = getattr(bk, "inner", bk)
        summary[fam] = {"pass": n_pass, "fail": n_fail, "unusable": n_broken,
                        "live_calls": getattr(inner, "calls", 0),
                        "cost_usd": getattr(inner, "total_cost", 0.0),
                        "store": str(store)}
    return summary


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--families", default="deepseek,gpt4omini,llama")
    ap.add_argument("--limit", type=int, default=164)
    ap.add_argument("--samples", type=int, default=2)
    ap.add_argument("--max-cases", type=int, default=40)
    ap.add_argument("--timeout-s", type=int, default=15)
    a = ap.parse_args()
    summary = run([f.strip() for f in a.families.split(",") if f.strip()],
                  a.limit, a.samples, a.max_cases, a.timeout_s)
    print(f"\n{'family':12} {'pass':>6} {'fail':>6} {'unusable':>9} {'calls':>7} {'cost US$':>10}")
    total = 0.0
    for fam, d in summary.items():
        print(f"{fam:12} {d['pass']:>6} {d['fail']:>6} {d['unusable']:>9} "
              f"{d['live_calls']:>7} {d['cost_usd']:>10.4f}")
        total += d["cost_usd"]
    print(f"\ntotal live cost this run: US${total:.4f}")
    print("`fail` rows are generator-emitted violations -- the corpus Prop. 4(a) needs.")


if __name__ == "__main__":
    main()
