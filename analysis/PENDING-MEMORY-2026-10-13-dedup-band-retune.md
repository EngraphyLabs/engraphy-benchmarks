# Pending memory writes: the dedup band measurement

The Engraphy MCP tools were not loaded in the session of 2026-10-13, so this went
unrecorded. Write it to `proj-engraphy` when the tools are available, additively,
checking `outcome` and resolving `needs_confirmation` in the same turn.

## Node 1: the confirm band on conversational stores is topical neighbourhood, not near-duplicates

Measured 2026-10-13 from the LoCoMo settle runs (engraphy-benchmarks
`results/locomo/locomo-settle-a` and `-b`, engine `b9a3afc` and `a1b7e73`, profile
`onnx-fp32`, bands 0.95/0.80), pair level read from the settle store
(`engraphy-settle-pg`, `dedup_log`). Full write-up:
`analysis/2026-10-13-dedup-band-retune.md`.

The confirm band took 70.6% of 4,628 drafts (A `llm` 62.2%, A `llm_wide` 73.0%,
B `llm_wide` 73.3%; per conversation 53.4% to 85.7%). Confirm-band similarity has a
median of 0.852 and continues smoothly from direct inserts, whose median
nearest-neighbour score is 0.770. There is no valley between the two. Only 0.8% of
confirm pairs share half their claim words, and all of those sit at 0.87 or above.
Only 43 writes reached t_high, and 37 of them were merge-linked as novel.

Every LoCoMo run used `confirm_policy: always_distinct`, so the 100% distinct
resolutions are the policy and carry no evidence about the pairs.

Proposed: t_high stays 0.95; t_low 0.86 for conversational spaces on `onnx-fp32`,
as a per-space `dedup.t_low` config row. That cuts confirm traffic to 29.3% with no
high-overlap pair moving. The code-default route was rejected for now:
`dedup_cases.yaml` pins `pending` on fixtures at 0.8242 and 0.8586, which would flip,
and the fp32 t_low window would shrink to 0.002. A 300-pair stratified judged sample
(150 in [0.80, 0.86), 100 in [0.86, 0.89), 50 control in [0.89, 0.95)) is sized and
not yet run; it gates any step to 0.88 or 0.89.

## Node 2: t_low 0.86 for conversational onnx-fp32 spaces is validated and documented (2026-11-26)

Scope proj-engraphy. Pre-registered (engraphy-benchmarks 29be17f) and met on every
condition (results 67e8bc7, tool bench.dedup_replay on engraphy branch
bench/dedup-replay 5007a1b): a paired replay of the three LoCoMo settle stores (6,612
writes, stored embeddings, original order) reproduces the logged confirm-band counts
within 0.4% at 0.80 and gives 23.9% to 33.1% at 0.86 (confirm round trips 4,747 to
2,035). The bench adjudicator found 0 duplicates in 150 judged pairs in [0.80, 0.86),
0 in 100 in [0.86, 0.89), and 3 of 50 in the [0.89, 0.95) control. Search results
differ only in equal-score ties (15 of 5,944 questions; 8 against 9 correct).
Shipped as operator docs in EngraphyLabs/engraphy PR #46 (per-space config, code
default 0.80 unchanged). The [0.86, 0.89) result is evidence toward a later 0.88
step, which needs its own replay.
