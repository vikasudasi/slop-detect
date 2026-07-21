from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

FIXTURE_DIR = Path(__file__).parent / "fixtures"


def _run(args: list[str], stdin_text: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "slop_detect", *args],
        input=stdin_text,
        text=True,
        capture_output=True,
        check=False,
    )


def test_help_exits_zero():
    result = _run(["--help"])
    assert result.returncode == 0
    assert "usage:" in result.stdout.lower()


def test_nonexistent_file_exits_two():
    result = _run(["does-not-exist.txt"])
    assert result.returncode == 2
    assert "error:" in result.stderr.lower()


def test_file_input_and_json_output():
    path = FIXTURE_DIR / "human_sample.txt"
    result = _run(["--json", str(path)])
    assert result.returncode in (0, 1)
    payload = json.loads(result.stdout)
    assert payload["text"] == str(path)
    assert payload["word_count"] > 0
    assert "burstiness" in payload["detectors"]


def test_text_input_and_detector_subset():
    result = _run(["--text", "This is a short sentence. This is another sentence.", "--detectors", "burstiness,repetition"])
    assert result.returncode in (0, 1)
    assert "OVERALL CONFIDENCE" in result.stdout


def test_stdin_input():
    result = _run(["--stdin", "--json"], stdin_text="Additionally, this is worth noting. Furthermore, this is transformative.")
    assert result.returncode in (0, 1)
    payload = json.loads(result.stdout)
    assert payload["text"] == "<stdin>"
    assert payload["char_count"] > 0


def test_exit_codes_ai_vs_human():
    human = FIXTURE_DIR / "human_sample2.txt"
    ai = FIXTURE_DIR / "ai_sample.txt"

    human_result = _run([str(human)])
    ai_result = _run([str(ai)])

    assert human_result.returncode == 0
    assert ai_result.returncode == 1
