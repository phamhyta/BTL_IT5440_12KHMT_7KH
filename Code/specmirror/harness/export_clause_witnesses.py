"""Attach an executable divergence witness to every clause awaiting a label.

Clause-level ground truth is needed because ``gt_holds`` is one boolean per unit
broadcast to every clause of that unit -- so a "clause-level" F1 really scores a unit
label replicated about five times, and the proxy rewards a checker that flags
indiscriminately. Labelling the 144 clauses purely by eye would need human judgement on
each one.

Most of that judgement is avoidable. For every buggy unit the benchmark ships BOTH the
mutated code and the canonical solution, plus up to ~900 concrete inputs. Running the
two side by side yields the exact set of inputs on which the mutant misbehaves, and
what it does instead. That set is a fact, not an opinion, and it converts the labelling
question from the wide

    "does this code satisfy this clause?"

into the narrow, auditable

    "does this clause describe behaviour that these witnesses show broken?"

A labeller who disagrees can be shown the input that settles it. Clauses whose subject
never diverges (a return TYPE that is stable across every input, say) are decided
outright by the summary, with no judgement at all.

What this module does NOT do is assign the label. It exports the evidence. The label,
and the adjudication rule it is made under, stay a separate step -- see
``data/labels/clause_gt_template.jsonl``.

Divergence is measured against the ``plus`` input set, the same oracle the unit-level
``gt_holds`` comes from, so a clause label can never contradict its unit label on the
question of whether the unit is buggy at all.

  uv run --extra corpus python -m specmirror.harness.export_clause_witnesses
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from specmirror.corpus.loaders import CORPORA, clean_code
from specmirror.harness._stores import require_stores

POOL = Path("data/labels/clause_text.jsonl")
OUT = Path("data/labels/clause_witnesses.jsonl")

MAX_WITNESSES = 6  # concrete diverging inputs recorded per unit
TIMEOUT_S = 60

# Runs both implementations over every plus input in one child process. Values are
# repr'd back rather than pickled so the record stays readable in the JSONL.
_PROBE = '''
import json, sys
_ns_c, _ns_b = {{}}, {{}}
exec({canonical!r}, _ns_c)
exec({buggy!r}, _ns_b)
fc, fb = _ns_c[{ep!r}], _ns_b[{ep!r}]
inputs = json.loads({inputs!r})

def call(f, a):
    try:
        return ("ok", f(*a))
    except Exception as e:
        return ("raise", type(e).__name__)

def same(x, y):
    if x == y:
        return True
    if isinstance(x, float) and isinstance(y, float):
        return abs(x - y) < 1e-6
    return False

n = div = 0
wit, ctypes, btypes, shape = [], [], [], []
for a in inputs:
    n += 1
    kc, vc = call(fc, a)
    kb, vb = call(fb, a)
    ctypes.append(type(vc).__name__ if kc == "ok" else "raise:" + str(vc))
    btypes.append(type(vb).__name__ if kb == "ok" else "raise:" + str(vb))
    ok = (kc == kb) and (same(vc, vb) if kc == "ok" else vc == vb)
    if not ok:
        div += 1
        if len(wit) < {maxw}:
            wit.append({{"input": repr(a)[:300],
                        "canonical": (repr(vc)[:300] if kc == "ok" else "raises " + str(vc)),
                        "mutant": (repr(vb)[:300] if kb == "ok" else "raises " + str(vb))}})
    if kc == "ok" and kb == "ok":
        try:
            shape.append((len(vc), len(vb)))
        except TypeError:
            pass

print("@@" + json.dumps({{
    "n_inputs": n, "n_diverge": div, "witnesses": wit,
    "canonical_types": sorted(set(ctypes)), "mutant_types": sorted(set(btypes)),
    "length_differs": any(a != b for a, b in shape),
    "mutant_raises": sum(1 for t in btypes if t.startswith("raise:")),
    "canonical_raises": sum(1 for t in ctypes if t.startswith("raise:")),
}}))
'''


def _probe(canonical: str, buggy: str, entry_point: str, inputs: list) -> dict:
    """Run both implementations over the input set; return the divergence summary."""
    src = _PROBE.format(canonical=canonical, buggy=buggy, ep=entry_point,
                        inputs=json.dumps(inputs), maxw=MAX_WITNESSES)
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as fh:
        fh.write(src)
        path = fh.name
    try:
        r = subprocess.run([sys.executable, path], capture_output=True, text=True,
                           timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return {"error": "timeout"}
    finally:
        Path(path).unlink(missing_ok=True)
    for line in r.stdout.splitlines():
        if line.startswith("@@"):
            return json.loads(line[2:])
    return {"error": (r.stderr or r.stdout or "no output").strip()[:400]}


def _entry_point(unit_id: str) -> str:
    """`all_prefixes_bug` -> `all_prefixes`. Unit ids are <entry_point>_<variant>."""
    return unit_id.rsplit("_", 1)[0]


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pool", type=Path, default=POOL)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--corpus", default="humaneval_plus")
    ap.add_argument("--limit", type=int, default=164)
    a = ap.parse_args(argv)

    if not require_stores(a.pool, how='the clause-labelling pipeline (README section 1; '
                                      'not reproducible from this package alone)'):
        return
    clauses = [json.loads(l) for l in a.pool.read_text().splitlines() if l.strip()]
    by_ep = {it["entry_point"]: it for it in CORPORA[a.corpus](a.limit)}

    units: dict[str, dict] = {}
    for c in clauses:
        units.setdefault(c["unit_id"], {"code": c["code"], "clauses": []})
        units[c["unit_id"]]["clauses"].append(c)

    out, stats = [], Counter()
    for uid in sorted(units):
        ep = _entry_point(uid)
        item = by_ep.get(ep)
        if item is None:
            stats["no_corpus_item"] += 1
            summary = {"error": f"no corpus item for entry_point {ep!r}"}
        else:
            summary = _probe(clean_code(item), units[uid]["code"], ep,
                             item["plus_input"])
            stats["probed"] += 1
            if "error" in summary:
                stats["probe_error"] += 1
            elif summary["n_diverge"] == 0:
                stats["no_divergence"] += 1
        for c in units[uid]["clauses"]:
            out.append({**c, "entry_point": ep, "witness": summary})
            stats["clauses"] += 1

    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("".join(json.dumps(r) + "\n" for r in out), encoding="utf-8")
    print(f"wrote {a.out}  ({stats['clauses']} clauses over {len(units)} units)")
    for k in sorted(stats):
        print(f"  {k:<18}{stats[k]}")

    ok = [r for r in out if "error" not in r["witness"]]
    if ok:
        div = [r["witness"]["n_diverge"] / r["witness"]["n_inputs"] for r in ok]
        print(f"\n  divergence rate over the plus inputs: "
              f"min {min(div):.4f}  median {sorted(div)[len(div)//2]:.4f}  max {max(div):.4f}")
        typed = sum(1 for r in ok if r["witness"]["canonical_types"]
                    == r["witness"]["mutant_types"])
        print(f"  clauses whose unit never changes output TYPE: {typed}/{len(ok)}"
              "  (type-level clauses on these are decided without judgement)")
        raises = sum(1 for r in ok if r["witness"]["mutant_raises"]
                     > r["witness"]["canonical_raises"])
        print(f"  clauses whose mutant raises where the canonical does not: {raises}/{len(ok)}")


if __name__ == "__main__":
    main()
