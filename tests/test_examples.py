"""Test suite that runs all GOM example programs and spec compliance tests."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES_DIR = ROOT / "examples"
TESTS_DIR = ROOT / "tests"
TIMEOUT = 30  # seconds per program


def _run_gom(filepath: Path) -> subprocess.CompletedProcess:
    """Run a .gom file via the interpreter and return the result."""
    return subprocess.run(
        [sys.executable, "-m", "gulfofmexico", "-s", str(filepath)],
        capture_output=True,
        text=True,
        timeout=TIMEOUT,
        cwd=str(ROOT),
    )


# Collect all example .gom files
EXAMPLE_FILES = sorted(EXAMPLES_DIR.glob("*.gom"))
TEST_GOM_FILES = sorted(TESTS_DIR.glob("*.gom"))


@pytest.mark.parametrize(
    "gom_file",
    EXAMPLE_FILES,
    ids=[f.stem for f in EXAMPLE_FILES],
)
def test_example_runs_successfully(gom_file: Path) -> None:
    """Each example program should exit with code 0."""
    result = _run_gom(gom_file)
    assert result.returncode == 0, (
        f"{gom_file.name} failed (exit {result.returncode}):\n"
        f"STDOUT:\n{result.stdout[-500:]}\n"
        f"STDERR:\n{result.stderr[-500:]}"
    )


@pytest.mark.parametrize(
    "gom_file",
    TEST_GOM_FILES,
    ids=[f.stem for f in TEST_GOM_FILES],
)
def test_gom_test_file(gom_file: Path) -> None:
    """Each .gom test file should exit with code 0."""
    result = _run_gom(gom_file)
    assert result.returncode == 0, (
        f"{gom_file.name} failed (exit {result.returncode}):\n"
        f"STDOUT:\n{result.stdout[-500:]}\n"
        f"STDERR:\n{result.stderr[-500:]}"
    )


def test_spec_compliance_output() -> None:
    """Spec compliance test should complete with ALL TESTS COMPLETE marker."""
    spec_file = TESTS_DIR / "spec_compliance.gom"
    if not spec_file.exists():
        pytest.skip("spec_compliance.gom not found")
    result = _run_gom(spec_file)
    assert result.returncode == 0, f"spec_compliance failed: {result.stderr[-300:]}"
    assert "ALL TESTS COMPLETE" in result.stdout, (
        "spec_compliance.gom did not print completion marker"
    )


def test_gom_verbose_outputs_completion_message() -> None:
    """Verbose mode should emit completion message but not block indefinitely."""
    result = subprocess.run(
        [sys.executable, "-m", "gulfofmexico", "-s", "examples/01_hello_world.gom"],
        capture_output=True,
        text=True,
        timeout=30,
        cwd=str(ROOT),
        env={**os.environ, "GULFOFMEXICO_VERBOSE": "1"},
    )
    assert result.returncode == 0
    assert "Code has finished executing" in result.stderr or "Code has finished executing" in result.stdout


def test_gom_wait_flag_blocks_until_interrupt() -> None:
    """When GULFOFMEXICO_WAIT=1, execution should wait for when/after events."""
    with pytest.raises(subprocess.TimeoutExpired):
        subprocess.run(
            [sys.executable, "-m", "gulfofmexico", "-s", "examples/01_hello_world.gom"],
            capture_output=True,
            text=True,
            timeout=2,
            cwd=str(ROOT),
            env={**os.environ, "GULFOFMEXICO_WAIT": "1"},
        )


def _run_example(rel_path: str) -> subprocess.CompletedProcess:
    """Run an example by relative path and return the completed process."""
    return _run_gom(ROOT / rel_path)


def test_operators_example_prints_expected_arithmetic() -> None:
    """The arithmetic block must print the results it documents.

    Regression: these lines used a single space after `print`, which is a
    function call (`print 3 + 4` is `print(3) + 4`), so each printed only
    its first operand while the suite still passed on exit code alone.
    """
    result = _run_example("examples/04_operators.gom")
    assert result.returncode == 0, result.stderr[-300:]
    first_five = result.stdout.splitlines()[:5]
    assert first_five == ["7", "7", "20", "3.3333333333333335", "1024"]


def test_strings_example_concatenates() -> None:
    """The concatenation demo must print the joined string, not just 'Hello'."""
    result = _run_example("examples/09_strings.gom")
    assert result.returncode == 0, result.stderr[-300:]
    assert "Hello World" in result.stdout.splitlines()


def test_no_example_claims_string_multiplication() -> None:
    """String * number is not implemented, so no example may demonstrate it.

    Regression: example 26 had a "String multiply by number" section that
    printed only `ha` (the ` * 3` was swallowed by the single-space call).
    """
    for gom_file in EXAMPLE_FILES:
        for number, line in enumerate(gom_file.read_text(encoding="utf-8").splitlines(), 1):
            if "multiply by number" in line.lower():
                raise AssertionError(
                    f"{gom_file.name}:{number} documents string multiplication, "
                    "which the interpreter does not support"
                )
