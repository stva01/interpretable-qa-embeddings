# CUAD v4 — extra paper metrics (calculated 2026-12-04)

**Status: calculation only.** Every number below is derived from files already on disk — no new model runs, no new answering, no page or GitHub touches. Sources: `cuad-v4/score_v4.json` (headline, per-category TP/FP/FN/TN, retrieval queries and means), `cuad-v4/answers_v4_0..99.json` (predicted vectors, used to recompute rankings), `cuad-v4/questions_v4.json` (category order), `/tmp/CUAD_v1.json` (ground truth; category = `qa['id'].split('__',1)[1]`; GT YES iff not `is_impossible` AND at least one answer has non-empty text).

## 0. Micro-F1 confirmation

- Headline F1 in `score_v4.json`: **0.8851** (TP 1109, FP 137, FN 151, TN 2703, n = 4,100).
- Micro-F1 recomputed from the pooled counts, 2TP / (2TP + FP + FN) = 2218 / 2506 = **0.88508**, which rounds to **0.8851** — identical to the headline. Confirmed: the headline F1 *is* the pooled (micro) F1.
- Macro-F1 recomputed as the mean of the per-category F1s (categories with tp+fp+fn > 0): **0.7832**, identical to the file value. Confirmed.

## 1. Cohen's kappa, per category and overall

Formulas, per category with n = 100: observed agreement po = (TP + TN) / 100; expected (chance) agreement pe = [(TP + FP)(TP + FN) + (FN + TN)(FP + TN)] / 10000; kappa = (po − pe) / (1 − pe). Overall kappa uses the pooled counts (n = 4,100) the same way.

- **Overall kappa: 0.8345** (po = 0.9298, pe = 0.5756). Landis–Koch reading: substantial-to-almost-perfect agreement.
- Mean kappa across the 40 categories where it is defined: **0.6841**. Mean kappa across the 32 Y/N retrieval dimensions: **0.6966** (mean F1 on those same dims: 0.7460) — kappa runs about 0.05 below F1 there, which is the chance-agreement discount doing its job.

