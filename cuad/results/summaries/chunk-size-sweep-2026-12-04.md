# Chunk-size sweep — 10k / 20k / 35k on the same 15 longest contracts (2026-12-04)

Third point in the sweep, after 10k and 20k (v4 subset). Same 15 contracts
(0–99, >100k chars): 8, 9, 10, 21, 26, 30, 36, 39, 41, 53, 54, 71, 72, 82, 86.
615 pairs. Questions identical to v4 in all three points (middle
Post-Termination wording + 3 NO rules, CRE v4 replacement), so chunk size is
the only variable. Scorer validated by exactly reproducing score_v4.json.

## Three-point comparison (same 15 contracts)

| Chunk size | Accuracy | Precision / Recall | F1 | Macro-F1 | Verbatim |
|---|---|---|---|---|---|
| 10k | 0.8894 | 0.877 / 0.864 | 0.8702 | 0.7506 | 100% |
| **20k (v4)** | **0.9024** | **0.892 / 0.879** | **0.8855** | **0.7999** | 100% |
| 35k | 0.8894 | 0.883 / 0.856 | 0.8692 | 0.7604 | 100% |

35k does NOT beat 20k. Accuracy is identical to 10k (0.8894) and F1 is
essentially identical to 10k (0.8692 vs 0.8702). The shape is an inverted U
with 20k at the peak. Deltas 35k vs 20k: accuracy −0.013, F1 −0.016,
macro-F1 −0.040 — inside the ±0.02 noise band for a 15-contract subset, so
this is not proof 35k is worse; it is absence of any evidence it is better.

## What moved (35k vs v4, same 15)

- Net −8 correct answers of 615 (555 → 547): TP 232 → 226, FP 28 → 30,
  FN 32 → 38. The loss is recall (−0.023), not precision.
- 30 flips of 615, spread across 23 categories (Cap On Liability 4,
  Expiration Date 3, the rest 1–2) — diffuse, no systematic category effect.
- Per contract: 8 worse, 4 unchanged, 3 better. Worst: c36 −0.073 (FPs 1→4),
  c86 −0.073 (TP 12→10, FN 3→5), c39 −0.049 (lost its perfect score),
  c71 −0.049 (FN 5→7). Best: c21 +0.049, c8 +0.049.
- Post-Termination on the subset improved (F1 0.762 → 0.857, recall 1.000,
  TP 9/9) — but on 9 GT positives, directional only (2 flips).
- Competitive Restriction Exception fell 0.333 → 0.000 — one lost TP on a
  5-positive denominator, pure wobble, not a chunk effect.
- Retrieval (hybrid: v4 vectors for the 85 untouched + 35k vectors for the
  15): P@3 unchanged 0.733, MRR 0.850 vs v4 0.800 (+0.05) — inside per-query
  noise. Q5 unchanged.

## Mechanism read

The hypothesised benefit of larger chunks (fewer chunks = fewer false-alarm
lottery tickets under OR-aggregation) did NOT materialise — FPs actually rose
28 → 30 — while recall fell, consistent with clauses getting buried inside
longer chunks. 20k balances context against attention; both directions away
from it land at the same lower accuracy.

## Recommendation for the 510

**Keep 20k chunks.** It is the peak of the three tested sizes, the cheapest
proven protocol (35k saves little: 77 chunks vs 131 at 20k for these 15),
and there is no evidence for switching. Combined with the factorial result,
the 510 runs on **broad A wording + 20k chunks**.

## Files

- `score_middle_35k.json` — headline, per-contract, per-category, retrieval,
  comparison vs v4 subset (full detail)
- `answers_middle_35k_<i>.json` (15 files), `questions_middle_35k.json`
  (copy of questions_v4.json), `chunks_35k/` + `chunks_35k_manifest.json`
  (77 files, all verified present with matching char counts)
- `score_middle_35k.py` — the scorer (validates by reproducing
  score_v4.json exactly before scoring)
