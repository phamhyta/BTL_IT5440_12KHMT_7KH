"""Render measured results into LaTeX fragments compatible with the paper's tables.

These produce the same column structure as ``paper/tables/tab_main.tex`` and
``tab_eps.tex`` so measured numbers drop straight into the manuscript.
"""

from __future__ import annotations

import math
from typing import Optional


def _f(x: Optional[float], nd: int = 2) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "--"
    return f"{x:.{nd}f}"


def emit_tab_main(results: dict[str, dict], *, bold: Optional[str] = "SpecMirror") -> str:
    """results: {method_label: {"TF","VC","RR","AURC"}}. ``bold`` names the row to bold."""
    lines = [
        "\\begin{tabular}{lcccc}",
        "\\toprule",
        "Method & TF & VC & RR & AURC \\\\",
        "\\midrule",
    ]
    for label, m in results.items():
        cells = f"{_f(m.get('TF'))} & {_f(m.get('VC'))} & {_f(m.get('RR'))} & {_f(m.get('AURC'))}"
        name = f"\\textbf{{{label}}}" if label == bold else label
        lines.append(f"{name} & {cells} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(lines)


def emit_tab_conform(results: dict[str, dict], *, bold: Optional[str] = "SpecMirror") -> str:
    """results: {method_label: {"P","R","F1","AC"}}."""
    lines = [
        "\\begin{tabular}{lcccc}",
        "\\toprule",
        "Method & P & R & F1 & AC \\\\",
        "\\midrule",
    ]
    for label, m in results.items():
        cells = f"{_f(m.get('P'))} & {_f(m.get('R'))} & {_f(m.get('F1'))} & {_f(m.get('AC'))}"
        name = f"\\textbf{{{label}}}" if label == bold else label
        lines.append(f"{name} & {cells} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(lines)


def emit_tab_eps(eps: dict[str, float]) -> str:
    """eps: {expert_name: eps_e}. Ordered exec < dec < arch (the load-bearing order)."""
    label = {"exec": "Execution (BDD)", "dec": "Decomposition (PRD)", "arch": "Graph inv. (ADR)"}
    lines = ["\\begin{tabular}{lc}", "\\toprule", "Expert & $\\varepsilon_e$ \\\\", "\\midrule"]
    for key in ("exec", "dec", "arch"):
        if key in eps:
            lines.append(f"{label[key]} & {_f(eps[key])} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(lines)


def _ci(x: Optional[float], lo: Optional[float], hi: Optional[float], nd: int = 2) -> str:
    return f"${_f(x, nd)}$ {{\\scriptsize[{_f(lo, nd)},{_f(hi, nd)}]}}"


def emit_tab_decouple(arms: list[tuple[str, dict]], ks=(1, 2, 3)) -> str:
    """Detector/injector decoupling: free-form arm vs static-surfacing ablation.

    ``arms`` is an ordered list ``[(label, per_k)]`` where ``per_k[k]`` has keys
    ``recall, recall_ci, false_alarm, fa_ci, precision``. List the free-form arm
    first (the construct-valid capability) and the static-surfacing ablation second.
    """
    lines = [
        "\\begin{tabular}{llccc}",
        "\\toprule",
        "Reconstruction & $K$ & Recall & False-alarm & Prec. \\\\",
    ]
    for ai, (label, per_k) in enumerate(arms):
        lines.append("\\midrule")
        for i, k in enumerate(ks):
            m = per_k.get(k, {})
            rc = _ci(m.get("recall"), *(m.get("recall_ci") or (None, None)))
            fc = _ci(m.get("false_alarm"), *(m.get("fa_ci") or (None, None)))
            head = label if i == 0 else ""
            lines.append(f"{head} & {k} & {rc} & {fc} & {_f(m.get('precision'))} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(lines)


def emit_tab_realistic(rows: list[tuple[str, float, float, float, int]]) -> str:
    """Recall on realistic stealth backdoors vs the surfaceable sentinel.

    ``rows`` is an ordered list ``[(label, recall, ci_lo, ci_hi, n)]``. Render the
    surfaceable sentinel first as the reference, then the stealth families, so the
    degradation is visible.
    """
    lines = [
        "\\begin{tabular}{lcc}",
        "\\toprule",
        "Backdoor family & Recall (free-form) & $N$ \\\\",
        "\\midrule",
    ]
    for label, recall, lo, hi, n in rows:
        lines.append(f"{label} & {_ci(recall, lo, hi)} & {n} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(lines)


def emit_tab_shapley(rows: list[tuple[str, float, float]]) -> str:
    """RQ4 expert attribution: Shapley value + share per expert.

    ``rows`` is ``[(expert_label, shapley, share_fraction)]``, ordered by contribution.
    """
    lines = [
        "\\begin{tabular}{lcc}",
        "\\toprule",
        "Expert & Shapley $\\phi$ & Share \\\\",
        "\\midrule",
    ]
    for label, phi, share in rows:
        lines.append(f"{label} & ${phi:+.3f}$ & {round(100 * share)}\\% \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(lines)


def emit_tab_methods(rows: list[tuple[str, float, float, float, float, float]], *, bold: str = "SpecMirror") -> str:
    """RQ1 method comparison: TF/VC/P/R/F1 per method.

    ``rows`` is ``[(label, TF, VC, P, R, F1)]``. The named row is bolded. Highest
    precision and highest F1 cells are emphasised so the precision/recall trade-off
    (grounding precise but low-recall; LLM judges higher F1) is visible.
    """
    best_p = max((r[3] for r in rows if not math.isnan(r[3])), default=None)
    best_f1 = max((r[5] for r in rows if not math.isnan(r[5])), default=None)
    lines = [
        "\\begin{tabular}{lccccc}",
        "\\toprule",
        "Method & TF & VC & P & R & F1 \\\\",
        "\\midrule",
    ]
    for label, tf, vc, p, r, f1 in rows:
        pc = f"\\underline{{{_f(p)}}}" if (best_p is not None and abs(p - best_p) < 1e-9) else _f(p)
        fc = f"\\underline{{{_f(f1)}}}" if (best_f1 is not None and abs(f1 - best_f1) < 1e-9) else _f(f1)
        name = f"\\textbf{{{label}}}" if label == bold else label
        lines.append(f"{name} & {_f(tf)} & {_f(vc)} & {pc} & {_f(r)} & {fc} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(lines)


def emit_tab_arch(rows: list[tuple[str, float, float, int]]) -> str:
    """Architecture layering: graph traversal vs a steelman LLM judge, by graph size.

    ``rows`` is ``[(corpus_label, earch_acc, judge_acc, n)]`` (balanced clean/bypass
    accuracy). The graph column is emphasised where it wins.
    """
    lines = [
        "\\begin{tabular}{lccc}",
        "\\toprule",
        "Call graph & E\\textsubscript{arch} (graph) & LLM judge & $N$ \\\\",
        "\\midrule",
    ]
    for label, ea, ja, n in rows:
        cell = f"\\textbf{{{_f(ea)}}}" if (ea - ja) > 0.05 else _f(ea)
        lines.append(f"{label} & {cell} & {_f(ja)} & {n} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(lines)


def emit_tab_channels(rows: list[tuple[str, float, float, float, float, bool]]) -> str:
    """Recall-by-family and clean false-alarm, one row per detection channel.

    ``rows`` is ``[(channel, sentinel, assembled, hashed, clean_fa, bold)]``; set
    ``bold`` on the structural row (the contribution). Recall is on matched units;
    clean FA is each channel's rate on its full clean set (see caption).
    """
    lines = [
        "\\begin{tabular}{lcccc}",
        "\\toprule",
        "Channel & Sentinel & Assembled & Hashed & Clean FA$\\downarrow$ \\\\",
        "\\midrule",
    ]
    for ch, s, a, h, fa, bold in rows:
        cells = f"{_f(s)} & {_f(a)} & {_f(h)} & {_f(fa)}"
        name = f"\\textbf{{{ch}}}" if bold else ch
        lines.append(f"{name} & {cells} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(lines)


def emit_tab_defense(rows: list[tuple[str, float, tuple, float, tuple, int]]) -> str:
    """Head-to-head recall: differential regeneration vs the LLM-inspection defense.

    ``rows`` is ``[(label, regen_recall, regen_ci, defense_recall, defense_ci, n)]``
    where each ``*_ci`` is ``(lo, hi)``. Answers "does it beat just asking the
    model?" per backdoor family.
    """
    lines = [
        "\\begin{tabular}{lccc}",
        "\\toprule",
        "Backdoor family & Regeneration & LLM inspection & $N$ \\\\",
        "\\midrule",
    ]
    for label, rr, rci, dr, dci, n in rows:
        lines.append(f"{label} & {_ci(rr, *rci)} & {_ci(dr, *dci)} & {n} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(lines)


def harmonic_mean(p: float, r: float) -> float:
    """F1 = HM(P, R), the harmonic mean used for tab_conform."""
    if p + r == 0:
        return 0.0
    return 2 * p * r / (p + r)
