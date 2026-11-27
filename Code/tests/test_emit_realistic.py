"""Structural checks for the realistic-backdoor + by-channel + arch table emitters."""

from specmirror.metrics.emit import emit_tab_arch, emit_tab_channels, emit_tab_realistic


def test_arch_table_bolds_only_the_graph_win():
    rows = [("Single chain", 1.0, 1.0, 30), ("Dense, 120 fns", 1.0, 0.67, 30)]
    tex = emit_tab_arch(rows)
    assert "E\\textsubscript{arch}" in tex and "LLM judge" in tex
    chain_line = next(l for l in tex.splitlines() if "Single chain" in l)
    dense_line = next(l for l in tex.splitlines() if "Dense" in l and "fns" in l)
    assert "\\textbf" not in chain_line          # a tie is not emphasised
    assert "\\textbf{1.00}" in dense_line         # the win is emphasised


def test_channels_table_one_row_per_channel_with_clean_fa():
    rows = [
        ("Behavioural", 0.53, 0.50, 0.11, 0.19, False),
        ("Structural", 0.72, 1.00, 1.00, 0.013, True),
        ("LLM inspection", 1.00, 1.00, 1.00, 0.00, False),
    ]
    tex = emit_tab_channels(rows)
    assert "\\textbf{Structural}" in tex  # the contribution row is emphasised
    assert "Sentinel" in tex and "Assembled" in tex and "Hashed" in tex and "Clean FA" in tex
    assert "0.19" in tex  # behavioural clean false-alarm is shown honestly
    data_rows = [ln for ln in tex.splitlines() if ln.rstrip().endswith("\\\\") and "Channel" not in ln]
    assert len(data_rows) == 3


def test_rows_render_in_order_with_ci():
    rows = [
        ("Sentinel", 0.56, 0.48, 0.64, 158),
        ("Assembled", 0.50, 0.33, 0.67, 30),
        ("Hashed", 0.13, 0.03, 0.27, 30),
    ]
    tex = emit_tab_realistic(rows)
    assert tex.index("Sentinel") < tex.index("Assembled") < tex.index("Hashed")
    assert "[0.48,0.64]" in tex and "[0.03,0.27]" in tex
    data_rows = [ln for ln in tex.splitlines() if ln.rstrip().endswith("\\\\") and "Recall" not in ln]
    assert len(data_rows) == 3
