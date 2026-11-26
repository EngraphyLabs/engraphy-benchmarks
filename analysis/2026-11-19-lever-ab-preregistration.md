# Lever A/B: the competitor-research levers, measured against the shipped baseline

Date: 2026-11-19. Written before any model call of this experiment, so the arms,
endpoints and keep rules below are pre-registered. Each lever is built as a
measurable arm in the benchmark harness, not in the engine. Shipped engine defaults
(`llm_wide` extractor, `grounded` reader, `k = 25` search) stay unchanged. Order, by
evidence and cost: Chain-of-Note reading, time-aware retrieval, reranking with
adaptive k, fact-augmented multi-key indexing, and the assistant-turns extractor.
Graph memory is out of scope.

Spend: every batch is gated by `ops/usage-watchdog/spend_gate.py` at a 90% weekly
ceiling; the gate halts when telemetry is unreachable (checked by simulation on
2026-11-19). Small batch first.

Harness: `engraphy-bench-lme`, branch `bench/levers-20261119`, from `1cb8fd5`.
`git diff aa7daa2 -- engraphy/` is empty.

## 1. The baseline

The shipped reader (grounded stance, verify contract, prose rendering, Opus 4.8)
re-reads each run's saved envelopes, with `ENGRAPHY_BENCH_CLI_ISOLATE_SETTINGS=1`
and `ENGRAPHY_BENCH_ANONYMOUS_USER=1`, graded by LongMemEval's official judge prompts
on Claude Sonnet 5 (one pass). The published answers are not the baseline: they
ran with neither flag. The baseline is read **twice** (B0, B0'). B0 against B0' is
the noise floor of reader plus judge; every arm is paired against B0.

## 2. Testbeds

| testbed | questions | used for |
|---|---|---|
| LongMemEval oracle, runs `lme-oracle-n30-a` and `-b` | 180 per run, the same 180 questions; 360 paired reads | reader levers 1 and 5 |
| LongMemEval-S, runs `lme-s-pt10-a` and `-b` | 60 per run, the same 60; 120 paired | every lever; the retrieval levers' main LongMemEval testbed (about 48 sessions per question, so retrieval has distractors to work against) |
| BEAM-100K, runs `beam100k-{a,b}-c*` | 400 per run | retrieval levers 2 and 3, if its stores and session dates are intact, under BEAM's own rubric judge |

The oracle's two runs ask the same questions, so run B replicates run A rather
than holding questions out. Prompts are fixed in this document before measuring.
The first small batch draws from the **dev half** (questions whose id hash is even,
`--slice dev`); a fix found there is a format fix only, and is recorded. Every
figure is reported on all questions and, separately, on the **test half**, which
no development step has read.

The oracle and S stores were ingested before the extractor's anonymous-user
instruction existed, so their memories can name the user after the operator. Every
arm and the baseline read the same memories, so the comparison is unaffected.

## 3. The arms

| lever | arm | what differs from B0 |
|---|---|---|
| 1 | `con-prose` | reader output contract `con`: a `NOTES:` section with one line per numbered memory that bears on the question, brief reasoning, then `ANSWER:` (text in `bench/core/answer.py`, `_CON_FORMAT`). The CLI route applies no output cap to any arm |
| 1 | `con-json` | `con-prose`, with the envelope shown as a JSON array of the same fields (`render_envelope_json`) |
| 2 | `date-annotate` | each memory shows the date of the session it was extracted from, mapped through the store's `source_session`; the ingest-time `recorded` date is dropped |
| 2 | `date-sort` | `date-annotate`, with the memories ordered oldest to newest |
| 2 | `time-expand` | `date-sort`, retrieving 50 and keeping first the memories whose session falls in a time range a model extracts from the question and its date, then the rest by rank, cut to 25 |
| 3 | `rerank-adaptive` | retrieve 50; a model scores each memory 0 to 3 for the question; keep those scored 2 or 3, ordered by score then rank, at least 5 and at most 25 |
| 4 | `multikey` | a cloned store in which a model writes each memory's atomic facts, entities, key phrases and dates into `extra_search` (the engine's existing search-text column, which feeds both full-text search and the embedding); bodies unchanged; same search at k 25 |
| 5 | `asst-scoped` | the shipped reader over the `lme-oracle-fix-asst-{a,b}` envelopes (extractor `llm_wide_asst`, which keeps the assistant's statements), against B0 on the same questions |

Lever 2's `date-annotate` corrects a harness artefact: the baseline shows the 2026
ingest date beside a question dated years earlier, where a deployment would show a
date close to the conversation. If it lifts, it is reported as a harness realism
fix as well as a lever, and the later retrieval arms are compared against it too.

## 4. Endpoints and keep rule

Pooled over the testbed's runs, paired by question:

- **Primary:** overall accuracy and the lever's target category: preference and
  overall for lever 1, temporal reasoning for 2, multi-session and temporal for 3,
  multi-session for 4, single-session-assistant for 5.
- **Significance:** exact two-sided sign test on the questions whose verdict
  differs from B0 (McNemar).
- **Keep** when the overall or the target category improves with p < 0.05, the net
  gain exceeds the B0 against B0' net difference, the overall is not lower, and
  abstention loses at most 2 more questions than B0 across the pooled runs.
- Every other category delta is descriptive.
- **Cost:** reader output tokens per question, extra model calls per question, and
  weekly usage points per pass.

## 5. Before any engine PR

A kept lever is then checked on LoCoMo: a stratified sample of 300 questions from
the `locomo-settle-a` envelopes, matched convention, isolated judge. A drop with
p < 0.05, or a net loss over 1 point, blocks the engine PR. Engine code is touched
only where a lever cannot be built in the harness, behind a flag, in a pull request.

## 6. Addendum, 2026-11-19 evening: the reranking arms and the combined arm

Written after levers 1, 2a, 2b and 5 were measured (commit `329e6da`) and before any
reranking call. Spend ceiling raised by the owner to 95% weekly.

**Wider envelopes.** `bench.wide_envelopes --k 50` searches each run's kept store
again with the run's own arm at width 50, through the same `SearchOnly` path, and
checks that the first 25 results equal the run's saved envelope.

| arm | source envelopes | transform | compared with |
|---|---|---|---|
| `rerank-adaptive` | `lme-oracle-n30-{a,b}` and `lme-s-pt10-{a,b}`, k 50 | `rerank-adaptive` (section 3) | B0 |
| `asst-rerank` | `lme-oracle-fix-asst-{a,b}`, k 50 | `rerank-adaptive` | B0 for the keep rule; `asst-scoped` descriptively |

`asst-rerank` is lever 3 applied to lever 5's store: the question is whether reranking
with adaptive k recovers the temporal reasoning lever 5 lost, keeps its
single-session-assistant gain, and brings abstention within the bar. It is judged by
the section 4 keep rule against B0, with single-session-assistant and temporal
reasoning as its primary categories. The reranker prompt (`bench/prompts/rerank.md`)
and its thresholds are fixed as committed in `d18c8c3`; a small batch of 30 dev-half
questions goes first, and any change after it is a format fix only, recorded.

## 7. Addendum, 2026-11-19 night: the speaker-aware reader

Written after every arm in `analysis/2026-11-19-lever-ab-consolidated-report.md`
(commit `3c8e534`) and before any speaker-aware call. Harness `817d0d4`.

**Why.** Lever 5's losses are reader distraction: in 27 of its 36 lost questions every
memory of the store was in front of the reader, which treated what the assistant said
as facts about the user.

**What.** Transform `speaker-tag` marks each memory `said_by` the user, the assistant,
or both, from the speakers of its verbatim source turns (no model call). Reader flag
`--speaker-aware` appends `SPEAKER_DIRECTIVE` (`bench/core/answer.py`) to the stance:
answer questions about what the assistant said from the assistant's memories, and
every other question from what the user said, using an assistant-only memory there
only where the user's own words confirm it.

| arm | envelopes | compared with |
|---|---|---|
| `asst-speaker` | `lme-oracle-fix-asst-{a,b}`, saved | B0 for the keep rule; `asst-scoped` descriptively |
| `b0-speaker` | `lme-oracle-n30-{a,b}`, saved | B0: the directive must not cost the shipped store |

Primary categories for `asst-speaker`: single-session-assistant, temporal reasoning
and abstention. It is the candidate fix for the assistant-turns category if it keeps
the single-session-assistant gain, loses no category significantly against B0, and
loses at most 2 abstention questions. Small batch first: 30 dev-half questions of
`lme-oracle-fix-asst-a`; the full arms run only if every answer parses.

## 8. Addendum, 2026-11-19 night: retrieval at width 50, and multi-key indexing

Written before any call of these arms. Both run on LongMemEval-S (`lme-s-pt10-{a,b}`,
120 paired reads), the only testbed where a question's scope exceeds 25 memories.

**Width 50.** Engine draft pull request EngraphyLabs/engraphy#39 adds
`ENGRAPHY_SEARCH_WIDTH`, off by default. With it set to 50,
`bench.wide_envelopes --name envelopes-k50w` saved 48 to 50 results per question
(median 50); the first 25 equal the saved envelope in 56 and 60 of 60 questions.

| arm | envelopes | transform | role |
|---|---|---|---|
| `wide50` | `envelopes-k50w` | none | width alone: the reader sees all 50 |
| `rerank50` | `envelopes-k50w` | `rerank-adaptive` (unchanged: scores 2 or 3 kept, at least 5, at most 25) | lever 3 as first registered |
| `time-expand50` | `envelopes-k50w` | `time-expand` (in-range sessions first, cut to 25, oldest first) | lever 2c |

Small batch first: 18 dev-half questions of `lme-s-pt10-a` (3 per type) through
`time-expand50` and `rerank50`.

**Multi-key indexing.** Each S store is cloned row for row into a new space
(`<space>-mk`), new node ids, the same bodies, embeddings and scopes. A model
(Claude Sonnet 5, low effort, `bench/prompts/multikey.md`) writes for each memory its
atomic facts, entities, key phrases and dates. These are appended to that memory's
`extra_search`, and the embedding is recomputed through the engine's own
`searchable_text` and `embed_document`. Titles and bodies are unchanged, so the
reader sees exactly what it saw before. Arm `multikey`: the shipped search (width
25) over the clone, read by the shipped reader, against B0.

Keep rule: section 4, with primary categories multi-session and temporal reasoning
for every arm in this section.

**Correction to section 7, recorded before the arm ran.** Counted exactly, by scope in
the store, 29 of lever 5's 36 lost questions had every active memory of their scope in
the envelope (section 7 gave 27, from the 25-result cap). That the reader treats
assistant statements as user facts is the hypothesis this arm tests, not a measured
finding.

## 9. Addendum, 2026-11-26: the envelope-size control for the assistant-turns extractor

Written before any call of this arm. A diagnostic, not a lever: it decides why the
assistant-turns arm loses temporal reasoning, and nothing ships from it.

**Arm `b0-plus-asst`.** Harness `e7cb703`, `bench.control_envelopes`. For each oracle
question, the B0 envelope plus only those memories of the `asst-scoped` envelope whose
verbatim source is wholly assistant turns, ordered by search score and cut to 25. The
user memories are exactly the baseline's; only assistant statements are added. Built
from saved envelopes, with no store or model call. Median envelope sizes for temporal
reasoning are 12.5 (B0), 18.5 (`asst-scoped`) and 18.0 (control) on run A, and 12.0,
19.0 and 16.5 on run B; multi-session is 16.0, 21.5 and 21.5 on A and 15.5, 22.5 and
22.0 on B. Read by the shipped reader, oracle runs A and B, 360 paired reads, against
B0 and against `asst-scoped`.

**Reading the result, fixed now:**

- **Size alone explains the loss** if the control's temporal reasoning is below B0 with
  p < 0.05 and within 5 points of `asst-scoped`.
- **The extra memories are not the cause** if the control's temporal reasoning is
  within the B0 against B0' noise of B0 (5 points) and above `asst-scoped` with
  p < 0.05. The loss would then lie in how the assistant-turns extractor rewrites the
  user memories themselves.
- Anything between is reported as inconclusive at this sample size.

Multi-session is read the same way, as a secondary endpoint.

**Correction to section 9, recorded before the result was read.** The cut to 25 binds:
"the user memories are exactly the baseline's" holds for 345 of 360 paired questions.
In the other 15, lower-scored baseline memories fall out of the control envelope: 9
multi-session questions (36 memories), 4 temporal reasoning (15), 2 knowledge-update
(7) and 1 preference (6), counted from the saved control envelopes. The control is
therefore exact for the questions under the cap and approximate for these 15; the
result is also reported with them excluded.

**Correction to the note above.** The count is 16 questions, not 15: 8 in each run
(9 multi-session, 4 temporal reasoning, 2 knowledge-update, 1 preference), so the
control is exact for 344 of 360 paired questions. The memory counts stand.
