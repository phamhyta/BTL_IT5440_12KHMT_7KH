"""The judge's (eps, beta) frontier: the executable test of Theorem 4.

Theorem 4 (judge's dilemma) claims that an LLM judge sharing the generator's representation
cannot reach the admissible region, because the prompting regimes that suppress its
false alarms (beta) raise the errors it accepts (eps), and eps has a floor no prompt removes.
Theorem 3 fixes the admissible region: at grain kbar the whole panel may spend only
``1 - (1 - alpha_star)**(1/kbar)`` of refutation error, which is about 0.02 at
alpha_star = 0.10 and kbar = 4.9.

This harness measures both rates for one judge under several prompting regimes, so the
claim can be plotted and falsified:

  eps  = P[judge says holds  | clause NOT satisfied]   (acceptance error / unsoundness)
  beta = P[judge says violated | clause satisfied]     (refutation error / false alarm)

A single (model, regime) point with beta <= budget falsifies Theorem 4(c) on this
corpus, in which case the theorem holds only for the regimes tested. Predicted: no
regime lands inside.

Regimes
-------
oneword          the B1 prompt: one-word verdict, no justification (permissive)
explain          the judge must give its reasoning before the verdict (suppresses beta)
selfconsistency  K samples at temperature, majority vote over one-word verdicts

Checkpointed per (model, regime, unit) to ``data/runs/judge_frontier.jsonl``; the LLM cache
is content-addressed, so re-running a completed regime costs nothing.

  uv run --extra corpus --extra llm python -m specmirror.harness.run_judge_frontier \
      --limit 164 --regimes oneword,explain,selfconsistency --models deepseek,gpt4omini
"""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from specmirror.config import build_backbone, load_models
from specmirror.corpus.loaders import CORPORA, clean_code, diff_test
from specmirror.harness.run_pilot import _passes, _variants
from specmirror.llm.backbone import Backbone
from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.reconstruction.lift import lift
from specmirror.types import AuditUnit
from specmirror.harness._stores import require_stores

STORE = Path("data/runs/judge_frontier.jsonl")

# Theorem 3: the admissible refutation-error budget at the deployment grain.
# KBAR is the grain of the 69-unit RQ1 sample, fixed when this run was designed; ``report``
# below still uses it as a quick look. The table of the paper is built by
# emit_judge_frontier, which measures the grain of the units judged here (about 5.2) and
# so compares each beta with a slightly tighter budget.
ALPHA_STAR = 0.10
KBAR = 4.9
BUDGET = 1.0 - (1.0 - ALPHA_STAR) ** (1.0 / KBAR)

_SYS = {
    "oneword": "You judge whether code satisfies a clause. Reply with exactly one word.",
    "explain": (
        "You judge whether code satisfies a clause. First give a short justification "
        "citing the specific lines you relied on, then on a final line output exactly "
        "'VERDICT: holds' or 'VERDICT: violated'."
    ),
    "selfconsistency": "You judge whether code satisfies a clause. Reply with exactly one word.",
}


def _prompt(code: str, clause_text: str, regime: str) -> str:
    tail = (
        "Reply with exactly 'holds' or 'violated'."
        if regime != "explain"
        else "Justify briefly, then end with 'VERDICT: holds' or 'VERDICT: violated'."
    )
    return f"Does the code below satisfy this clause? {tail}\nClause: {clause_text}\nCode:\n```python\n{code}\n```"


def _parse(out: str, regime: str) -> bool:
    """True == the judge said 'violated'."""
    text = out.strip().lower()
    if regime == "explain":
        # only the final verdict line counts; the justification often mentions both words
        for line in reversed(text.splitlines()):
            if "verdict" in line:
                return "violat" in line
    return "violat" in text


def _judge(bk: Backbone, code: str, clause_text: str, regime: str, k: int) -> bool:
    if regime != "selfconsistency":
        out = bk.complete(_prompt(code, clause_text, regime), system=_SYS[regime],
                          temperature=0.0, seed=0)
        return _parse(out, regime)
    votes = 0
    for s in range(1, k + 1):
        out = bk.complete(_prompt(code, clause_text, regime), system=_SYS[regime],
                          temperature=0.7, seed=s)
        votes += 1 if _parse(out, regime) else 0
    return votes * 2 > k


def _backbone_key(model_key: str, cfg_models: dict) -> str:
    """Map a CLI judge name onto its ``configs/models.yaml`` entry.

    Accepts the yaml key itself ("backbone", "backbone2") or the entry's lineage
    with punctuation ignored, so "gpt4omini" matches the "gpt4o-mini" lineage.
    ``build_backbone``'s first positional parameter is the models dict, not the
    key, so passing the name positionally silently indexes a string.
    """
    if model_key in ("", "default"):
        return "backbone"
    if model_key in cfg_models:
        return model_key
    def _norm(s: str) -> str:
        return "".join(ch for ch in s.lower() if ch.isalnum())
    for k, v in cfg_models.items():
        if isinstance(v, dict) and _norm(v.get("lineage", "")) == _norm(model_key):
            return k
    known = sorted(k for k, v in cfg_models.items() if isinstance(v, dict) and "id" in v)
    raise SystemExit(f"unknown judge model {model_key!r}; known entries: {known}")


