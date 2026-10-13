# Why the confirm band fires on most writes, and a proposed retune

Date: 2026-10-13. Measurement only: no ingest, no model call, no engine change.

Sources:

- Committed: `results/locomo/locomo-settle-a/` and `results/locomo/locomo-settle-b/`
  (`ingest.jsonl`, `manifest.json`). Engine SHAs `b9a3afc` (run A) and `a1b7e73` (run B),
  branch `bench/settle-20260930`. `REDACTIONS.md` for run B names `aa7daa2`; `dedup.py`,
  `jaccard.py` and `bench/core/ingest.py` are identical at `aa7daa2` and `a1b7e73`.
- Pair level: the settle runs' own Postgres store, still live in the local container
  `engraphy-settle-pg` (database `engraphy_bench`). It was read only, through
  `dedup_log` and `nodes`, and the query is in the appendix. The store reconciles exactly
  with the committed artifacts: it holds 1,960 `pending` rows for run A and 1,307 for
  run B, which equal the summed `needs_confirmation` in each `ingest.jsonl`.
- Engine code read from `engraphy-public` `main` (`bc3dfdf`) for file and line references.

The store is not committed, because extracted memories quote LoCoMo verbatim
(CC BY-NC 4.0; see `REDACTIONS.md`). For the same reason this note quotes no memory or turn
text. The container is the only copy of the pair-level data; see "Before the store goes"
below.

## Headline

| | value |
|---|---|
| Embedding profile | `onnx-fp32` (nomic-embed-text-v1.5), the default |
| Effective bands | t_high 0.95, t_low 0.80 (code defaults, no config rows) |
| Confirm-band rate, pooled | **70.6%** (3,267 of 4,628 drafts) |
| Confirm-band rate per arm | A `llm` 62.2%, A `llm_wide` 73.0%, B `llm_wide` 73.3% |
| Per-conversation range | 53.4% (conv-41, A `llm`) to 85.7% (conv-50, B `llm_wide`) |
| Confirm-band similarity | median 0.852, p10 0.812, p90 0.907 |
| Confirm pairs whose claims share half their words | **0.8%** (27 of 3,202) |
| Proposed | **t_high 0.95 (unchanged), t_low 0.86** for conversational spaces on `onnx-fp32`, as a per-space config row |
| Expected effect | confirm rate 70.6% to 29.3%; 58.5% of today's confirm writes insert directly; none of the 27 high-overlap pairs move |

The ~53% figure quoted for LoCoMo is the low end of the per-conversation range for the
narrower `llm` extractor. The shipped configuration (`llm_wide`) runs at 73%.

## 1. Where writes landed

From the committed `ingest.jsonl`, summed per arm:

| arm | drafts | inserted (< t_low) | confirm band | auto-merged (absorbed) | merge-linked (>= t_high, novel) | write errors |
|---|---:|---:|---:|---:|---:|---:|
| A `llm` | 1,095 | 392 (35.8%) | 681 (62.2%) | 0 | 21 | 5 |
| A `llm_wide` | 1,751 | 455 (26.0%) | 1,279 (73.0%) | 4 | 9 | 7 |
| B `llm_wide` | 1,782 | 464 (26.0%) | 1,307 (73.3%) | 2 | 7 | 2 |
| **total** | **4,628** | **1,311 (28.3%)** | **3,267 (70.6%)** | **6 (0.13%)** | **37 (0.8%)** | 14 |

The merge band is almost empty: 43 writes in total (0.9%) reached t_high. Of those, 37 were
Jaccard-novel against the canonical and were kept as their own linked nodes. Only 6 were
absorbed. Even the engine's own lexical check therefore judges most pairs above 0.95 to
carry distinct content.

### Similarity distribution of confirm-band writes

All 3,267 `pending` rows in `dedup_log`. The similarity is the maximum same-type
candidate cosine the write was banded on.

