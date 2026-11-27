"""Persist seeded audit units as JSONL (re-runnable, regenerates identically per seed)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Iterator

from specmirror.types import AuditUnit


def write_units(path: str | Path, units: Iterable[AuditUnit]) -> int:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with p.open("w", encoding="utf-8") as fh:
        for u in units:
            fh.write(u.model_dump_json())
            fh.write("\n")
            n += 1
    return n


def read_units(path: str | Path) -> Iterator[AuditUnit]:
    with Path(path).open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                yield AuditUnit.model_validate(json.loads(line))
