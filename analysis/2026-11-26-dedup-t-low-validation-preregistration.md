# Validating dedup t_low 0.86: pre-registration

Date: 2026-11-26. Written before any replay write or model call. Follows
`analysis/2026-10-13-dedup-band-retune.md`, which proposed t_high 0.95 (unchanged) and
t_low 0.86 for conversational spaces on `onnx-fp32`, as a per-space config row, not a
code default.

That note makes two claims, and each needs its own evidence:

1. **0.86 cuts the confirm-band rate** from 70.6% to about 29.3%. Projected from the
   logged similarities, not observed.
2. **No real duplicate is lost.** Under `always_distinct` both thresholds write the
   same nodes, so a replay cannot see a missed merge. Only judged pairs can.

Source store: the LoCoMo settle store (`engraphy-settle-pg`, database `engraphy_bench`),
spaces `bench-locomo-settle-{a,b,c}-conversational`. A `pg_dump` was taken on
2026-11-26 to a local path outside git, because the store quotes LoCoMo text. The
source spaces are only read.

## 1. Paired replay at 0.80 and 0.86

Tool: `bench.dedup_replay` (harness `engraphy-bench-settle`, branch
`bench/dedup-replay`).

- **Setup.** Each source space is cloned without its nodes (space row, config, node
  types, edge types and rules, principals, scopes, grants) into `<space>-r80` and
  `<space>-r86`. The threshold is set with the same per-space config row the engine
  documents (`dedup.t_low`), so the replay tests the exact setting that would ship.
- **Writes.** Every source node is written again in its original order (`created_at`,
  then id), through the harness's own `_write_draft` with `AlwaysDistinct`. Each write
  reuses the node's stored embedding, so the two arms see identical vectors.
- **Fidelity gate.** The 0.80 replay must reproduce the source's logged confirm-band
  count per space to within 1%. If it fails, the 0.86 figure is not reported as a
  measurement. Two known gaps:
  - the 13 drafts that were absorbed by merge left no node, so they are not replayed;
  - supersede writes are replayed as plain writes.
- **Endpoint.** The confirm-band rate per space at 0.86, against the note's
  projections: A `llm` 23.3%, A `llm_wide` 30.7%, B `llm_wide` 31.7%. Settle C was not
  in the note; it is reported as a further replication.

## 2. Score effect

Search results are compared, not assumed. Every LoCoMo question of each run is
searched at k 25 over the `-r80` and `-r86` spaces.

- If every question's result list is identical in node content and order, the reader
  sees the same input in both arms, and the score delta is zero by construction. No
  reader pass is run.
- Otherwise, only the questions whose results differ are read and judged in both arms,
  with the run's shipped reader and judge.

## 3. Judged sample: are duplicates lost below 0.86?

The sample is the one sized in the 2026-10-13 note: confirm-band pairs from settle A
and B (the 3,202 that join back to their incoming node, through the appendix query
of that note), drawn uniformly within each stratum with seed 20261126.

| stratum | pairs | role |
|---|---:|---|
| [0.80, 0.86) | 150 | decides t_low 0.86 |
| [0.86, 0.89) | 100 | informs a later step to 0.88 or 0.89; not a ship gate now |
| [0.89, 0.95) | 50 | positive control |

- **Judge.** The harness's own adjudicator, `LLMAdjudicate` with `bench/prompts/adjudicate.md`
  on its configured model (`claude-opus-4-8`, high effort), with settings isolated. One
  call per pair; the incoming memory against its banded candidate.
- **A duplicate** is a pair the adjudicator resolves `merge`.

## 4. Ship rule

0.86 ships as per-space guidance for conversational spaces on `onnx-fp32` only if all
of these hold:

- **Replay.** The 0.80 replay passes its fidelity gate, and the 0.86 confirm-band rate
  is within 3 points of the projection for each of A `llm`, A `llm_wide` and B
  `llm_wide`.
- **Positive control.** The judge resolves at least 3 of the 50 control pairs `merge`.
  Fewer means the judge is too strict to detect duplicates, and nothing ships on this
  evidence.
- **Lost duplicates.** At most 3 of the 150 pairs in [0.80, 0.86) are resolved `merge`,
  an observed rate of at most 2%.
- **Score.** The score is unchanged, by construction or by the paired read.

If any condition fails, the pull request is not opened and the result is reported as
measured.
