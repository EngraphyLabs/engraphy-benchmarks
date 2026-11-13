# BEAM-100K results

Harness `engraphy-bench-beam` at `bef83ba` (branch bench/beam-20261110), engine tree
`aa7daa2`, run 2026-11-12 to 2026-11-13. Every run here was made with:

- `ENGRAPHY_BENCH_CLI_ISOLATE_SETTINGS=1`: the CLI loads no user or project settings.
- `ENGRAPHY_BENCH_ANONYMOUS_USER=1`: `bench/prompts/anonymous-user.md` (sha256
  `6cf597bd8e6c0781...`) appended to the extractor and reader system prompts, recorded
  in each run manifest as `anonymous_user_instruction`. BEAM's user is anonymous; the
  instruction keeps the model from naming them after the CLI's signed-in account.
- `bench.beam_pass --reader engraphy --render-decline`: the reader's own answers, graded
  by BEAM's rubric judge (claude-sonnet-5). A bare `INSUFFICIENT` is graded as the fixed
  sentence "I don't have any information about that in our previous conversations.",
  in every category, never conditioned on the gold label. Rows keep `answer_raw`.
- Extractor llm_wide, reader grounded, k = 25, prompt budget 20,000 chars.

| directory | conversations | role |
|---|---|---|
| beam100k-a-c01, -c06, -c11, -c16 | 1 to 20 in four chunks of five | full run A |
| beam100k-b-c01, -c06, -c11, -c16 | 1 to 20 in four chunks of five | full run B |
| beam100k-anon-c2 | 1, 2 | verification batch for the anonymous-user instruction |

`aggregate-100k.json` holds each run's per-category score: the mean over the 20
conversations of each conversation's mean, as upstream's report_results.py computes it.

| category | run A | run B | mean |
|---|---|---|---|
| abstention | 76.2 | 62.5 | 69.4 |
| contradiction_resolution | 47.2 | 47.5 | 47.3 |
| event_ordering | 31.8 | 26.7 | 29.2 |
| information_extraction | 71.2 | 68.1 | 69.7 |
| instruction_following | 42.5 | 51.2 | 46.9 |
| knowledge_update | 58.1 | 58.1 | 58.1 |
| multi_session_reasoning | 39.7 | 46.5 | 43.1 |
| preference_following | 78.1 | 79.4 | 78.8 |
| summarization | 29.6 | 28.8 | 29.2 |
| temporal_reasoning | 56.2 | 63.7 | 60.0 |
| unweighted mean of 10 categories | 53.1 | 53.3 | 53.2 |

Upstream reports the ten categories and no overall; the unweighted mean is the
harness's summary. Graded with the bare token left as it is (rendered declines scored 0
outside event_ordering), the mean is 46.1 and 47.5 and abstention is 6.2 and 5.0: the
abstention figure rests on the decline rendering. event_ordering scores an empty
ordering at its tau floor (about 0.21) under upstream's metric, with or without the
rendering.

Redaction: `scripts/redact_beam.py`. Question, rubric and context text and the judge's
per-item replies are dropped. Three places where the reader's own event_ordering answer
in beam100k-a-c01 coincided verbatim with another question's rubric item are replaced by
`[dataset text]`. No operator identity occurs in any run.
