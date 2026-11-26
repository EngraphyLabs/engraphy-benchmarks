# Lever A/B, consolidated report, 2026-11-19

Every lever from the competitor research that this session could build in the
benchmark harness, measured against the shipped baseline on our own fixed judge.
Pre-registration: `analysis/2026-11-19-lever-ab-preregistration.md` (`e3b72b3`, with
the reranking addendum `ebb6bde`), committed before any measured call. Results:
`results/levers/` (`329e6da`, `77a7e2c`), recomputable with
`scripts/lever_compare.py`. Harness `engraphy-bench-lme`, branch
`bench/levers-20261119` (`66f5231` to `9814b63`); `git diff aa7daa2 -- engraphy/` is
empty, and no shipped default changed.

## Headline

**None of the literature levers replicated or cleared the keep rule on our own
fixed-judge evaluation.** Chain-of-Note, session dates, date-sorted reading and
reranking with adaptive k move nothing outside judge noise. The assistant-turns
extractor lifts its own category from 23 to 88 but fails the abstention bar, and
reranking on top of it does not repair that: it makes temporal reasoning and
multi-session significantly worse. The one promising fix not yet tested is a
**speaker-aware reader**: use assistant-attributed memories only for "what did you
tell me" questions. The speaker is already recorded in each memory's verbatim source.

## Method

- **Baseline (B0):** the shipped reader (grounded stance, verify contract, prose
  rendering, Opus 4.8) re-reading each run's saved envelopes.
- **Settings:** `ENGRAPHY_BENCH_CLI_ISOLATE_SETTINGS=1` and
  `ENGRAPHY_BENCH_ANONYMOUS_USER=1` for every arm.
