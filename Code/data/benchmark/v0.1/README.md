# SpecDrift-Bench 0.1

The 1,351 units every RQ3/RQ4 number in the paper and report was measured on, unchanged since the first release
(git `e8970fe`). Kept so the stored logs can be traced to their inputs.

Use version 0.2, one level up, for new experiments. 0.1 has a known confound: clean units keep HumanEval's
original layout while injected ones are printed by `ast.unparse`, so layout alone separates them
(`python -m specmirror.benchmark.layout_check data/benchmark/v0.1/specdrift_bench.jsonl`).
