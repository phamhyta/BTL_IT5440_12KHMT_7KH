"""Re-running the clause-label witnesses by machine: extraction, execution, verdicts.

Every test here builds its own small programs, witness records and label notes, so the
suite needs neither ``data/labels/`` nor ``data/runs/``, which are not distributed. On a
copy without them the script prints one ``SKIP:`` line per missing store, with the reason,
and exits 0; that is tested below too. The numbers the paper reports are checked against
the real labels by ``verify_claims`` (group C23), which skips in the same way.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from specmirror.harness import verify_claims as vc
from specmirror.harness import verify_witnesses as vw

CODE = Path(__file__).resolve().parents[1]

CANON = {
    "double": '''
def half(x):
    return x / 2


def double(n):
    """Return twice n."""
    return n * 2
''',
    "pair": '''
def pair(a, b):
    """Return the sum of a and b."""
    return a + b
''',
    "first": '''
def first(xs):
    """Return the first item, or None for an empty list."""
    return xs[0] if xs else None
''',
}
MUTANT = {
    "double": CANON["double"].replace("x / 2", "x // 2")
                             .replace("return n * 2", "return n * 3 if n > 2 else n * 2"),
    "pair": CANON["pair"].replace("a + b", "a - b"),
    "first": CANON["first"].replace("xs[0] if xs else None", "xs[-1]"),
}
RECORDED = {
    "double": [{"input": "[3]", "canonical": "6", "mutant": "9"},
               {"input": "[10]", "canonical": "20", "mutant": "30"}],
    "pair": [{"input": "[7, 13]", "canonical": "20", "mutant": "-6"}],
    "first": [{"input": "[[]]", "canonical": "None", "mutant": "raises IndexError"},
              {"input": "[[1, 2]]", "canonical": "1", "mutant": "2"}],
}
# clause id -> (holds, note); what each note is there to exercise is on its right
NARROW = {
    "double_bug:c0": (False, "Ran the mutant: double(3) -> 9, canonical 6."),       # a call
    "double_bug:c1": (False, "double(1) -> 2, the same as the canonical."),         # no difference
    "double_bug:c2": (False, "Read the code: the n > 2 branch triples; d(5) = 15."),  # no input
    "double_bug:c3": (True, "double(1) -> 2 as documented."),                       # not violated
    "double_bug:c4": (False, "double(3) -> 10 where canonical returns 6."),         # wrong result
    "double_bug:c5": (False, "n=4 -> 12, canonical 8; swept n=1..50."),             # a parameter
    "double_bug:c6": (False, "The helper is wrong too: half(5) -> 2, canonical 2.5."),
    "pair_bug:c0": (False, "Witness [7, 13]: canonical 20, mutant -6."),            # a triple
    "pair_bug:c1": (False, "On 12 of 12 inputs the outputs diverge."),              # no input
    "first_bug:c0": (False, "[1, 2]: canonical 1, mutant 2; "
                            "[] -> canonical None, mutant raises IndexError."),
}
BROAD = {
    "double_bug:c0": (False, "double(10**2) -> 300, canonical 200."),               # a power
    "double_bug:c1": (False, "Canonical double(3) = 6, mutant returns 9."),         # named side
    "double_bug:c2": (True, ""),
    "double_bug:c3": (False, ""),                                                   # empty note
    "double_bug:c4": (True, ""),
    "double_bug:c5": (False, "n=4 and again n=4: n=4 -> 12."),                      # cited thrice
    "double_bug:c6": (True, ""),
    "pair_bug:c0": (False, "pair(a=1, b=2) -> -1 (canonical 3)"),                   # keywords
    "pair_bug:c1": (True, ""),
    "first_bug:c0": (True, ""),
}
EXPECTED = {
    "units": 3, "recorded": 5, "recorded reproduced": 5, "recorded not reproduced": 0,
    "recorded not runnable": 0,
    "narrow violated": 9, "narrow confirmed": 5, "narrow not confirmed": 2,
    "narrow not runnable": 2, "narrow inputs": 8, "narrow inputs differ": 7,
    "narrow inputs timed out": 0, "narrow stated": 15, "narrow stated reproduced": 14,
    "broad violated": 5, "broad confirmed": 4, "broad not confirmed": 0,
    "broad not runnable": 1, "broad inputs": 4, "broad inputs differ": 4,
    "broad inputs timed out": 0, "broad stated": 7, "broad stated reproduced": 7,
}


def write(path: Path, rows: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return path


def build(root: Path, canon: dict, mutant: dict, recorded: dict, narrow: dict,
          broad: dict | None = None) -> dict[str, Path]:
    """A labels/ directory and a benchmark file under ``root``, shaped like the real ones."""
    witnesses = []
    for cid in narrow:
        name = cid.split("_bug")[0]
        row = {"unit_id": f"{name}_bug", "clause_id": cid, "clause_text": "a clause",
               "code": mutant[name], "gt_holds_induced": False, "injected": "subtle_bug",
               "entry_point": name, "witness": {"witnesses": recorded.get(name, [])}}
        if name == "first":
            del row["entry_point"]  # the name is then read off the unit id
        witnesses.append(row)
    bench = [{"family": "clean", "entry_point": n, "code": c} for n, c in canon.items()]
    bench.append({"family": "subtle_bug", "entry_point": next(iter(canon)), "code": "x = 1\n"})

    def labels(notes):
        return [{"clause_id": c, "holds": holds, "witness_cited": note}
                for c, (holds, note) in notes.items()]

    return {"witnesses": write(root / "labels" / "clause_witnesses.jsonl", witnesses),
            "narrow": write(root / "labels" / "clause_gt.jsonl", labels(narrow)),
            "broad": write(root / "labels" / "clause_gt_broad.jsonl", labels(broad or {})),
            "bench": write(root / "bench.jsonl", bench)}


def run(paths: dict[str, Path], **kw) -> dict:
    return vw.verify(vw.load(paths["witnesses"], paths["bench"]),
                     {"narrow": vw.read_jsonl(paths["narrow"]),
                      "broad": vw.read_jsonl(paths["broad"])}, **kw)


def one_unit(root: Path, canon: str, mutant: str, note: str, recorded=()) -> dict:
    """Verify a single unit ``f`` whose one violated label carries ``note``."""
    paths = build(root, {"f": canon}, {"f": mutant}, {"f": list(recorded)},
                  {"f_bug:c0": (False, note)})
    return run(paths, timeout=1.5, timeout_one=1.5)


@pytest.fixture
def paths(tmp_path):
    return build(tmp_path, CANON, MUTANT, RECORDED, NARROW, BROAD)


def cite(note, functions=("f",), entry="f", param="n"):
    return [(c.form, c.fn, c.readings, c.say)
            for c in vw.cited_inputs(note, set(functions), entry, param)]


# ---------------------------------------------------------------- what is extracted

def test_a_literal_does_not_start_inside_a_word():
    assert vw.literal_at("-3.5e2,", 0) == (6, -350.0)
    assert vw.literal_at("{'a': [1, (2, None)]} next", 0) == (21, {"a": [1, (2, None)]})
    assert vw.literal_at("mutant's 'x'", 6) is None     # an apostrophe, not a string
    assert vw.literal_at("xs[1]", 2) is None            # a subscript, not a list
    assert vw.literal_at("[1, 2", 0) is None            # never closed
    assert vw.literal_at("1..50", 0) is None            # a range, not the number 1
    assert vw.literal_at("5 items", 0) == (1, 5)


def test_a_call_needs_a_known_function_and_literal_arguments():
    assert cite("f(6) -> [6]") == [("call", "f", [([6], {})], {"mutant": ("value", [6])})]
    assert cite("helper([1, 2], 3) and f(10**3)", functions=("f", "helper")) == [
        ("call", "helper", [([[1, 2], 3], {})], {}), ("call", "f", [([1000], {})], {})]
    assert cite("g(6) -> [6]") == []          # g is not defined: an abbreviation or a typo
    assert cite("f(x) -> 3") == []            # x is not a literal
    assert cite("f(1..4): 2, 4, 6") == []     # a range of inputs
    assert cite("obj.f(3) and prof(3)") == []  # another function whose name ends the same


def test_a_named_parameter_needs_a_one_parameter_function():
    assert cite("with n=40 the count is off") == [("param", "f", [([40], {})], {})]
    assert cite("with n=40 the count is off", param=None) == []
    assert cite("swept n=1..300; n == 3 is special; len=4") == []


def test_a_bare_literal_needs_both_outputs():
    both = {"canonical": ("value", 2), "mutant": ("value", 6)}
    assert cite("[6,4]: canonical 2, mutant 6", param=None) == [
        ("triple", "f", [([[6, 4]], {}), ([6, 4], {})], both)]
    assert cite("for [4.0, 6.0] the mutant returns [0.0, 0.5]") == []   # one output only
    assert cite("returns [6,4]: canonical 2, mutant 6") == []           # that is an output
    assert cite("12 of 12 inputs diverge") == []


def test_one_input_cited_twice_is_one_input():
    assert cite("f(3) -> 9; canonical f(3) = 6; f(4)") == [
        ("call", "f", [([3], {})], {"mutant": ("value", 9), "canonical": ("value", 6)}),
        ("call", "f", [([4], {})], {})]


def test_stated_results():
    v = lambda x: ("value", x)  # noqa: E731
    assert vw.stated(" -> [9]", 0) == {"mutant": v([9])}
    assert vw.stated(" -> 3 vs canonical 1", 0) == {"mutant": v(3), "canonical": v(1)}
    assert vw.stated(" (a square): canonical 3, mutant 40", 0) == {"canonical": v(3), "mutant": v(40)}
    assert vw.stated(" = 4, mutant returns 20", 0, implicit="canonical") == {
        "canonical": v(4), "mutant": v(20)}
    assert vw.stated(" -> raises IndexError", 0) == {"mutant": ("raise", "IndexError")}
    assert vw.stated(": canonical 0.5, mutant ZeroDivisionError", 0) == {
        "canonical": v(0.5), "mutant": ("raise", "ZeroDivisionError")}
    assert vw.stated(": canonical 0, mutant raises", 0) == {
        "canonical": v(0), "mutant": ("raise", None)}
    # a description is not a value, and a list of alternatives belongs to no one call
    assert vw.stated(" -> 3 odd items", 0) == {}
    assert vw.stated(" -> [0], where canonical returns [1] / [2]", 0) == {"mutant": v([0])}
    assert vw.stated(" gives 14", 0) == {}


# ---------------------------------------------------------------- verdicts

def test_verdicts_and_counts(paths):
    result = run(paths)
    assert vw.summary(result) == EXPECTED
    verdict = {r["clause_id"]: r["verdict"] for r in result["labels"]["narrow"]}
    assert "double_bug:c3" not in verdict  # a label that holds is not re-run
    assert [c for c, v in verdict.items() if v == "not confirmed"] == [
        "double_bug:c1", "double_bug:c4"]
    assert [c for c, v in verdict.items() if v == "not runnable"] == [
        "double_bug:c2", "pair_bug:c1"]


def test_differing_with_the_wrong_stated_result_does_not_confirm(paths):
    label = next(r for r in run(paths)["labels"]["narrow"] if r["clause_id"] == "double_bug:c4")
    (cited,) = label["inputs"]
    assert cited["differ"] and not cited["confirms"]
    assert cited["said"] == {"mutant": False, "canonical": True}


def test_a_triple_is_read_as_one_argument_or_as_the_argument_list(paths):
    by_clause = {r["clause_id"]: r for r in run(paths)["labels"]["narrow"]}
    assert [i["call"] for i in by_clause["pair_bug:c0"]["inputs"]] == ["pair(7, 13)"]
    assert [i["call"] for i in by_clause["first_bug:c0"]["inputs"]] == ["first([1, 2])",
                                                                       "first([])"]
    assert by_clause["first_bug:c0"]["inputs"][1]["mutant"] == "raises IndexError"


def test_recorded_witnesses_that_no_longer_reproduce(tmp_path):
    canon = "def f(n):\n    return 'a' * n\n"
    mutant = "def f(n):\n    return 'b' * n\n"
    cut = repr("a" * 400)[:300], repr("b" * 400)[:300]  # the export cuts a repr at 300
    recorded = [{"input": "[400]", "canonical": cut[0], "mutant": cut[1]},  # still comparable
                {"input": "[2]", "canonical": "'aa'", "mutant": "'bb'"},
                {"input": "[2]", "canonical": "'aa'", "mutant": "'cc'"},    # not what it returns
                {"input": "[3]", "canonical": "'aaa'", "mutant": "raises ValueError"},
                {"input": "[[1, 2, 3", "canonical": "1", "mutant": "2"}]    # input cut short
    result = one_unit(tmp_path, canon, mutant, "", recorded)
    assert [(r["runnable"], r["reproduced"]) for r in result["recorded"]] == [
        (True, True), (True, True), (True, False), (True, False), (False, False)]
    s = vw.summary(result)
    assert (s["recorded"], s["recorded reproduced"], s["recorded not reproduced"],
            s["recorded not runnable"]) == (5, 2, 2, 1)
    assert s["narrow not runnable"] == 1  # an empty note cites nothing


# ---------------------------------------------------------------- execution

def test_what_counts_as_a_difference(tmp_path):
    canon = '''
def f(x):
    if x == 1:
        return 0.1 + 0.2
    if x == 2:
        return [1.0, (2.0, 3.0)]
    if x in (3, 4):
        raise ValueError("no")
    if x == 5:
        print("noise")
    return x
'''
    mutant = '''
def f(x):
    if x == 1:
        return 0.3
    if x == 2:
        return [1.0000000001, (2.0, 3.0)]
    if x == 3:
        raise ValueError("another message")
    if x == 4:
        raise KeyError("no")
    if x == 5:
        print("@@ not a result line")
        return 6
    if x == 6:
        raise SystemExit(3)
    if x == 8:
        return [8]
    return x
'''
    result = one_unit(tmp_path, canon, mutant, "f(1) f(2) f(3) f(4) f(5) f(6) f(7) f(8)")
    (label,) = result["labels"]["narrow"]
    assert [i["differ"] for i in label["inputs"]] == [
        False,  # floats within 1e-6
        False,  # the same inside a list
        False,  # the same exception type
        True,   # another exception type
        True,   # and what the programs print is not read as a result
        True,   # an exit is a raise; the inputs after it still run
        False,
        True]   # 8 against [8]
    assert label["inputs"][5]["mutant"] == "raises SystemExit"
    assert label["verdict"] == "confirmed"


def test_each_program_gets_its_own_copy_of_the_arguments(tmp_path):
    canon = "def f(xs):\n    return xs[0]\n"
    mutant = "def f(xs):\n    xs.sort()\n    return xs[0]\n"
    (label,) = one_unit(tmp_path, canon, mutant, "f([3, 1, 2]) -> 1, canonical 3")["labels"]["narrow"]
    assert label["inputs"][0]["said"] == {"mutant": True, "canonical": True}
    assert label["verdict"] == "confirmed"


def test_an_endless_loop_costs_one_input_not_the_unit(tmp_path):
    canon = "def f(n):\n    return n\n"
    mutant = "def f(n):\n    while n == 0:\n        pass\n    return n + 1\n"
    result = one_unit(tmp_path, canon, mutant, "f(1) -> 2, canonical 1; f(0) hangs; f(2) -> 3.",
                      [{"input": "[5]", "canonical": "5", "mutant": "6"}])
    (label,) = result["labels"]["narrow"]
    assert [(i["timeout"], i["differ"]) for i in label["inputs"]] == [
        (False, True), (True, False), (False, True)]
    assert label["verdict"] == "confirmed"
    assert vw.summary(result)["narrow inputs timed out"] == 1
    assert result["recorded"] == [{"unit_id": "f_bug", "runnable": True, "reproduced": True}]


def test_a_label_whose_only_input_hangs_is_not_confirmed(tmp_path):
    canon = "def f(n):\n    return n\n"
    mutant = "def f(n):\n    while n == 0:\n        pass\n    return n\n"
    (label,) = one_unit(tmp_path, canon, mutant, "f(0) never returns")["labels"]["narrow"]
    assert label["verdict"] == "not confirmed" and label["inputs"][0]["timeout"]


# ---------------------------------------------------------------- inputs that do not fit

def test_the_canonical_solution_must_be_unambiguous(tmp_path, paths):
    rows = vw.read_jsonl(paths["bench"])
    twice = write(tmp_path / "twice.jsonl", rows + [rows[0]])
    with pytest.raises(ValueError, match="2 canonical solutions named 'double'"):
        vw.load(paths["witnesses"], twice)
    none = write(tmp_path / "none.jsonl", [r for r in rows if r["entry_point"] != "pair"])
    with pytest.raises(ValueError, match="0 canonical solutions named 'pair'"):
        vw.load(paths["witnesses"], none)
    other = write(tmp_path / "other.jsonl", [dict(r, code="def g():\n    pass\n") for r in rows])
    with pytest.raises(ValueError, match="is not defined in both programs"):
        vw.load(paths["witnesses"], other)


def test_a_label_without_a_witness_row_is_an_error(paths):
    store = vw.load(paths["witnesses"], paths["bench"])
    stray = [{"clause_id": "elsewhere_bug:c0", "holds": False, "witness_cited": "f(1)"}]
    with pytest.raises(ValueError, match="elsewhere_bug:c0 has no row in the witness file"):
        vw.verify(store, {"narrow": stray})


# ---------------------------------------------------------------- the command

def _files(root: Path) -> dict[Path, bytes]:
    return {p: p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def test_the_command_prints_the_counts_and_writes_nothing(paths, tmp_path, capsys):
    before = _files(tmp_path)
    argv = ["--witnesses", str(paths["witnesses"]), "--narrow", str(paths["narrow"]),
            "--broad", str(paths["broad"]), "--bench", str(paths["bench"])]
    assert vw.main(argv) is None
    out = capsys.readouterr().out
    assert "recorded witnesses of 3 units: 5 inputs, 5 reproduced, 0 not reproduced" in out
    table = [line.split() for line in out.splitlines() if line.startswith(("  narrow", "  broad"))]
    assert table[0] == ["narrow", "9", "5", "(", "55.6%)", "2", "(", "22.2%)", "2", "(", "22.2%)"]
    assert table[1] == ["broad", "5", "4", "(", "80.0%)", "0", "(", "0.0%)", "1", "(", "20.0%)"]
    assert "narrow     8 inputs, the programs differ on 7; 15 stated results, 14 reproduced" in out
    assert "double_bug:c4" not in out  # per-label lines only on request

    assert vw.main([*argv, "--details"]) is None
    out = capsys.readouterr().out
    assert "narrow double_bug:c4" in out and "mutant NOT as stated, canonical as stated" in out
    assert "[no difference]" in out
    assert _files(tmp_path) == before


def test_without_the_labels_the_command_skips_with_the_reason(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert vw.main([]) is None  # returned normally: exit code 0
    out = capsys.readouterr().out.splitlines()
    assert len(out) == 3 and all(line.startswith("SKIP: data/labels/clause_") for line in out)
    assert all("is not distributed with this repository; run " in line
               and line.endswith(" to regenerate it") for line in out)
    assert list(tmp_path.iterdir()) == []


def test_without_the_labels_the_process_exits_zero(tmp_path):
    r = subprocess.run([sys.executable, "-m", "specmirror.harness.verify_witnesses"],
                       cwd=tmp_path, capture_output=True, text=True, timeout=120,
                       env={"PYTHONPATH": str(CODE), "PATH": "/usr/bin:/bin"})
    assert r.returncode == 0, r.stderr
    assert r.stdout.startswith("SKIP: data/labels/clause_witnesses.jsonl"), r.stdout
    assert list(tmp_path.iterdir()) == []


# ---------------------------------------------------------------- the published numbers

def test_the_independent_recount_agrees(paths, tmp_path, monkeypatch):
    monkeypatch.setattr(vw, "BENCH", paths["bench"])
    got = vc.c_witness(vc.Data(tmp_path))
    renamed = {"recorded inputs": "recorded"}
    assert got == {k: EXPECTED[renamed.get(k, k)] for k in got}
    claim, where, inputs, fn, paper, decimals = vc.CLAIMS["C23"]
    assert fn is vc.c_witness and decimals == 0
    assert set(paper) <= set(got)  # every published value is one the recount produces
    assert all((tmp_path / f"{name}.jsonl").exists() for name in inputs)
    for rule in ("narrow", "broad"):  # the three classes partition the violated labels
        assert paper[f"{rule} violated"] == sum(
            paper[f"{rule} {v}"] for v in vw.VERDICTS)


@pytest.mark.corpus
def test_the_shipped_canonical_solutions_are_the_humaneval_plus_ones():
    """The script reads the canonical solutions from the benchmark file so that it needs
    neither the corpus extra nor the network; they must be the solutions the witnesses
    were exported against."""
    pytest.importorskip("evalplus")
    from specmirror.corpus.loaders import clean_code, load_humaneval_plus

    shipped = vw.canonical_solutions(vw.BENCH)
    items = load_humaneval_plus()
    assert sum(map(len, shipped.values())) == len(items)
    assert all(clean_code(i) in shipped[i["entry_point"]] for i in items)
