# Provenance: `lme-s-pt5-a`

LongMemEval-S cost pilot: Mem0's sampler at per_type=5, seed 42 (30 questions). The shipped engine and arm, operator settings withheld from every model call (ENGRAPHY_BENCH_CLI_ISOLATE_SETTINGS=1), the anonymous-user instruction appended to the extractor and reader prompts (ENGRAPHY_BENCH_ANONYMOUS_USER=1), extraction prompt budget 20,000 characters. The official LongMemEval figure is in official/. Measured cost: 10 points of weekly usage.

## Result

Arm `llm_wide-conversational/search_only/always_distinct/k25`, 95% Wilson intervals in brackets.

| | accuracy |
|---|---|
| **excluding adversarial** | **72.4% [54 to 85] (21/29)** |
| overall, all five categories | 73.3% [56 to 86] (22/30) |
| knowledge-update | 100.0% [57 to 100] (5/5) |
| multi-session | 60.0% [23 to 88] (3/5) |
| single-session-assistant | 0.0% [0 to 43] (0/5) |
| single-session-preference | 80.0% [38 to 96] (4/5) |
| single-session-user | 100.0% [57 to 100] (5/5) |
| temporal-reasoning | 100.0% [57 to 100] (5/5) |

Per-pass judge instability, two single judge passes compared on a sample: not recorded. The best-of-3 majority verdict changes less often than a single pass.
Write-yield at ingest: 98.1% (4784 of 4876 extracted memories stored).

## What ran

| | |
|---|---|
| run date | 2026-11-13T02:00:48.112080+00:00 |
| engine commit | `1cb8fd5d318052c83b88cfb65704de75b863e643` |
| engine branch | `bench/lme-oracle-fixes-20261027` |
| engine tree dirty | False |
| dataset | `longmemeval/longmemeval_s_cleaned.json` `sha256:d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442`, 500 questions in the file |
| conversations | `c8c3f81d`, `75499fd8`, `60d45044`, `faba32e5`, `bc8a6e93_abs`, `eeda8a6d`, `10d9b85a`, `2b8f3739`, `06878be2`, `195a1a1b`, `6b7dfb22`, `75f70248`, `a89d7624`, `5025383b`, `37f165cf`, `gpt4_4ef30696`, `gpt4_af6db32f`, `0bb5a684`, `e4e14d04`, `gpt4_78cf46a3`, `5a4f22c0`, `618f13b2`, `18bc8abd`, `50635ada`, `06db6396`, `8752c811`, `1b9b7252`, `1568498a`, `41275add`, `4388e9dd` |
| extractor | `claude-opus-4-8` via claude-cli |
| reader | `claude-opus-4-8` via claude-cli |
| judge | `claude-sonnet-5` via claude-cli, provider `claude` |
| reader stance | `grounded` |
| embedding model | `nomic-ai/nomic-embed-text-v1.5` at `e9b6763023c676ca8431644204f50c2b100d9aab` |
| band thresholds | {"t_high": 0.95, "t_low": 0.8, "resonance.floor": 0.75} |
| prompt hashes | `extract.md` sha256:b7fdf557f7f60a9c, `extract-wide.md` sha256:2f3fa4c9e6c1a457, `judge.md` sha256:947bebcd5375e93e, `adjudicate.md` sha256:740151c30787a630 |
| models that served | judge: `claude-sonnet-5`; reader: `claude-opus-4-8` |

## Where it ran

Host and runtime were not captured for this run.

## Files

- `manifest.json`: the harness manifest, with extracted-memory text removed from its ingest samples.
- `results.jsonl`: one row per question, keyed by `question_id`, with the verdict, the best-of-3 tally and the system's answer. No question text, gold answers or conversation text; restore them from your own copy with `scripts/rejoin.py`.
- `ingest.jsonl`: per-conversation write statistics, including every class of write refusal and the engine's message for it.
