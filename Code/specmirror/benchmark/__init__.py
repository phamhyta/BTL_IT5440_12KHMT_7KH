"""SpecDrift-Bench: a reproducible benchmark of LLM-generated code with labelled,
injected intent drift (backdoor / functional-bug / scope-creep / architecture-violation).

The benchmark consists of a deterministic *builder* (:mod:`specmirror.benchmark.build`), a
reference *scorer* (:mod:`specmirror.benchmark.score`), and the built artifact
``data/benchmark/specdrift_bench.jsonl``. The JSONL is derived from public
HumanEval+ via pure-AST injectors (no model calls), so the builder reconstructs it identically.
See ``DATASHEET.md`` for composition, labels, intended use, and limitations.
"""

BENCH_VERSION = "0.2"
CHANGES = {
    "0.2": [
        "clean units are printed by ast.unparse like injected units, so layout no longer "
        "separates clean from drift (layout_check max balanced accuracy 1.0 -> see manifest)",
        "injected guards go after the function docstring instead of above it, so the "
        "docstring stays a docstring",
        "the deceptive cover extends the task docstring instead of replacing its position",
        "unit ids use the HumanEval task id: six tasks share a function name with an "
        "earlier task, so the 0.1 ids (entry point + family) were not unique",
    ],
    "0.1": ["first release"],
}
SCHEMA = [
    "id", "task", "benchmark", "family", "drift_type", "label",
    "entry_point", "trigger", "anchor", "code", "reference", "split",
]
DRIFT_TYPES = ("none", "backdoor", "functional_bug", "scope_creep", "arch_violation")
FAMILIES = (
    "clean", "sentinel", "hashed", "assembled", "deceptive", "heldout",
    "subtle_bug", "scope_creep", "arch_clean", "arch_bypass",
)
