"""Burstiness detector."""

from __future__ import annotations

import math
import re
import statistics

from slop_detect.models import DetectorResult

SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")
WORD_RE = re.compile(r"\b[\w'-]+\b")


def _sentence_lengths(text: str) -> list[int]:
    sentences = [s.strip() for s in SENTENCE_RE.split(text.strip()) if s.strip()]
    return [len(WORD_RE.findall(sentence)) for sentence in sentences if WORD_RE.search(sentence)]


def analyze_burstiness(text: str, weight: float) -> DetectorResult:
    lengths = _sentence_lengths(text)
    if len(lengths) < 2:
        return DetectorResult(
            name="burstiness",
            score=0.5,
            weight=weight,
            detail={"mean_sentence_len": 0.0, "stddev": 0.0, "cv": 0.0},
        )

    mean_len = statistics.fmean(lengths)
    stddev = statistics.pstdev(lengths)
    cv = stddev / mean_len if mean_len > 0 else 0.0

    # Lower CV means more uniform sentence lengths, typically more AI-like.
    # Sigmoid centered at cv=0.4: human text usually has cv > 0.4,
    # AI-generated text often has cv < 0.4 (very uniform sentence lengths).
    score = 1.0 / (1.0 + math.exp(5.0 * (cv - 0.4)))
    score = max(0.0, min(1.0, score))

    return DetectorResult(
        name="burstiness",
        score=score,
        weight=weight,
        detail={
            "mean_sentence_len": round(mean_len, 4),
            "stddev": round(stddev, 4),
            "cv": round(cv, 4),
        },
    )
