# CUAD retrieval test — design (pilot scale, 10 contracts)

Prepared 2026-11-16 evening (IST), for the JEV Laya side chat.
Answers Satva's question of 2026-11-16 12:45 UTC: "is it accuracy of embedding
or retrieval?" — and the assistant's offer in the same thread to design the
retrieval test. **No new LLM calls needed: it reuses the pilot's predicted
embeddings and CUAD ground truth.** Nothing here runs the test; this is the
design, queries, ground-truth relevance and scoring, ready to run or hand to
the side chat.

## The question, in one line

The pilot's F1 0.872 is the accuracy of the *answering* step (LLM said yes,
CUAD says yes = hit). It is not a test of whether the 41-bit embeddings
actually *retrieve* the right contracts. The NeurIPS paper looks worse
because it measures something harder: predicting noisy fMRI signal
(correlation 0.116) and ranking MS MARCO documents (MRR 0.45 vs BM25 0.77).
Binary yes/no on lawyer-labelled clauses, with "no" the common answer (68%),
is an easier task — doing nothing already scores 0.673 accuracy.

## Corpus (fixed, already computed)

- The 10 pilot contracts (indices 0–9), first 10 of CUAD v1.
- Two vectors per contract, both already in
  `~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-pilot/pilot_data.json`:
  - **Predicted embedding** — the pilot's LLM answers (410 pairs).
  - **Ground-truth (oracle) embedding** — CUAD labels, presence = ≥1 span.
- Use the **32 Y/N dimensions only**. Drop the 9 value/metadata categories
  (Document Name, Parties, dates, Governing Law, Warranty Duration): they are
  present in 8–10 of 10 contracts and would dominate cosine similarity with
  no signal. This matches the bank file's working-bank rule.
- Pilot headline numbers (for the record, not the test): accuracy 0.917,
  precision 0.866, recall 0.879, F1 0.872, macro-F1 0.788; TP 116, FP 18,
  FN 16, TN 260; all-no baseline 0.673. Evidence quotes verbatim 128/134.

## The 6 queries (ground truth verified from pilot_data.json, 2026-11-16)

Each query is plain lawyer language + the 2 categories it fires on.
"Strict-relevant" = contract has BOTH categories in CUAD ground truth.
"Any" = has at least one. Contract indices refer to the pilot's 0–9.

| # | Query (lawyer wording) | Fires on | GT strict-relevant | GT any |
|---|---|---|---|---|
| Q1 | "Find contracts we can walk away from easily, where our maximum payout is limited." | Cap On Liability + Termination For Convenience | 3, 8, 9 | 1, 3, 6, 8, 9 |
| Q2 | "Find contracts that lock us out of competing and lock in exclusivity." | Non-Compete + Exclusivity | 5, 8, 9 | 0, 5, 6, 8, 9 |
| Q3 | "Find contracts where we get a licence that can't be taken away." | License Grant + Irrevocable Or Perpetual License | 6, 9 | 0, 1, 5, 6, 8, 9 |
| Q4 | "Find contracts where a buyout triggers something and we can audit the other side." | Audit Rights + Change Of Control | 1, 8, 9 | 1, 8, 9 |
| Q5 | "Find contracts with obligations that survive after termination, and an easy way out." | Post-Termination Services + Termination For Convenience | 6, 9 | 0, 3, 6, 8, 9 |
| Q6 | "Find contracts where we share revenue and own the IP created." | Revenue/Profit Sharing + IP Ownership Assignment | 8, 9 | 6, 8, 9 |

Notes on what the test can and can't see:
- Q1 is the worked example already on the live page
  (satva.is-a.dev/fyp-research/cuad-draft1); its predicted-vs-GT ranking
  matched on 9/10, the only miss contract 0 ranked too high on its
  false-alarm termination hit.
- Q5 is the deliberate stress test: the pilot's known error is
  Post-Termination Services over-firing (6 of 18 FPs). Predicted strict set
  for Q5 is [0, 3, 6, 8, 9] vs GT [6, 9] — the test should expose exactly
  that. If Q5 looks clean, something is wrong with the test, not the model.
- Q4/Q6 expose real misses too: contract 8 is GT-relevant for Q4 but the
  pilot missed its Change Of Control (predicted strict [1, 9]); contract 9
  is GT-relevant for Q6 but the pilot missed its Revenue/Profit Sharing
  (predicted strict [8]).
- Q1/Q2/Q3 predicted strict sets already match GT exactly — for those, the
  discriminating signal is ranking *order*, not set membership.