| Category | TP | FP | FN | TN | GT pos | F1 | kappa |
|---|---:|---:|---:|---:|---:|---:|---:|
| Document Name | 100 | 0 | 0 | 0 | 100 | 1.000 | undef |
| Parties | 98 | 0 | 2 | 0 | 100 | 0.990 | 0.000 |
| Agreement Date | 79 | 0 | 12 | 9 | 91 | 0.929 | 0.542 |
| Effective Date | 68 | 7 | 6 | 19 | 74 | 0.913 | 0.658 |
| Expiration Date | 77 | 6 | 3 | 14 | 80 | 0.945 | 0.702 |
| Renewal Term | 28 | 8 | 1 | 63 | 29 | 0.862 | 0.796 |
| Notice Period To Terminate Renewal | 20 | 2 | 2 | 76 | 22 | 0.909 | 0.883 |
| Governing Law | 85 | 1 | 3 | 11 | 88 | 0.977 | 0.823 |
| Most Favored Nation | 2 | 0 | 2 | 96 | 4 | 0.667 | 0.658 |
| Non-Compete | 18 | 2 | 4 | 76 | 22 | 0.857 | 0.819 |
| Exclusivity | 28 | 5 | 4 | 63 | 32 | 0.862 | 0.795 |
| No-Solicit Of Customers | 5 | 2 | 2 | 91 | 7 | 0.714 | 0.693 |
| Competitive Restriction Exception | 10 | 3 | 6 | 81 | 16 | 0.690 | 0.638 |
| No-Solicit Of Employees | 15 | 0 | 1 | 84 | 16 | 0.968 | 0.962 |
| Non-Disparagement | 1 | 2 | 1 | 96 | 2 | 0.400 | 0.385 |
| Termination For Convenience | 35 | 10 | 5 | 50 | 40 | 0.824 | 0.694 |
| Rofr/Rofo/Rofn | 6 | 0 | 5 | 89 | 11 | 0.706 | 0.681 |
| Change Of Control | 17 | 5 | 5 | 73 | 22 | 0.773 | 0.709 |
| Anti-Assignment | 65 | 1 | 6 | 28 | 71 | 0.949 | 0.838 |
| Revenue/Profit Sharing | 21 | 5 | 5 | 69 | 26 | 0.808 | 0.740 |
| Price Restrictions | 1 | 5 | 1 | 93 | 2 | 0.250 | 0.227 |
| Minimum Commitment | 24 | 6 | 4 | 66 | 28 | 0.828 | 0.757 |
| Volume Restriction | 9 | 11 | 2 | 78 | 11 | 0.581 | 0.511 |
| Ip Ownership Assignment | 21 | 4 | 2 | 73 | 23 | 0.875 | 0.836 |
| Joint Ip Ownership | 3 | 1 | 3 | 93 | 6 | 0.600 | 0.580 |
| License Grant | 47 | 9 | 1 | 43 | 48 | 0.904 | 0.801 |
| Non-Transferable License | 20 | 10 | 5 | 65 | 25 | 0.727 | 0.625 |
| Affiliate License-Licensor | 1 | 5 | 2 | 92 | 3 | 0.222 | 0.190 |
| Affiliate License-Licensee | 9 | 4 | 1 | 86 | 10 | 0.783 | 0.755 |
| Unlimited/All-You-Can-Eat-License | 1 | 0 | 1 | 98 | 2 | 0.667 | 0.662 |
| Irrevocable Or Perpetual License | 13 | 1 | 3 | 83 | 16 | 0.867 | 0.843 |
| Source Code Escrow | 3 | 0 | 0 | 97 | 3 | 1.000 | 1.000 |
| Post-Termination Services | 27 | 7 | 8 | 58 | 35 | 0.783 | 0.668 |
| Audit Rights | 37 | 0 | 3 | 60 | 40 | 0.961 | 0.937 |
| Uncapped Liability | 13 | 4 | 7 | 76 | 20 | 0.703 | 0.636 |
| Cap On Liability | 35 | 2 | 15 | 48 | 50 | 0.805 | 0.660 |
| Liquidated Damages | 7 | 6 | 1 | 86 | 8 | 0.667 | 0.630 |
| Warranty Duration | 10 | 1 | 7 | 82 | 17 | 0.714 | 0.670 |
| Insurance | 29 | 0 | 4 | 67 | 33 | 0.935 | 0.907 |
| Covenant Not To Sue | 18 | 0 | 4 | 78 | 22 | 0.900 | 0.875 |
| Third Party Beneficiary | 3 | 2 | 2 | 93 | 5 | 0.600 | 0.579 |

### Where kappa tells a different story from F1 — and why it is (mostly) an artefact

