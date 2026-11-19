# Lever A/B results

Pre-registered in `analysis/2026-11-19-lever-ab-preregistration.md` (commit `e3b72b3`)
before any model call. Produced by `bench.lever_ab` in `engraphy-bench-lme`, branch
`bench/levers-20261119`: oracle run A's baseline, Chain-of-Note arms and small batch at
`66f5231`, every other arm at `0631a58`. The two commits read and render a saved
envelope identically; `0631a58` adds envelope transforms that only the date arms use.
Every manifest records `cli_settings_isolated: true`, `anonymous_user_instruction: true`
and a clean harness tree. Run 2026-11-19.

| directory | source run | questions |
|---|---|---|
| `lme-oracle-n30-a/`, `-b/` | the published oracle runs' saved envelopes | 180 each, the same 180 |
| `lme-oracle-n30-{a,b}/asst-scoped/` | `lme-oracle-fix-asst-{a,b}` (extractor `llm_wide_asst`), the same 180 questions | 180 each |
| `lme-s-pt10-a/`, `-b/` | the LongMemEval-S sample's saved envelopes | 60 each, the same 60 |
| `lme-oracle-n30-a/sb-*` | the small batch: 30 dev-half questions | 30 |

Each arm directory holds `results.jsonl` (id, type, answer, verdict, reader model and
output tokens, envelope hash) and `manifest.json` (reader system sha256, contract,
rendering, transform, judge). The reader's notes and the judge's reasoning are dropped.

Recompute any comparison with:

    python scripts/lever_compare.py results/levers/lme-oracle-n30-a \
        results/levers/lme-oracle-n30-b --base b0 --arm con-prose

## Reranking arms, 2026-11-19 evening

Harness `9814b63` (adds `bench.wide_envelopes`). Arms `rerank-adaptive` (oracle and S)
and `asst-rerank` (the assistant-turns store, under `lme-oracle-n30-{a,b}/` beside the
baseline), and the small batch `sb-rerank-adaptive`. Each reads the run's
`envelopes-k50.jsonl`. The engine caps a search at 25 results (`_MAX_LIMIT` in
`engraphy/core/search.py`), so a width-50 search returns the same 25 as the saved
envelope: 178, 180, 179, 180, 60 and 60 of the questions match their saved envelope
exactly in order, and the rest differ in order only. The reranker's candidate pool
is therefore the engine's 25. Each row records the reranker's scores and how many
memories it kept (`lever`). One reranked answer named the user after the operator,
from memories ingested before the extractor's anonymous-user instruction; it is
scrubbed to `[operator]`.
