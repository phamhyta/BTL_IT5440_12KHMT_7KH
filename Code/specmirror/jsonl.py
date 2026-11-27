"""Read/write :class:`Verdict` records as JSONL -- the re-runnable protocol log.

One clause-verdict per line. The schema is pydantic-validated on read, so a
malformed line fails loudly rather than silently corrupting a metric.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Iterator

from specmirror.types import Verdict


def write_verdicts(path: str | Path, verdicts: Iterable[Verdict]) -> int:
    """Append-free write of verdicts to ``path`` (one JSON object per line).
    Returns the number of records written. Parent dirs are created."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with p.open("w", encoding="utf-8") as fh:
        for v in verdicts:
            fh.write(v.model_dump_json())
            fh.write("\n")
            n += 1
    return n


def read_verdicts(path: str | Path) -> Iterator[Verdict]:
    """Yield validated :class:`Verdict` records from a JSONL file."""
    p = Path(path)
    with p.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            yield Verdict.model_validate(json.loads(line))
