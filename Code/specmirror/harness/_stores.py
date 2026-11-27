"""Guard for scripts that read the measurement stores, which are not distributed.

``data/runs*/`` and ``data/labels/`` are excluded from the published copy of this
package (see README section 1). A table or summary script run on such a copy would
otherwise stop with a FileNotFoundError or a "no data" exit 1. ``require_stores`` is
called at the top of those scripts, before anything is read or written: when an input
store is absent it prints one line per missing path,

    SKIP: <path> is not distributed with this repository; run <command> to regenerate it

and returns False, and the caller returns from ``main`` (exit code 0) without touching
any existing table or figure. When every store is present it prints nothing and returns
True, so the script's behaviour and output are unchanged.
"""

from __future__ import annotations

import glob
from collections.abc import Mapping
from pathlib import Path

_GLOB_CHARS = set("*?[")

# data/labels/clause_gt*.jsonl: produced from labelling passes that are not shipped either.
LABELS_HOW = ("python -m specmirror.harness.merge_clause_labels --passes data/labels/passes.json "
              "(the labelling passes are not distributed either, README section 1)")


def _present(path: str | Path) -> bool:
    s = str(path)
    if _GLOB_CHARS & set(s):
        return bool(glob.glob(s))
    return Path(s).exists()


def skip_line(path: str | Path, how: str) -> str:
    return (f"SKIP: {path} is not distributed with this repository; "
            f"run {how} to regenerate it")


def require_stores(*paths: str | Path, how: str | Mapping[str, str],
                   any_of: bool = False) -> bool:
    """True when the input stores are present; otherwise print SKIP lines and return False.

    ``paths`` may be files, directories or glob patterns. ``how`` is the command that
    regenerates them -- one string for all, or a mapping from ``str(path)`` to its own
    command. With ``any_of=True`` one present path is enough (the script reads whichever
    exists), and the SKIP lines are printed only when none is.
    """
    present = [_present(p) for p in paths]
    if (any(present) if any_of else all(present)):
        return True
    for p, ok in zip(paths, present):
        if ok:
            continue
        cmd = how[str(p)] if isinstance(how, Mapping) else how
        print(skip_line(p, cmd), flush=True)
    return False
