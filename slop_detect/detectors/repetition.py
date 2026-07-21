"""N-gram repetition detector."""

from __future__ import annotations

import re

from slop_detect.models import DetectorResult

WORD_RE = re.compile(r"\b[\w'-]+\b")


def _repeated_ratio(words: list[str], n: int) -> float:
    total = len(words) - n + 1
    if total <= 0:
        return 0.0
    seen: set[tuple[str, ...]] = set()
    repeated = 0
    for i in range(total):
        gram = tuple(words[i : i + n])
        if gram in seen:
            repeated += 1
        else:
            seen.add(gram)
    return repeated / total


def analyze_repetition(text: str, weight: float) -> DetectorResult:
    words = [w.lower() for w in WORD_RE.findall(text)]
    r3 = _repeated_ratio(words, 3)
    r5 = _repeated_ratio(words, 5)
    r8 = _repeated_ratio(words, 8)
    combined = (0.5 * r3) + (0.3 * r5) + (0.2 * r8)

    # Map low absolute repetition to low scores while still separating AI-like looping.
    # Lower denominator (0.015 vs 0.05) makes the detector more sensitive — AI text
    # with even 1.5% repeated n-grams crosses the 0.5 threshold.
    score = combined / (combined + 0.015) if combined > 0 else 0.0
    score = max(0.0, min(1.0, score))

    return DetectorResult(
        name="repetition",
        score=score,
        weight=weight,
        detail={
            "repeated_3grams": round(r3, 4),
            "repeated_5grams": round(r5, 4),
            "repeated_8grams": round(r8, 4),
        },
    )
