# slop-detect — SPEC.md

## Overview
A privacy-preserving CLI tool that detects AI-written text using multiple local heuristics. No API calls, no data leaves the machine. Built in response to the arXiv slop crisis (65% of CS papers estimated AI-written).

## CLI Interface
```
slop-detect [OPTIONS] [FILE]

Arguments:
  FILE                  Text file to analyze (or use --text or --stdin)

Options:
  --text TEXT           Analyze text directly from command line
  --stdin               Read text from stdin
  --json                Output results as JSON
  --threshold FLOAT     Confidence threshold (0.0-1.0, default: 0.5)
  --sensitivity LEVEL   Sensitivity: low, medium, high (default: medium)
  --list-detectors      List available detectors and exit
  --detectors LIST      Comma-separated subset of detectors to run
  --verbose, -v         Verbose output with per-detector breakdown
  --version             Show version and exit
  --help                Show help message and exit

Exit codes:
  0 = analysis completed successfully
  1 = analysis ran but text detected as AI-written (above threshold)
  2 = error (file not found, invalid option, etc.)
```

## Available Detectors (all local)

### 1. burstiness (default: on)
Human writing has variable sentence length; AI text is more uniform.
- Compute mean, stddev, and coefficient of variation of sentence lengths
- High stddev = more human-like
- Weight: 0.25

### 2. perplexity-estimate (default: on)
Use character-level 4-gram frequency model to estimate how surprising text is.
- Build n-gram frequencies from the input text itself (self-referential, no external corpus)
- Lower average surprisal = more AI-like
- Weight: 0.20

### 3. repetition (default: on)
Detect unusual n-gram repetition.
- Count repeated 3-grams, 5-grams, and 8-grams
- Ratio of repeated to total n-grams
- High repetition = more AI-like
- Weight: 0.20

### 4. hedging (default: on)
Analyze frequency of AI-typical hedging phrases and buzzwords.
- Phrase list: "delve", "foster", "navigate", "in the realm of", "arguably", "it's worth noting", "in conclusion", "additionally", "furthermore", "moreover", "not only...but also", "a holistic", "intricate", "nuanced", "paradigm shift", "tapestry", "bespoke", "ever-evolving", "transformative", "landscape", "robust", "leverage", "game-changer", "cutting-edge", "state-of-the-art", "revolutionary", "groundbreaking", "unprecedented", "in today's world", "in an era of", "overall", "overarching", "as discussed", "as previously mentioned"
- Count occurrences per 1000 words
- Above threshold = more AI-like
- Weight: 0.20

### 5. readability-consistency (default: on)
AI text has consistent readability across sections; human text varies more.
- Split text into chunks, compute Flesch Reading Ease or similar for each
- Measure variance across chunks
- Low variance = more AI-like
- Weight: 0.15

## Output Format

### Default (human-readable table):
```
╔════════════════════════╤════════════╤══════════╗
║ Detector              │ Score      │ Weight   ║
╠════════════════════════╪════════════╪══════════╣
║ Burstiness            │ 0.32       │ 0.25     ║
║ Perplexity Estimate   │ 0.78       │ 0.20     ║
║ Repetition            │ 0.65       │ 0.20     ║
║ Hedging Phrases       │ 0.55       │ 0.20     ║
║ Readability Variance  │ 0.21       │ 0.15     ║
╠════════════════════════╪════════════╪══════════╣
║ OVERALL CONFIDENCE    │ 0.50       │          ║
║ VERDICT               │ UNCERTAIN  │          ║
╚════════════════════════╧════════════╧══════════╝
```

### JSON output (--json):
```json
{
  "text": "sample.txt",
  "char_count": 12345,
  "word_count": 2345,
  "sentence_count": 120,
  "detectors": {
    "burstiness": {"score": 0.32, "weight": 0.25, "detail": {"mean_sentence_len": 15.2, "stddev": 4.8, "cv": 0.32}},
    "perplexity-estimate": {"score": 0.78, "weight": 0.20, "detail": {"mean_surprisal": 2.1, "stddev": 0.3}},
    "repetition": {"score": 0.65, "weight": 0.20, "detail": {"repeated_3grams": 0.45, "repeated_5grams": 0.12, "repeated_8grams": 0.02}},
    "hedging": {"score": 0.55, "weight": 0.20, "detail": {"hits_per_1k": 12.5, "match_count": 29, "phrase_list": ["delve", "foster", "landscape"]}},
    "readability-consistency": {"score": 0.21, "weight": 0.15, "detail": {"mean_readability": 62.5, "stddev": 3.2, "chunks": 8}}
  },
  "overall_score": 0.50,
  "verdict": "uncertain",
  "threshold": 0.5
}
```

### Verdict levels:
- `human` (score < threshold - 0.15)
- `uncertain` (score within ±0.15 of threshold)
- `ai-generated` (score > threshold + 0.15)
- Score is 0.0 (definitely human) to 1.0 (definitely AI)

## File Structure
```
slop-detect/
├── pyproject.toml           # Project metadata, deps, CLI entry point
├── README.md
├── SPEC.md
├── tests/
│   ├── __init__.py
│   ├── test_cli.py          # Test CLI interface
│   ├── test_detectors.py    # Test each detector individually
│   └── fixtures/
│       ├── human_sample.txt    # Known human-written text (e.g., news article)
│       ├── human_sample2.txt   # Another human sample (e.g., literary fiction)
│       └── ai_sample.txt       # Known AI-generated text (e.g., ChatGPT output)
└── slop_detect/
    ├── __init__.py
    ├── __main__.py          # `python -m slop_detect` entry point
    ├── cli.py               # Typer/argparse CLI setup
    ├── detectors/
    │   ├── __init__.py
    │   ├── burstiness.py
    │   ├── perplexity.py
    │   ├── repetition.py
    │   ├── hedging.py
    │   └── readability.py
    ├── models.py            # Data classes for results
    └── output.py            # Formatting (table, JSON)
```

## Dependencies
- Python 3.10+
- No external ML/AI dependencies
- rich (for table formatting) — only non-stdlib dep
- argparse (stdlib, no typer dependency for simplicity)

## Implementation Notes

1. **Perplexity estimator**: Build a character-level n-gram frequency table from the input text. Compute average log-surprisal per character. Higher = more surprising = more human-like. Convert to 0-1 score with sigmoid normalization.

2. **Burstiness**: Use sentence tokenization (split on .!? followed by whitespace/end). Compute coefficient of variation. Normalize: cv=1.0 → score=0.5, cv<0.3 → score=0.8+, cv>2.0 → score=0.1.

3. **Repetition**: Sliding window over words. Count unique n-grams vs total positions. Ratio of repeated positions to total. Higher ratio = more AI-like.

4. **Hedging**: Case-insensitive word/phrase matching. Count occurrences per 1000 words. Normalize: 0 = 0.0, 15+ per 1k = 1.0.

5. **Readability**: Simple implementation: 206.835 - 1.015*(words/sentences) - 84.6*(syllables/words). Syllables approximated by vowel groups. Compute across chunks of 100 words. Variance → score.

6. **Sensitivity levels**: low = threshold 0.7, medium = 0.5, high = 0.3. Only affects the verdict, not individual scores.

7. **Test fixtures**: Create realistic samples. Human samples from Project Gutenberg or real news. AI sample generated by a well-known LLM.

## Test Expectations
- `pytest tests/` — all pass
- Each detector unit test: known human text scores < 0.5, known AI text scores > 0.5
- CLI tests: file input, --text, --stdin, --json, exit codes
- `slop-detect --help` exits 0
- `slop-detect nonexistent.txt` exits 2