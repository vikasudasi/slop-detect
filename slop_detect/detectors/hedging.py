"""Hedging/buzzword detector."""

from __future__ import annotations

import re

from slop_detect.models import DetectorResult

PHRASES = [
    "delve",
    "foster",
    "navigate",
    "in the realm of",
    "arguably",
    "it's worth noting",
    "in conclusion",
    "additionally",
    "furthermore",
    "moreover",
    "a holistic",
    "intricate",
    "nuanced",
    "paradigm shift",
    "tapestry",
    "bespoke",
    "ever-evolving",
    "transformative",
    "landscape",
    "robust",
    "leverage",
    "game-changer",
    "cutting-edge",
    "state-of-the-art",
    "revolutionary",
    "groundbreaking",
    "unprecedented",
    "in today's world",
    "in an era of",
    "overall",
    "overarching",
    "as discussed",
    "as previously mentioned",
]

WORD_RE = re.compile(r"\b[\w'-]+\b")
NOT_ONLY_PATTERN = re.compile(r"\bnot only\b.{0,120}?\bbut also\b", re.IGNORECASE | re.DOTALL)


def _count_phrase(text_lower: str, phrase: str) -> int:
    if " " in phrase or "'" in phrase or "-" in phrase:
        return len(re.findall(re.escape(phrase), text_lower))
    return len(re.findall(rf"\b{re.escape(phrase)}\b", text_lower))


def analyze_hedging(text: str, weight: float) -> DetectorResult:
    words = WORD_RE.findall(text)
    word_count = max(1, len(words))
    text_lower = text.lower()

    match_count = 0
    matched: list[str] = []
    for phrase in PHRASES:
        hits = _count_phrase(text_lower, phrase)
        if hits:
            matched.append(phrase)
            match_count += hits

    not_only_hits = len(NOT_ONLY_PATTERN.findall(text))
    if not_only_hits:
        matched.append("not only...but also")
        match_count += not_only_hits

    per_1k = (match_count / word_count) * 1000.0
    score = max(0.0, min(1.0, per_1k / 15.0))

    return DetectorResult(
        name="hedging",
        score=score,
        weight=weight,
        detail={
            "hits_per_1k": round(per_1k, 4),
            "match_count": match_count,
            "phrase_list": sorted(set(matched)),
        },
    )
