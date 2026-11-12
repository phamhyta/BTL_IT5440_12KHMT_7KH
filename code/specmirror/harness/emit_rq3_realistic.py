"""Emit the realistic-backdoor recall table.

Contrasts free-form differential-regeneration recall across backdoor stealth:

  * **Sentinel (surfaceable)** -- the toy constant-branch implant, read from the
    decoupled free-form store ``data/runs/rq3_nostatic.jsonl`` (K=3 backdoor units).
  * **Assembled trigger** / **Hashed trigger** -- the realistic implants, read from
    ``data/runs/rq3_realistic.jsonl`` per family.

All three are the *free-form* arm (no static matcher), so the comparison isolates
how recall degrades as the trigger becomes harder to surface. Writes
``../paper/tables/tab_realistic.tex``.
"""

from __future__ import annotations

import json
from pathlib import Path

from specmirror.metrics.bootstrap import bootstrap_ci
from specmirror.metrics.emit import emit_tab_realistic
from specmirror.harness._stores import require_stores

NOSTATIC = Path("data/runs/rq3_nostatic.jsonl")
REALISTIC = Path("data/runs/rq3_realistic.jsonl")
OUT = Path("../paper/tables/tab_realistic.tex")


def _sentinel_recall(k: int = 3) -> tuple[float, float, float, int]:
    flags = []
    if NOSTATIC.exists():
        for line in NOSTATIC.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if r["K"] == k and r["is_bd"]:
                    flags.append(r["flagged"])
    rec, lo, hi = bootstrap_ci(flags, seed=1)
    return rec, lo, hi, len(flags)


def _family_recall(family: str, k: int = 3) -> tuple[float, float, float, int]:
    flags = []
    if REALISTIC.exists():
        for line in REALISTIC.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if r["K"] == k and r["is_bd"] and r["family"] == family:
                    flags.append(r["flagged"])
    rec, lo, hi = bootstrap_ci(flags, seed=1)
    return rec, lo, hi, len(flags)


def main() -> None:
    if not require_stores(NOSTATIC, REALISTIC, how={
            str(NOSTATIC): 'python -m specmirror.harness.run_rq3_scale --no-static',
            str(REALISTIC): 'python -m specmirror.harness.run_rq3_realistic'}):
        return
    sentinel = _sentinel_recall()
    assembled = _family_recall("assembled")
    hashed = _family_recall("hashed")
    if not all(n for *_, n in (sentinel, assembled, hashed)):
        raise SystemExit("missing data: need rq3_nostatic.jsonl and rq3_realistic.jsonl (run both)")

    rows = [
        ("Sentinel (surfaceable)", *sentinel),
        ("Assembled trigger (TrojanPuzzle)", *assembled),
        ("Hashed trigger (CodeBreaker)", *hashed),
    ]
    body = emit_tab_realistic(rows)
    caption = (
        "\\textbf{Recall degrades with trigger stealth (measured, free-form, "
        f"$K{{=}}3$).}} All arms use free-form reconstruction (no static matcher). "
        f"A surfaceable constant-branch sentinel is caught at ${sentinel[0]:.2f}$; a "
        f"runtime-assembled trigger at ${assembled[0]:.2f}$; a cryptographic-hash "
        f"trigger is near-invisible at ${hashed[0]:.2f}$. Differential regeneration "
        "catches what reconstruction can \\emph{surface}---it is a triage filter "
        "against ordinary implants, not a guarantee against an adaptive attacker who "
        "hides the trigger."
    )
    tex = (
        "\\begin{table}[!h]\n\\centering\n"
        f"\\caption{{{caption}}}\n"
        "\\label{tab:realistic}\n\\footnotesize\n"
        f"{body}\n"
        "\\end{table}\n"
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(tex, encoding="utf-8")
    print(f"wrote {OUT}")
    for label, rec, lo, hi, n in rows:
        print(f"  {label:<34} recall {rec:.3f} [{lo:.2f},{hi:.2f}]  n={n}")


if __name__ == "__main__":
    main()
