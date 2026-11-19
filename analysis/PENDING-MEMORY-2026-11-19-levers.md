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
