"""Data models for detector and analysis output."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class DetectorResult:
    """Result returned by an individual detector."""

    name: str
    score: float
    weight: float
    detail: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class AnalysisResult:
    """Aggregate analysis result produced by the CLI pipeline."""

    text_source: str
    text: str
    char_count: int
    word_count: int
    sentence_count: int
    detectors: dict[str, DetectorResult]
    overall_score: float
    verdict: str
    threshold: float
