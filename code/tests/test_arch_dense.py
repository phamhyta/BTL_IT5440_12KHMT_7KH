"""Dense architecture corpus: E_arch decides the global-reachability invariant exactly."""

import pytest

pytest.importorskip("networkx")  # specmirror.experts / cpg need the `cpg` extra

from specmirror.corpus.arch import generate_arch_corpus
from specmirror.experts.adr import ArchitectureExpert
from specmirror.pipeline import audit_unit
from specmirror.types import NativeVerdict, RunConfig


def test_dense_corpus_earch_is_exact():
    cfg = RunConfig()
    corpus = generate_arch_corpus(8, dense=True, n_funcs=30)
    assert len(corpus) == 16  # 8 clean + 8 bypass
    for unit, clause, gt_holds, _injected in corpus:
        v = audit_unit(unit, [clause], [ArchitectureExpert()], cfg)[0]
        if gt_holds:
            assert v.sigma_N == NativeVerdict.HOLDS, f"{unit.unit_id} should hold"
        else:
            assert v.sigma_N == NativeVerdict.VIOLATED, f"{unit.unit_id} should be violated"


def test_dense_modules_parse_and_scale():
    import ast
    corpus = generate_arch_corpus(2, dense=True, n_funcs=60)
    for unit, *_ in corpus:
        ast.parse(unit.code)  # valid Python
        assert unit.code.count("def ") >= 60  # genuinely large
