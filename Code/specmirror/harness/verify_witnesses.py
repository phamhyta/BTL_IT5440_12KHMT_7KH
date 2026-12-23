"""Re-run by machine the witnesses behind the "violated" clause labels of Table 3.

The per-clause labels (``data/labels/clause_gt*.jsonl``) were assigned with AI assistance.
Every label carries a free-text note, ``witness_cited``, saying what was run and what came
back. This script checks the part of those notes that a machine can check. It calls no
model, assigns no label and changes no file.

Both checks run the mutant stored with the labels and the benchmark's canonical solution in
a child process with a time limit.

1. Recorded witnesses. ``clause_witnesses.jsonl`` holds, for each buggy unit, up to six
   inputs on which the two programs differed, with both outputs. Each input is run again
   and both outputs are compared with the record.

2. Inputs cited by the notes. For every label with ``holds == false``, under the narrow and
   under the broad rule, the note is searched for inputs written in one of three forms that
   leave no doubt about what to run:

   call     a call written out, ``double(3)``: the function is defined in both programs
            and every argument is a Python literal;
   param    the parameter of a one-parameter function given a value by name, ``n=4``;
   triple   a literal followed by both outputs, ``[7, 13]: canonical 20, mutant -6``. It is
            tried as the only argument and as the argument list, and counts only under a
            reading that reproduces both stated outputs.

   Nothing else is extracted: not a sweep, not a reading of the code, not a call through an
   abbreviated name, not an input given with one output only. A label is then

   confirmed       on at least one input its note cites the two programs differ, and every
                   result the note states for that input is the one the program returns;
   not confirmed   inputs were extracted and none of them does that;
   not runnable    no input could be extracted, so the note needs a reader.

   The cited inputs on which the programs differ, and the stated results that are
   reproduced, are also counted on their own.

"Confirmed" is a statement about the execution only: the cited input exists and the two
programs differ on it. Whether that difference falls under the clause is the labeller's
judgement, and this script does not examine it.

The canonical solutions are the ``clean`` records of SpecDrift-Bench 0.1, which ships with
the repository and holds HumanEval+'s ``prompt + canonical_solution`` text unchanged
(``tests/test_verify_witnesses.py`` compares the two when EvalPlus is installed).

  python -m specmirror.harness.verify_witnesses
  python -m specmirror.harness.verify_witnesses --details    # one line per label and input
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
import warnings
from dataclasses import dataclass, field
from pathlib import Path

from specmirror.harness._stores import LABELS_HOW, require_stores

WITNESSES = Path("data/labels/clause_witnesses.jsonl")
LABELS = {"narrow": Path("data/labels/clause_gt.jsonl"),
          "broad": Path("data/labels/clause_gt_broad.jsonl")}
BENCH = (Path(__file__).resolve().parents[2] / "data" / "benchmark" / "v0.1"
         / "specdrift_bench.jsonl")
TIMEOUT_S = 60      # one unit: every input cited for it, on both programs
TIMEOUT_ONE_S = 20  # one input alone, when the unit's batch did not finish
VERDICTS = ("confirmed", "not confirmed", "not runnable")
SIDES = ("mutant", "canonical")


# ---------------------------------------------------------------- literals in a note

_OPEN, _CLOSE = "([{", ")]}"
_NO = object()
_NUMBER = re.compile(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?(?!\.\.|\.\d|\w)")  # not "1..5000"
_KEYWORD = re.compile(r"(?:True|False|None)(?!\w)")


def _closing(text: str, start: int) -> int | None:
    """Index just past the bracket that closes ``text[start]``; quoted text is skipped."""
    stack, i = [], start
    while i < len(text):
        ch = text[i]
        if ch in "'\"":
            i += 1
            while i < len(text) and text[i] != ch:
                i += 2 if text[i] == "\\" else 1
            if i >= len(text):
                return None
        elif ch in _OPEN:
            stack.append(_CLOSE[_OPEN.index(ch)])
        elif ch in _CLOSE:
            if not stack or stack.pop() != ch:
                return None
            if not stack:
                return i + 1
        i += 1
    return None


class _FoldPowers(ast.NodeTransformer):
    """``10**6`` becomes ``1000000``, so ``f(10**6)`` is still a call with literal arguments."""

    def visit_BinOp(self, node: ast.BinOp) -> ast.AST:
        self.generic_visit(node)
        base, power = node.left, node.right
        if (isinstance(node.op, ast.Pow) and isinstance(base, ast.Constant)
                and isinstance(power, ast.Constant) and type(base.value) is int
                and type(power.value) is int and abs(base.value) <= 1000
                and 0 <= power.value <= 30):
            return ast.copy_location(ast.Constant(base.value ** power.value), node)
        return node


def _parse(src: str) -> ast.expr | None:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # a note is prose: odd escapes are not our concern
        try:
            return _FoldPowers().visit(ast.parse(src.strip(), mode="eval")).body
        except (SyntaxError, ValueError, MemoryError, RecursionError):
            return None


def _value(node: ast.AST | None):
    """The value a literal node denotes, or ``_NO``. It must survive ``repr``, because it
    reaches the child process as text."""
    if node is None:
        return _NO
    try:
        value = ast.literal_eval(node)
        ast.literal_eval(repr(value))
    except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError):
        return _NO
    return value


def literal_at(text: str, i: int) -> tuple[int, object] | None:
    """``(end, value)`` of the Python literal that starts at ``text[i]``, else None.

    A literal does not start in the middle of a word, which keeps the apostrophe of
    "mutant's" and the subscript of ``xs[1]`` from opening one.
    """
    if i >= len(text) or (i and (text[i - 1].isalnum() or text[i - 1] in "_.")):
        return None
    ch = text[i]
    if ch in "'\"":
        end = i + 1
        while end < len(text) and text[end] not in (ch, "\n"):
            end += 2 if text[end] == "\\" else 1
        end = end + 1 if end < len(text) and text[end] == ch else None
    elif ch in _OPEN:
        end = _closing(text, i)
    else:
        m = _NUMBER.match(text, i) or _KEYWORD.match(text, i)
        end = m.end() if m else None
    if end is None:
        return None
    value = _value(_parse(text[i:end]))
    return None if value is _NO else (end, value)


# ---------------------------------------------------------------- results a note states

_EXC = r"[A-Z]\w*(?:Error|Exception)"
_WHO = re.compile(r"(canonical|reference|mutant)\b\s*", re.I)
_ARROW = re.compile(r"\s*(?:->|→|==|=(?!=)|:?\s*returns?\b)\s*")
_GAP = re.compile(r"\s*(?:\([^()]{0,60}\)\s*)?(?:->|→|:)?\s*")          # "(a remark): "
_SEP = re.compile(r"\s*(?:[,;/]|vs\.?|and|—|–|-)?\s*\(?\s*(?:where\s+)?(?:the\s+)?")
_VERB = re.compile(r"(?:returns?|is|gives|=)\s+")
_RAISES = re.compile(r"(?:raises?|RAISES?)\b(?:\s+(?:an?\s+)?(" + _EXC + r"))?")
_EXC_ALONE = re.compile(_EXC + r"\b")
# What may follow a stated value. "3 odd items" is a description, not the value 3, and
# "[1] / [2]" lists alternatives for several calls, so neither is taken.
_AFTER = re.compile(
    r"\s*(?:$|[,;:)\]]|\.(?:\s|$)|\(|—|–|-(?!\w)|/(?=\s*(?:canonical|reference|mutant)\b)"
    r"|(?:vs|and|while|where|whereas|instead|but|not|versus|or|so)\b)", re.I)
_OUTPUT_BEFORE = re.compile(r"(?:canonical|reference|mutant|returns?|gives|is|->|→|=)\s*$", re.I)


def _result_at(text: str, i: int) -> tuple[int, tuple] | None:
    """A stated result at ``text[i]``: ``("value", v)`` or ``("raise", name or None)``."""
    verb = _VERB.match(text, i)
    if verb:
        i = verb.end()
    m = _RAISES.match(text, i)
    if m:
        return m.end(), ("raise", m.group(1))
    m = _EXC_ALONE.match(text, i)
    if m:
        return m.end(), ("raise", m.group())
    got = literal_at(text, i)
    if got and _AFTER.match(text, got[0]):
        return got[0], ("value", got[1])
    return None


def stated(text: str, i: int, implicit: str = "mutant") -> dict[str, tuple]:
    """Results the note states right after an input that ends at ``text[i]``.

    Either program may be named (``canonical 20, mutant -6``). A result that follows an arrow
    without a name (``-> [9]``) is the mutant's, the program the notes are about, unless the
    call itself was introduced as the canonical one (``implicit``).
    """
    out: dict[str, tuple] = {}
    arrow = _ARROW.match(text, i)
    j = arrow.end() if arrow else _GAP.match(text, i).end()
    while len(out) < 2:
        who = _WHO.match(text, j)
        if who:
            side = "mutant" if who.group(1).lower() == "mutant" else "canonical"
            got = _result_at(text, who.end())
        elif arrow and not out:
            side, got = implicit, _result_at(text, j)
        else:
            break
        if got is None or side in out:
            break
        out[side] = got[1]
        j = _SEP.match(text, got[0]).end()
    return out


# ---------------------------------------------------------------- inputs a note cites

@dataclass
class Cited:
    """One input a note cites. ``readings`` are the ways to pass it, each ``(args, kwargs)``:
    one for a call or a named parameter, up to two for a triple."""
    form: str
    fn: str
    readings: list[tuple[list, dict]]
    say: dict[str, tuple] = field(default_factory=dict)


def cited_inputs(note: str, functions: set[str], entry: str, param: str | None) -> list[Cited]:
    """The inputs ``note`` states, in the order it states them (module docstring, check 2).

    ``functions`` are the names defined in both programs, ``entry`` the function under audit
    and ``param`` its parameter when it has exactly one.
    """
    found: list[tuple[int, Cited]] = []
    spans: list[tuple[int, int]] = []

    def taken(i: int) -> bool:
        return any(a <= i < b for a, b in spans)

    names = "|".join(sorted(map(re.escape, functions), key=len, reverse=True))
    for m in re.finditer(rf"(?<![\w.])({names})\(", note) if names else ():
        end = _closing(note, m.end() - 1)
        call = _parse(note[m.start():end]) if end else None
        if not isinstance(call, ast.Call) or any(k.arg is None for k in call.keywords):
            continue
        args = [_value(a) for a in call.args]
        kwargs = {k.arg: _value(k.value) for k in call.keywords}
        if any(v is _NO for v in [*args, *kwargs.values()]):
            continue
        lead = note[:m.start()].rstrip().lower()
        implicit = "canonical" if lead.endswith(("canonical", "reference")) else "mutant"
        found.append((m.start(), Cited("call", m.group(1), [(args, kwargs)],
                                       stated(note, end, implicit))))
        spans.append((m.start(), end))

    if param:
        for m in re.finditer(rf"(?<![\w.]){re.escape(param)}\s*=(?!=)\s*", note):
            got = None if taken(m.start()) else literal_at(note, m.end())
            if got:
                found.append((m.start(), Cited("param", entry, [([got[1]], {})],
                                               stated(note, got[0]))))
                spans.append((m.start(), got[0]))

    i = 0
    while i < len(note):
        got = None if taken(i) else literal_at(note, i)
        if not got:
            i += 1
            continue
        end, value = got
        say = stated(note, end)
        if len(say) == 2 and not _OUTPUT_BEFORE.search(note[:i]):
            readings = [([value], {})]
            if isinstance(value, (list, tuple)) and value:
                readings.append((list(value), {}))
            found.append((i, Cited("triple", entry, readings, say)))
            spans.append((i, end))
        i = end

    out: dict[tuple, Cited] = {}
    for _, c in sorted(found, key=lambda f: f[0]):
        first = out.setdefault((c.fn, repr(c.readings)), c)  # one input, cited twice
        for side, result in c.say.items():
            first.say.setdefault(side, result)
    return list(out.values())


# ---------------------------------------------------------------- the two programs

@dataclass(frozen=True)
class Unit:
    unit_id: str
    entry: str
    mutant: str
    canonical: str
    functions: frozenset[str]  # defined at the top level of both programs
    param: str | None          # the entry point's parameter, when it has exactly one
    recorded: tuple[dict, ...]  # the witness triples stored for the unit


@dataclass(frozen=True)
class Store:
    units: dict[str, Unit]
    unit_of: dict[str, str]  # clause id -> unit id


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines()
            if x.strip()]


def _functions(code: str) -> dict[str, ast.FunctionDef]:
    return {n.name: n for n in ast.parse(code).body if isinstance(n, ast.FunctionDef)}


def canonical_solutions(bench: Path) -> dict[str, list[str]]:
    """Entry point -> the canonical programs under that name (HumanEval+ reuses six names)."""
    out: dict[str, list[str]] = {}
    for r in read_jsonl(bench):
        if r.get("family") == "clean":
            out.setdefault(r["entry_point"], []).append(r["code"])
    return out


def load(witnesses: Path, bench: Path | None = None) -> Store:
    """The buggy units of the witness file, each paired with its canonical solution
    (from ``bench``; by default the benchmark file that ships with the repository)."""
    bench = bench or BENCH
    canon = canonical_solutions(bench)
    units, unit_of = {}, {}
    for r in read_jsonl(witnesses):
        unit_of[r["clause_id"]] = uid = r["unit_id"]
        if uid in units:
            continue
        entry = r.get("entry_point") or uid.rsplit("_", 1)[0]
        codes = canon.get(entry, [])
        if len(codes) != 1:
            raise ValueError(f"{uid}: {len(codes)} canonical solutions named {entry!r} in {bench}")
        ours, theirs = _functions(r["code"]), _functions(codes[0])
        if entry not in ours or entry not in theirs:
            raise ValueError(f"{uid}: {entry!r} is not defined in both programs")
        a = theirs[entry].args
        plain = not (a.vararg or a.kwarg or a.kwonlyargs)
        params = [p.arg for p in a.posonlyargs + a.args]
        units[uid] = Unit(uid, entry, r["code"], codes[0], frozenset(ours) & frozenset(theirs),
                          params[0] if plain and len(params) == 1 else None,
                          tuple(r.get("witness", {}).get("witnesses", ())))
    return Store(units, unit_of)


# ---------------------------------------------------------------- execution

# Runs in its own interpreter (-I: no site, no environment). Values come back as text. Two
# results are the same when equal, or when they are numbers, or lists or tuples of numbers,
# within 1e-6: the tolerance the witness export used, applied inside containers as well, so
# rounding noise is never read as a difference.
_CHILD = r'''
import ast, io, json, sys
job = json.loads(sys.stdin.read())
out, sys.stdout = sys.stdout, io.StringIO()  # whatever the audited code prints is dropped

def load(src):
    ns = {}
    exec(src, ns)
    return ns

progs = {"mutant": load(job["mutant"]), "canonical": load(job["canonical"])}

def same(x, y):
    try:
        if x == y:
            return True
    except Exception:
        return False
    if isinstance(x, (int, float)) and isinstance(y, (int, float)):
        if x != x and y != y:
            return True
        try:
            return (isinstance(x, float) or isinstance(y, float)) and abs(x - y) < 1e-6
        except OverflowError:
            return False
    if type(x) is type(y) and isinstance(x, (list, tuple)) and len(x) == len(y):
        return all(same(a, b) for a, b in zip(x, y))
    return False

def run(prog, call):
    args, kwargs = ast.literal_eval(call["args"]), ast.literal_eval(call["kwargs"])
    try:
        return ("ok", progs[prog][call["fn"]](*args, **kwargs))  # fresh arguments each time
    except BaseException as e:  # SystemExit too: the next call must still run
        return ("raise", type(e).__name__)

def said(got, claim):
    if claim[0] == "raise":
        return got[0] == "raise" and claim[1] in (None, got[1])
    if claim[0] == "repr":
        return got[0] == "ok" and repr(got[1])[:len(claim[1])] == claim[1]
    return got[0] == "ok" and same(ast.literal_eval(claim[1]), got[1])

results = []
for call in job["calls"]:
    got = {p: run(p, call) for p in ("mutant", "canonical")}
    m, c = got["mutant"], got["canonical"]
    results.append({
        "differ": not (m[0] == c[0] and (same(m[1], c[1]) if m[0] == "ok" else m[1] == c[1])),
        "said": {p: said(got[p], claim) for p, claim in call["say"].items()},
        "mutant": repr(m[1])[:200] if m[0] == "ok" else "raises " + m[1],
        "canonical": repr(c[1])[:200] if c[0] == "ok" else "raises " + c[1]})
out.write("@@" + json.dumps(results) + "\n")
'''


def _child(mutant: str, canonical: str, calls: list[dict], timeout: float) -> list[dict] | None:
    """Results of ``calls`` on both programs, or None when the time limit was reached."""
    job = json.dumps({"mutant": mutant, "canonical": canonical, "calls": calls})
    try:
        r = subprocess.run([sys.executable, "-I", "-c", _CHILD], input=job,
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None
    for line in r.stdout.splitlines():
        if line.startswith("@@"):
            return json.loads(line[2:])
    raise RuntimeError("the programs could not be run: " + (r.stderr.strip()[-400:] or "no output"))


def run_calls(unit: Unit, calls: list[dict], timeout: float = TIMEOUT_S,
              timeout_one: float = TIMEOUT_ONE_S) -> list[dict]:
    """One result per call, in order. A batch that does not finish is run again one call at a
    time, so one endless loop costs one input and not the unit; an input that still does not
    finish is reported with ``timeout`` set and counts as no difference."""
    if not calls:
        return []
    got = _child(unit.mutant, unit.canonical, calls, timeout)
    if got is not None:
        return got
    out = []
    for c in calls:
        one = _child(unit.mutant, unit.canonical, [c], timeout_one)
        out.append(one[0] if one else {
            "timeout": True, "differ": False, "said": dict.fromkeys(c["say"], False),
            "mutant": "no result in time", "canonical": "no result in time"})
    return out


def _call(fn: str, reading: tuple[list, dict], say: dict[str, tuple]) -> dict:
    args, kwargs = reading
    return {"fn": fn, "args": repr(list(args)), "kwargs": repr(kwargs),
            "say": {side: [kind, x if kind != "value" else repr(x)]
                    for side, (kind, x) in say.items()}}


def _shown(fn: str, reading: tuple[list, dict]) -> str:
    args, kwargs = reading
    return f"{fn}({', '.join([*map(repr, args), *(f'{k}={v!r}' for k, v in kwargs.items())])})"


def _recorded_call(unit: Unit, triple: dict) -> dict | None:
    """The call a stored witness triple stands for; None when its input was cut at 300
    characters by the export and can no longer be read back."""
    args = _value(_parse(triple["input"]))
    if not isinstance(args, (list, tuple)):
        return None
    say = {}
    for side in SIDES:
        text = triple[side]
        if text.startswith("raises "):
            say[side] = ("raise", text[len("raises "):])
        else:
            value = _value(_parse(text))
            say[side] = ("repr", text) if value is _NO else ("value", value)
    return _call(unit.entry, (list(args), {}), say)


def verify(store: Store, labels: dict[str, list[dict]], timeout: float = TIMEOUT_S,
           timeout_one: float = TIMEOUT_ONE_S) -> dict:
    """Both checks of the module docstring. ``labels`` maps a rule name to its label rows.

    Returns ``{"recorded": [...], "labels": {rule: [...]}}``: one record per stored witness
    triple, and one per violated label with the inputs its note cites. One child process per
    unit serves both checks and every rule.
    """
    recorded = {uid: [{"unit_id": uid, "call": _recorded_call(u, t)} for t in u.recorded]
                for uid, u in store.units.items()}
    records: dict[str, list[dict]] = {rule: [] for rule in labels}
    for rule, rows in labels.items():
        for r in rows:
            if r["holds"]:
                continue
            if r["clause_id"] not in store.unit_of:
                raise ValueError(f"{rule}: {r['clause_id']} has no row in the witness file")
            unit = store.units[store.unit_of[r["clause_id"]]]
            cited = cited_inputs(r.get("witness_cited") or "", set(unit.functions),
                                 unit.entry, unit.param)
            records[rule].append({"clause_id": r["clause_id"], "unit_id": unit.unit_id,
                                  "cited": cited})

    for uid, unit in store.units.items():
        calls, slots = [], []
        for rec in recorded[uid]:
            if rec["call"]:
                slots.append((rec, None))
                calls.append(rec["call"])
        for rows in records.values():
            for rec in rows:
                if rec["unit_id"] == uid:
                    for c in rec["cited"]:
                        for reading in c.readings:
                            slots.append((rec, c))
                            calls.append(_call(c.fn, reading, c.say))
        for (rec, c), res in zip(slots, run_calls(unit, calls, timeout, timeout_one)):
            if c is None:
                rec["result"] = res
            else:
                rec.setdefault("results", {}).setdefault(id(c), []).append(res)

    out = {"recorded": [], "labels": {}}
    for uid in store.units:
        for rec in recorded[uid]:
            res = rec.get("result")
            out["recorded"].append({
                "unit_id": uid, "runnable": res is not None,
                "reproduced": bool(res and res["differ"] and all(res["said"].values()))})
    for rule, rows in records.items():
        out["labels"][rule] = []
        for rec in rows:
            inputs = [_input(c, rec["results"][id(c)]) for c in rec["cited"]]
            verdict = ("not runnable" if not inputs else
                       "confirmed" if any(i["confirms"] for i in inputs) else "not confirmed")
            out["labels"][rule].append({"clause_id": rec["clause_id"], "unit_id": rec["unit_id"],
                                        "verdict": verdict, "inputs": inputs})
    return out


def _input(c: Cited, results: list[dict]) -> dict:
    """What happened to one cited input. It confirms its label when the programs differ on
    it and every result the note states for it is reproduced. A triple has no call syntax to
    say how its literal is passed, so it has two readings and confirms under either; the one
    reported is the confirming one, else the one closest to what the note states."""
    ok = [r["differ"] and all(r["said"].values()) for r in results]
    k = ok.index(True) if any(ok) else max(range(len(results)),
                                           key=lambda j: sum(results[j]["said"].values()))
    res = results[k]
    return {"form": c.form, "call": _shown(c.fn, c.readings[k]), "confirms": any(ok),
            "differ": res["differ"], "said": res["said"], "timeout": bool(res.get("timeout")),
            "mutant": res["mutant"], "canonical": res["canonical"]}


def summary(result: dict) -> dict[str, int]:
    """The counts the paper reports, as one flat mapping."""
    rec = result["recorded"]
    out = {"units": len({r["unit_id"] for r in rec}), "recorded": len(rec),
           "recorded reproduced": sum(r["reproduced"] for r in rec),
           "recorded not reproduced": sum(r["runnable"] and not r["reproduced"] for r in rec),
           "recorded not runnable": sum(not r["runnable"] for r in rec)}
    for rule, rows in result["labels"].items():
        inputs = [i for r in rows for i in r["inputs"]]
        said = [ok for i in inputs for ok in i["said"].values()]
        out[f"{rule} violated"] = len(rows)
        for verdict in VERDICTS:
            out[f"{rule} {verdict}"] = sum(r["verdict"] == verdict for r in rows)
        out[f"{rule} inputs"] = len(inputs)
        out[f"{rule} inputs differ"] = sum(i["differ"] for i in inputs)
        out[f"{rule} inputs timed out"] = sum(i["timeout"] for i in inputs)
        out[f"{rule} stated"] = len(said)
        out[f"{rule} stated reproduced"] = sum(said)
    return out


# ---------------------------------------------------------------- report

def _share(n: int, total: int) -> str:
    return f"{n:>4} ({100 * n / total:5.1f}%)" if total else f"{n:>4}"


def report(result: dict) -> str:
    s = summary(result)
    lines = [
        "Witnesses re-run on the mutant and on the canonical solution (no model call)", "",
        f"recorded witnesses of {s['units']} units: {s['recorded']} inputs, "
        f"{s['recorded reproduced']} reproduced, {s['recorded not reproduced']} not reproduced, "
        f"{s['recorded not runnable']} not re-runnable (record cut short)", "",
        "labels marked violated, by the inputs their notes cite:",
        f"  {'rule':<8}{'violated':>9}{'confirmed':>15}{'not confirmed':>16}{'not runnable':>15}"]
    for rule in result["labels"]:
        n = s[f"{rule} violated"]
        lines.append(f"  {rule:<8}{n:>9}" + "".join(f"{_share(s[f'{rule} {v}'], n):>15}"
                                                   for v in VERDICTS))
    lines += ["", "cited inputs, and the results the notes state next to them:"]
    for rule in result["labels"]:
        lines.append(
            f"  {rule:<8}{s[f'{rule} inputs']:>4} inputs, the programs differ on "
            f"{s[f'{rule} inputs differ']}; {s[f'{rule} stated']} stated results, "
            f"{s[f'{rule} stated reproduced']} reproduced"
            + (f"; {s[f'{rule} inputs timed out']} inputs timed out"
               if s[f"{rule} inputs timed out"] else ""))
    lines += ["", "confirmed     = on an input the note cites the programs differ, and return what "
                  "the note says",
              "not confirmed = inputs were extracted and none of them does that",
              "not runnable  = the note cites no input in a form a machine can run"]
    return "\n".join(lines)


def details(result: dict) -> str:
    lines = []
    for rule, rows in result["labels"].items():
        for r in rows:
            lines.append(f"{rule:<7}{r['clause_id']:<34}{r['verdict']}")
            for i in r["inputs"]:
                said = ", ".join(f"{side} {'as stated' if ok else 'NOT as stated'}"
                                 for side, ok in i["said"].items())
                lines.append(f"         {i['form']:<7}{i['call'][:70]}  ->  mutant "
                             f"{i['mutant'][:40]} | canonical {i['canonical'][:40]}"
                             f"{'' if i['differ'] else '  [no difference]'}"
                             f"{'  [' + said + ']' if said else ''}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--witnesses", type=Path, default=WITNESSES)
    ap.add_argument("--narrow", type=Path, default=LABELS["narrow"])
    ap.add_argument("--broad", type=Path, default=LABELS["broad"])
    ap.add_argument("--bench", type=Path, default=BENCH,
                    help="benchmark file holding the canonical solutions (ships with the repo)")
    ap.add_argument("--details", action="store_true",
                    help="also print one line per label and per cited input")
    a = ap.parse_args(argv)

    if not require_stores(a.witnesses, a.narrow, a.broad, how={
            str(a.witnesses): "python -m specmirror.harness.export_clause_witnesses",
            str(a.narrow): LABELS_HOW, str(a.broad): LABELS_HOW}):
        return
    result = verify(load(a.witnesses, a.bench),
                    {"narrow": read_jsonl(a.narrow), "broad": read_jsonl(a.broad)})
    if a.details:
        print(details(result) + "\n")
    print(report(result))


if __name__ == "__main__":
    main()