- **Document Name: kappa undefined.** GT is yes in 100/100 contracts and the model says yes 100/100, so po = 1 and pe = 1 and kappa is 0/0. Edge case: a constant category carries no variance, so kappa cannot be computed. (It is one of the 9 value categories, excluded from the 32-dim retrieval vectors anyway.)
- **Parties: F1 0.990, kappa 0.000 — the kappa paradox, in the wild.** The model agrees with the lawyers on 98/100 contracts, but GT is yes in 100/100 and the model says yes in 98/100, so chance agreement pe = 0.980 eats the whole observed agreement. Kappa 0.000 does **not** mean the model is bad here — it means kappa is meaningless for a near-constant category. F1 (0.990) is the honest number.
- **The same pattern, milder, in the other near-constant date/name categories** (GT yes in 74–100 of 100 contracts): Agreement Date F1 0.929 → kappa 0.542; Expiration Date 0.945 → 0.702; Effective Date 0.913 → 0.658; Governing Law 0.977 → 0.823. In every case the model is genuinely good and kappa is deflated by high prevalence. Do not headline kappa for this question bank: 9 of the 41 categories are near-constant value fields.
- **For rare categories (GT pos ≤ 10) kappa tracks F1 closely** (within ~0.03): Price Restrictions 0.250 vs 0.227, Affiliate License-Licensor 0.222 vs 0.190, Third Party Beneficiary 0.600 vs 0.579, Source Code Escrow 1.000 vs 1.000, Most Favored Nation 0.667 vs 0.658. Kappa adds nothing new there — it confirms F1.
- **Mid-prevalence categories: kappa sits 0.05–0.15 below F1**, mostly the chance discount plus the TN credit: Cap On Liability 0.805 → 0.660 (15 misses — the model under-fires), Termination For Convenience 0.824 → 0.694, Post-Termination Services 0.783 → 0.668, Competitive Restriction Exception 0.690 → 0.638. No category's story flips once prevalence is accounted for: kappa confirms the F1 ranking, it does not overturn it.
- **Paper implication:** keep F1 as the headline metric; report kappa per category as an agreement check with the prevalence caveat stated, or not at all for the 9 near-constant categories.

## 2. nDCG@10 for the v4 retrieval test

