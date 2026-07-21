from __future__ import annotations

from pathlib import Path

from slop_detect.detectors.burstiness import analyze_burstiness
from slop_detect.detectors.hedging import analyze_hedging
from slop_detect.detectors.perplexity import analyze_perplexity
from slop_detect.detectors.readability import analyze_readability_consistency
from slop_detect.detectors.repetition import analyze_repetition

FIXTURE_DIR = Path(__file__).parent / "fixtures"


def _fixture(name: str) -> str:
    return (FIXTURE_DIR / name).read_text(encoding="utf-8")


def test_burstiness_human_lower_than_ai():
    human = _fixture("human_sample.txt")
    ai = _fixture("ai_sample.txt")
    human_score = analyze_burstiness(human, 1.0).score
    ai_score = analyze_burstiness(ai, 1.0).score
    assert human_score < 0.5
    assert ai_score > 0.5


def test_perplexity_human_lower_than_ai():
    human = _fixture("human_sample2.txt")
    ai = _fixture("ai_sample.txt")
    human_score = analyze_perplexity(human, 1.0).score
    ai_score = analyze_perplexity(ai, 1.0).score
    assert human_score < 0.5
    assert ai_score > 0.5


def test_repetition_human_lower_than_ai():
    human = _fixture("human_sample2.txt")
    ai = _fixture("ai_sample.txt")
    human_score = analyze_repetition(human, 1.0).score
    ai_score = analyze_repetition(ai, 1.0).score
    assert human_score < 0.5
    assert ai_score > 0.5


def test_hedging_human_lower_than_ai():
    human = _fixture("human_sample.txt")
    ai = _fixture("ai_sample.txt")
    human_score = analyze_hedging(human, 1.0).score
    ai_score = analyze_hedging(ai, 1.0).score
    assert human_score < 0.5
    assert ai_score > 0.5


def test_readability_human_lower_than_ai():
    human = _fixture("human_sample.txt")
    ai = _fixture("ai_sample.txt")
    human_score = analyze_readability_consistency(human, 1.0).score
    ai_score = analyze_readability_consistency(ai, 1.0).score
    assert human_score < 0.5
    assert ai_score > 0.5
