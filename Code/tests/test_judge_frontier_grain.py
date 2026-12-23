"""The judge frontier compares each beta with the budget at the grain of the units it judged."""

import pytest

from specmirror.harness.emit_judge_frontier import budget, conforming_units, frontier


def _rows(unit, n, holds=True, flagged=()):
    return [{"model": "deepseek", "regime": "explain", "unit_id": unit,
             "clause_id": f"{unit}:c{i}", "gt_holds": holds, "flagged_violated": i in flagged}
            for i in range(n)]


def test_two_tasks_sharing_a_function_name_are_two_functions():
    # HumanEval+ has six such names (solve, add, sort_array, ...): the store keeps one id for both
    rows = _rows("solve_clean", 6) + _rows("add_clean", 3) + _rows("solve_clean", 5)
    assert conforming_units(rows) == 3


def test_a_clause_added_by_a_resumed_run_stays_with_its_function():
    rows = _rows("f_clean", 2) + _rows("g_clean", 4)
    rows.append({"model": "deepseek", "regime": "explain", "unit_id": "f_clean",
                 "clause_id": "f_clean:c2", "gt_holds": True, "flagged_violated": False})
    assert conforming_units(rows) == 2


def test_violating_units_do_not_enter_the_grain():
    rows = _rows("f_clean", 4) + _rows("f_bug", 4, holds=False)
    assert conforming_units(rows) == 1


def test_budget_tightens_as_units_carry_more_clauses():
    assert budget(4.9) == pytest.approx(0.0213, abs=5e-5)       # the 69-unit RQ1 sample
    assert budget(905 / 175) == pytest.approx(0.0202, abs=5e-5)  # the units of the frontier
    assert budget(905 / 175) < budget(4.9)


def test_frontier_uses_the_measured_grain_for_admissibility():
    rows = (_rows("f_clean", 5, flagged={0}) + _rows("g_clean", 5)
            + _rows("f_bug", 5, holds=False, flagged={0, 1}))
    (p,) = frontier({("deepseek", "explain"): rows})
    assert (p["units_sat"], p["kbar"]) == (2, 5.0)
    assert p["budget"] == pytest.approx(budget(5.0))
    assert p["beta"] == pytest.approx(0.1) and not p["admissible"]