Method: `score_v4.json` stores only the top-3 ranked lists, not top-10, so the full rankings were recomputed from `answers_v4_*.json` (32-dim predicted vectors) plus CUAD ground truth, using the exact ranking rule — primary coverage (fraction of the query's fired categories present, descending), secondary cosine, tertiary contract index. Relevance is strict binary: a contract counts only if *both* fired categories are present in the lawyers' labels. DCG@10 = Σ rel_i / log2(i+1) over ranks 1–10; IDCG@10 is the same sum over the ideal ranking (all relevant docs first); nDCG@10 = DCG@10 / IDCG@10. The number of GT-relevant docs per query matters for IDCG, so it is listed.

Verification that the recomputation is exact: for all 10 queries the recomputed top-3 matches the stored `v4.top3`, the recomputed strict-GT sets match the stored `strict_gt` lists, and the recomputed P@3 and MRR match the stored values (to the file's 4-decimal rounding). The recomputed means also match: P@3 0.7333, MRR 0.800.

| Query | Fired categories | GT-relevant | P@3 | MRR | nDCG@10 |
|---|---|---:|---:|---:|---:|
| Q1 | Termination For Convenience + Cap On Liability | 27 | 0.667 | 0.500 | **0.621** |
| Q2 | Non-Compete + Exclusivity | 8 | 0.667 | 1.000 | **0.881** |
| Q3 | License Grant + Irrevocable Or Perpetual License | 15 | 1.000 | 1.000 | **0.922** |
| Q4 | Change Of Control + Audit Rights | 14 | 1.000 | 1.000 | **0.931** |
| Q5 | Post-Termination Services + Termination For Convenience | 19 | 0.667 | 1.000 | **0.624** |
| Q6 | Revenue/Profit Sharing + Ip Ownership Assignment | 8 | 0.333 | 0.500 | **0.621** |
| Q7 | Irrevocable Or Perpetual License + Affiliate License-Licensee | 4 | 1.000 | 1.000 | **0.962** |
| Q8 | Non-Compete + Audit Rights | 11 | 0.667 | 1.000 | **0.776** |
| Q9 | Change Of Control + Cap On Liability | 16 | 0.667 | 0.500 | **0.542** |
| Q10 | Revenue/Profit Sharing + Joint Ip Ownership | 5 | 0.667 | 0.500 | **0.384** |
| **Mean** | — | — | 0.733 | 0.800 | **0.726** |

Query texts: Q1 “walk away easily, payout limited”; Q2 “lock out of competing, lock in exclusivity”; Q3 “a licence that can't be taken away”; Q4 “a buyout triggers something and we can audit”; Q5 “obligations that survive after termination, and an easy way out”; Q6 “we share revenue and own the IP created”; Q7–Q10 are the four alpha-added queries (see `score_v4.json` under `retrieval.queries` for full text).

- **Mean nDCG@10: 0.7263.** It sits between P@3 (0.733) and MRR (0.800) — the same story as the other retrieval metrics: clearly above random, clearly below the oracle (1.000).
- **Worst: Q10 (0.384) and Q9 (0.542).** Q10 has only 5 GT-relevant docs and only 3 of them land in the top 10 — and none after rank 3 — so the tail of the ranking earns nothing. Q9 has 16 relevant docs but the first one only arrives at rank 2 and the ranking is patchy after that. These two queries are where the answering errors bite hardest.
- **Best: Q7 (0.962), Q4 (0.931), Q3 (0.922).** Q7 has only 4 relevant docs and 3 of them are in the top 3; Q3/Q4 put a relevant doc at rank 1 and keep them coming through the top 10.
- **Middle: Q1, Q5, Q6 all ≈ 0.62.** Q1 and Q5 both start with a miss at rank 1 (MRR 0.5) and never fully recover; Q6 has the weakest P@3 (0.333) of the ten.
- nDCG@10 adds one thing P@3/MRR do not: it scores the whole top 10, so it punishes rankings that find one good doc early and then run dry (Q10) and rewards rankings that keep finding relevant docs down the list (Q3, Q4).

## 3. ONR — oracle-normalised retrieval

**Definition (stated explicitly because ONR is not a standard metric):** ONR(metric) = (metric − random) / (oracle − random). It is the fraction of the way from random performance to oracle performance on that metric: 0 = no better than random, 1 = equal to the oracle (the lawyers' own labels ranked by the same rule). Computed from the stored means in `score_v4.json` (oracle 1.000 on both metrics).

- **ONR(MRR) = (0.800 − 0.2913) / (1.000 − 0.2913) = 0.7178**
- **ONR(P@3) = (0.7333 − 0.127) / (1.000 − 0.127) = 0.6945**
- Reading: v4 retrieval sits **about 70% of the way from random to oracle** on both metrics. That is the one-number version of “good but not oracle” — useful in the paper as a single summary, but it must always be printed with its definition, since no reader will know ONR unprompted.
- No ONR is reported for nDCG@10: nDCG is already normalised against its own ideal (IDCG), and no random nDCG@10 baseline was computed for this test, so (nDCG − random) has no measured random term.

## 4. What cannot be computed from existing data (and what experiment each would need)

- **Evidence-necessity flip rate** (does the answer flip when the supporting evidence is removed or contradicted?) — needs a new model experiment: re-answer contracts with the evidence clause deleted or negated and count flips. No such data exists.
- **Paraphrase-stability kappa** (do the answers stay the same when the questions are reworded?) — needs a new model experiment: re-answer the same contracts with paraphrased question definitions and compare. No such data exists.
- **Geometry fidelity and external-label probe accuracy vs E5/BM25** — needs dense E5 embeddings and a BM25 baseline computed on the same queries and contracts, to compare against the QA embeddings. Neither was run; no such data exists.
- **ECE / reliability curve** — this is the Laya confidence-calibration track from the *team* paper. Laya is not used in this CUAD QA-Emb track at all, so ECE does not apply here; there is no confidence score to calibrate.
- **Per-contract cost / latency** — not logged per contract. Only rough totals exist: ~7.4M input tokens base, ~11M with chunking, a few dollars, 30–60 min rough estimate for a 100-contract run. A 510-run cost table would need per-call token/latency logging added to the answering script.

## Files used

- `cuad-v4/score_v4.json`, `cuad-v4/answers_v4_0..99.json`, `cuad-v4/questions_v4.json`, `/tmp/CUAD_v1.json` (re-downloaded 2026-12-04, 40,128,638 bytes).
- Computation script (scratch, not a deliverable): `/tmp/compute_metrics.py`; intermediate JSON: `/tmp/metrics_extra_out.json`.