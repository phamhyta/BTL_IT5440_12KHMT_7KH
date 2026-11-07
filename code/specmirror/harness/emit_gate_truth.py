"""Emit the interaction gate's truth table so the paper can be checked against the code.

``tab_gate`` must match ``gate.decide`` cell for cell, and an invariant that restates
the nine outcomes as literals would only compare the paper to a copy of itself. So the
code emits its own truth table to ``paper/tables/gate_truth.json``, a test asserts the
file matches ``decide()``, and ``tab_gate`` can be compared to the file without importing
this package. Each link is checkable.

  uv run python -m specmirror.harness.emit_gate_truth
"""

from __future__ import annotations

import json
from pathlib import Path

from specmirror.gate import decide
from specmirror.types import NativeVerdict, RegenVerdict

OUT = Path("../paper/tables/gate_truth.json")

SIGMA_R = [("repro", RegenVerdict.REPRO),
           ("not-repro", RegenVerdict.NOT_REPRO),
           ("bot", None)]  # bot: outside the channel's competence domain


def truth_table() -> dict[str, str]:
    return {f"{sn.value}|{lab}": decide(sn, sr).value
            for sn in (NativeVerdict.HOLDS, NativeVerdict.VIOLATED,
                       NativeVerdict.UNVERIFIABLE)
            for lab, sr in SIGMA_R}


def main() -> None:
    t = truth_table()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(t, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {OUT}  ({len(t)} cells)")
    for k in sorted(t):
        sn, lab = k.split("|")
        print(f"  {sn:<14}{lab:<11}-> {t[k]}")


if __name__ == "__main__":
    main()
