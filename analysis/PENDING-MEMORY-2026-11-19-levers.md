# Memory nodes staged for Engraphy, 2026-11-19

The Engraphy MCP server was not connected in this session, so these are staged
here for scope `proj-engraphy`. One node per heading.

## Engraphy: no competitor-research lever cleared the keep rule on our fixed-judge eval

2026-11-19, pre-registered (engraphy-benchmarks e3b72b3), LongMemEval oracle (360
paired reads) and S (120), shipped reader as baseline read twice, isolated official
judge, anonymous-user instruction on. Results:
- Chain-of-Note (prose and JSON), session-date annotation, date-sorted reading and
  rerank with adaptive k: all level with the baseline, inside judge noise.
- Assistant-turns extractor: single-session-assistant 23 -> 88 (p < 0.001), but it
  loses 3 abstention questions (bar 2) and temporal reasoning -16.7 (p = 0.021).
- Rerank on top of assistant turns: temporal -20 (p = 0.004) and multi-session -16.7
  (p = 0.031).

Nothing was productionised and no engine default changed. Report: engraphy-benchmarks
analysis/2026-11-19-lever-ab-consolidated-report.md (3c8e534).

## Engraphy: the assistant-turns loss is not top-25 crowd-out; distraction is the hypothesis

Of the 36 oracle questions the assistant-turns extractor lost, 29 had every active
memory of their scope in front of the reader (oracle stores are 9 to 14 memories at the
median). The hypothesis, tested by the speaker-aware arm, is that the reader treats
what the assistant said as facts about the user. Reranking removes
evidence and makes it worse. The candidate fix is a speaker-aware reader: each memory
tagged said_by from its verbatim source, and assistant memories used only for "what
did you tell me" questions (harness 817d0d4, pre-registered 298c41f).

## Engraphy: search caps results at 25; ENGRAPHY_SEARCH_WIDTH is the opt-in to measure wider

engraphy/core/search.py has `_MAX_LIMIT = 25` and `_LEG_CAP = 30`, so any width above 25
returns the same 25 results. Draft PR EngraphyLabs/engraphy#39 adds
ENGRAPHY_SEARCH_WIDTH: off by default, measurement only. It blocks nothing on the
oracle, where stores fit in 25, but it is needed on LongMemEval-S (about 160 memories
per question).

## Engraphy: Docker Desktop backend crash from a stale dockerInference socket

When Docker Desktop's backend crashes at start with "remove ...\Docker\run\dockerInference:
The file cannot be accessed by the system", the stale AF_UNIX reparse points cannot
be deleted (del and fsutil both fail). The fix is to quit Docker Desktop, rename
%LOCALAPPDATA%\Docker\run aside, and relaunch. It was applied 2026-07-21, 2026-08-21
and 2026-11-19. Never use "Reset to factory defaults": it deletes the bench
database volumes.

## Engraphy: post-reset lever queue (2026-11-20): speaker-aware, width 50 and multi-key all dropped

Scope proj-engraphy. Corrects the speaker-aware note above: the arm ran on 2026-11-20
(harness 817d0d4) and did not support the hypothesis. It kept the assistant-turns gain
(+63.3 on the oracle) but temporal stayed −16.7 (p = 0.031), the same as without the
tags (22 up, 24 down against asst-scoped). The open explanation is envelope size; the
untested control is the baseline's memories plus only the assistant memories.
On LongMemEval-S with the PR #39 width at 50: width alone −3.3, rerank over 50 0.0,
time-aware expansion +1.7, none significant. Multi-key indexing (Sonnet keys in
extra_search on cloned stores, 99.8% keyed) scored −7.5 against B0 (p = 0.035; −5.0,
p = 0.24, against the repeat read), with answer-session recall unchanged at 0.90.
Report: engraphy-benchmarks analysis/2026-11-19-lever-ab-consolidated-report.md.

## Engraphy: the assistant-turns temporal loss is not envelope size (2026-11-26)

Scope proj-engraphy. The control arm b0-plus-asst (harness e7cb703: the shipped
store's envelope plus only the assistant-turns store's wholly-assistant memories, cut
to 25) has envelopes as large as asst-scoped but keeps temporal reasoning at 81.7
against B0 85.0 and asst-scoped 68.3 (control against asst-scoped 11 up, 3 down,
p = 0.057; p = 0.039 on the 344 questions the cut leaves exact). The temporal loss
travels with the assistant-turns extractor's own rewrites of user memories. The
assistant-only memories recover about half the category gain (+31.7 of +65.0). Next
candidate: a dual-pass ingest, shipped extractor plus an assistant-only pass.
