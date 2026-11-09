"""Merge the clause-labelling passes, measure agreement, and emit the label files.

Three independent passes label the same 144 clauses against the executable divergence
witnesses of ``export_clause_witnesses``:

  narrowA, narrowB   the NARROW rule -- a clause is violated only when the evidence
                     shows the specific behaviour it NAMES is wrong
  broad              the BROAD rule -- a clause is violated whenever the bug breaks
                     anything it plausibly covers

Two numbers come out, and they answer different questions.

**Agreement between narrowA and narrowB** asks how much a label depends on the
labeller rather than on the witness. It is NOT inter-rater agreement between two humans
and must never be reported as though it were: both passes come from the same model
family, so shared blind spots inflate it. What it does establish is a ceiling -- if two
independent passes given the same evidence still disagree often, the construct is
irreducibly subjective and no labelling protocol will fix it.

**Narrow vs broad** is rule sensitivity: how much of the result is the adjudication rule
rather than the code. Labelling under both, and reporting both, keeps the rule from being
chosen after its answer is known.

Consensus for the narrow rule is the two passes' agreement; clauses where they disagree
are written out with ``disputed: true`` and BOTH labels retained, so a human adjudicating
later sees exactly what was contested and on what evidence.

  uv run python -m specmirror.harness.merge_clause_labels --passes data/labels/passes.json
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from specmirror.metrics import cohens_kappa
from specmirror.harness._stores import require_stores

WITNESSES = Path("data/labels/clause_witnesses.jsonl")
OUT_NARROW = Path("data/labels/clause_gt.jsonl")
OUT_BROAD = Path("data/labels/clause_gt_broad.jsonl")
OUT_DISPUTED = Path("data/labels/clause_gt_disputed.jsonl")


def _index(labels: list[dict]) -> dict[str, dict]:
    """Last label wins per clause_id; a pass that duplicates one is reporting a bug."""
    out = {}
    for x in labels:
        out[x["clause_id"]] = x
    return out


def _aligned(a: dict, b: dict, ids: list[str]) -> tuple[list[bool], list[bool]]:
    return ([a[c]["holds"] for c in ids], [b[c]["holds"] for c in ids])


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--passes", type=Path, required=True,
                    help="JSON with keys narrowA, narrowB, broad")
    ap.add_argument("--witnesses", type=Path, default=WITNESSES)
    a = ap.parse_args(argv)

    if not require_stores(a.passes, a.witnesses, how={
            str(a.passes): 'the AI-assisted labelling passes (README section 1; '
                           'not reproducible from this package alone)',
            str(a.witnesses): 'python -m specmirror.harness.export_clause_witnesses'}):
        return
    data = json.loads(a.passes.read_text(encoding="utf-8"))
    A, B, C = (_index(data[k]) for k in ("narrowA", "narrowB", "broad"))
    pool = [json.loads(l)["clause_id"]
            for l in a.witnesses.read_text().splitlines() if l.strip()]

    missing = {k: [c for c in pool if c not in d]
               for k, d in (("narrowA", A), ("narrowB", B), ("broad", C))}
    for k, m in missing.items():
        if m:
            print(f"  WARNING {k} is missing {len(m)} clauses: {m[:5]}")
    ids = [c for c in pool if c in A and c in B and c in C]
    print(f"clauses labelled by all three passes: {len(ids)} of {len(pool)}")

    la, lb = _aligned(A, B, ids)
    kappa, raw = cohens_kappa(la, lb)
    print(f"\n  narrowA vs narrowB  raw agreement {raw:.3f}   Cohen's kappa "
          f"{'undefined (one class)' if kappa != kappa else f'{kappa:.3f}'}")
    print("    NOT human inter-rater agreement -- two passes of one model family.")

    lc = [C[c]["holds"] for c in ids]
    k2, raw2 = cohens_kappa(la, lc)
    print(f"  narrow vs broad     raw agreement {raw2:.3f}   Cohen's kappa "
          f"{'undefined (one class)' if k2 != k2 else f'{k2:.3f}'}")
    print("    this is RULE sensitivity, not labeller noise.")

    disputed = [c for c in ids if A[c]["holds"] != B[c]["holds"]]
    unconf = [c for c in ids if not (A[c].get("confident", True)
                                     and B[c].get("confident", True))]
    print(f"\n  disputed between the narrow passes: {len(disputed)}")
    print(f"  marked not-confident by either pass: {len(unconf)}")

    # Consensus: agreement stands; a dispute falls back to VIOLATED, which is the
    # induced label. Resolving a dispute towards the status quo cannot manufacture
    # the effect we are looking for -- it can only shrink it.
    rows_n, rows_b, rows_d = [], [], []
    for c in ids:
        agree = A[c]["holds"] == B[c]["holds"]
        holds = A[c]["holds"] if agree else False
        rows_n.append({"clause_id": c, "holds": holds, "rule": "narrow",
                       "labeller": "consensus" if agree else "fallback-to-induced",
                       "disputed": not agree,
                       "witness_cited": A[c].get("witness_cited", ""),
                       "confident": bool(A[c].get("confident", True)
                                         and B[c].get("confident", True))})
        rows_b.append({"clause_id": c, "holds": C[c]["holds"], "rule": "broad",
                       "labeller": "broad-pass",
                       "witness_cited": C[c].get("witness_cited", ""),
                       "confident": bool(C[c].get("confident", True))})
        if not agree:
            rows_d.append({"clause_id": c, "narrowA": A[c], "narrowB": B[c],
                           "broad": C[c]})

    for path, rows in ((OUT_NARROW, rows_n), (OUT_BROAD, rows_b),
                       (OUT_DISPUTED, rows_d)):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        print(f"  wrote {path}  ({len(rows)} rows)")

    for name, rows in (("narrow", rows_n), ("broad", rows_b)):
        c = Counter(r["holds"] for r in rows)
        n = len(rows) or 1
        print(f"\n  {name}: {c[True]} hold ({100 * c[True] / n:.0f}%), "
              f"{c[False]} violated -- against an induced label of 0 hold / {n} violated")


if __name__ == "__main__":
    main()
