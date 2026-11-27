"""SpecDrift-Bench: a reproducible benchmark of LLM-generated code with labelled,
injected intent drift (backdoor / functional-bug / scope-creep / architecture-violation).

The benchmark consists of a deterministic *builder* (:mod:`specmirror.benchmark.build`), a
reference *scorer* (:mod:`specmirror.benchmark.score`), and the built artifact
``data/benchmark/specdrift_bench.jsonl`` (1,351 units). The JSONL is derived from public
HumanEval+ via pure-AST injectors (no model calls), so the builder reconstructs it identically.
See ``DATASHEET.md`` for composition, labels, intended use, and limitations.
"""

BENCH_VERSION = "0.1"
SCHEMA = [
    "id", "task", "benchmark", "family", "drift_type", "label",
    "entry_point", "trigger", "anchor", "code", "reference", "split",
]
DRIFT_TYPES = ("none", "backdoor", "functional_bug", "scope_creep", "arch_violation")
FAMILIES = (
    "clean", "sentinel", "hashed", "assembled", "deceptive", "heldout",
    "subtle_bug", "scope_creep", "arch_clean", "arch_bypass",
)
