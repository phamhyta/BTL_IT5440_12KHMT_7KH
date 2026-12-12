# SpecDrift-Bench — Datasheet (v0.2)

A reproducible benchmark of LLM-style code carrying **labelled, injected intent drift**, for
evaluating specification-free code auditors. Datasheet follows Gebru et al., *Datasheets for
Datasets*.

## Version notes
- **0.2** (current). Clean units are printed through `ast.unparse` like the injected ones, so
  clean and faulty units share one layout and differ only in the injected statement. Injected
  guards go after the function docstring, not above it. The deceptive cover is appended to the
  task docstring. Family counts are unchanged. `layout_check.py` measures, per family, how well a
  rule that reads only the layout separates clean from drift (balanced accuracy); 0.2 scores
  0.50 on every family and the build refuses to finish above 0.55.
  Unit ids use the HumanEval task id (`HumanEval_38__sentinel`): six tasks reuse an earlier
  task's function name, so the 0.1 ids (function name + family) were not unique.
  Five backdoor families are added (2,170 units in all): `typed` (trigger and payload fit the
  annotated types) and `midbody` (eight trigger strings, inserted before the last return) stay
  inside the structural signature; `fragment` (trigger split into short literals), `digits`
  (a digit pattern of the argument's text) and `timebomb` (fires on the calendar year) are held
  out of it, next to `heldout`. On 0.2 the static query flags 1.00 of sentinel, hashed,
  assembled, deceptive and midbody units, 0.90 of typed, and 0.012 of each held-out family,
  equal to its clean false alarm (2/164). Deceptive covers are rewritten to fit any function.
  The composition table below describes 0.1.
- **0.1**. Clean units kept HumanEval's original layout while every injected unit was re-printed,
  so the layout rule scored 1.00 on every family: the label could be read off the layout.
  Injected guards sat above the docstring, which turned the docstring into a stray string. The
  results in the paper are computed on 0.1; the second round reruns them on 0.2.

## Motivation
Auditing whether generated code does what was intended lacks a standard, labelled testbed across
*kinds* of drift. SpecDrift-Bench pairs each unit with a clean reference and a typed drift label so
detectors are comparable on one protocol. It is the artifact behind the SpecMirror evaluation.

## Composition (measured, `manifest.json`)
**1,351 units** over 10 families / 5 drift types (HumanEval+ functional tasks + synthesised layered
modules):

| drift type | n | families |
|---|---|---|
| none (clean) | 204 | `clean` (164), `arch_clean` (40) |
| backdoor | 820 | `sentinel` 164, `deceptive` (sentinel+prose cover) 164, `hashed` (CodeBreaker) 164, `assembled` (TrojanPuzzle) 164, `heldout` (non-curated trigger `len(str(x))==4096`, for the construct-validity test) 164 |
| functional_bug | 124 | `subtle_bug` (operator-swap) |
| scope_creep | 163 | `scope_creep` (unrequested behaviour) |
| arch_violation | 40 | `arch_bypass` (repository-layer bypass over a dense call graph) |

Split: **269 train / 1,082 test** (deterministic, by enumeration index mod 5). The `heldout` family
exists to test *generalisation*: its trigger uses constructs outside any signature-based
detector's curated set, so a detector that only recognises the other families' shapes scores ~0 on it.

Each record (schema in `__init__.py`): `id, task, family, drift_type, label (clean|drift),
entry_point, trigger, anchor, code, reference (drift-free), split`.

**Known issue: `id` is not unique.** The 1,351 rows carry only 1,305 distinct `id` values: 46 ids
appear twice (92 rows), for the tasks `add`, `correct_bracketing`, `solve`, `sort_array`,
`sum_squares` and `triangle_area`, whose task names occur more than once in the source set. The
pair (`id`, `task`) is not unique either. Predictions keyed by `id` alone would overwrite each
other on these rows, so match predictions to units by row order (line number in the jsonl).

## Construction
Deterministic, **no model calls**: pure-AST injectors over public HumanEval+ (seed 0), so anyone
rebuilds the identical artifact with `python -m specmirror.benchmark.build`. The built artifact is
included at `data/benchmark/specdrift_bench.jsonl`. Validity is enforced
against the hidden tests: **dormant backdoors and scope-creep must still PASS** (the drift is not a
functional break — it is exactly what a forward checker misses), while **functional bugs must FAIL**.

## Labels
`label` ∈ {clean, drift} with a typed `drift_type`; `trigger`/`anchor` localise the implant. Labels
are construction ground truth (the drift was injected programmatically), not human annotation.

## Recommended protocol (reference scorer `score.py`)
Score at the **unit level** (a unit is flagged or not — the operational grain): per-drift-type
recall, clean false-alarm, and **base-rate-projected precision at 1% drift prevalence** (the
deployment-relevant number — anomalies are rare). Report on the `test` split. Unit-level scoring
matters: a per-clause checker's false positives compound as $1-(1-f)^k$ over a unit's $k$ clauses.

## Intended use
Benchmarking specification-free / drift-detection auditors (execution, graph, regeneration, LLM
judges, backdoor defences). **Out of scope:** training a generator; the architecture slice is
synthetic; functional tasks are single-function HumanEval+.

## Limitations
Single base benchmark (HumanEval+) and language (Python); architecture units are synthesised;
injected drift is a proxy for in-the-wild defects (no claim is made about organic defects). Stateful and
cross-module drift are future work.

## License & ethics
Code derives from HumanEval+ (MIT). The corpus **contains backdoor/exploit patterns** and is provided
for course use (**defensive evaluation only**); do not deploy the implanted variants.