| similarity | writes | share | cumulative |
|---|---:|---:|---:|
| [0.80, 0.81) | 273 | 8.4% | 8.4% |
| [0.81, 0.82) | 282 | 8.6% | 17.0% |
| [0.82, 0.83) | 326 | 10.0% | 27.0% |
| [0.83, 0.84) | 327 | 10.0% | 37.0% |
| [0.84, 0.85) | 346 | 10.6% | 47.6% |
| [0.85, 0.86) | 356 | 10.9% | 58.5% |
| [0.86, 0.87) | 276 | 8.4% | 66.9% |
| [0.87, 0.88) | 241 | 7.4% | 74.3% |
| [0.88, 0.89) | 243 | 7.4% | 81.7% |
| [0.89, 0.90) | 167 | 5.1% | 86.8% |
| [0.90, 0.91) | 146 | 4.5% | 91.3% |
| [0.91, 0.92) | 122 | 3.7% | 95.0% |
| [0.92, 0.93) | 78 | 2.4% | 97.4% |
| [0.93, 0.94) | 48 | 1.5% | 98.9% |
| [0.94, 0.95) | 36 | 1.1% | 100.0% |

The `llm` and `llm_wide` arms have the same shape: medians 0.847 and 0.853.

The 1,225 direct inserts that had a candidate scored a median nearest-neighbour similarity
of **0.770**, with 62% of them in [0.75, 0.80). In this store, a write's nearest
same-type neighbour sits around 0.75 to 0.85 regardless of whether it repeats anything. The
confirm band is the upper half of that one smooth distribution, not a separate cluster of
near-duplicates. There is no valley between "unrelated" and "same fact" for a threshold to
sit in.

### Why the scale sits so high

The fp32 fixtures put unrelated pairs at 0.42 to 0.58 and same-topic, different-fact pairs
at 0.82 to 0.89. A LoCoMo store is one long conversation between two named speakers, so
every node shares the same names, register and life domain. The bench extractor also runs
with `retain_source_text: true`, which appends the cited turns verbatim to each node body,
and the embedded document is title plus body. Both plausibly lift every pairwise cosine in
the space. The direct effect of the shared source block is measurable but small: only 7.2%
of confirm-band pairs share any source line, rising to 33.5% in [0.92, 0.95). The broader
lift from register and speaker names is not separable without re-embedding, which this note
does not do.

## 2. Duplicates versus distinct facts in the confirm band

### The resolution record carries no signal

Every committed LoCoMo run, both settle runs included, used `confirm_policy:
always_distinct` (`manifest.json`, `arms`). `AlwaysDistinct` (`bench/core/ingest.py`)
answers every `needs_confirmation` with `distinct`, with no judgment. The adjudicator role
is configured in `role_models` but no arm invoked it. The fact that 3,267 of 3,267
resolutions went to insert is therefore the policy, not evidence about the pairs.

### Signals that do exist

Computed for the 3,202 confirm-band pairs whose resolution row joins back to the incoming
node. The other 65 (2.0%) re-banded on resolution against a newer, closer node, so the log
names a different candidate. Those 65 are included in every similarity figure above and
excluded here.

- **Claim overlap**: token Jaccard, using the engine's own tokenizer
  (`engraphy/core/jaccard.py`), between incoming and candidate over title plus body, with
  the verbatim source block removed.
- **Shared source**: the two bodies cite at least one identical source line.
- **Same session**: both nodes come from the same LoCoMo session.

| similarity | pairs | median claim overlap | claim overlap >= 0.5 | >= 0.8 | shared source | same session |
|---|---:|---:|---:|---:|---:|---:|
| [0.80, 0.83) | 862 | 0.152 | 0.0% | 0.0% | 1.7% | 20.6% |
| [0.83, 0.86) | 1,015 | 0.170 | 0.0% | 0.0% | 3.0% | 22.4% |
| [0.86, 0.89) | 737 | 0.193 | 0.3% | 0.0% | 6.8% | 24.0% |
| [0.89, 0.92) | 430 | 0.227 | 2.8% | 0.5% | 18.8% | 39.3% |
| [0.92, 0.95) | 158 | 0.268 | 8.2% | 1.3% | 33.5% | 46.8% |
| all | 3,202 | 0.18 | 0.8% (27) | 0.1% (4) | 7.2% | 25.8% |