- Corpus skew (honest caveat): contracts 8 and 9 are dense (25 and 24 GT
  positives) and are strict-relevant for 5 of 6 queries; contracts 2, 4, 7
  have only 6, 3, 6 GT positives and should sit at the bottom for most
  queries. If 2/4/7 appear in any top-3, that is a failure signal.

## How to score it

For each query, rank all 10 contracts three ways and compare:
- **A — Predicted QA embeddings:** cosine similarity on the 32 Y/N dims
  between the hand-built query vector (1s on its 2 fired categories) and
  each contract's predicted vector. Primary ranking. Also compute Jaccard
  as a check — with 68% zeros, Jaccard will be low even for good matches;
  report it, don't rank on it.
- **B — Oracle GT embeddings:** same cosine, but on ground-truth vectors.
  This is the ceiling: it shows how much of any loss is answering error
  vs the representation itself. If A ≈ B, the embedding idea is fine and
  the errors are answering errors. If B is also bad, the representation
  (or the similarity) is the problem.
- **C — Random expectation:** expected Precision@3 for a random ranking =
  (# strict-relevant)/10 × 3, e.g. Q1: 0.9 of 3. Any claim has to beat this.

Metrics per query (strict relevance = both categories present):
- **Precision@3** — fraction of the top 3 that are strict-relevant.
- **MRR** — 1 / rank of the first strict-relevant contract.
- **Coverage (diagnostic only)** — fraction of the query's categories the
  contract satisfies; it saturates (many contracts hit 1.0) so don't rank
  on it alone.
Report the mean of P@3 and MRR across the 6 queries, for A and for B,
plus the per-query table. Do not report a single pooled number without
the per-query table — with 10 docs, one query can hide in an average.

## The one decision Satva needs to make

**Query vectors: hand-built (recommended) vs LLM-answered.**
- Hand-built (fires_on lists above, as in the worked example): isolates the
  passage side. The test then measures only "do the contract embeddings
  retrieve?" — which is the question he asked.
- LLM-answered (ask the 41 query-side questions of each query text): also
  measures query-side answering, which adds a second error source and needs
  6 × 41 = 246 new LLM calls. Do this as a Variant B later, not in the
  first run.

## What counts as a pass (pilot scale — a sanity check, not a paper claim)

- A beats random clearly on mean P@3 and MRR, and A is close to B (oracle).
- Q5's ranking shows the Post-Termination problem (contracts 0/3/8 ranked
  too high) rather than hiding it.
- Contracts 2, 4, 7 stay out of every top-3.
- If A ≈ B ≈ random, the honest conclusion is the embedding doesn't
  retrieve on this corpus, whatever the 0.872 answering F1 says.

## Sample-size caveat (say this on the page if results are shared)

10 documents × 6 queries is a pilot-scale sanity check. P@3/MRR will be
noisy and no confidence interval will be tight. A real retrieval claim
needs a bigger corpus — the next step would be more contracts (e.g. the
next 40), not a new metric. The full 510-contract run stays deferred:
Satva said 2026-11-16 "nah 510 would be a lot for now" — do not scale
without a fresh go-ahead.

## Results table (blank, to fill when run)

| Query | A: P@3 | A: MRR | A: top-3 | B: P@3 | B: MRR | B: top-3 | Random P@3 |
|---|---|---|---|---|---|---|---|
| Q1 | 1.00 | 1.00 | 3, 8, 9 | 1.00 | 1.00 | 3, 9, 8 | 0.90 |
| Q2 | 1.00 | 1.00 | 5, 8, 9 | 1.00 | 1.00 | 5, 9, 8 | 0.90 |
| Q3 | 0.67 | 1.00 | 6, 9, 5 | 0.67 | 1.00 | 6, 9, 1 | 0.60 |
| Q4 | 1.00 | 1.00 | 1, 9, 8 | 1.00 | 1.00 | 1, 9, 8 | 0.90 |
| Q5 | 0.33 | 0.33 | 3, 7, 6 | 0.67 | 0.50 | 3, 6, 9 | 0.60 |
| Q6 | 0.67 | 1.00 | 8, 6, 9 | 0.67 | 1.00 | 9, 8, 6 | 0.60 |
| **Mean** | **0.78** | **0.89** | | **0.83** | **0.92** | | **0.75** |

## Hand-built query vectors (single-step, approved approach 2026-11-16)

