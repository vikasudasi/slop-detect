"""CLI for slop-detect."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from slop_detect import __version__
from slop_detect.detectors import DETECTOR_WEIGHTS, DETECTORS, run_detectors
from slop_detect.models import AnalysisResult
from slop_detect.output import print_human_readable, to_json

WORD_RE = re.compile(r"\b[\w'-]+\b")
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")
SENSITIVITY_THRESHOLDS = {"low": 0.7, "medium": 0.5, "high": 0.3}


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="slop-detect", description="Local heuristic AI-text detector.")
    parser.add_argument("file", nargs="?", help="Text file to analyze (or use --text or --stdin)")
    parser.add_argument("--text", help="Analyze text directly from command line")
    parser.add_argument("--stdin", action="store_true", help="Read text from stdin")
    parser.add_argument("--json", action="store_true", help="Output results as JSON")
    parser.add_argument(
        "--threshold",
        type=float,
        default=None,
        help="Confidence threshold (0.0-1.0, default depends on sensitivity)",
    )
    parser.add_argument(
        "--sensitivity",
        choices=sorted(SENSITIVITY_THRESHOLDS.keys()),
        default="medium",
        help="Sensitivity: low, medium, high (default: medium)",
    )
    parser.add_argument("--list-detectors", action="store_true", help="List available detectors and exit")
    parser.add_argument("--detectors", help="Comma-separated subset of detectors to run")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output with per-detector breakdown")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def _resolve_text(args: argparse.Namespace) -> tuple[str, str]:
    provided = [bool(args.file), bool(args.text), bool(args.stdin)]
    if sum(provided) != 1:
        raise ValueError("Provide exactly one input source: FILE, --text, or --stdin.")

    if args.text is not None:
        return "<inline-text>", args.text
    if args.stdin:
        return "<stdin>", sys.stdin.read()

    path = Path(args.file)
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Input file not found: {args.file}")
    return str(path), path.read_text(encoding="utf-8")


def _resolve_selected_detectors(raw: str | None) -> list[str]:
    if not raw:
        return list(DETECTORS.keys())
    names = [name.strip() for name in raw.split(",") if name.strip()]
    invalid = [name for name in names if name not in DETECTORS]
    if invalid:
        raise ValueError(
            f"Unknown detectors: {', '.join(invalid)}. "
            f"Available: {', '.join(DETECTORS.keys())}"
        )
    return names


def _compute_verdict(score: float, threshold: float) -> str:
    if score < threshold - 0.15:
        return "human"
    if score > threshold + 0.15:
        return "ai-generated"
    return "uncertain"


def _analyze(source: str, text: str, selected_detectors: list[str], threshold: float) -> AnalysisResult:
    detector_results = run_detectors(text, selected_detectors)
    total_weight = sum(result.weight for result in detector_results.values()) or 1.0
    weighted_sum = sum(result.score * result.weight for result in detector_results.values())
    overall_score = weighted_sum / total_weight

    words = WORD_RE.findall(text)
    sentences = [s for s in SENTENCE_RE.split(text.strip()) if s.strip()]

    return AnalysisResult(
        text_source=source,
        text=text,
        char_count=len(text),
        word_count=len(words),
        sentence_count=len(sentences),
        detectors=detector_results,
        overall_score=round(overall_score, 4),
        verdict=_compute_verdict(overall_score, threshold),
        threshold=threshold,
    )


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.list_detectors:
        for name, weight in DETECTOR_WEIGHTS.items():
            print(f"{name} (weight={weight:.2f})")
        return 0

    try:
        threshold = args.threshold if args.threshold is not None else SENSITIVITY_THRESHOLDS[args.sensitivity]
        if not (0.0 <= threshold <= 1.0):
            raise ValueError("--threshold must be between 0.0 and 1.0")
        selected = _resolve_selected_detectors(args.detectors)
        source, text = _resolve_text(args)
        if not text.strip():
            raise ValueError("Input text is empty.")
        result = _analyze(source, text, selected, threshold)
    except Exception as exc:  # pragma: no cover - tested via CLI integration
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(to_json(result))
    else:
        print_human_readable(result, verbose=args.verbose)

    return 1 if result.overall_score >= threshold else 0
