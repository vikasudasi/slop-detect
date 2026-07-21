"""Character-level self-referential perplexity detector."""

from __future__ import annotations

import math
import statistics
from collections import Counter, defaultdict

from slop_detect.models import DetectorResult

NGRAM_N = 4


def analyze_perplexity(text: str, weight: float) -> DetectorResult:
    if len(text) < NGRAM_N + 5:
        return DetectorResult(
            name="perplexity-estimate",
            score=0.5,
            weight=weight,
            detail={"mean_surprisal": 0.0, "stddev": 0.0},
        )

    context_totals: Counter[str] = Counter()
    transitions: dict[str, Counter[str]] = defaultdict(Counter)

    for i in range(len(text) - NGRAM_N + 1):
        gram = text[i : i + NGRAM_N]
        context = gram[:-1]
        nxt = gram[-1]
        context_totals[context] += 1
        transitions[context][nxt] += 1

    alphabet_size = max(1, len(set(text)))
    surprisals: list[float] = []
    for i in range(NGRAM_N - 1, len(text)):
        context = text[i - (NGRAM_N - 1) : i]
        nxt = text[i]
        total = context_totals.get(context, 0)
        hit = transitions.get(context, Counter()).get(nxt, 0)
        prob = (hit + 1.0) / (total + alphabet_size)
        surprisals.append(-math.log2(prob))

    mean_surprisal = statistics.fmean(surprisals)
    stddev = statistics.pstdev(surprisals) if len(surprisals) > 1 else 0.0

    # Lower surprisal is more predictable and thus more AI-like.
    score = 1.0 / (1.0 + math.exp(1.4 * (mean_surprisal - 3.6)))
    score = max(0.0, min(1.0, score))

    return DetectorResult(
        name="perplexity-estimate",
        score=score,
        weight=weight,
        detail={"mean_surprisal": round(mean_surprisal, 4), "stddev": round(stddev, 4)},
    )
