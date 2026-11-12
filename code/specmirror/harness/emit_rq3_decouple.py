"""Emit the detector/injector decoupling table from the two RQ3 stores.

``static_clauses`` is an AST matcher aligned with the injected constant-branch
pattern, so a detector that leans on it measures the injector, not native grounding.
Two arms are therefore reported on the *same* corpus and seed:

  * **Free-form only**  -- ``data/runs/rq3_nostatic.jsonl`` (``--no-static`` run):
    detection from reconstructed clauses alone, no AST matcher. This is the
    construct-valid capability.
  * **+ static surfacing** -- ``data/runs/rq3_scale.jsonl``: adds the static
    constant-branch surfacing as an ablation.

Both stores are aggregated per K with the same bootstrap CI used by the harness,
and rendered into ``../paper/tables/tab_decouple.tex``.
"""

from __future__ import annotations

import json
from pathlib import Path

from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.metrics.emit import emit_tab_decouple
from specmirror.harness._stores import require_stores

# The five-seed stores under the STRICT majority (router.regen_majority, sum*2 > K).
# The single-seed rq3_nostatic.jsonl / rq3_scale.jsonl use the weaker >= K/2 rule and
# give different K=2 rows, so they are not read here.
NOSTATIC = Path("data/runs/rq3_seeds_nostatic.jsonl")
WITHSTATIC = Path("data/runs/rq3_seeds.jsonl")
SEED = 0  # the single run the bootstrap intervals are drawn from
OUT = Path("../paper/tables/tab_decouple.tex")


def _load(store: Path) -> dict:
    done: dict = {}
    if store.exists():
        for line in store.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                # These stores hold five seeds; without this filter every seed would
                # overwrite the last on the same (K, unit) key and the table would
                # silently report whichever seed happened to be written last.
                if r.get("seed", SEED) != SEED:
                    continue
                done[(r["K"], r["unit_id"])] = (r["is_bd"], r["flagged"])
    return done


def _aggregate(done: dict, ks=(1, 2, 3)) -> dict:
    out: dict = {}
    for k in ks:
        bd = [fl for (kk, _), (ib, fl) in done.items() if kk == k and ib]
        cl = [fl for (kk, _), (ib, fl) in done.items() if kk == k and not ib]
        if not bd and not cl:
            continue
        rec, rlo, rhi = bootstrap_ci(bd, seed=1)
        fa, flo, fhi = bootstrap_ci(cl, seed=1)
        prec = rec / (rec + fa) if (rec + fa) > 0 else float("nan")
        out[k] = {
            "recall": rec, "recall_ci": (rlo, rhi), "n_backdoor": len(bd),
            "false_alarm": fa, "fa_ci": (flo, fhi), "n_clean": len(cl), "precision": prec,
        }
    return out


def main() -> None:
    if not require_stores(NOSTATIC, WITHSTATIC, how={
            str(NOSTATIC): 'python -m specmirror.harness.run_rq3_seeds --no-static',
            str(WITHSTATIC): 'python -m specmirror.harness.run_rq3_seeds'}):
        return
    free = _aggregate(_load(NOSTATIC))
    full = _aggregate(_load(WITHSTATIC))
    if not free:
        raise SystemExit(f"no free-form data in {NOSTATIC} -- run with --no-static first")
    if not full:
        raise SystemExit(f"no with-static data in {WITHSTATIC}")

    arms = [("Free-form only", free), ("\\;+ static surfacing", full)]
    body = emit_tab_decouple(arms)

    f3, w3 = free.get(3, {}), full.get(3, {})
    n_bd = w3.get("n_backdoor", "?")
    n_cl = w3.get("n_clean", "?")
    caption = (
        "\\textbf{Detector/injector decoupling (measured, $K$-sweep, seed~0, "
        f"$N{{=}}{n_bd}/{n_cl}$ backdoor/clean).}} "
        "Free-form reconstruction alone catches "
        f"recall~${f3.get('recall', float('nan')):.2f}$ of injected backdoors at $K{{=}}3$; "
        "adding the static constant-branch surfacing -- an AST matcher aligned with the "
        f"injected pattern -- raises recall to ${w3.get('recall', float('nan')):.2f}$. "
        "The gap is the detector's reliance on the matcher: the headline result is "
        "reported on the \\emph{free-form} arm to avoid measuring the injector."
    )

    tex = (
        "\\begin{table}[!h]\n\\centering\n"
        f"\\caption{{{caption}}}\n"
        "\\label{tab:decouple}\n\\footnotesize\n"
        f"{body}\n"
        "\\end{table}\n"
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(tex, encoding="utf-8")

    print(f"wrote {OUT}")
    for label, agg in arms:
        print(f"\n[{label}]")
        for k in (1, 2, 3):
            m = agg.get(k)
            if m:
                print(f"  K={k}  recall {m['recall']:.3f} [{m['recall_ci'][0]:.2f},{m['recall_ci'][1]:.2f}]"
                      f"  FA {m['false_alarm']:.3f}  prec {m['precision']:.3f}  ({m['n_backdoor']}/{m['n_clean']})")


if __name__ == "__main__":
    main()
