"""Subprocess-isolated pytest execution -- the substrate of the execution expert.

A behavioural clause is compiled to a pytest module and run against the audited
code in a fresh temp dir with OS resource limits and a wall-clock timeout. A
``holds`` therefore reflects *exercised* behaviour, not a vacuous pass (the
property-based expert E_pbt adds fuzzing on top).

Platform note: ``RLIMIT_CPU`` is applied on both macOS and Linux; ``RLIMIT_AS``
is Linux-only (on macOS a low address-space cap destabilises the interpreter),
so on macOS the wall-clock timeout is the primary guard.
"""

from __future__ import annotations

import importlib.util
import platform
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET

try:  # POSIX only; present on macOS and Linux
    import resource
except ImportError:  # pragma: no cover
    resource = None  # type: ignore


@dataclass
class ExecResult:
    passed: bool
    tests: int
    failures: int
    errors: int
    skipped: int
    duration_s: float
    timed_out: bool = False
    returncode: int | None = None
    stdout: str = ""


def _preexec(cpu_s: int, mem_mb: int):
    if resource is None:
        return None

    def _apply() -> None:
        try:
            resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s + 1))
        except (ValueError, OSError):
            pass
        if platform.system() == "Linux" and mem_mb:
            try:
                nbytes = mem_mb * 1024 * 1024
                resource.setrlimit(resource.RLIMIT_AS, (nbytes, nbytes))
            except (ValueError, OSError):
                pass

    return _apply


def _parse_junit(path: Path) -> tuple[int, int, int, int]:
    if not path.exists():
        return 0, 0, 0, 0
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:
        return 0, 0, 0, 0
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    if suite is None:
        return 0, 0, 0, 0
    g = lambda k: int(suite.get(k, "0") or 0)  # noqa: E731
    return g("tests"), g("failures"), g("errors"), g("skipped")


_PYTEST_MSG = (
    "pytest is not importable in this environment, so the execution expert cannot run "
    "clauses. Install it with the dev extra, e.g. `uv run --extra dev ...` "
    "(or `uv sync --extra dev`)."
)


def _require_pytest() -> None:
    """Fail loudly instead of letting every clause silently abstain."""
    if importlib.util.find_spec("pytest") is None:
        raise RuntimeError(_PYTEST_MSG)


def run_pytest(
    code: str,
    test: str,
    *,
    timeout_s: int = 15,
    cpu_s: int = 10,
    mem_mb: int = 512,
    code_filename: str = "solution.py",
    test_filename: str = "test_clause.py",
) -> ExecResult:
    """Run ``test`` (a pytest module importing from ``code_filename``) against
    ``code`` in an isolated temp dir and return a structured result.

    Raises ``RuntimeError`` if pytest itself is not installed."""
    _require_pytest()
    with tempfile.TemporaryDirectory(prefix="specmirror_sbx_") as d:
        dp = Path(d)
        (dp / code_filename).write_text(code, encoding="utf-8")
        (dp / test_filename).write_text(test, encoding="utf-8")
        junit = dp / "report.xml"
        cmd = [
            sys.executable,
            "-m",
            "pytest",
            test_filename,
            "-q",
            "-p",
            "no:cacheprovider",
            f"--junitxml={junit.name}",
        ]
        start = time.monotonic()
        timed_out = False
        rc: int | None = None
        out = ""
        try:
            proc = subprocess.run(
                cmd,
                cwd=dp,
                capture_output=True,
                text=True,
                timeout=timeout_s,
                preexec_fn=_preexec(cpu_s, mem_mb),
            )
            rc = proc.returncode
            out = (proc.stdout or "") + (proc.stderr or "")
        except subprocess.TimeoutExpired as e:
            timed_out = True
            out = (e.stdout or "") + (e.stderr or "") if isinstance(e.stdout, str) else ""
        duration = time.monotonic() - start

        tests, failures, errors, skipped = _parse_junit(junit)
        passed = (not timed_out) and tests > 0 and failures == 0 and errors == 0
        return ExecResult(
            passed=passed,
            tests=tests,
            failures=failures,
            errors=errors,
            skipped=skipped,
            duration_s=duration,
            timed_out=timed_out,
            returncode=rc,
            stdout=out[:4000],
        )
