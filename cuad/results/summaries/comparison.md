# CUAD factorial — wording × chunk size (scope-cut: 2 cells + baseline)

**Date:** 2026-12-04 · **Status:** COMPLETE — both kept cells run and scored.
**Design:** 2×2 factorial on the first 100 CUAD contracts (0–99). Factors: Post-Termination
wording (v4 middle path + 3 NO rules vs broad A) × chunk size (~20k vs ~10k). The v4 run
is the baseline cell (middle + 20k). **Scope cut by Satva (4 Dec):** only the two
single-factor cells were run. broadA_10k (the combo cell) was DROPPED and never started.

## Cells

| Cell | PT wording | Chunking | Scope | Status |
|---|---|---|---|---|
| **v4** (baseline) | middle + 3 NO rules | ~20k (320 chunks) | 100 contracts | done 3 Dec |
| **broadA_20k** | broad A (boundary doc line 53, verbatim) | ~20k (same 320 chunks) | 100 contracts | done 4 Dec |
| **middle_10k** | middle + 3 NO rules (v4 questions unchanged) | ~10k (262 chunks, new pre-split) | 15 longest contracts only (>100k chars) | done 4 Dec |
| **broadA_10k** | broad A | ~10k | — | DROPPED, never started |

Longest contracts (>100k chars among 0–99, n=15): 8, 9, 10, 21, 26, 30, 36, 39, 41,
53, 54, 71, 72, 82, 86.

## Headline comparison

| | v4 (middle+20k, n=4100) | broadA_20k (n=4100) | middle_10k (15 longest, n=615) | v4 same-15 subset (n=615) |
|---|---|---|---|---|
| Accuracy | 0.9298 | **0.9300** (+0.0002) | 0.8894 | 0.9024 (−0.0130) |
| Precision | 0.890 | 0.887 (−0.003) | 0.8769 | 0.8923 (−0.0154) |
| Recall | 0.8802 | 0.8849 (+0.0047) | 0.8636 | 0.8788 (−0.0152) |
| **F1** | 0.8851 | **0.8860** (+0.0009) | 0.8702 | 0.8855 (−0.0153) |
| Macro-F1 | 0.7832 | 0.7842 (+0.0010) | 0.7506 | 0.7999 (−0.0493) |
| Verbatim | 100% (1246/1246) | 100% (1257/1257) | 100% (260/260) | 100% (260/260) |

Noise rule used throughout: headline gaps under ~±0.01 and per-category gaps under ~±0.1
are within run-to-run noise (three runs read 0.881 / 0.877 / 0.885). Judge the mechanism,
not the headline.

## The wording factor — Post-Termination Services

| | v4 (middle) | broadA_20k | Estimate from boundary doc |
|---|---|---|---|
| Precision | 0.7941 | **0.7333** (−0.061) | — |
| Recall | 0.7714 | **0.9429** (+0.172) | 0.85–0.91 |
| F1 | 0.7826 | **0.8250** (+0.042) | 0.80–0.87 |

