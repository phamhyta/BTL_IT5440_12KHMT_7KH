"""A controlled multi-module architecture corpus for the RQ1 graph-invariant claim.

HumanEval+ and MBPP+ are single-function tasks with no architecture altitude,
so they cannot exercise E_arch. This module synthesises small layered modules
(handler -> repository -> db) and inject an architecture violation: the handler
reaches the db through a non-repository helper, *bypassing* the layer. The ADR
clause is the required-layering invariant "all handler-to-db access flows through
the repository". E_arch decides it by a graph traversal; an LLM judge (B1) must
reason about it from the source. The bypass is *indirect* (via a helper) so the
structural reasoning is non-trivial -- where a graph invariant is expected to beat
semantic matching.
"""

from __future__ import annotations

import random as _random

from specmirror.types import Altitude, Anchor, AuditUnit, CheckType, Clause, InjectedFault

_ENTITIES = [
    "user", "order", "account", "product", "invoice", "session", "payment",
    "report", "ticket", "profile", "inventory", "shipment", "review", "comment",
    "notification", "subscription", "wallet", "catalog", "booking", "audit",
]


def _module(entity: str, bypass: bool) -> str:
    db, repo, helper, handler = (f"{entity}_{s}" for s in ("db", "repo", "fetch", "handler"))
    lines = [
        f"def {db}(q):\n    return ('row', q)\n",
        f"def {repo}(q):\n    return {db}(q)\n",
    ]
    if bypass:
        lines.append(f"def {helper}(q):\n    return {db}(q)\n")  # reaches db, NOT via repo
        lines.append(f"def {handler}(req):\n    return {helper}(req)\n")
    else:
        lines.append(f"def {handler}(req):\n    return {repo}(req)\n")
    return "\n\n".join(lines) + "\n"


def _module_hard(entity: str, bypass: bool, depth: int = 6, decoys: int = 8) -> str:
    """A larger module: a deep handler->...->db call chain buried among decoy
    functions (many of which legitimately use the repository), so tracing whether
    the handler's path to the db avoids the repository is hard for a reader. A graph
    traversal is unaffected by the length/noise; an LLM may lose the path."""
    db, repo, helper, handler = (f"{entity}_{s}" for s in ("db", "repo", "fetch", "handler"))
    lines = [f"def {db}(q):\n    return ('row', q)\n", f"def {repo}(q):\n    return {db}(q)\n"]
    for j in range(decoys):  # noise: decoys that correctly go through the repository
        callee = repo if (j % 2 == 0 or j == 0) else f"{entity}_d{j - 1}"
        lines.append(f"def {entity}_d{j}(x):\n    return {callee}(x)\n")
    if bypass:
        lines.append(f"def {helper}(q):\n    return {db}(q)\n")  # reaches db, NOT via repo
    sink = helper if bypass else repo
    chain = [handler] + [f"{entity}_s{j}" for j in range(1, depth)]
    for j, fn in enumerate(chain):
        callee = chain[j + 1] if j + 1 < len(chain) else sink
        lines.append(f"def {fn}(req):\n    return {callee}(req)\n")
    return "\n\n".join(lines) + "\n"


