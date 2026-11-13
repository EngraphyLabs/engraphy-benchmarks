# Provenance: `lme-s-pt10-b`

LongMemEval-S stratified sample: Mem0's sampler at per_type=10, seed 42 (60 questions, 2,887 sessions), run b of two. The shipped engine and arm, operator settings withheld from every model call (ENGRAPHY_BENCH_CLI_ISOLATE_SETTINGS=1), the anonymous-user instruction appended to the extractor and reader prompts (ENGRAPHY_BENCH_ANONYMOUS_USER=1), extraction prompt budget 20,000 characters. The official LongMemEval figure is in official/. Measured cost: about 18 points of weekly usage per run.

## Result

Arm `llm_wide-conversational/search_only/always_distinct/k25`, 95% Wilson intervals in brackets.

| | accuracy |
|---|---|
| **excluding adversarial** | **66.1% [53 to 77] (37/56)** |
| overall, all five categories | 68.3% [56 to 79] (41/60) |
| knowledge-update | 80.0% [49 to 94] (8/10) |
| multi-session | 80.0% [49 to 94] (8/10) |
| single-session-assistant | 20.0% [6 to 51] (2/10) |
| single-session-preference | 40.0% [17 to 69] (4/10) |
| single-session-user | 100.0% [72 to 100] (10/10) |
| temporal-reasoning | 90.0% [60 to 98] (9/10) |

Per-pass judge instability, two single judge passes compared on a sample: not recorded. The best-of-3 majority verdict changes less often than a single pass.
Write-yield at ingest: 98.3% (9723 of 9895 extracted memories stored).

## What ran

| | |
|---|---|
| run date | 2026-11-13T06:06:05.520490+00:00 |
| engine commit | `1cb8fd5d318052c83b88cfb65704de75b863e643` |
| engine branch | `bench/lme-oracle-fixes-20261027` |
| engine tree dirty | False |
| dataset | `longmemeval/longmemeval_s_cleaned.json` `sha256:d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442`, 500 questions in the file |
| conversations | `c960da58`, `726462e0`, `94f70d80`, `ad7109d1`, `75499fd8`, `21436231`, `36580ce8`, `3d86fd0a`, `15745da0_abs`, `bc8a6e93_abs`, `0a995998`, `6cb6f249`, `2ce6a0f2`, `gpt4_d12ceb0e`, `10d9b85a`, `81507db6`, `edced276_abs`, `35a27287`, `32260d93`, `195a1a1b`, `caf03d32`, `09d032c9`, `1da05512`, `b0479f84`, `07b6f563`, `1c0ddc50`, `0a34ad58`, `7405e8b1`, `77eafa52`, `0ea62687`, `gpt4_59149c77`, `gpt4_1d4ab0c9`, `gpt4_7ddcf75f`, `gpt4_85da3956`, `71017277`, `4dfccbf8`, `gpt4_2d58bcd6`, `982b5123`, `gpt4_2c50253f`, `a3045048`, `a1eacc2a`, `184da446`, `0f05491a`, `5a4f22c0`, `618f13b2`, `18bc8abd`, `50635ada`, `dfde3500`, `06db6396`, `2133c1b5_abs`, `4c36ccef`, `ceb54acb`, `0e5e2d1a`, `58470ed2`, `71a3fd6b`, `3249768e`, `e982271f`, `a40e080f`, `e48988bc`, `778164c6` |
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