32 Y/N dims in bank order: 0 Most Favored Nation, 1 Non-Compete,
2 Exclusivity, 3 No-Solicit Of Customers, 4 Competitive Restriction
Exception, 5 No-Solicit Of Employees, 6 Non-Disparagement,
7 Termination For Convenience, 8 Rofr/Rofo/Rofn, 9 Change Of Control,
10 Anti-Assignment, 11 Revenue/Profit Sharing, 12 Price Restrictions,
13 Minimum Commitment, 14 Volume Restriction, 15 Ip Ownership Assignment,
16 Joint Ip Ownership, 17 License Grant, 18 Non-Transferable License,
19 Affiliate License-Licensor, 20 Affiliate License-Licensee,
21 Unlimited/All-You-Can-Eat-License, 22 Irrevocable Or Perpetual License,
23 Source Code Escrow, 24 Post-Termination Services, 25 Audit Rights,
26 Uncapped Liability, 27 Cap On Liability, 28 Liquidated Damages,
29 Insurance, 30 Covenant Not To Sue, 31 Third Party Beneficiary.
Rule: a bit is 1 only if the query explicitly asks for that clause;
silence = 0.

- Q1: 00000001000000000000000000010000 — dim 7 Termination For
  Convenience ("walk away from easily"), dim 27 Cap On Liability
  ("maximum payout is limited"). Liquidated Damages stays 0: a cap is
  not pre-agreed damages.
- Q2: 01100000000000000000000000000000 — dim 1 Non-Compete, dim 2
  Exclusivity.
- Q3: 00000000000000000100001000000000 — dim 17 License Grant (a licence
  must be granted to be irrevocable), dim 22 Irrevocable Or Perpetual
  License ("can't be taken away").
- Q4: 00000000010000000000000001000000 — dim 9 Change Of Control
  ("buyout triggers something"), dim 25 Audit Rights.
- Q5: 00000001000000000000000010000000 — dim 24 Post-Termination
  Services ("obligations that survive after termination"), dim 7
  Termination For Convenience ("an easy way out").
- Q6: 00000000000100010000000000000000 — dim 11 Revenue/Profit Sharing,
  dim 15 Ip Ownership Assignment ("own the IP created").

## Results (run 2026-11-16, ties broken by contract index)

Means: A P@3 0.78, MRR 0.89 | B (oracle) P@3 0.83, MRR 0.92 | random P@3 0.75.
Full per-query cosine/Jaccard values in
`~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-pilot/retrieval_results.json`.

Verdict: mixed, not a clean pass.
- MRR is the real signal: A 0.89 (first strict-relevant at rank 1 on 5 of 6
  queries) vs random ~0.45. P@3 barely beats random (0.78 vs 0.75) because
  with 2-3 strict-relevant docs in a 10-doc corpus, a random top-3 already
  averages 0.75 strict — P@3 cannot discriminate at this scale.
- A is close to B (0.78 vs 0.83 P@3; 0.89 vs 0.92 MRR): the oracle ceiling is
  barely higher, so the bottleneck is the representation/similarity itself,
  not just answering errors. Even with perfect labels, cosine on sparse
  32-bit vectors only reaches P@3 0.83.
- Q5 failed as designed (A P@3 0.33, MRR 0.33): the Post-Termination
  over-firing puts contracts 0/3/8 too high, and contract 7 — which has
  NEITHER category in ground truth — ranked 2nd on a single false-alarm
  Post-Termination bit. Cosine's length normalisation rewards near-empty
  contracts: one matching bit in a 1-bit contract scores 0.707, above a
  dense contract matching both bits (contract 6: 0.535). Contract 7 in a
  top-3 also breaks the design's own pass criterion (2/4/7 stay out).
- Q4 looks perfect (P@3 1.00) despite the known miss of contract 8's
  Change Of Control: contract 8 still ranks 3rd on its Audit Rights bit
  alone, because the field is thin. Same for Q6 (contract 9 ranks 3rd
  despite the missed Revenue/Profit Sharing). The misses cost ranking
  position, not P@3 — MRR/top-3 forgiving at this scale.
- All predicted strict sets matched the design doc's pre-registered claims
  (Q1 [3,8,9], Q2 [5,8,9], Q3 [6,9], Q4 [1,9], Q5 [0,3,6,8,9] vs GT
  [6,9], Q6 [8]).

Implication for the paper: the pilot is end-to-end complete (answering +
retrieval both measured), but the retrieval claim is "works on 5 of 6
queries, fails on the Post-Termination stress test, and cosine on sparse
binary vectors is itself a weak ranker — even the oracle stalls at 0.83
P@3". The next step is a better similarity (e.g. coverage-first ranking
or learned weights), not just better answering.
