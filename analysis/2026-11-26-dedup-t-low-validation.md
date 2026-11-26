# Dedup t_low 0.86 for conversational spaces: validated

Date: 2026-11-26. Pre-registration: `analysis/2026-11-26-dedup-t-low-validation-preregistration.md`
(`29be17f`), committed before any replay write or model call. Proposal:
`analysis/2026-10-13-dedup-band-retune.md`. Tool: `bench.dedup_replay`, harness
`engraphy-bench-settle`, branch `bench/dedup-replay`. Data:
`results/dedup-t-low-20261126/`.

## Verdict

Every pre-registered condition holds. **t_low 0.86 ships as per-space guidance for
conversational spaces on `onnx-fp32`.** The code default (0.80) and the fixtures are
unchanged.

| condition | rule | measured | holds |
|---|---|---|---|
| replay fidelity | 0.80 replay within 1% of the source's logged confirm-band count | within 0.4% in all four arms | yes |
| confirm rate at 0.86 | within 3 points of the projection | 23.9 / 31.3 / 32.0 against 23.3 / 30.7 / 31.7 | yes |
| positive control | at least 3 of 50 pairs in [0.89, 0.95) judged duplicates | 3 of 50 | yes, at the bar |
| lost duplicates | at most 3 of 150 pairs in [0.80, 0.86) judged duplicates | 0 of 150 | yes |
| score | unchanged | 8 of 15 against 9 of 15 on the only questions whose results differ | yes |

## 1. Paired replay

Each settle space was copied without its nodes into `-r80` and `-r86`, with the
threshold set through the per-space `dedup.t_low` config row. Every source node was then
written again in its original order through the harness's own write path with
`AlwaysDistinct`, reusing its stored embedding (`replays.json`).

| store, arm | writes | confirm band, source log | at 0.80 (replay) | at 0.86 (replay) | 0.86 projected (2026-10-13) |
|---|---:|---:|---:|---:|---:|
| A, `llm` | 1,090 | 681 | 684 (62.8%) | 260 (23.9%) | 23.3% |
| A, `llm_wide` | 1,741 | 1,279 | 1,280 (73.5%) | 544 (31.3%) | 30.7% |
| B, `llm_wide` | 1,778 | 1,307 | 1,308 (73.6%) | 569 (32.0%) | 31.7% |
| C, `llm_wide` | 2,003 | 1,480 | 1,475 (73.6%) | 662 (33.1%) | not projected |

- The replay reproduces the source to within five writes per arm. The 13 drafts that
  merge absorbed left no node and are not replayed; rates here use the replayed writes
  as the denominator.
- Three writes (two in A, one in C) fail the engine's attribute validation on rewrite,
  in both arms alike, so both arms lack the same three nodes.
- Across all 6,612 writes, 0.86 removes 57% of confirm round trips: 4,747 at 0.80
  against 2,035 at 0.86.

## 2. Search results

Every LoCoMo question of each run was searched at k 25 over both replayed spaces
(`search-compare.json`): 5,944 searches in each arm, none empty.

- 15 questions differed on the first pass, 11 of them only in order. On a second pass
  over store B one of its five no longer differed, so these are ties between memories
  with equal fused scores, which the database orders arbitrarily, and not an effect of
  the threshold. Read-time near-duplicate collapse acts only on pairs at 0.95 or above,
  which no edge in the [0.80, 0.86) band touches.
- As pre-registered, the 15 were read and judged in both arms with the run's reader and
  judge (`differing-questions-read.json`): 8 correct at 0.80 and 9 at 0.86, one flip on
  a question whose results were only reordered. The score is unchanged.

## 3. Judged sample

300 confirm-band pairs from settle A and B, drawn uniformly within strata with seed
20261126, each resolved by the harness's own adjudicator (`LLMAdjudicate`,
`bench/prompts/adjudicate.md`, Claude Opus 4.8, high effort, settings isolated): the
incoming memory against the candidate it was banded on (`judged-pairs.jsonl`, reasons
withheld because they quote LoCoMo).

| stratum | pairs | judged duplicate (`merge`) | bound if the true rate were higher (95%) |
|---|---:|---:|---|
| [0.80, 0.86) | 150 | 0 | at most 2.0% |
| [0.86, 0.89) | 100 | 0 | at most 3.0% |
| [0.89, 0.95) | 50 | 3 (6%) | positive control |

- The three control duplicates are paraphrases of one fact (similarities 0.891, 0.922
  and 0.930), the case the adjudication prompt defines as a merge. The judge does find
  duplicates where the October proxies put them.
- The control sits exactly at its pre-registered bar of 3. The adjudication prompt
  resolves close calls as distinct by design, so the control measures a conservative
  judge; that is the judge an agent following the shipped prompt would be.
- Zero duplicates in [0.86, 0.89) is evidence toward the later step to 0.88 or 0.89
  that the October note named. It is not a ship gate here, and that step needs its
  own replay.

## 4. What ships

Operator documentation in the engine (`EngraphyLabs/engraphy`): set
`engraphy-admin config set --space <space> --key dedup.t_low --value 0.86` on
conversational spaces running `onnx-fp32`. No code default, fixture or pack changes.
The value is measured on `onnx-fp32` over conversational LoCoMo stores and does not
transfer to `onnx-int8`, `micro`, or stores of short technical notes.

Spend: weekly usage 19% to 24% across the replay, comparisons, judged sample and reads.