- **Judge:** LongMemEval's official judge prompts, Claude Sonnet 5, one pass.
- **Noise floor:** the baseline was read twice (B0, B0'). B0' against B0 is the
  reader-plus-judge noise. On the oracle it differs from B0 on 42 of 360 questions
  (17 up, 25 down, net −8); on S on 11 of 120 (4 up, 7 down).
- **Testbeds:**
  - LongMemEval oracle, runs `lme-oracle-n30-a` and `-b`: the same 180 questions,
    360 paired reads.
  - LongMemEval-S, runs `lme-s-pt10-a` and `-b`: the same 60 questions, 120 paired
    reads.
- **Keep rule (pre-registered):** the overall or the target category improves with
  p < 0.05 (exact sign test on the questions whose verdict differs); the net gain
  exceeds the B0 against B0' net; the overall is not lower; and abstention loses at
  most 2 more questions than B0.
- **Small batches:** each new arm first ran on 30 dev-half questions. No prompt or
  threshold was changed after a small batch.

## Results, oracle, 360 paired reads (deltas in points against B0)

| category | B0 | B0' | CoN prose | CoN JSON | date-annotate | date-sort | rerank-adaptive | asst-turns | asst + rerank |
|---|---|---|---|---|---|---|---|---|---|
| overall | 68.3 | −2.2 | +0.3 | −0.8 | −1.7 | +0.3 | −1.7 | +4.7 | +4.2 |
| knowledge-update | 96.7 | −1.7 | 0.0 | −1.7 | +3.3 | −1.7 | −5.0 | −5.0 | −1.7 |
| multi-session | 81.7 | −5.0 | +5.0 | 0.0 | −10.0 | −3.3 | −3.3 | −8.3 | **−16.7** |
| single-session-assistant | 23.3 | +1.7 | +3.3 | 0.0 | +3.3 | +3.3 | +1.7 | **+65.0** | **+65.0** |
| single-session-preference | 31.7 | −3.3 | −8.3 | −6.7 | −6.7 | +3.3 | −5.0 | −5.0 | 0.0 |
| single-session-user | 91.7 | 0.0 | +1.7 | +3.3 | +3.3 | 0.0 | +1.7 | −1.7 | −1.7 |
| temporal-reasoning | 85.0 | −5.0 | 0.0 | 0.0 | −3.3 | 0.0 | 0.0 | **−16.7** | **−20.0** |
| abstention (20) | 95.0 | +5.0 | 0.0 | 0.0 | +5.0 | 0.0 | +5.0 | −15.0 | −15.0 |
| overall up / down | | 17 / 25 | 18 / 17 | 19 / 22 | 15 / 21 | 24 / 23 | 14 / 20 | 53 / 36 | 55 / 40 |
| overall p | | 0.28 | 1.0 | 0.76 | 0.41 | 1.0 | 0.39 | 0.089 | 0.15 |

Bold deltas are significant at p < 0.05:
- single-session-assistant +65.0: 39 up, 0 down, p < 0.001 in both arms;
- asst-turns temporal −16.7: 3 up, 13 down, p = 0.021;
- asst + rerank temporal −20.0: 2 up, 14 down, p = 0.004;
- asst + rerank multi-session −16.7: 4 up, 14 down, p = 0.031.

## Results, LongMemEval-S, 120 paired reads (deltas in points against B0)

| category | B0 | B0' | CoN prose | CoN JSON | date-annotate | date-sort | rerank-adaptive |
|---|---|---|---|---|---|---|---|
| overall | 63.3 | −2.5 | +5.0 | +0.8 | −1.7 | −3.3 | +1.7 |
| knowledge-update | 80.0 | 0.0 | +10.0 | +5.0 | +10.0 | +5.0 | +10.0 |
| multi-session | 65.0 | +5.0 | +15.0 | +15.0 | −5.0 | −5.0 | −5.0 |
| single-session-assistant | 15.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| single-session-preference | 35.0 | −10.0 | +5.0 | −15.0 | −5.0 | −5.0 | +10.0 |
| single-session-user | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| temporal-reasoning | 85.0 | −10.0 | 0.0 | 0.0 | −10.0 | −15.0 | −5.0 |
| overall up / down | | 4 / 7 | 8 / 2 | 4 / 3 | 7 / 9 | 5 / 9 | 7 / 5 |
| overall p | | 0.55 | 0.11 | 1.0 | 0.80 | 0.42 | 0.77 |

20 questions per type (8 abstention): no S category delta is significant.

## Verdict per lever

| lever | arm | cleared judge noise? | cost | verdict | engine PR? |
|---|---|---|---|---|---|
| 1, Chain-of-Note | `con-prose` | No. Oracle +0.3. S +5.0 (p = 0.11), mostly in the dev half; the held-out test half is 3 up, 2 down. Preference, the research's target, falls 8.3 on the oracle. | +54% reader output (266 against 173 tokens a question), no extra calls | drop | No. Re-test only on a larger S sample. |
| 1, Chain-of-Note | `con-json` | No; the JSON rendering is level or worse than prose everywhere. | as `con-prose` | drop | No |
| 2a, session dates | `date-annotate` | No. Overall −1.7; temporal −3.3 on the oracle and −10.0 on S. | none; harness-side | drop | No |
| 2b, date-sorted reading | `date-sort` | No. Overall +0.3; temporal 0.0 on the oracle and −15.0 on S. | none | drop | No |
| 3, rerank with adaptive k | `rerank-adaptive` | No. Oracle −1.7 (p = 0.39), S +1.7 (p = 0.77). | one extra Sonnet call a question (about 130 output tokens); envelopes cut to about a third | drop | No |
| 5, assistant turns | `asst-scoped` | Yes for its category: +65.0, p < 0.001. Fails the abstention bar: 3 more lost, against a bar of 2. Temporal −16.7 (p = 0.021). | store +49%; envelopes 24 KB against 14 KB a question | not kept as is | Not yet: the speaker-aware reader below first |
| 3 + 5 | `asst-rerank` | Keeps the +65.0. Fails abstention (3 lost); temporal −20.0 (p = 0.004) and multi-session −16.7 (p = 0.031) against B0. Against `asst-scoped` alone: 17 up, 19 down. | as levers 3 and 5 together | drop | No |

Session dates are a harness realism fix as well as a lever: the baseline shows the
2026 ingest date beside a question dated years earlier. Correcting it changes nothing
measurable, so the baseline's temporal figure is not depressed by the wrong date.

## The assistant-turns loss is not crowd-out

The earlier reading of lever 5 (2026-11-10) attributed its temporal loss to user
events crowded out of the top 25. Measured this session, that is not the main cause:

- On the oracle, a question's whole store is 9 to 12 memories at the median, 14 on
  the assistant-turns store.
- Of the 36 questions lever 5 lost against B0, 29 had every active memory of their
  scope in the envelope: counted in the store, by scope, against the envelope's
  length. The other 7 envelopes held fewer.
- So for most lost questions the reader had the user's facts and answered wrongly
  anyway. The hypothesis under test is that the assistant memories distract it: that
  it treats what the assistant said as facts about the user, and that abstention
  fails the same way. The reader's `CHECK` lines paraphrase rather than quote titles,
  so they cannot confirm which memory it relied on; the speaker-aware arm tests the
  hypothesis directly.
- Reranking cannot fix this. It removes memories, keeping 4.8 of 13.7 on average,
  and temporal and multi-session questions need several memories together.

**The candidate fix is a speaker-aware reader.** It would mark each memory as
user-stated or assistant-stated (the speaker is in the verbatim source,
`user:` or `assistant:`), and use assistant-stated memories only for questions about
what the assistant said. It is the next arm in the queue, pre-registered before it
runs.

## The engine's 25-result search cap

`engraphy/core/search.py:31`, `_MAX_LIMIT = 25`; each search leg also keeps its top 30
before fusion. A width-50 search returns the same 25 results. Measured: 178, 180, 179,
180, 60 and 60 questions per run match their saved width-25 envelope exactly, the rest
in order only.

- The pre-registered "retrieve 50, rerank down" therefore ran on the engine's 25.
  This makes no difference on the oracle, where each question's whole store fits in
  25, but it does on S, where a question's scope holds about 160 memories.
- Time-aware query expansion (lever 2c) inside a 25-result pool reduces to
  date-sort, already measured as level, so it was not run.
- Both need a width above 25. The queue opens a flagged engine pull request that
  raises the cap for benchmark retrieval only, default unchanged.

## Redaction

Every committed lever file passes `check_clean`. One reranked answer
(`lme-oracle-n30-a/rerank-adaptive`, a multi-session question) named the user after
the operator. It came from oracle memories ingested before the extractor's
anonymous-user instruction existed, and the reader-side instruction did not prevent
it in that one answer. The redaction scrubbed it to `[operator]`. It is the only one
in the 4,200 committed lever answers. Stores ingested from now on use the extractor
instruction as well.

## Spend

Weekly usage went from 72% to 93% for the whole session, under ceilings of 90% and
then 95%, with the gate checked before every arm:

| pass | weekly points |
|---|---|
| 180-question reader pass | about 0.75 |
| with the reranker | about 1 |
| 60-question S pass | about 0.25 |

## Queued after the 09:00 reset, gate-checked before every arm, HALT at 95%

Built, tested and pre-registered before this report was closed:

- **Speaker-aware reader.** Pre-registration section 7 (`298c41f`), harness
  `817d0d4`.
- **Search-width flag.** Draft engine pull request
  [EngraphyLabs/engraphy#39](https://github.com/EngraphyLabs/engraphy/pull/39),
  carried on the lever branch at `b93714a`. True width-50 envelopes are built for
  both S runs.
- **Multi-key indexing.** Harness `6b0cbc9`. Both S stores are cloned; the shipped
  search over each un-augmented clone returns the saved envelopes exactly, for 60 of
  60 questions per run.

The queue runs in this order; each stage starts with its small batch:

1. **Speaker-aware reader on the assistant-turns store.** This is the candidate fix
   for that category. Pre-registered first; small batch first; then oracle A and B
   against B0 and against `asst-scoped`.
2. **Flagged engine pull request** raising the search cap for benchmark retrieval.
   Then a true retrieve-50 rerank and time-aware query expansion on S.
3. **Multi-key indexing on S**, on cloned stores, with keys added beside the
   memories, never replacing them.

## Update, 2026-11-20: the speaker-aware reader (queue stage a)

Run 2026-11-20 09:05 to 09:37, after the weekly reset, harness `817d0d4`, pre-registered
in section 7 (`298c41f`). Small batch 30 of 30 parsed; 442 memories tagged. Weekly
usage 0% to 3% for the five passes.

| category | B0 | asst-scoped | asst-speaker | asst-speaker against B0: up / down, p |
|---|---|---|---|---|
| overall | 68.3 | 73.1 | 72.5 | 56 / 41, p = 0.16 |
| single-session-assistant | 23.3 | 88.3 | 86.7 | 38 / 0, p < 0.001 |
| temporal-reasoning | 85.0 | 68.3 | 68.3 | 4 / 14, **p = 0.031** |
| multi-session | 81.7 | 73.3 | 71.7 | 7 / 13, p = 0.26 |
| knowledge-update | 96.7 | 91.7 | 91.7 | 0 / 3, p = 0.25 |
| single-session-preference | 31.7 | 26.7 | 25.0 | 4 / 8, p = 0.39 |
| single-session-user | 91.7 | 90.0 | 91.7 | 3 / 3, p = 1.0 |
| abstention (20) | 95.0 | 80.0 | 85.0 | 1 / 3, p = 0.63 |

- **Against `asst-scoped`**, the same store read without the speaker tags, it changes
  nothing: 22 up, 24 down, every category within 1.7 points.
- **Keep rule.** It keeps the single-session-assistant gain, and abstention is now
  exactly at the bar: 2 more lost than B0, net. But temporal reasoning loses
  significantly against B0, so section 7's condition fails. **Drop.** It is not the
  fix for the assistant-turns category.
- **The hypothesis is not supported.** Telling the reader who said each memory, and
  to use the assistant's memories only for questions about the assistant, leaves the
  temporal and multi-session losses exactly where they were. Mistaking assistant
  statements for user facts does not explain them.
- **Next to test.** The remaining explanation consistent with the data is the larger
  envelope itself: the assistant store gives temporal and multi-session questions 18
  to 22 memories against the baseline's 12 to 16. More near-relevant text alone could
  cost the reader dates and counts. The direct test is the assistant-turns store
  restricted, for each question, to the memories the baseline store would give, plus
  only the assistant memories. That arm is not built.
- **`b0-speaker`** (the directive on the shipped store) costs nothing measurable:
  overall −1.4 (17 up, 22 down, p = 0.52), and reader output is unchanged (161
  against 164 tokens a question).
- **Engine PR? No.**

## Update, 2026-11-20: retrieval at width 50 (queue stage b)

Run 2026-11-20 09:40 to 10:07, harness `23aacd1` with the opt-in search width of draft
pull request EngraphyLabs/engraphy#39, pre-registered in section 8 (`aae8562`).
LongMemEval-S, 120 paired reads against B0. Small batches 18 of 18 parsed. Weekly
usage went from 4% to 7%.

| category | B0 | wide50 | rerank50 | time-expand50 |
|---|---|---|---|---|
| overall | 63.3 | −3.3 (3 / 7, p = 0.34) | 0.0 (5 / 5, p = 1.0) | +1.7 (7 / 5, p = 0.77) |
| knowledge-update | 80.0 | −5.0 | +10.0 | +10.0 |
| multi-session | 65.0 | −5.0 | −5.0 | −10.0 |
| single-session-assistant | 15.0 | 0.0 | 0.0 | 0.0 |
| single-session-preference | 35.0 | −5.0 | +5.0 | +15.0 |
| single-session-user | 100.0 | 0.0 | −5.0 | 0.0 |
| temporal-reasoning | 85.0 | −5.0 | −5.0 | −5.0 |
| abstention (8) | 100.0 | 0.0 | −12.5 | 0.0 |

No category delta is significant; the largest is 4 up, 1 down.

- **Width alone** (`wide50`, the reader sees 48 to 50 memories) is level or worse,
  with twice the context: 51.5 KB a question against 25.7 KB.
- **Rerank over 50** (`rerank50`) keeps 5.3 of 49.6 memories on average and lands
  exactly on the baseline: 5 up, 5 down.
- **Time-aware query expansion** (`time-expand50`) finds a time range for only 23 of
  the 120 questions. Where it finds one, about 27 of the 50 memories fall in range.
  The arm stays inside noise.
- **Verdict:** drop all three. Reranking and query expansion have now been measured
  over both the engine's 25 and a true 50, and neither moves the figure.
- **Engine PR?** Draft #39 is still needed for any retrieval experiment wider than 25.
  None of these levers justifies taking it out of draft for its own sake.
- **Path redaction.** The lever redaction now cuts every recorded path to start at the
  harness's `runs` directory. Earlier local commits of `results/levers` (from
  `329e6da` to `fedc091`, none pushed) recorded absolute paths that include the
  operator's user folder; the current tree has none.

## Update, 2026-11-20: multi-key indexing on S (queue stage c)

Run 2026-11-20 10:10 to 13:43, harness `23aacd1`, pre-registered in section 8
(`aae8562`). Primary categories: multi-session and temporal reasoning. LongMemEval-S,
120 paired reads against B0. Weekly usage went from 7% to 10%, almost all of it the
key model.

- **Augmentation.** Claude Sonnet 5 at low effort wrote keys for 9,604 of 9,624
  memories in store A and 9,703 of 9,723 in store B, in 20-memory calls (482 and 487,
  plus retries). 20 memories per store stayed without keys after three passes, a share
  of 0.21%, under the pre-registered 2% limit. Summaries:
  `results/levers/lme-s-pt10-{a,b}/_checks/multikey-augment.json`. The keys
  themselves stay local, as they quote dataset text.
- **Retrieval moved little.** Each question's 25 results share 92% to 93% of their
  memories with the saved envelope (at least 80% for every question). The share of
  answer sessions reached is 0.90 in both, with 6.7 evidence memories a question in
  both (`scripts/lever_evidence_recall.py`).

| category | B0 | multikey | up / down | p |
|---|---|---|---|---|
| overall | 63.3 | 55.8 (−7.5) | 3 / 12 | 0.035 |
| knowledge-update | 80.0 | 80.0 | 2 / 2 | 1.0 |
| multi-session | 65.0 | 50.0 (−15.0) | 0 / 3 | 0.25 |
| single-session-assistant | 15.0 | 15.0 | 0 / 0 | 1.0 |
| single-session-preference | 35.0 | 15.0 (−20.0) | 1 / 5 | 0.22 |
| single-session-user | 100.0 | 100.0 | 0 / 0 | 1.0 |
| temporal-reasoning | 85.0 | 75.0 (−10.0) | 0 / 2 | 0.50 |
| abstention (8) | 100.0 | 87.5 | 0 / 1 | 1.0 |

- **Verdict: drop.** The overall is lower against B0 (p = 0.035) and both primary
  categories are lower. Against the repeat read B0' the overall is −5.0 (6 up, 12
  down, p = 0.24), so part of the drop is reader noise. Either way the arm does not
  lift, and the keys did not bring more evidence into the envelope.
