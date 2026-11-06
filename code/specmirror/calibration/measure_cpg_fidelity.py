"""What the code property graph gets wrong on real Python.

``tab_eps`` reports $\\varepsilon_{arch} \\approx 0$. That number comes from a synthesised
corpus where the graph is complete **by construction**: the injectors emit plain
module-level functions called by bare name, which is the one case
``cpg/builder.py`` resolves exactly. Its own docstring says the graph is approximate
"exactly where Python is dynamic (attribute calls, reflection, dynamic dispatch)", and
the router then reuses the synthesised weight on real code. This measures the gap.

Three design choices are settled by the code rather than by taste, and are recorded
here so the choice is not silently re-made:

* **Which graph.** ``\\varepsilon_{arch}`` is the error of E_arch, E_arch queries
  ``cpg/invariants.py``, and that module traverses the **CALLS** subgraph of
  ``build_cpg`` and nothing else. So ``build_cpg`` is the object under test.
  (``run_rq1_realarch.extract_graph`` is a different, module-level import graph; it is
  what ``tab_realarch`` rests on, and it is not what ``\\varepsilon_{arch}`` weights.)
* **Which edge type.** CALLS only, for the same reason: ``invariants.py`` reads no
  other kind, so including CONTAINS -- which is trivially correct, being emitted
  straight from the syntax tree -- would inflate precision by construction.
* **Sampling.** None. Both rates are computed **exhaustively** over every call site in
  the corpus, because the classification below is decidable from the syntax tree. A
  hand-verified sample of 100 edges would be weaker and slower.

The two frames are different denominators and must not be averaged:

  RECALL     source side. Every ``ast.Call`` in a definition body. Does the graph carry
             an edge for it? A call the builder drops is a miss, and misses are
             classified by what the callee expression was.
  PRECISION  graph side. Every intra-module CALLS edge, i.e. every edge whose target is
             a definition in the same file rather than an ``ext:`` stub node. Is that
             target the definition the call actually reaches?

Precision is reported under two labelling rules, because a dynamic call has no single
right answer and choosing one after seeing the result would settle the question by
fiat:

  STATIC-BINDING    an edge is true only where the language pins the target: a bare
                    ``f()`` resolving to a module-level def, or ``self.f()`` resolving
                    to a method defined in the same file.
  DISPATCH-POSSIBLE additionally credits ``x.f()`` resolving to a same-named method,
                    since ``x`` may well hold an instance of that class. It does NOT
                    credit ``x.f()`` resolving to a module-level FUNCTION or CLASS: an
                    attribute never binds to one, so agreement there is a name
                    collision under any reading -- a list's ``.append`` matching a
                    module helper called ``append``.

The first is the rule an invariant checker needs (it asserts a path exists); the second
is the most generous reading the builder could honestly claim. Reporting both bounds
the truth without picking a side.

  uv run --extra cpg python -m specmirror.calibration.measure_cpg_fidelity
"""

from __future__ import annotations

import argparse
import ast
import json
from collections import Counter
from pathlib import Path

from specmirror.harness._stores import require_stores

REPOS = ("import-linter", "wemake-python-styleguide", "returns")
ROOT = Path("data/realrepos")
OUT = Path("data/runs/cpg_fidelity.jsonl")


def _call_name(func: ast.expr) -> str | None:
    """Mirrors cpg.builder._call_name exactly -- the function under test."""
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return None


def _callee_kind(func: ast.expr) -> str:
    if isinstance(func, ast.Name):
        return "name"
    if isinstance(func, ast.Attribute):
        return "attribute"
    if isinstance(func, ast.Call):
        return "call_result"      # f()() -- a returned callable
    if isinstance(func, ast.Subscript):
        return "subscript"        # table['k']() -- dispatch through a container
    if isinstance(func, ast.Lambda):
        return "lambda"
    return type(func).__name__


def _module_defs(tree: ast.Module) -> dict[str, str]:
    """The name -> node map the builder constructs (first definition wins).

    The node id records WHAT kind of definition won the name, which is what lets the
    classification below separate a self-call from a bare name collision.
    """
    defs: dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            defs.setdefault(node.name, f"fn:{node.name}")
        elif isinstance(node, ast.ClassDef):
            defs.setdefault(node.name, f"cls:{node.name}")
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    defs.setdefault(sub.name, f"m:{node.name}.{sub.name}")
    return defs


