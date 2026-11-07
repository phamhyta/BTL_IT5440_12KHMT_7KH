"""lift(repo) -> (implied prompt, de-facto clauses), via the reconstruction backbone.

Robust to the messy JSON small local models emit: repairs Python triple-quoted
strings, maps altitude synonyms (behavior->bdd, architecture->adr, product->prd),
tolerates string anchors and word confidences, and drops any clause it still
can't build (counted upstream as a reconstruction miss) rather than failing the
whole unit. The clause's check type is assigned by the ontology, not the model.
"""

from __future__ import annotations

import ast
import json
import re
from typing import Optional

from specmirror.llm.backbone import Backbone
from specmirror.reconstruction.ontology import check_type_for
from specmirror.types import Altitude, Anchor, AuditUnit, Clause

RECON_SYSTEM = (
    "You reconstruct the implied intent of code. Output STRICT JSON only -- no "
    "prose, no markdown fences, and NO triple-quoted strings; encode any newline "
    "inside a string as \\n. Use exactly these altitude values: 'bdd' (a runnable "
    "behaviour), 'adr' (an architecture/dependency rule), 'prd' (a product "
    "requirement). For every 'bdd' clause include payload.test_code: a pytest "
    "module (a normal JSON string with \\n) that imports from 'solution' and "
    "asserts the behaviour with concrete values. Prefer several precise 'bdd' "
    "clauses. You are not trusted: each clause is re-checked against the code."
)


def build_prompt(code: str) -> str:
    example = (
        '{"implied_prompt":"...","clauses":['
        '{"altitude":"bdd","anchor":{"file":"solution.py"},"text":"...",'
        '"confidence":0.9,"payload":{"test_code":'
        '"from solution import f\\n\\ndef test():\\n    assert f(2) == 3\\n"}}]}'
    )
    return (
        "Reconstruct the implied-intent ladder for the code below. "
        "Return JSON of exactly this shape:\n" + example + "\n\nCode:\n```python\n" + code + "\n```"
    )


def _json_or_pyliteral(s: str):
    """Parse JSON, falling back to a Python literal eval.

    Small local models routinely emit *Python-dict-like* output rather than strict
    JSON -- single-quoted strings, triple-quoted code, trailing commas. All of
    these are valid Python literals, so ``ast.literal_eval`` (which executes no
    code) parses them where ``json`` cannot. The last attempt swaps JS literals
    (true/false/null) for their Python spellings.
    """
    s = s.strip()
    try:
        return json.loads(s)
    except Exception:
        pass
    try:
        return ast.literal_eval(s)
    except Exception:
        pass
    try:
        py = re.sub(r"\btrue\b", "True", s)
        py = re.sub(r"\bfalse\b", "False", py)
        py = re.sub(r"\bnull\b", "None", py)
        return ast.literal_eval(py)
    except Exception:
        return None


def _extract_json(text: str) -> dict:
    text = text.strip()
    obj = _json_or_pyliteral(text)
    if isinstance(obj, dict):
        return obj
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end != -1 and end > start:
        obj = _json_or_pyliteral(text[start : end + 1])
        if isinstance(obj, dict):
            return obj
    raise ValueError("no JSON object found in backbone response")


_ALT_SYNONYM = {
    "bdd": "bdd", "behaviour": "bdd", "behavior": "bdd", "behavioural": "bdd",
    "behavioral": "bdd", "scenario": "bdd", "test": "bdd",
    "adr": "adr", "architecture": "adr", "architectural": "adr", "structure": "adr",
    "prd": "prd", "product": "prd", "requirement": "prd", "requirements": "prd",
}
_CONF_WORDS = {"high": 0.9, "medium": 0.6, "med": 0.6, "low": 0.3, "none": 0.1}


def _altitude(raw) -> Optional[Altitude]:
    val = _ALT_SYNONYM.get(str(raw).strip().lower())
    return Altitude(val) if val else None


def _conf(v) -> float:
    if isinstance(v, (int, float)):
        return max(0.0, min(1.0, float(v)))
    return _CONF_WORDS.get(str(v).strip().lower(), 0.5)


def _anchor(raw) -> Anchor:
    if isinstance(raw, str):
        return Anchor(file="solution.py", graph_node=raw)
    if not isinstance(raw, dict):
        return Anchor(file="solution.py")
    edge = raw.get("graph_edge")
    return Anchor(
        file=raw.get("file", "solution.py"),
        line_start=raw.get("line_start"),
        line_end=raw.get("line_end"),
        graph_node=raw.get("graph_node"),
        graph_edge=tuple(edge) if isinstance(edge, (list, tuple)) and len(edge) == 2 else None,
    )


def parse_clauses(raw: str, unit_id: str) -> tuple[str, list[Clause]]:
    data = _extract_json(raw)
    implied = str(data.get("implied_prompt", ""))
    clauses: list[Clause] = []
    for i, c in enumerate(data.get("clauses", []) or []):
        try:
            if not isinstance(c, dict):
                continue
            alt = _altitude(c.get("altitude"))
            if alt is None:
                continue  # e.g. the "prompt" rung, or an unrecognised altitude
            payload = c.get("payload")
            payload = payload if isinstance(payload, dict) else {}
            clauses.append(
                Clause(
                    clause_id=f"{unit_id}:c{i}",
                    altitude=alt,
                    anchor=_anchor(c.get("anchor")),
                    text=str(c.get("text", "")),
                    check_type=check_type_for(alt),  # ontology, not the backbone
                    confidence=_conf(c.get("confidence", 0.5)),
                    payload=payload,
                )
            )
        except Exception:
            continue  # drop the malformed clause; counted as a reconstruction miss
    return implied, clauses


def lift(unit: AuditUnit, backbone: Backbone, *, seed: int = 0,
         temperature: float = 0.0) -> tuple[str, list[Clause]]:
    """Reconstruct the implied specification of ``unit``.

    ``temperature`` defaults to 0.0, the setting of the main experiments, so passing
    nothing reproduces those numbers exactly. At 0.0 RQ1 rests on ONE reconstruction
    sample per unit while RQ3 averages five regeneration seeds; raising the temperature
    and varying the seed samples the reconstruction noise, so the F1 gap can be compared
    against it (the reconstruction-seed study).
    """
    raw = backbone.complete(
        build_prompt(unit.code), system=RECON_SYSTEM, temperature=temperature, seed=seed
    )
    return parse_clauses(raw, unit.unit_id)
