"""Table and figure scripts on a copy without data/runs/ or data/labels/: SKIP, exit 0.

The raw measurement stores are not distributed (README section 1). Every script that
reads one must say so in a single ``SKIP:`` line per missing store and return normally
(exit code 0), without writing or deleting any table or figure.
"""

import importlib
import importlib.util
import subprocess
import sys
from pathlib import Path
from unittest import mock

import pytest

from specmirror.harness._stores import require_stores, skip_line

CODE = Path(__file__).resolve().parents[1]
FIGS = CODE.parent / "paper" / "figures" / "gen_measured_figs.py"

# (module, argv) -- argv is what main() would see on the command line.
SCRIPTS = [
    ("specmirror.harness.emit_clause_gt", []),
    ("specmirror.harness.emit_clause_gt", ["--paper"]),
    ("specmirror.harness.emit_e1_nodoc", []),
    ("specmirror.harness.emit_e6_seeds", []),
    ("specmirror.harness.emit_gate_outcomes", []),
    ("specmirror.harness.emit_generator_judge_matrix", []),
    ("specmirror.harness.emit_grain_sweep", []),
    ("specmirror.harness.emit_judge_frontier", []),
    ("specmirror.harness.emit_ksweep", []),
    ("specmirror.harness.emit_ksweep", ["--implant-only"]),
    ("specmirror.harness.emit_recall_law", []),
    ("specmirror.harness.emit_recall_law", ["--induced"]),
    ("specmirror.harness.emit_rq1_arch", []),
    ("specmirror.harness.emit_rq1_methods", []),
    ("specmirror.harness.emit_rq1_significance", ["--paper"]),
    ("specmirror.harness.emit_rq1_tables", []),
    ("specmirror.harness.emit_rq2_clause_labels", []),
    ("specmirror.harness.emit_rq3_channels", []),
    ("specmirror.harness.emit_rq3_decouple", []),
    ("specmirror.harness.emit_rq3_defense", []),
    ("specmirror.harness.emit_rq3_realistic", []),
    ("specmirror.harness.emit_rq4_shapley", []),
    ("specmirror.harness.emit_rq4_shapley", ["--per-slice"]),
    ("specmirror.harness.emit_rule_delta", []),
    ("specmirror.harness.emit_unit_tables", []),
    ("specmirror.harness.export_clause_witnesses", []),
    ("specmirror.harness.merge_clause_labels", ["--passes", "data/labels/passes.json"]),
    ("specmirror.harness.run_judge_frontier", ["--report-only"]),
    ("specmirror.harness.run_rq_overlap", ["--analyse-only"]),
    ("specmirror.calibration.measure_cpg_fidelity", []),
]


@pytest.fixture
def empty_copy(tmp_path, monkeypatch):
    """A code/ directory with no data/, plus a sibling paper/ that must stay empty."""
    code = tmp_path / "code"
    code.mkdir()
    monkeypatch.chdir(code)
    return tmp_path


def _files(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*") if p.is_file())


@pytest.mark.parametrize("module,argv", SCRIPTS, ids=lambda v: v if isinstance(v, str) else " ".join(v))
def test_missing_store_is_a_skip_not_an_error(module, argv, empty_copy, monkeypatch, capsys):
    try:
        mod = importlib.import_module(module)
    except ModuleNotFoundError as e:  # an optional extra (cpg, corpus, ...) is not installed
        if (e.name or "").startswith("specmirror"):
            raise
        pytest.skip(f"{module} needs {e.name}")
    monkeypatch.setattr(sys, "argv", [module, *argv])
    assert mod.main() is None  # returned normally: exit code 0, no SystemExit
    out = capsys.readouterr().out
    skips = [l for l in out.splitlines() if l.startswith("SKIP: ")]
    assert skips, out
    assert all("is not distributed with this repository; run " in l
               and l.endswith(" to regenerate it") for l in skips)
    assert _files(empty_copy) == []  # nothing written: no table, no summary, no stub store


def test_emitter_as_a_process_exits_zero(empty_copy):
    """The real entry point: `python -m ...` from an empty code/ directory."""
    env = {"PYTHONPATH": str(CODE), "PATH": "/usr/bin:/bin"}
    for module in ("specmirror.harness.emit_rq1_tables", "specmirror.harness.emit_rq4_shapley",
                   "specmirror.harness.emit_rq3_decouple"):
        r = subprocess.run([sys.executable, "-m", module], cwd=empty_copy / "code",
                           capture_output=True, text=True, env=env, timeout=120)
        assert r.returncode == 0, r.stderr
        assert r.stdout.startswith("SKIP: data/runs/"), r.stdout
    assert _files(empty_copy) == []


def test_require_stores_semantics(tmp_path, capsys):
    a, b = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    a.write_text("{}\n", encoding="utf-8")
    assert require_stores(a, how="x") is True
    assert capsys.readouterr().out == ""  # present: silent, behaviour unchanged

    assert require_stores(a, b, how={str(a): "run_a", str(b): "run_b"}) is False
    assert capsys.readouterr().out == skip_line(b, "run_b") + "\n"  # only the missing one

    assert require_stores(a, b, how="x", any_of=True) is True
    assert require_stores(tmp_path / "c", b, how="x", any_of=True) is False
    assert len(capsys.readouterr().out.splitlines()) == 2

    assert require_stores(str(tmp_path / "*.jsonl"), how="x") is True  # glob pattern
    assert require_stores(str(tmp_path / "z_*.jsonl"), how="x") is False


def test_figure_script_skips_store_figures_and_keeps_the_pngs(tmp_path, monkeypatch, capsys):
    """gen_measured_figs runs under `uv run` with matplotlib; matplotlib is stubbed here."""
    plt = mock.MagicMock()
    mpl = mock.MagicMock(pyplot=plt)
    monkeypatch.setitem(sys.modules, "matplotlib", mpl)
    monkeypatch.setitem(sys.modules, "matplotlib.pyplot", plt)
    spec = importlib.util.spec_from_file_location("gen_measured_figs_under_test", FIGS)
    figs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(figs)
    monkeypatch.setattr(figs, "RUNS", tmp_path / "code" / "data" / "runs")
    monkeypatch.setattr(figs, "OUT", tmp_path)

    figs.fig_riskcov()
    figs.fig_shapley()
    out = capsys.readouterr().out.splitlines()
    assert len(out) == 2 and all(l.startswith("SKIP: ") for l in out), out
    assert "rq2_riskcov.jsonl" in out[0] and "rq4_shapley.jsonl" in out[1]
    plt.subplots.assert_not_called()  # no figure drawn, so no PNG overwritten
