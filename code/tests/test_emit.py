"""Emitting LaTeX fragments compatible with the essay's tables."""

from specmirror.metrics.emit import (
    emit_tab_conform,
    emit_tab_eps,
    emit_tab_main,
    harmonic_mean,
)


def test_emit_tab_main_bolds_specmirror_and_handles_missing():
    res = {
        "B1 LLM match": {"TF": 0.58, "VC": 0.41, "RR": None, "AURC": 17.4},
        "SpecMirror": {"TF": 0.91, "VC": 0.85, "RR": 0.23, "AURC": 6.2},
    }
    out = emit_tab_main(res)
    assert out.strip().startswith("\\begin{tabular}")
    assert "\\textbf{SpecMirror}" in out
    assert "0.91" in out and "0.58" in out
    assert "--" in out  # B1 has no RR


def test_emit_tab_eps_keeps_exec_before_arch():
    out = emit_tab_eps({"exec": 0.03, "dec": 0.07, "arch": 0.10})
    assert out.index("Execution") < out.index("Graph inv.")
    assert "0.03" in out and "0.10" in out


def test_emit_tab_conform_has_ac_column():
    out = emit_tab_conform({"SpecMirror": {"P": 0.89, "R": 0.82, "F1": 0.85, "AC": 0.83}})
    assert "AC" in out and "0.83" in out


def test_harmonic_mean_matches_definition():
    assert abs(harmonic_mean(0.89, 0.82) - (2 * 0.89 * 0.82 / (0.89 + 0.82))) < 1e-9
    assert harmonic_mean(0.0, 0.0) == 0.0