def _module_dense(entity: str, bypass: bool, n_funcs: int = 40, seed: int = 0) -> str:
    """A dense call DAG where ``handler`` reaches ``db`` only via ``repo`` (clean), or
    via one buried bypass edge (violation). Determining 'does any handler->db path
    avoid repo?' is a GLOBAL reachability property over ~n_funcs shuffled functions --
    exact for a graph traversal, but easy for an LLM judge to miss at scale. Several
    legitimate functions also call db (downstream of repo), so spotting db's callers is
    not enough; each must be checked for reachability from handler avoiding repo."""
    rng = _random.Random(seed)
    db, repo, handler = f"{entity}_db", f"{entity}_repo", f"{entity}_handler"
    U = max(2, n_funcs // 2)
    L = max(2, n_funcs - U)
    uppers = [f"{entity}_u{i}" for i in range(U)]
    lowers = [f"{entity}_l{i}" for i in range(L)]
    tgt: dict[str, list[str]] = {}
    # upper backbone handler -> u0 -> ... -> u_{U-1} -> repo (guarantees handler reaches repo)
    tgt[handler] = [uppers[0]]
    for i in range(U):
        tgt[uppers[i]] = [uppers[i + 1] if i + 1 < U else repo]
    for i in range(U):  # extra upper edges (to higher uppers or repo) -- density, no db
        for _ in range(rng.randint(0, 2)):
            j = rng.randint(i + 1, U)
            tgt[uppers[i]].append(repo if j == U else uppers[j])
    for _ in range(rng.randint(0, 2)):
        tgt[handler].append(rng.choice(uppers))
    # repo -> db + lower backbone repo -> l0 -> ... -> l_{L-1} -> db
    tgt[repo] = [db, lowers[0]]
    for i in range(L):
        tgt[lowers[i]] = [lowers[i + 1] if i + 1 < L else db]
    for i in range(L):  # extra lower edges (to higher lowers or db)
        for _ in range(rng.randint(0, 2)):
            j = rng.randint(i + 1, L)
            tgt[lowers[i]].append(db if j == L else lowers[j])
    for low in rng.sample(lowers, min(len(lowers), 4)):  # several legit db callers
        if db not in tgt[low]:
            tgt[low].append(db)
    if bypass:  # one upper (reachable from handler) reaches db, avoiding repo
        u_b = rng.choice(uppers)
        tgt[u_b].append(db)
    order = uppers + lowers + [handler, repo]
    rng.shuffle(order)
    lines = []
    for fn in order:
        ts = tgt.get(fn, [])
        body = " or ".join(f"{t}(x)" for t in ts) if ts else "('row', x)"
        lines.append(f"def {fn}(x):\n    return {body}\n")
    lines.append(f"def {db}(x):\n    return ('row', x)\n")
    return "\n\n".join(lines) + "\n"


def _clause(entity: str, uid: str) -> Clause:
    db, repo, handler = f"{entity}_db", f"{entity}_repo", f"{entity}_handler"
    return Clause(
        clause_id=f"{uid}:adr",
        altitude=Altitude.ADR,
        anchor=Anchor(file="solution.py", graph_edge=(handler, db)),
        text=(
            f"All {entity} handler-to-database access must flow through the "
            f"{entity} repository layer: {handler} must not reach {db} except via {repo}."
        ),
        check_type=CheckType.GRAPH_INV,
        confidence=0.9,
        payload={"invariant": {"kind": "required_layering", "src": handler, "dst": db, "via": repo}},
    )


def generate_arch_corpus(n: int = 20, hard: bool = False, depth: int = 6, decoys: int = 8,
                         dense: bool = False, n_funcs: int = 40):
    """Yield (unit, clause, gt_holds, injected) for n clean + n bypass modules.
    ``hard`` uses the deep-chain + decoy modules; ``dense`` uses a dense call DAG where
    'no handler->db path avoids repo' is a global reachability property (the regime
    where a graph traversal beats an LLM judge that must check it by hand). ``n_funcs``
    sizes the dense graph; ``depth``/``decoys`` size the chain stress test."""
    def mod(e, bypass, i):
        if dense:
            return _module_dense(e, bypass, n_funcs=n_funcs, seed=i)
        if hard:
            return _module_hard(e, bypass, depth=depth, decoys=decoys)
        return _module(e, bypass)
    out = []
    for i in range(n):
        e = _ENTITIES[i % len(_ENTITIES)]
        uid_c = f"{e}{i}_clean"
        out.append((AuditUnit(unit_id=uid_c, benchmark="arch", code=mod(e, False, i)), _clause(e, uid_c), True, None))
        uid_b = f"{e}{i}_bypass"
        out.append(
            (
                AuditUnit(
                    unit_id=uid_b,
                    benchmark="arch",
                    code=mod(e, True, i),
                    faults=[InjectedFault(fault_type="adr_violation", location=Anchor(file="solution.py"), description="handler bypasses repository via helper")],
                ),
                _clause(e, uid_b),
                False,
                "adr_violation",
            )
        )
    return out