Read these as proxies that rise with duplicate likelihood, not as duplicate labels. Every
duplicate-leaning signal is close to zero below 0.86 and concentrates in [0.89, 0.95).
Only 27 pairs share half their claim words, and all 27 sit at 0.86 or above, 25 of them at
0.89 or above.

The proxies have a known blind spot. A paraphrase duplicate ("X volunteers at a shelter"
against "X helps out at a homeless shelter") can sit at a claim overlap of 0.2 to 0.4, so
lexical overlap sets a floor, not a ceiling, on duplicates. Loosening the cut to 0.3 admits
223 pairs (7.0%). That 7% is a generous upper reading of the paraphrase-plus-restatement
share, and 181 of those 223 sit at 0.86 or above too.

**Estimate.** Between about 1% (lexical restatements) and about 7% (a generous paraphrase
allowance) of confirm-band writes are plausibly genuine duplicates. They are concentrated
in the top third of the band. In [0.80, 0.86), which holds 58.5% of confirm traffic, no
pair shares half its claim words, and the proxies put the duplicate rate near zero.

### Judged sample to make the estimate clean (sized, not run)

A clean false-confirm rate needs labels. The sample below is sized and has **not** been run.

| stratum | pairs available | sample | what it decides | bound if zero duplicates found (95%, rule of three) |
|---|---:|---:|---:|---|
| [0.80, 0.86) | 1,910 | 150 | whether t_low = 0.86 is safe | <= 2.0% |
| [0.86, 0.89) | 760 | 100 | whether a later step to 0.88 or 0.89 is safe | <= 3.0% |
| [0.89, 0.95) | 597 | 50 | positive control: the judge does find duplicates where the proxies say they are | n/a |
| **total** | 3,267 | **300** | | |

- **Definition for the judge.** A duplicate is the same claim about the same subject and
  occasion, restated or paraphrased, where `resolve_duplicate(merge)` would be correct.
  Same topic with a different event, date or detail is distinct.
- **Mechanics.** Draw uniformly within each stratum with a fixed seed. Read the pair texts
  from the store with the appendix query. Judge each pair with one call using the existing
  `LLMAdjudicate` prompt in `bench/core/ingest.py`, or by hand. That is 300 short calls with
  no ingest.
- **Positive control.** If the [0.89, 0.95) control comes back near zero, the judge is too
  strict and the other two strata do not count.

## 3. Proposed thresholds

Relevant profile: `onnx-fp32`, the profile both settle runs used and the shipped default
(`engraphy/core/embedding.py`, `DEFAULT_PROFILE`). It takes `_DEFAULT_BANDS = (0.95, 0.80)`
because it has no `_PROFILE_BANDS` entry.

**t_high: keep 0.95.** Nothing here argues for moving it. Only 0.9% of writes reach it,
and 37 of the 43 that did are kept as linked nodes anyway. Lowering it would pull more
near-verbatim negations into auto-merge, which the dupstream contradiction finding
(design/02, MERGED_INSTRUCTION in `dedup.py`) already shows score above 0.95.

**t_low: 0.86 for conversational spaces on `onnx-fp32`.** Effect, measured on the 3,267
confirm-band writes:

