# Memory nodes staged for Engraphy, 2026-11-13

The Engraphy MCP server was not connected in this session, so these are staged here
for scope `proj-engraphy`. One node per heading. Where a heading says "update", apply
it with `mcp__engraphy__update` to the node staged in
PENDING-MEMORY-2026-11-10-oracle-fixes.md, not as a new node.

## Engraphy: LoCoMo figures hold with the judge isolated; LongMemEval oracle figures do not

Judge-only re-grade of the published answers, 2026-11-12, judge with no user or project
settings (ENGRAPHY_BENCH_CLI_ISOLATE_SETTINGS=1). LoCoMo settle-a/b: like-for-like 91.4
(2103/2302), defensible 90.1, floor 81.8, strict 75.6; flips symmetric at judge-noise
size. The launch figures stand. LongMemEval oracle n30-a/b: Engraphy reader 73.3 -> 68.9
(9 up / 25 down, p = 0.009), official template 82.2 -> 72.5 (3 up / 38 down, p < 0.0001),
mostly preference (81.7 -> 41.7). Temporal reasoning 90.0 -> 81.7. Replacement lines for
WEBSITE-FIGURES.md are proposed in engraphy-benchmarks
analysis/2026-11-13-consolidated-benchmark-report.md, not applied.

## Engraphy: BEAM-100K full figure is 53.2%, with a decline-rendering convention

2026-11-12/13, harness engraphy-bench-beam bef83ba, two runs of 20 conversations, settings
withheld, anonymous-user instruction on, rubric judge Claude Sonnet 5. Unweighted mean
of ten categories 53.1 and 53.3. A bare INSUFFICIENT is graded as one fixed decline
sentence in every category (the owner's call of 2026-11-12); without it abstention is
about 5% and the mean about 47. Weakest: summarization and event_ordering 29.2. About
10 weekly points per run.

## Engraphy: LongMemEval-S sample is 60.8% on 60 questions; a full run costs ~160 weekly points

2026-11-13, Mem0 sampler per_type=10 seed 42, two runs, harness engraphy-bench-lme
1cb8fd5, settings withheld, anonymous-user instruction on: 37/60 and 36/60, 95% [52, 69].
Weak types: single-session-assistant 15, preference 35, multi-session 55 (abstention counted inside its type). Measured
1,306 extractor output tokens per session and 18 to 20 weekly points per 60 questions:
a full 500-question run is about 160 weekly points (more than a week at the 95%
ceiling) or about $670 through the Batch API.

## Update: the Claude CLI carries the account email into every call; it blocks BEAM

Correction of 2026-11-13: resolved for benchmark runs. bench/prompts/anonymous-user.md
(sha256 6cf597bd8e6c0781), opt-in ENGRAPHY_BENCH_ANONYMOUS_USER=1, appended to the
extractor and reader system prompts and recorded in each manifest (BEAM harness 6b34d9d,
LongMemEval harness 1cb8fd5). With it, 0 occurrences of the operator's identity across
full BEAM-100K and LongMemEval-S runs, against 269 of 342 BEAM memories before. Shipped
prompts are unchanged. The operator's name remains in early public git history of
EngraphyLabs/engraphy-benchmarks; rewriting it is the owner's decision.

## Update: the benchmark spend gate governs on the weekly window, ceiling 80%

Correction of 2026-11-12: the owner raised weekly_ceiling to 95 in
~/.usage-watchdog/config.json; HALT at 95% weekly or when the gate is unreachable.
Measured costs: about 7 weekly points per 6,000 judge calls, 0.3 points per
LongMemEval-S question, 0.5 points per BEAM-100K conversation.
