"""--check must report changed numbers, ignore formatting, and leave the paper's tables alone."""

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
