# Consolidated benchmark report, 2026-11-13

One report for the queue the owner set on 2026-11-12: two measurement fixes, a
judge-only re-grade of the published LoCoMo and LongMemEval figures, full BEAM-100K,
and a LongMemEval-S sample with a full-run projection. Engine tree `aa7daa2`
throughout; `git diff aa7daa2 -- engraphy/` is empty in every harness used. Shipped
defaults (`llm_wide` extractor, `grounded` reader) and shipped prompts are unchanged.
Every batch was gated by `ops/usage-watchdog/spend_gate.py` at a 95% weekly ceiling.

## Verdicts

| benchmark | verdict | figure to quote |
|---|---|---|
| LoCoMo | **keep** | 91.4% like-for-like, 90.0% defensible, 81.2% floor, 75.4% strict: all hold with the judge isolated |
| LongMemEval oracle | **replace the figures** | 68.9% with Engraphy's own reader, 72.5% with the official template |
| BEAM-100K | **keep, with the convention stated** | 53.2%, unweighted mean of the ten categories, two runs |
| LongMemEval-S | **caveat: a sample, not a full-S figure** | 60.8% on a 60-question stratified sample, two runs |

## 1. What was fixed before measuring

| fix | where | effect, verified |
|---|---|---|
| Anonymous-user instruction appended to the extractor and reader system prompts, opt-in `ENGRAPHY_BENCH_ANONYMOUS_USER=1`, recorded in every run manifest with its hash (`bench/prompts/anonymous-user.md`, sha256 `6cf597bd8e6c0781...`) | BEAM harness `6b34d9d`, LongMemEval harness `1cb8fd5` | The CLI carries the signed-in account into every call. Without the instruction, 269 of 342 BEAM memories named the anonymous user after the account. With it: 0 occurrences of the operator's name or email in any store, envelope, answer or judge reply across all BEAM and LongMemEval-S runs below |
| Decline rendering: a bare `INSUFFICIENT` is graded as one fixed sentence, "I don't have any information about that in our previous conversations.", in every category, never conditioned on the gold label; rows keep `answer_raw` | BEAM harness `bef83ba`, flag `--render-decline` | Correct abstention declines now score (51 of 52 rendered abstention declines scored 1.0 over the two full runs). Rendered declines outside abstention scored 0 under the rubric judge, so the rendering lifts no other category |
| Judge isolation (`--setting-sources ""`) ported to the LoCoMo checkout, and a judge-only strict re-grade tool | settle harness `416a2a9`, `f56c7c2` (`bench.strict_regrade`) | The manifest records `cli_settings_isolated: true` |
| Redaction: judge replies dropped (they quote BEAM's rubric), a BEAM redaction script, the operator scrub matches after a JSON escape, dataset text the system's own answer happens to quote is masked | this repository `54153eb`, `3f9be17` | Every committed directory passes `check_clean` with 0 operator occurrences |

The LongMemEval-S harness fixes from the earlier small batch (`23c68bb`, `4a6ae6b`,
`391af84`) are in force for every S run here.

## 2. The published figures, re-graded with the judge given only its own prompt

Judge calls only: the runs' own saved answers, unchanged, graded again by the same
judge with no user or project settings in its context.

### LoCoMo (runs `locomo-settle-a`, `-b`)

| figure | quoted | isolated re-grade | per run |
|---|---|---|---|
| like-for-like, raw | 91.4% (2,104/2,302) | 91.4% (2,103/2,302) | 90.9, 91.8 |
| defensible | 90.0% | 90.1% | |
| floor | 81.2% | 81.8% | |
| strict convention | 75.4% (1,736/2,302) | 75.6% (1,740/2,302) | 75.2, 76.0 |

Flips are symmetric and at the size of judge noise: like-for-like 6 up and 7 down
(p = 1; the same-condition noise control moved 2 up and 3 down), strict 11 up and 7
down (p = 0.48). The launch figures are not soft. Results:
`results/locomo/locomo-settle-{a,b}/reference-isolated` and `strict-isolated`.

### LongMemEval oracle (runs `lme-oracle-n30-a`, `-b`, 360 questions)

| convention | quoted | isolated re-grade | flips |
|---|---|---|---|
| official judge, Engraphy's own reader | 73.3% (264/360) | **68.9%** (248/360), runs 70.0, 67.8, 95% [64, 73] | 9 up, 25 down, p = 0.009 |
| official judge, official answer template | 82.2% (296/360) | **72.5%** (261/360), runs 70.6, 74.4, 95% [68, 77] | 3 up, 38 down, p < 0.0001 |

By type, Engraphy's own reader: knowledge-update 94.6, single-session-user 91.1,
multi-session 85.4, temporal-reasoning 81.7, single-session-preference 30.0,
single-session-assistant 26.7, abstention 100. Under the official template, most of
the movement is preference (81.7 to 41.7): with the operator's settings in context
the judge credited personalised answers it does not credit on its own prompt. A
second isolated pass over run B gave the same total (134/180), so the corrected figure
is stable. Results: `official-rejudge-isolated`, `official-reader-rejudge-isolated`
and `-isolated-2` under `results/longmemeval/lme-oracle-n30-{a,b}`.

## 3. BEAM-100K, full, two runs

Harness `bef83ba`, 20 conversations and 400 questions per run, run in four gated
chunks; settings withheld, anonymous-user instruction on, decline rendering on,
BEAM's rubric judge on Claude Sonnet 5. Each category is the mean over conversations
of the per-conversation mean, as upstream's report_results.py computes it.

| category | run A | run B | mean |
|---|---|---|---|
| preference_following | 78.1 | 79.4 | 78.8 |
| information_extraction | 71.2 | 68.1 | 69.7 |
| abstention | 76.2 | 62.5 | 69.4 |
| temporal_reasoning | 56.2 | 63.7 | 60.0 |
| knowledge_update | 58.1 | 58.1 | 58.1 |
| contradiction_resolution | 47.2 | 47.5 | 47.3 |
| instruction_following | 42.5 | 51.2 | 46.9 |
| multi_session_reasoning | 39.7 | 46.5 | 43.1 |
| event_ordering | 31.8 | 26.7 | 29.2 |
| summarization | 29.6 | 28.8 | 29.2 |
| **unweighted mean** | **53.1** | **53.3** | **53.2** |

- **Convention.** Upstream reports the ten categories and no overall; the mean is the
  harness's summary. The abstention figure rests on the decline rendering: graded with
  the bare token, abstention is 6.2 and 5.0 and the mean 46.1 and 47.5. Quote 53.2%
  only with the rendering stated.
- **event_ordering** scores an empty ordering at its tau floor (about 0.21) under
  upstream's metric, with or without the rendering.
- **Store size.** Conversations 1 and 2 hold 324 and 323 memories in the two runs,
  342 without the anonymous-user instruction: about 5% fewer, within run-to-run spread.
- **Write errors.** 36 and 26 of about 4,950 drafts per run were refused by the
  store's closed attribute spec (under 1%).
- Results: `results/beam/`, with `PROVENANCE.md` and `aggregate-100k.json`.

## 4. LongMemEval-S, a stratified sample

Mem0's sampler at `per_type=10, seed=42`: 60 questions, 2,887 sessions, two runs;
settings withheld, anonymous-user instruction on, prompt budget 20,000 characters,
harness `1cb8fd5`. A `per_type=5` run (30 questions) went first as the cost pilot.

| type | run A | run B | mean |
|---|---|---|---|
| single-session-user | 8/8 | 8/8 | 100 |
| abstention | 4/4 | 4/4 | 100 |
| knowledge-update | 8/9 | 7/9 | 83.3 |
| temporal-reasoning | 8/10 | 7/10 | 75.0 |
| multi-session | 5/9 | 4/9 | 50.0 |
| single-session-preference | 3/10 | 4/10 | 35.0 |
| single-session-assistant | 1/10 | 2/10 | 15.0 |
| **official judge** | **37/60, 61.7%** | **36/60, 60.0%** | **60.8%, 73/120, 95% [52, 69]** |

The pilot scored 17/30 (56.7%). The two runs disagree on 9 of 60 questions. The weak
types are the oracle failure classes measured on 2026-11-10: facts the assistant
stated are not kept by `llm_wide`, and preference questions want a personalised
answer the grounded reader does not give. The pre-registered extraction lever (a),
which lifted single-session-assistant from 25.0 to 87.5 on oracle, is the obvious
next experiment on S once its abstention cost is fixed.

**Ingest, measured.** 1,306 extractor output tokens per session (3.78M and 3.76M per
run), 185 windows split, 0 refused, 0 failed. About 2 h 45 min per run.

### What a full S run costs

| | one run (500 questions, 23,854 sessions) | two runs |
|---|---|---|
| extractor output, measured 1,306 tokens per session | about 31M tokens | about 62M |
| extractor input, estimated (the CLI does not report it) | about 110M tokens | about 220M |
| per-token route, Opus 4.8 at $5 / $25 per million | about $1,330 | about $2,700 |
| the Batch API at half price | about $670 | about $1,350 |
| subscription, measured 18 and 20 weekly points per 60 questions | about 160 weekly points (140 to 175) | about 320 |
| wall-clock at the same concurrency | about 23 h | about 46 h |

A full S run is more than one week of the subscription at the 95% ceiling. Two runs
take about four weeks of the whole allowance, or about $1,350 through the Batch API.

## 5. Proposed replacement lines for WEBSITE-FIGURES.md

Not edited; for the owner to apply.

- **LongMemEval oracle table**, Engraphy's own reader:
  "**68.9%**, 248/360, 95% [64, 73] | 70.0, 67.8"
- **LongMemEval oracle table**, official template:
  "**72.5%**, 261/360, 95% [68, 77] | 70.6, 74.4"
- **LongMemEval oracle, quotable**: "On LongMemEval's oracle setting, 68.9% with
  Engraphy's own reader and 72.5% with the official answer template, mean of two runs,
  graded by the official judge prompts."
- **Per-type line**: "90% or more on LongMemEval's knowledge-update and
  single-session-user questions" (94.6 and 91.1). Temporal reasoning is 81.7.
- **Against the paper's oracle baseline**: "gpt-4o reading the raw evidence sessions
  at 87.0%, Engraphy is behind under both conventions: 68.9% (64 to 73) and 72.5%
  (68 to 77)."
- **Source runs line** for the oracle section: add "graded with the judge given only
  its own prompt: `official-rejudge-isolated` and `official-reader-rejudge-isolated`".
- **"Engraphy has no LongMemEval-S figure"** becomes: "On a 60-question stratified
  sample of LongMemEval-S (Mem0's sampler, per_type=10, seed 42), 60.8%, mean of two
  runs, 95% [52, 69]. A sample, not the full 500-question set." The do-not-say list
  still applies: no comparison with a vendor's full-S figure.
- **BEAM-100K, new**: "53.2% on BEAM-100K, the unweighted mean of BEAM's ten
  categories, two runs, rubric judge on Claude Sonnet 5. A bare decline is graded as a
  fixed decline sentence." Caveat line: "Upstream reports the ten categories without
  an overall."
- **LoCoMo**: no figure changes. Add to the method line: "Re-graded on 2026-11-12
  with the judge given only its own prompt: 91.4%, 90.1%, 81.8% and 75.6%."

## 6. For the owner

- **The operator's name remains in public git history.** Earlier commits of
  `EngraphyLabs/engraphy-benchmarks`, before `5c20e76`, carry the operator's first
  name in four committed official-reader files. The current tree is clean. Rewriting
  history is the owner's decision; nothing here rewrites it.
- **Not yet pushed.** On `analysis/benchmark-expansion`, origin has `54153eb`; the
  commits after it (`3c2b5da` onward) are local.
- The `per_type=1` S sample of 2026-11-10 ran without the anonymous-user instruction;
  its committed copy is scrubbed.
- Usage: weekly window at 52% after the queue (reset 2026-11-13 01:00 UTC; the
  previous window took the re-grades and BEAM).

## Commits

| repository | commit | what |
|---|---|---|
| engraphy-bench-settle | `416a2a9`, `f56c7c2` | judge isolation; strict re-grade tool |
| engraphy-bench-beam | `6b34d9d`, `bef83ba` | anonymous-user instruction; decline rendering |
| engraphy-bench-lme | `1cb8fd5` | anonymous-user instruction |
| engraphy-benchmarks | `54153eb` | LoCoMo like-for-like and LongMemEval oracle re-grades |
| engraphy-benchmarks | `3c2b5da` | LoCoMo strict re-grade |
| engraphy-benchmarks | `3f9be17` | BEAM-100K, two full runs |
| engraphy-benchmarks | `1ee2125` | LongMemEval-S pilot |
| engraphy-benchmarks | this commit | LongMemEval-S sample and this report |
