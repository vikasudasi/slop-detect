"""Sentence length GINI coefficient detector.

Human writing naturally mixes short and long sentences, creating inequality in
sentence length distribution. AI-generated text tends to use more uniform
sentence lengths, resulting in a lower GINI coefficient.
"""

from __future__ import annotations

import math
import re
from slop_detect.models import DetectorResult

SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")
WORD_RE = re.compile(r"\b[\w'-]+\b")


def _gini_coefficient(values: list[float]) -> float:
    """Compute the GINI coefficient of a list of values.
    
    0 = perfect equality (all values equal), 1 = maximal inequality.
    """
    n = len(values)
    if n < 2 or sum(values) == 0:
        return 0.0
    sorted_vals = sorted(values)
    # Normalized Gini: sum((2i - n - 1) * x_i) / (n * sum(x_i))
    numerator = sum((2 * i + 1 - n - 1) * v for i, v in enumerate(sorted_vals))
    return numerator / (n * sum(sorted_vals))


def _sentence_lengths(text: str) -> list[int]:
    sentences = [s.strip() for s in SENTENCE_RE.split(text.strip()) if s.strip()]
    return [len(WORD_RE.findall(s)) for s in sentences if WORD_RE.search(s)]


def analyze_readability_consistency(text: str, weight: float) -> DetectorResult:
    lengths = _sentence_lengths(text)
    if len(lengths) < 3:
        return DetectorResult(
            name="readability-consistency",
            score=0.5,
            weight=weight,
            detail={"gini": 0.0, "n_sentences": len(lengths)},
        )

    gini = _gini_coefficient([float(l) for l in lengths])

    # Human text has higher GINI (mixes short and long sentences).
    # AI text has lower GINI (uniform sentence lengths).
    # Sigmoid centered at gini=0.15: human text typically has gini > 0.15,
    # AI-generated text typically has gini < 0.15.
    score = 1.0 / (1.0 + math.exp(20.0 * (gini - 0.15)))
    score = max(0.0, min(1.0, score))

    return DetectorResult(
        name="readability-consistency",
        score=score,
        weight=weight,
        detail={
            "gini": round(gini, 4),
            "n_sentences": len(lengths),
            "min_len": min(lengths),
            "max_len": max(lengths),
            "mean_len": round(sum(lengths) / len(lengths), 2),
        },
    )