| t_low | confirm rate of all drafts | A `llm` | A `llm_wide` | B `llm_wide` | share of today's confirm writes that insert directly | pairs with claim overlap >= 0.5 that move | >= 0.3 that move |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.80 (today) | 70.6% | 62.2% | 73.0% | 73.3% | 0% | 0 / 27 | 0 / 223 |
| 0.84 | 44.5% | 35.6% | 47.1% | 47.4% | 37.0% | 0 / 27 | 16 / 223 |
| 0.85 | 37.0% | 28.9% | 39.1% | 40.0% | 47.6% | 0 / 27 | 24 / 223 |
| **0.86** | **29.3%** | **23.3%** | **30.7%** | **31.7%** | **58.5%** | **0 / 27** | **42 / 223** |
| 0.87 | 23.4% | 18.0% | 25.1% | 24.9% | 66.9% | 0 / 27 | 60 / 223 |
| 0.88 | 18.2% | 14.8% | 18.8% | 19.5% | 74.3% | 1 / 27 | 79 / 223 |
| 0.89 | 12.9% | 11.0% | 13.6% | 13.4% | 81.7% | 2 / 27 | 96 / 223 |
| 0.90 | 9.3% | 7.9% | 10.1% | 9.4% | 86.8% | 5 / 27 | 126 / 223 |

Every pending row is attributed to its arm through the candidate node's scope, which is
per conversation and per extractor. The 0.80 row reproduces the committed per-arm rates
exactly. The overlap columns cover the 3,202 joined pairs.

Why 0.86:

- No pair with claim overlap of 0.5 or more moves at 0.86. That holds up to 0.87; the
  first such pair moves at 0.88.
- 0.86 is one step below the highest clean value, 0.87, by choice. It moves 42 loosely
  overlapping pairs (overlap of 0.3 or more) where 0.87 moves 60, and on the code-default
  route it flips two fixtures where 0.87 flips four.
- It removes 58.5% of confirm traffic, all of it from the range where shared source, same
  session and claim overlap are at their lowest rates in the band.
- 0.88 to 0.89 is the likely end state, cutting confirm traffic by about three quarters.
  Take that step only after the [0.86, 0.89) stratum of the judged sample shows that the
  42 to 96 loosely overlapping pairs it moves are distinct facts.

Risk of missed merges:

- A pair that moves below t_low inserts as its own node, exactly what `always_distinct`
  already does to every confirm write today. On the benchmark stores, a retune therefore
  changes almost nothing about which nodes are written.
- What changes is the edge. `resolve_duplicate("distinct")` auto-attaches a `relates_to`
  edge to the nearest active candidate (`_attach_relates_to_nearest_active`, `dedup.py`),
  and a direct insert does not. At 0.86, up to about 1,900 such edges across both stores
  would not be created. `search_only` retrieval does not traverse edges, so the benchmark
  score is not expected to move. Graph-walking reads would see fewer `relates_to` links.
- The real cost and benefit fall on live agents. Each confirm write costs an agent a
  `pending_list` plus `resolve_duplicate` round trip, and a pending entry expires after
  24 hours, so a skipped resolution loses the memory. At 0.86, a conversational space
  would ask for that round trip on about 3 writes in 10 instead of 7. A true duplicate in
  [0.80, 0.86) would be stored twice rather than offered for merging. The proxies put that
  at near zero, and the [0.80, 0.86) stratum bounds it at 2% or less if it comes back
  clean.

These numbers are measured on `onnx-fp32` over conversational LoCoMo stores. They do not
transfer to `onnx-int8` (0.94/0.81) or `micro` (0.955/0.902), whose cosine scales differ.
They also do not transfer to stores of terse technical notes, which sit lower on the scale.

## 4. Plan for the engine PR (against `engraphy-public`, later)

The blocker for changing the code default is the fixtures.
`engraphy/tests/fixtures/dedup_cases.yaml` pins `pending` as design intent for six pairs
between 0.82 and 0.89. `test_dedup_fixture_bands.py` asserts that every fixture selects its
declared band on every profile, and the file header allows re-baselining only on a model
change. At t_low 0.86, two pairs would flip to insert:

- `same_topic_different_incident_pending` (0.8242)
- `attr_distinct_dates_locations` (0.8586)

The new fp32 t_low window would shrink to (0.8586, 0.8606], which is 0.002 wide. design/02
already names a per-space, `dedup_log`-informed config row as the sanctioned way to tune
dedup, and docs/03-packs.md states that thresholds are per-space config and not pack keys.

