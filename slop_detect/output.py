"""Output formatters for slop-detect."""

from __future__ import annotations

import json

from rich.console import Console
from rich.table import Table

from slop_detect.models import AnalysisResult


def _display_name(detector_name: str) -> str:
    mapping = {
        "burstiness": "Burstiness",
        "perplexity-estimate": "Perplexity Estimate",
        "repetition": "Repetition",
        "hedging": "Hedging Phrases",
        "readability-consistency": "Readability Variance",
    }
    return mapping.get(detector_name, detector_name)


def print_human_readable(result: AnalysisResult, verbose: bool = False) -> None:
    console = Console()
    table = Table(show_header=True, header_style="bold", show_lines=False)
    table.add_column("Detector")
    table.add_column("Score", justify="right")
    table.add_column("Weight", justify="right")

    for name, detector_result in result.detectors.items():
        table.add_row(_display_name(name), f"{detector_result.score:.2f}", f"{detector_result.weight:.2f}")

    table.add_section()
    table.add_row("OVERALL CONFIDENCE", f"{result.overall_score:.2f}", "")
    table.add_row("VERDICT", result.verdict.upper(), "")

    console.print(table)
    if verbose:
        console.print("\n[bold]Detector details[/bold]")
        for name, detector_result in result.detectors.items():
            console.print(f"- {_display_name(name)}: {detector_result.detail}")


def to_json(result: AnalysisResult) -> str:
    payload = {
        "text": result.text_source,
        "char_count": result.char_count,
        "word_count": result.word_count,
        "sentence_count": result.sentence_count,
        "detectors": {
            name: {
                "score": det.score,
                "weight": det.weight,
                "detail": det.detail,
            }
            for name, det in result.detectors.items()
        },
        "overall_score": result.overall_score,
        "verdict": result.verdict,
        "threshold": result.threshold,
    }
    return json.dumps(payload, indent=2)