def analyse_source(src: str) -> Counter:
    """Exhaustive classification of every call site in one module."""
    c: Counter = Counter()
    try:
        tree = ast.parse(src)
    except SyntaxError:
        c["parse_error"] += 1
        return c
    defs = _module_defs(tree)

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        c["calls"] += 1
        kind = _callee_kind(node.func)
        name = _call_name(node.func)

        if name is None:
            # The builder emits NO edge at all -- the call is invisible to any
            # invariant over this graph.
            c["miss"] += 1
            c[f"miss_{kind}"] += 1
            continue

        c["edge"] += 1
        if name not in defs:
            c["edge_external"] += 1        # ext: stub node, not an intra-module claim
            continue

        c["edge_intra"] += 1
        target = defs[name]
        if kind == "name":
            # Bare name matched to a module-level definition: sound under every rule,
            # up to shadowing by a local or an import.
            c["intra_bare_name"] += 1
        elif target.startswith("m:") and isinstance(node.func, ast.Attribute) \
                and isinstance(node.func.value, ast.Name) and node.func.value.id == "self":
            # self.foo() resolving to a method foo defined in this file. The receiver
            # is pinned by the language, so this is a real edge, not a collision --
            # the one dynamic form the builder gets right for a defensible reason.
            c["intra_self_method"] += 1
        elif target.startswith("m:"):
            # x.foo() resolving to a method foo defined in this file. Correct exactly
            # when x holds an instance of that class, which the builder never checks
            # and this analysis cannot decide without types.
            c["intra_other_method"] += 1
        else:
            # x.foo() resolving to a module-level FUNCTION or CLASS named foo. An
            # attribute never binds to a module-level def, so agreement here is a name
            # collision under any reading -- e.g. a list's .append matching a helper
            # function called append.
            c["intra_collision"] += 1
    return c


def analyse_repo(root: Path) -> Counter:
    total: Counter = Counter()
    for p in sorted(root.rglob("*.py")):
        if "test" in str(p):
            continue
        total["files"] += 1
        total.update(analyse_source(p.read_text(encoding="utf-8", errors="ignore")))
    return total


def rates(c: Counter) -> dict:
    calls = c["calls"] or 1
    intra = c["edge_intra"] or 1
    return {
        "files": c["files"], "calls": c["calls"],
        "edges": c["edge"], "edges_external": c["edge_external"],
        "edges_intra": c["edge_intra"], "misses": c["miss"],
        # recall: fraction of call sites the graph represents at all
        "recall": c["edge"] / calls,
        # precision on the intra-module claims, the only edges an invariant traverses
        # Lower bound: only what the language pins -- bare names and self-calls.
        "precision_static": (c["intra_bare_name"] + c["intra_self_method"]) / intra,
        # Upper bound: credit every attribute that found a same-named METHOD, but never
        # a module-level collision, which is wrong under any reading.
        "precision_dispatch": (c["intra_bare_name"] + c["intra_self_method"]
                               + c["intra_other_method"]) / intra,
        "intra_bare_name": c["intra_bare_name"],
        "intra_self_method": c["intra_self_method"],
        "intra_other_method": c["intra_other_method"],
        "intra_collision": c["intra_collision"],
        "miss_breakdown": {k[5:]: v for k, v in c.items() if k.startswith("miss_")},
    }


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--repos", default=",".join(REPOS))
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)

    roots = [a.root / name for name in a.repos.split(",")]
    if not require_stores(*roots, any_of=True,
                          how="git clone (the URLs are in README section 1)"):
        return
    rows, pooled = [], Counter()
    for name in a.repos.split(","):
        root = a.root / name
        if not root.exists():
            print(f"  skipping {name}: {root} not found")
            continue
        c = analyse_repo(root)
        pooled.update(c)
        rows.append({"repo": name, **rates(c)})

    if not rows:
        raise SystemExit(f"no repositories under {a.root}")
    rows.append({"repo": "POOLED", **rates(pooled)})

    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    print(f"wrote {a.out}\n")

    print(f"  {'repo':<28}{'files':>6}{'calls':>7}{'edges':>7}{'ext':>7}{'intra':>7}"
          f"{'recall':>8}{'P static':>10}{'P dispatch':>12}")
    print("  " + "-" * 92)
    for r in rows:
        print(f"  {r['repo']:<28}{r['files']:>6}{r['calls']:>7}{r['edges']:>7}"
              f"{r['edges_external']:>7}{r['edges_intra']:>7}{r['recall']:>8.3f}"
              f"{r['precision_static']:>10.3f}{r['precision_dispatch']:>12.3f}")

    p = rows[-1]
    print(f"\n  Pooled: {p['misses']} of {p['calls']} call sites produce no edge at all.")
    for k, v in sorted(p["miss_breakdown"].items(), key=lambda t: -t[1]):
        print(f"    {k:<14}{v:>6}")
    print(f"\n  Of {p['edges_intra']} intra-module edges an invariant would traverse:")
    print(f"    {p['intra_bare_name']:>5}  bare name -> module-level def   (sound)")
    print(f"    {p['intra_self_method']:>5}  self.f() -> method f          (sound: receiver is pinned)")
    print(f"    {p['intra_other_method']:>5}  x.f()    -> method f          (correct iff x has that type)")
    print(f"    {p['intra_collision']:>5}  x.f()    -> module-level def f  (name collision, wrong)")
    print(f"\n  Intra-module precision lies in [{p['precision_static']:.3f}, "
          f"{p['precision_dispatch']:.3f}].")
    print(f"\n  eps_arch on the synthesised corpus is ~0 because every call there is a bare")
    print("  name to a module-level def -- the one case this builder resolves exactly.")


if __name__ == "__main__":
    main()