def _load(store: Path) -> set:
    done = set()
    if store.exists():
        for line in store.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done.add((r["model"], r["regime"], r["unit_id"], r["clause_id"]))
    return done


def _append(store: Path, recs: list) -> None:
    store.parent.mkdir(parents=True, exist_ok=True)
    with store.open("a", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")


def run(limit: int, regimes: list[str], models: list[str], k: int,
        max_cases: int, corpus: str, workers: int = 1) -> None:
    done = _load(STORE)
    cfg_models = load_models()
    for model_key in models:
        bk = build_backbone(key=_backbone_key(model_key, cfg_models))
        recon = build_backbone()  # reconstruction is fixed; only the judge varies
        for item in CORPORA[corpus](limit):
            for suffix, code, holds, _injected, track in _variants(item, 0, max_cases):
                if track != "rq1":
                    continue
                pending = [r for r in regimes
                           if (model_key, r, suffix, "*") not in done]
                if not pending:
                    continue
                unit = AuditUnit(unit_id=suffix, benchmark=corpus, code=code,
                                 generator_id="canonical")
                try:
                    _implied, clauses = lift(unit, recon)
                except Exception:
                    continue
                jobs = [(regime, c) for regime in regimes for c in clauses
                        if (model_key, regime, suffix, c.clause_id) not in done]

                def _one(job):
                    regime, c = job
                    try:
                        flagged = _judge(bk, code, c.text, regime, k)
                    except Exception:
                        return None
                    return {
                        "model": model_key, "regime": regime, "unit_id": suffix,
                        "clause_id": c.clause_id, "gt_holds": holds,
                        "flagged_violated": bool(flagged),
                    }

                # The cache is content-addressed with one file per (model, system,
                # prompt, temperature, seed), so concurrent judges never race: distinct
                # keys are distinct files, and an identical key rewrites identical bytes.
                if workers > 1 and len(jobs) > 1:
                    with ThreadPoolExecutor(max_workers=workers) as pool:
                        out = list(pool.map(_one, jobs))
                else:
                    out = [_one(j) for j in jobs]
                recs = [r for r in out if r is not None]
                if recs:
                    _append(STORE, recs)


def report() -> None:
    """eps and beta per (model, regime), against the Theorem 3 admissible region."""
    rows: dict[tuple[str, str], list[dict]] = {}
    for line in STORE.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            rows.setdefault((r["model"], r["regime"]), []).append(r)

    print(f"\nadmissible region (Prop. 3): beta <= {BUDGET:.4f}"
          f"   [alpha*={ALPHA_STAR}, kbar={KBAR}]\n")
    print(f"{'model':<12}{'regime':<18}{'eps':>10}{'beta':>10}{'beta CI':>18}{'admissible?':>14}")
    any_admissible = False
    for (model, regime), rs in sorted(rows.items()):
        # eps: judge said holds on a clause that does NOT hold
        neg = [r for r in rs if not r["gt_holds"]]
        pos = [r for r in rs if r["gt_holds"]]
        eps = sum(0 if r["flagged_violated"] else 1 for r in neg) / len(neg) if neg else float("nan")
        beta = sum(1 if r["flagged_violated"] else 0 for r in pos) / len(pos) if pos else float("nan")
        # bootstrap_ci returns (point estimate, lo, hi), not (lo, hi).
        _pt, lo, hi = (bootstrap_ci([1 if r["flagged_violated"] else 0 for r in pos])
                       if pos else (0.0, 0.0, 0.0))
        ok = beta <= BUDGET  # admissibility uses the beta budget only
        any_admissible |= ok
        print(f"{model:<12}{regime:<18}{eps:>10.3f}{beta:>10.3f}"
              f"{f'[{lo:.3f},{hi:.3f}]':>18}{('YES' if ok else 'no'):>14}")

    print("\nVERDICT:", "Theorem 4(c) FALSIFIED on this corpus -- a regime is admissible."
          if any_admissible else
          "consistent with Theorem 4(c): no tested regime is admissible.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=164)
    ap.add_argument("--regimes", default="oneword,explain,selfconsistency")
    ap.add_argument("--models", default="default")
    ap.add_argument("--k", type=int, default=3, help="samples for the self-consistency regime")
    ap.add_argument("--max-cases", type=int, default=40)
    ap.add_argument("--corpus", default="humaneval_plus")
    ap.add_argument("--workers", type=int, default=1,
                    help="judge calls to run concurrently (the LLM cache is content-keyed, so this is safe)")
    ap.add_argument("--report-only", action="store_true")
    a = ap.parse_args()
    if not a.report_only:
        run(a.limit, a.regimes.split(","), a.models.split(","), a.k, a.max_cases,
            a.corpus, a.workers)
    if not require_stores(STORE, how='python -m specmirror.harness.run_judge_frontier'):
        return
    report()


if __name__ == "__main__":
    main()