- **Why it does not help here.** The shipped search already reaches 90% of the answer
  sessions on S at width 25. Extra keys change about two of the 25 memories a question
  and leave that recall where it was.
- **Engine PR? No.** The clones (`<space>-mk`) stay in the bench database for
  re-reads.

## Close of the queue

All three post-reset stages ran to completion under the 60% weekly ceiling, ending at
10% weekly usage. No lever from the competitor research clears the pre-registered keep
rule on our fixed-judge evaluation, and none is recommended as an engine pull request.
The next arm worth building is the envelope-size control for the assistant-turns
extractor, described under stage (a).

## Update, 2026-11-26: the envelope-size control for the assistant-turns extractor

Run 2026-11-26 21:43 to 22:03, harness `e7cb703` (`bench.control_envelopes`),
pre-registered in section 9 (`8a06f1b`, corrections `84e9789` and the note after it).
Oracle runs A and B, 360 paired reads. Weekly usage went from 17% to 19%.

Arm `b0-plus-asst`: each question's B0 envelope plus only the assistant-turns store's
memories drawn wholly from assistant turns, ordered by score and cut to 25. Its
envelopes are as large as `asst-scoped`'s for temporal reasoning and multi-session
(medians 16.5 to 22 memories against 12 to 16 for B0); the user memories are the
baseline's own.