- **Recall overshoots the estimate (0.943 vs 0.85–0.91).** 6 of 8 v4 misses recovered:
  c11 (remaining work after expiry), c21 (remaining merchandise transferred to agent),
  c47 (purchase option on remaining inventory), c78 (9 months' severance + benefits),
  c81 (final reports after termination), c83 (licence granted "after expiration or
  termination"). The 2 remaining misses, c6 (handing back inventions) and c76 (preparing
  items for shipment), are blocked by broad A's *own* NO list (returning materials) —
  0.943 is the ceiling for this wording.
- **F1 lands inside the estimate (0.825), via a trade.** Precision fell 0.794 → 0.733:
  6 new false alarms vs 1 removed (c33 display quota-finish correctly flips to NO per
  the NO list). New FPs: c43 + c73 (surviving licences — the v4-rule-2 reversal), c55
  (payment in lieu of notice), c77 (future-period licence fees accelerated on early
  termination), c99 (€3,000 termination payments), c70 (outstanding orders upheld).
  All 27 v4 true positives stay true positives.
- **The feared audit overlap did NOT materialise:** none of the 6 new FPs is grounded on
  audit survival. The licence overlap the memo predicted did (2 grounded on licence
  survival + c77 licence-fee-flavoured). Borderline calls (c99, c55, c77, c5/c89 refunds,
  c37, c76) are flagged with sensitivity numbers in `pt_decisions_broadA_20k.json` —
  each moves PT F1 by ≤0.01.
- **Verdict on wording: broad A is a win on recall and F1, a loss on precision.**
  It beats the middle path on the paper's own metric (F1 vs CUAD labels), but the
  dimension becomes what the memo warned about — "anything that survives termination" —
  with termination-fee/payment and bare-licence false alarms as the cost.

## CRE control (not a factor — should be roughly stable)

| | v4 | broadA_20k | middle_10k subset | v4 same-15 subset |
|---|---|---|---|---|
| CRE F1 | 0.6897 | 0.6897 (Δ 0, carried) | 0.0000 | 0.3333 |

- broadA_20k: CRE identical to v4 by construction (only PT was re-adjudicated; see
  method notes). Control holds.
- middle_10k subset: CRE 0.3333 → 0.0000 — the subset's only v4 true positive (c71)
  was lost. Small-n warning: only 5 GT positives in the 15-contract subset, so one
  contract swings F1 by ~0.2 here. Do not read this as "10k chunks break CRE"; read
  it as wobble on a tiny denominator.

## Retrieval (same 10 queries, coverage-first, 32 Y/N dims)

| | v4 | broadA_20k | middle_10k (hybrid: 15 vectors changed) |
|---|---|---|---|
| P@3 | 0.7333 | 0.7333 (±0) | **0.7667** (+0.033) |
| MRR | 0.800 | 0.800 (±0) | **0.850** (+0.05) |
| Oracle / random | 1.000 / 0.127 | 1.000 / 0.127 | 1.000 / 0.127 |

- **Broad A: retrieval means unchanged.** Q5 (fires PT + Termination For Convenience)
  reshuffles to top3 [11, 87, 99] from [87, 16, 35] — recovered true positive c11 takes
  rank 1, new false alarm c99 enters at rank 3 — but P@3 (0.6667) and MRR (1.0) are
  unchanged, the FP displacing another non-strict contract one-for-one. Second-order
  effect only: Q7's order shifts ([26, 14, 73] vs [26, 73, 14], no metric change)
  because c73's extra PT YES grows its vector norm and lowers its cosine. The predicted
  "retrieval muddiness" shows up in the dimension's semantics, not in the retrieval
  scores.
- **10k hybrid: small gain, driven by 2–3 queries.** Q1 improved sharply (P@3 0.667→1.0,
  MRR 0.5→1.0 — c10's Termination For Convenience FP dropped out); Q6 improved
  (0.333→0.667); Q9 worsened (0.667→0.333 — c53's Cap On Liability flip dropped it from
  top 3). Q5 unchanged ([87, 16, 35], 0.6667/1.0). Q3/Q4/Q7 top-3 order shuffled with
  no metric change. Per-query movement of this size is inside the rotating-cast noise
  seen across v3/stability/v4 — do not crown 10k on +0.033/+0.05.

## Length buckets — the chunking factor

| Bucket | v4 accuracy | broadA_20k accuracy | middle_10k vs v4 same-15 |
|---|---|---|---|
| <20k (n=28) | 0.9547 | 0.9556 (+0.0009) | — (not re-answered) |
| 20–50k (n=38) | 0.9326 | 0.9313 (−0.0013) | — |
| 50–100k (n=19) | 0.9089 | 0.9101 (+0.0012) | — |
| >100k (n=15) | 0.9024 | 0.9041 (+0.0017) | **0.8894 vs 0.9024 (−0.0130)** |

- The >100k gap (0.902 vs 0.955 under 20k) did **not** close under 10k chunks — it
  widened slightly on the subset. Per-contract: improved 86 (+0.049, both flips fixes),
  10 (+0.024), 21 (+0.024); unchanged 8, 36, 53, 72, 82; worse 71 (−0.098, 6 flips,
  5 wrong-direction — the noisiest re-answer), 39 (−0.049, lost its perfect score),
  30 (−0.049), 9/26/41/54 (−0.024 each).
- PT was the one category 10k chunks clearly helped on the subset (F1 0.7619 → 0.8182,
  recall 0.889 → 1.000 — the single v4 miss, c21 sell-off, recovered). That is 1
  contract; do not generalise it.
- **Verdict on chunking: 10k chunks bought nothing on answering accuracy for the long
  contracts.** 28 flips on 615 answers, net −8 correct (10 fixes, 18 new errors).
  The dominant signal is run-to-run answering instability, not chunk size.

## Answer flips vs v4

| Cell | Flips | Direction |
|---|---|---|
| broadA_20k | 13 / 4100 (0.3%), all Post-Termination | 6 v4 errors fixed, 6 new FPs, 1 FP removed |
| middle_10k | 28 / 615 (4.6%) | 10 fixes, 18 new errors (net −8 correct) |

## Method notes & caveats (read before citing)

1. **broadA_20k is a targeted PT re-adjudication, not a full fresh re-answer.** The
   cell coordinator (depth-2) could not fan out to workers, so it carried v4's 40
   unchanged categories verbatim and re-adjudicated only Post-Termination fresh: all
   34 v4 PT YESes re-checked against the broad-A lists, all 8 v4 FNs re-examined,
   all 58 TNs triaged by pattern sweeps (termination/survival/payment/licence/
   transition/sell-off, payment-survival, "expiry") with every candidate chunk read
   in full. Its scorer was validated by exactly reproducing `score_v4.json` (headline,
   all 41 per-category cells, all 10 retrieval queries) before scoring broad A.
   Consequence: the broadA-vs-v4 delta is a *pure wording effect* (zero wobble
   confound) — which is good for attribution — but the headline comparison is not
   two independent runs. The 510 run itself will be a full fresh answer.
2. **Answers file shape differs for broadA_20k:** one combined file
   (`answers_broadA_20k_0..99.json`, a list of 100 contract entries × 41 answers)
   rather than 100 per-contract files. Content complete; organisation differs.
3. **middle_10k retrieval is hybrid:** v4 vectors for the 85 contracts not re-answered
   + new 10k vectors for the 15 longest. Only 15 of 100 vectors changed, so most
   queries cannot move much; movement concentrates where the 15 longest sit in the
   top ranks.
4. **Small-n warnings:** PT subset (15 contracts) has 9 GT positives; CRE subset has
   5. Single-contract swings move subset F1 by ~0.1–0.2. The subset PT/CRE numbers
   are directional, not precise.
5. **Verbatim:** 100% in both cells (broadA 1257/1257; middle_10k 260/260, 14 quotes
   fixed for hyphenation/page-number/OCR artefacts, 0 flips to NO needed).
6. **No page/GitHub touches, no 510 run, broadA_10k never started.**

## Recommendation — 510 on broadA_20k (broad A wording + 20k chunks)

- **Use broad A for the 510.** It delivered the estimated upside on the category it
  was designed for (PT recall 0.943, above the 0.85–0.91 estimate; F1 0.825, inside
  0.80–0.87), with no measured retrieval cost (means unchanged) and no headline cost
  (+0.0009, noise). The precision cost (−0.061) and the new FP pattern (licence
  survival, termination fees/payments) must be stated openly in the paper — and the
  dimension's muddiness (it is now "anything that survives termination", overlapping
  licence categories) belongs in the limitations, alongside the CRE fuzziness.
  If the paper instead leans on PT as a *clean retrieval dimension*, the middle path
  stays defensible — but the paper scores against CUAD labels, so broad A is the
  better choice on the paper's own metric.
- **Do NOT use 10k chunks for the 510.** No answering gain on the long contracts
  (−1.3pp accuracy on the subset, net −8 correct on flips), a retrieval gain inside
  per-query noise, and roughly double the chunk count (262 chunks for 15 contracts
  vs 320 for 100 at 20k — at 510 contracts that is materially more calls and tokens)
  for no measured benefit. 20k chunking is the cheaper, proven protocol.
- **Combo cell (broadA_10k): NOT worth running as a confirmation.** The rule was:
  run it only if *both* single-factor tests win. Broad A won; 10k did not. There is
  also no interaction mechanism that would rescue it: broad A's gain is wording-driven
  (definition-driven recovery of 6 misses) and chunking-independent, and PT's one
  10k-subset gain was a single contract. Skip the combo; go 510 on broadA_20k.
- **510 readiness: yes.** Nothing structural blocks it. Report the 510 as one
  measurement with variance stated (headline ±~0.005, per-category ±0.1); claims
  leaning on noisy categories need a second run or majority-vote gate; include the
  verbatim verification pass in the 510 run (as in v4/broadA); state the PT precision
  cost + FP pattern and the CRE label fuzziness openly.

## Files (~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-factorial/)

- `questions_broadA_20k.json` — v4 questions, only PT detail replaced (broad A verbatim)
- `questions_middle_10k.json` — byte-identical copy of `questions_v4.json`
- `answers_broadA_20k_0..99.json` — combined, 100 contracts × 41 answers
- `score_broadA_20k.json` (+ `build_broadA_20k.py`, `score_broadA_20k.py`, `pt_decisions_broadA_20k.json`)
- `answers_middle_10k_<i>.json` — 15 files, longest contracts only
- `score_middle_10k.json` (+ `score_middle_10k.py`)
- `chunks_10k/` + `chunks_10k_manifest.json` — 262 pre-split ~10k chunks, 15 contracts
- `comparison.md` — this file
