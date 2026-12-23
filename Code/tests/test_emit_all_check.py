"""--check must report changed numbers, ignore formatting, and leave the paper's tables alone."""

from pathlib import Path

from specmirror.harness import emit_all

ROW = "\\toprule\nMethod & F1 \\\\\n\\midrule\nB1 & ${}$ \\\\\n"


def test_formatting_is_ignored_and_numbers_are_not():
    old = {"t.tex": ROW.format("\\mathbf{0.66}")}
    assert emit_all.compare(old, {"t.tex": "% caption changed\n" + ROW.format(".66")}) == {}
    assert "t.tex" in emit_all.compare(old, {"t.tex": ROW.format("0.67")})


def test_check_restores_tables(tmp_path, monkeypatch):
    (tmp_path / "t.tex").write_text(ROW.format("0.66"))
    monkeypatch.setattr(emit_all, "TABLES", tmp_path)

    def fake(check, before):
        (tmp_path / "t.tex").write_text(ROW.format("0.99"))
        (tmp_path / "new.tex").write_text("x")
        return 1

    monkeypatch.setattr(emit_all, "_run", fake)
    assert emit_all.run(True) == 1
    assert (tmp_path / "t.tex").read_text() == ROW.format("0.66")
    assert not (tmp_path / "new.tex").exists()


# The three emitters whose store is not a module-level Path(...) constant: one takes it from a
# function of another module, one names it inside main(), one imports the constant.
INDIRECT = {
    "emit_rq1_methods": "data/runs/rq1_full.jsonl",
    "emit_unit_tables": "data/runs/rq1_full_mbpp_plus.jsonl",
    "emit_judge_frontier": "data/runs/judge_frontier.jsonl",
}


def test_inputs_reach_stores_named_in_a_function_or_another_module():
    for module, store in INDIRECT.items():
        assert [str(p) for p in emit_all.inputs(module)] == [store]
    assert emit_all.inputs("emit_gate_truth") == []  # reads nothing from data/
    # one store of an any_of call is enough, so the call itself adds no required input
    assert len(emit_all.inputs("emit_gate_outcomes")) == 2


def _copy_without_logs(tmp_path, monkeypatch):
    code = tmp_path / "Code"
    code.mkdir()
    (tmp_path / "Paper" / "tables").mkdir(parents=True)
    # the emitters run as `python -m specmirror.harness...` from the empty copy
    monkeypatch.setenv("PYTHONPATH", str(Path(emit_all.__file__).resolve().parents[2]))
    monkeypatch.setattr(emit_all, "CODE", code)
    monkeypatch.setattr(emit_all, "TABLES", tmp_path / "Paper" / "tables")
    monkeypatch.setattr(emit_all, "emitters", lambda: list(INDIRECT))
    return tmp_path


def _assert_all_skipped(tmp_path, out):
    assert "ran 0, skipped 3 (missing logs), failed 0" in out
    for module, store in INDIRECT.items():
        assert f"  skip  {module}: missing {store}" in out
    assert "  ok  " not in out
    assert "no table was rebuilt" in out and "matches the paper" not in out
    assert [p for p in tmp_path.rglob("*") if p.is_file()] == []


def test_copy_without_logs_skips_the_indirect_emitters(tmp_path, monkeypatch, capsys):
    root = _copy_without_logs(tmp_path, monkeypatch)
    assert emit_all.run(True) == 0
    _assert_all_skipped(root, capsys.readouterr().out)


def test_skip_line_printed_by_an_emitter_is_a_skip_not_ok(tmp_path, monkeypatch, capsys):
    """Even when ``inputs`` finds nothing, the emitter's own SKIP line decides."""
    root = _copy_without_logs(tmp_path, monkeypatch)
    monkeypatch.setattr(emit_all, "inputs", lambda module: [])
    assert emit_all.run(True) == 0
    _assert_all_skipped(root, capsys.readouterr().out)


def test_skip_paths_reads_only_skip_lines():
    out = ("wrote x.tex\n"
           "SKIP: data/runs/a.jsonl is not distributed with this repository; run x to regenerate it\n")
    assert emit_all.skip_paths(out) == ["data/runs/a.jsonl"]
    assert emit_all.skip_paths("wrote x.tex\n") == []