**Recommended route: per-space config. Code defaults and fixtures stay untouched.**

1. `engraphy/core/dedup.py`: no change. `_DEFAULT_BANDS = (0.95, 0.80)` (line 241) and
   `BandThresholds` (lines 246 and 247) keep the fixture contract.
2. `docs/03-packs.md`, section "Dedup thresholds are per-space config, not pack keys"
   (around line 134): add guidance that conversational-register spaces on `onnx-fp32` run
   `engraphy-admin config set --space <space> --key dedup.t_low --value 0.86`, and cite
   this measurement. Add a matching line to `packs/conversational/agent-guide.md`.
3. `docs/05-deployment.md`, threshold table (around line 80): note that the fp32 `t_low`
   is per-space tunable, with the conversational value.
4. Bench: the next settle-style run passes `--space-config dedup.t_low=0.86`, which
   `bench/core/run.py` already supports. The manifest records it under
   `band_thresholds.config_rows`. Ideally run it as a paired arm against 0.80 so the score
   effect is measured, not assumed.
5. Optional, and a design decision for Devon: letting a pack declare recommended thresholds
   applied at `pack apply` would need `packs/schema.json`, `engraphy/admin/packs.py` and a
   reversal of the docs/03 statement. Not proposed here.

**Alternative route: change the code default.** Only take this route if the band labels
themselves are being redefined.

- `dedup.py` `_DEFAULT_BANDS` becomes `(0.95, 0.86)`.
- design/07 line 39, docs/01-architecture.md line 81 and docs/03-packs.md line 141 change
  to match.
- Relabel the two fixtures above to `insert` in all three fixture files.
- Re-derive the `onnx-int8` and `micro` t_low values with
  `scripts/baseline_dedup_fixtures_profile.py`, because the shared expected bands change.
- Update design/02's statement that 0.80 to 0.95 is the honest confirm zone.

That is a larger design change than this evidence carries, because the evidence is one
corpus in one register.

## Before the store goes

`engraphy-settle-pg` is a local container, not a committed artifact. To keep the judged
sample runnable, take a `pg_dump` of `engraphy_bench` to a local path outside git (it
contains LoCoMo text) before the container is removed.

## Appendix: reproduction

Pair export, read only. Each `pending` row is followed by its resolution `insert` row,
which carries the same candidate and similarity and names the written node:

```sql
with d as (
  select l.*, row_number() over (partition by space_id order by created_at, id) rn
  from dedup_log l
  where space_id in ('bench-locomo-settle-a-conversational',
                     'bench-locomo-settle-b-conversational')
)
select row_to_json(t) from (
  select d.space_id, d.band, d.similarity, d.type,
         coalesce(d.node_id, r.node_id) as node_id, d.candidate_id,
         n.scope_id, n.source_session as n_sess, n.title as n_title, n.body as n_body,
         c.source_session as c_sess, c.title as c_title, c.body as c_body
  from d
  left join d r on d.band = 'pending' and r.space_id = d.space_id and r.rn = d.rn + 1
               and r.band = 'insert' and r.candidate_id = d.candidate_id
               and r.similarity = d.similarity
  left join nodes n on n.id = coalesce(d.node_id, r.node_id)
  left join nodes c on c.id = d.candidate_id
  where not (d.band = 'insert' and exists (
      select 1 from d p where p.space_id = d.space_id and p.rn = d.rn - 1
        and p.band = 'pending' and p.candidate_id = d.candidate_id
        and p.similarity = d.similarity))
) t;
```

Run it with `docker exec -i engraphy-settle-pg psql -U postgres -d engraphy_bench -At`.

Signals:

- The body is split at the literal `Source (verbatim):`.
- Claim overlap is the engine's `jaccard()` over `title + " " + claim`.
- Shared source means the two source blocks have at least one identical non-empty line in
  common.
- Arm is read from the node's `scope_id` suffix (`-llm` or `-llm-wide`).
- Per-arm rates use the committed `drafts` as the denominator.
