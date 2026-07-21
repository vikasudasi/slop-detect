"""Detector registry and shared constants."""

from slop_detect.detectors.burstiness import analyze_burstiness
from slop_detect.detectors.hedging import analyze_hedging
from slop_detect.detectors.perplexity import analyze_perplexity
from slop_detect.detectors.readability import analyze_readability_consistency
from slop_detect.detectors.repetition import analyze_repetition
from slop_detect.models import DetectorResult

DETECTOR_WEIGHTS = {
    "burstiness": 0.25,
    "perplexity-estimate": 0.20,
    "repetition": 0.20,
    "hedging": 0.20,
    "readability-consistency": 0.15,
}

DETECTORS = {
    "burstiness": analyze_burstiness,
    "perplexity-estimate": analyze_perplexity,
    "repetition": analyze_repetition,
    "hedging": analyze_hedging,
    "readability-consistency": analyze_readability_consistency,
}


def run_detectors(text: str, selected: list[str] | None = None) -> dict[str, DetectorResult]:
    """Run selected detectors and return keyed results."""
    names = selected or list(DETECTORS.keys())
    results: dict[str, DetectorResult] = {}
    for name in names:
        if name not in DETECTORS:
            continue
        results[name] = DETECTORS[name](text, DETECTOR_WEIGHTS[name])
    return results
