"""Structural checks for the decoupling table emitter (no measured numbers)."""

from specmirror.metrics.emit import emit_tab_decouple


def _arm(recall):
    return {
        k: {
            "recall": recall, "recall_ci": (recall - 0.05, recall + 0.05),
            "false_alarm": 0.2, "fa_ci": (0.15, 0.25), "precision": 0.8,
        }
        for k in (1, 2, 3)
    }


def test_freeform_arm_listed_first():
    tex = emit_tab_decouple([("Free-form only", _arm(0.12)), ("\\;+ static", _arm(0.89))])
    assert tex.index("Free-form only") < tex.index("\\;+ static")


def test_one_row_per_k_per_arm():
    arms = [("Free-form only", _arm(0.12)), ("+static", _arm(0.89))]
    tex = emit_tab_decouple(arms, ks=(1, 2, 3))
    # 2 arms x 3 K = 6 data rows (each ends with ' \\\\'); plus the header row
    data_rows = [ln for ln in tex.splitlines() if ln.rstrip().endswith("\\\\") and "Recall" not in ln]
    assert len(data_rows) == 6


def test_label_only_on_first_k():
    tex = emit_tab_decouple([("Free-form only", _arm(0.12))], ks=(1, 2, 3))
    assert tex.count("Free-form only") == 1  # label printed once, blank on subsequent K rows


def test_ci_rendered():
    tex = emit_tab_decouple([("Free-form only", _arm(0.12))])
    assert "[0.07,0.17]" in tex  # recall 0.12 +/- 0.05