| category | B0 | asst-scoped | b0-plus-asst | control against B0 | control against asst-scoped |
|---|---|---|---|---|---|
| overall | 68.3 | 73.1 | 70.8 | 37 / 28, p = 0.32 | 34 / 42, p = 0.42 |
| temporal-reasoning | 85.0 | 68.3 | 81.7 | 1 / 3, p = 0.63 | 11 / 3, p = 0.057 |
| multi-session | 81.7 | 73.3 | 78.3 | 6 / 8, p = 0.79 | 8 / 5, p = 0.58 |
| single-session-assistant | 23.3 | 88.3 | 55.0 | 19 / 0, p < 0.001 | 0 / 20, p < 0.001 |
| knowledge-update | 96.7 | 91.7 | 93.3 | 1 / 3 | 3 / 2 |
| single-session-preference | 31.7 | 26.7 | 21.7 | 6 / 12, p = 0.24 | 7 / 10 |
| single-session-user | 91.7 | 90.0 | 95.0 | 4 / 2 | 5 / 2 |
| abstention (20) | 95.0 | 80.0 | 85.0 | 0 / 2 | 1 / 0 |

On the 344 questions where the cut to 25 displaced no baseline memory, temporal
reasoning is 85.7 (B0), 69.6 (`asst-scoped`) and 83.9 (control): the control is 1 up,
2 down against B0 and 10 up, 2 down against `asst-scoped` (p = 0.039).

- **Reading, against the rule fixed in section 9.** Size alone does not explain the
  loss: with an envelope as large as the assistant-turns arm's, temporal reasoning
  stays within noise of B0 (−3.3 on all questions, −1.8 on the exact subset). The
  "not the cause" condition holds on the exact subset (p = 0.039) and falls just short
  on all 360 (p = 0.057), so by the letter of the rule the full-sample result is
  inconclusive. Both point the same way: the temporal loss comes with the assistant-
  turns extractor's own versions of the user memories, not with the added assistant
  statements.
- **The category gain is split.** The added assistant-only memories recover about half
  of the assistant-turns gain (+31.7 against +65.0). The rest comes from memories the
  wider extractor draws from both speakers' turns.
- **What follows.** The fix to test is at the extractor, not the reader or the
  envelope: keep the shipped extractor's user memories and add the assistant
  statements beside them, as this control does at read time. The control itself is
  that design measured offline: +2.5 overall (p = 0.32), assistant +31.7
  (p < 0.001), and abstention 2 lost, exactly at the bar. It does not clear the keep
  rule's overall significance test.
- **Engine PR? No.** A dual-pass ingest (shipped extractor plus an assistant-only
  pass) is the candidate to build and measure next.
