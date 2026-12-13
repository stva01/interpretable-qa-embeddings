# CUAD Retrieval v2 — Frozen Pre-Registration Protocol (Phase 1)

Status: **frozen before any Phase 2 model call or retrieval run.** Date frozen:
2026-12-13. This document, `queries.json`, `qrels-validation.json`, and
`validation.md` in this folder constitute the Phase 1 deliverable. Any change
to a frozen element after Phase 2 results are seen must be logged as a
deviation and the affected analysis relabelled exploratory.

Phase 1 ran **no** query-answering or contract-answering model calls and pushed
nothing to GitHub. Query drafting as text was done by an agent and is disclosed
as such (§11).

## 1. Question and hypotheses

The paper's claim under test is that *asymmetric* question banks — one bank
phrased for contracts (passages), a different bank phrased for search requests
(queries) — encode queries into the same binary clause space better than
applying the contract-side questions to the query text (symmetric control),
and that retrieval over the resulting binary vectors is competitive with
standard text-retrieval baselines.

- **H1 (primary, asymmetry):** Condition B (asymmetric query bank) beats
  Condition C (passage-side questions applied to query text) on nDCG@10 over
  the 60 test queries. Test: paired bootstrap (§7). This is the single
  primary confirmatory test.
- **H2 (query-answering loss):** Condition B is close to Condition A
  (hand-set intended bits, the oracle query encoding). The A−B gap measures
  how much retrieval quality is lost by having a model answer the query bank
  instead of using the intended bits.
- **H3 (encoding quality):** Query-encoding precision/recall/F1 against the
  intended bits is higher for B than for C.
- **H4 (baselines, secondary):** Condition B is competitive with or beats
  BM25 and E5 chunk max-similarity on nDCG@10 (paired bootstrap, secondary
  family, §7).

Null results are reportable outcomes; §10 fixes in advance what each outcome
does to the claims.

## 2. Corpus and passage vectors

- **Primary corpus:** 410 contracts — CUAD indices 100–509, i.e. the
  `cuad-v5/split_v5.json` dev (140) + test (270) contracts. Passage vectors
  are the existing **v5.1** answers (`cuad-v5/answers_v5.1_*.json`), restricted
  to the **32 binary dimensions** below. The first 100 contracts (0–99) are
  excluded as contaminated (question wording was tuned on them).
- **Sensitivity corpus:** all 510 contracts. Because v5.1 vectors exist only
  for the 410, the 510 analysis requires answering the first 100 contracts
  with the frozen v5.1 bank in Phase 2 and is labelled sensitivity only,
  never primary. Per-query strict counts on 510 are already in
  `qrels-validation.json`.
- **Dimensions (32, bank order):** the `cuad-v5/questions_v5.1.json` question
  order with the nine value categories removed (Document Name, Parties,
  Agreement Date, Effective Date, Expiration Date, Governing Law, Notice
  Period To Terminate Renewal, Renewal Term, Warranty Duration). The exact
  order is recorded as `dimension_order` in `queries.json` and is the order
  of every `intended_bits` vector.
- **Ground truth (qrels only, never an input to ranking):** a category is
  present in a contract iff its CUAD QA entry has `is_impossible` false and at
  least one answer with non-empty text; category name = qa id split on `__`,
  element [1].
- Naming caution: *query* dev/test (§3) and the v5 *contract* dev/test split
  are different splits. Primary evaluation is the 60 test **queries** over
  the full 410-contract corpus. A contract-test-only (270) corpus restriction
  may be reported as a secondary sensitivity.

## 3. Queries

80 natural lawyer-style queries in `queries.json`: 20 single-clause, 40
two-clause, 20 three-clause. Intended categories come only from the 32 binary
dimensions; each dimension is intended in exactly 5 queries (160 intended
slots = 32 × 5). Single-clause queries use the 20 rarest/mid-prevalence
dimensions so singles are not saturated by very common categories (e.g.
Anti-Assignment, GT prevalence 303/410, appears only in combinations).
Exactly 20/80 queries contain an intended category name verbatim
(case-insensitive substring; 5 single / 10 two / 5 three); 60/80 avoid all
intended names verbatim, and no query contains a non-intended dimension name
verbatim. Per query: `id`, `text`, `intended_categories` (bank order),
`intended_bits` (32-length 0/1), `stratum`, `clause_count`, `split`,
`verbatim_name`, `replaceable`.

- **Query split (frozen):** 20 dev / 60 test, stratified by stratum
  (dev = 5 single, 10 two, 5 three). Seed **20261213**; method: within each
  stratum, ids in id order shuffled with
  `random.Random(20261213*10+clause_count)`, first 25% are dev. Dev queries
  are for pipeline debugging and any bank/prompt checks; the confirmatory
  evaluation is on the 60 test queries. Dev results are reported separately
  and never pooled into the primary test.
- **Replaceable subset:** 20 queries flagged `replaceable` (stratified by
  stratum × split: single 1 dev/4 test, two 3 dev/7 test, three 1 dev/4 test;
  seed 20261214, method in `queries.json` metadata). Replacement rule in §9.
- **Combination selection disclosure:** pair/triple combinations were chosen
  with a seeded search (seed 20261213) over aggregate CUAD ground-truth
  co-occurrence counts on the 410 corpus so every query has a non-empty
  strict-relevant pool with strict counts in a usable range; semantically
  contradictory pairings (Cap On Liability + Uncapped Liability, Ip Ownership
  Assignment + Joint Ip Ownership, Unlimited license + Volume Restriction)
  were excluded. This is a design-time use of aggregate label counts to avoid
  empty qrels; it must be disclosed in the paper. Wording was not tuned on
  any retrieval result (none existed).

## 4. Conditions

All three conditions rank the **same** 410 v5.1 passage vectors with the
**same** ranking function (§5). Only the query vector differs.

- **A — hand-set intended bits (oracle encoding):** query vector =
  `intended_bits` from `queries.json`, fixed at query creation.
- **B — asymmetric query bank, model-answered:** a query-side question bank,
  one yes/no question per dimension phrased about the *search request*
  (e.g. of the form "Does this request ask for contracts in which …?"),
  answered by the Phase 2 model on the query text alone. The exact bank,
  prompt, and parsing rule are pinned in Phase 2 (§8) **before** any test
  query is answered; bank/prompt development may use dev queries only.
- **C — symmetric control:** the 32 passage-side v5.1 questions applied
  verbatim to the query text as if the query were a contract passage, same
  model and decoding settings as B as far as the interface allows; any
  unavoidable difference (e.g. evidence-quote instruction) is logged in the
  pinning record. C isolates the effect of question-bank asymmetry: B and C
  differ only in how the questions are phrased for the query side.

Answer parsing (B and C): a dimension's bit is 1 iff the parsed answer is an
affirmative yes under the pinned parsing rule; unparseable/refused answers
are bit 0 and counted and reported per condition, never re-asked with a
changed prompt on test queries. If a query vector is all zeros, its scores
are all 0, ranking falls to the tie-break rule, and the query is **retained**
in all primary metrics (it is an encoding failure, not missing data); a
sensitivity excluding all-zero query vectors may be reported alongside.

## 5. Ranking function

**Primary: rarity-weighted coverage.**

score(q, d) = Σ_i w_i · q_i · d_i ⁄ Σ_i w_i · q_i,

where q is the query bit vector (condition A, B, or C), d is the contract's
v5.1 binary passage vector, and the rarity weights are frozen as

w_i = ln((N+1)/(df_i+1)) + 1,  N = 410,

with df_i = number of the 410 corpus contracts whose **v5.1 predicted**
passage vector has bit i = 1 (yes-counts from `answers_v5.1_*.json`). The
weight source is deliberately the predicted corpus vectors — the deployable
analogue of corpus IDF — **not** ground-truth prevalence, so no label
information enters ranking. The numeric weights computed at freeze time are
tabulated in `validation.md` and `qrels-validation.json`
(`category_stats[*].idf_weight`); Phase 2 must use those numbers (recomputation
from the same answer files must match; a mismatch is a deviation to log).
If Σ_i w_i·q_i = 0 (all-zero query vector), score is defined as 0 for all d.

**Tie-breaking (frozen):** sort by descending score, then by ascending
SHA-256 hex digest of the string `20261213|<query_id>|<contract_index>`.
This is deterministic and reproducible but uncorrelated with relevance, so
tied blocks are ordered as if at random rather than by CUAD contract order.
Sensitivity: contract-index-ascending tie-break. The share of the top-10
boundary affected by ties should be reported as a diagnostic.

**Sensitivity ranking functions** (same conditions, reported alongside, never
substituted for the primary after seeing results): (i) unweighted coverage,
Σ_i q_i·d_i ⁄ Σ_i q_i; (ii) cosine similarity between q and d.

## 6. Metrics

Graded relevance: grade(q, d) = number of q's intended categories present in
CUAD ground truth (0..k, k = clause count). Strict-relevant means grade = k.
Full qrels are in `qrels-validation.json`.

- **Primary metric: nDCG@10** with gain 2^grade − 1, IDCG from the ideal
  grade ordering over the corpus, averaged over queries.
- **Secondary metrics:** Recall@10 and Recall@20 (strict-relevant retrieved /
  total strict-relevant), P@5 (strict), MRR (first strict-relevant), and
  strict P@3 (continuity with the v5.1 retrieval reporting). All averaged
  over queries; per-stratum breakdowns reported for the primary metric.
- **Query-encoding metrics (B and C vs intended bits):** precision, recall,
  F1 — micro over all query×dimension cells and macro per query — plus
  exact-match rate and a per-dimension table in an appendix. A is exact by
  construction and is not scored.
- Metrics are computed on the 60 test queries for confirmatory claims; the
  same table on the 20 dev queries is reported separately as a sanity check.

## 7. Inference

- **Bootstrap over queries:** stratified by stratum (resample with
  replacement within each stratum, preserving stratum sizes: test 15/30/15),
  **10,000 resamples, seed 20261213**. Report percentile 95% CIs for each
  condition/baseline mean nDCG@10 (and secondary metrics where claimed).
- **Paired bootstrap** for B−C (primary), B−A, and B−each baseline: the same
  resampled query indices are used for both sides; report mean difference,
  percentile 95% CI of the difference, and a two-sided bootstrap p-value
  2·min(P(diff ≤ 0), P(diff ≥ 0)) with the +1/(resamples+1) correction.
- **Multiplicity:** B−C nDCG@10 on test queries is the single primary test
  (α = 0.05, two-sided). The B-vs-baselines family (H4) is secondary; if
  p-values are quoted for it, apply Holm correction within that family.
  Everything else is descriptive with CIs, no significance claims.
- Encoding F1 difference (B−C) uses the same paired stratified bootstrap over
  queries (macro-F1 difference).

## 8. Baselines

All baselines rank the same 410 contracts for the same query texts and are
scored with the same qrels/metrics. Baseline model choices are pinned before
any test-query evaluation; selection/feasibility checks use dev queries or
contract-side considerations only.

1. **BM25** over full contract text: k1 = 1.5, b = 0.75, lowercase
   alphanumeric tokens (`[a-z0-9]+`), query text as-is (matching the existing
   v5 baseline implementation in `cuad-v5/e5_bm25_baseline.py`). Library/
   implementation version recorded in the pinning record.
2. **E5 chunk max-similarity:** `intfloat/e5-base-v2` (the model already used
   in v5), contracts split into ≤512-token windows with 128-token overlap,
   `passage: ` prefix for chunks, `query: ` prefix for queries, mean-pooled
   L2-normalised chunk embeddings; contract score = **maximum** chunk cosine
   (this differs from the v5 mean-of-chunks doc vector and is the frozen v2
   definition). Checkpoint revision/hash and tokenizer recorded.
3. **Long-context embedder (if feasible):** a single embedding of the whole
   contract from a model with ≥8k-token context, chosen and pinned before
   test evaluation; record model, context limit, truncation rate on the 410
   corpus, and query/document prefixes. If infeasible (access, cost, context),
   record the reason and drop it — it may not be replaced by a different
   model after test results are seen.
4. **Cross-encoder reranker (top-50):** reranks the E5 top-50 candidate pool.
   For each candidate contract, the cross-encoder scores the query against
   that contract's top-3 chunks by E5 similarity; contract score = max chunk
   score; contracts outside the pool keep their E5 order below the pool.
   Model pinned before test evaluation.
5. **Optional LLM relevance scorer:** scores a candidate pool (union of
   top-20 from B, C, BM25, E5 per query) for relevance to the query text.
   Pool items are presented **order-blinded** (shuffled with a recorded seed,
   no method labels, no scores shown). Because it only ranks within the pool,
   its metrics are pool-restricted and reported separately, never compared
   head-to-head with full-corpus rankings. Record model, prompt, cost, and
   latency.

Hybrid/fusion variants (e.g. RRF of B with BM25) are exploratory only and
must be labelled as such.

### Model/prompt/decoding pinning template (Phase 2)

Phase 2 fills one record per model-using component (B, C, each baseline that
uses a model) **before** running it on test queries. No values are invented
in Phase 1; fields to record:

| Field | Value (Phase 2) |
|---|---|
| Component (B / C / baseline name) | |
| Provider and exact model identifier + version/snapshot date | |
| Access route (API / local weights + revision hash) | |
| Question bank / prompt text (full, verbatim; file + hash) | |
| System prompt, if any | |
| Temperature, top-p, max tokens, seed (if supported) | |
| Input construction (query text alone / chunking / prefixes / truncation) | |
| Output format requested and parsing rule (incl. unparseable handling) | |
| Retries on API/transport errors (count, backoff) — never content-based re-asks | |
| Date(s) run, operator, code version/commit or script hash | |
| Raw outputs archived at (path) | |
| Cost and latency totals | |
| Deviations from this protocol, if any | |

B and C must use the same model and decoding settings; any difference forced
by the interface is recorded in both records and disclosed in the paper.

## 9. Replacement rule for blind human-written queries

The 20 `replaceable` queries may be replaced, **before Phase 2 begins**, by
queries written by a human who is blind to the original query text, to all
results, and to corpus statistics. The writer receives only: the intended
categories, the stratum, the verbatim-name target for that slot (whether the
replacement should or should not name a category verbatim), and the
instruction to write a natural lawyer-style search request for contracts with
those clause types. Intended categories, stratum, split, and qrels are
unchanged by replacement (qrels depend only on intended categories). Each
replacement is logged (query id, date, writer identifier, original text
retained in the log) and `queries.json` is versioned; the frozen original
remains recoverable. If fewer than 20 are replaced, the actual number is
reported. A sensitivity comparing replaced vs agent-drafted subsets is
reported if any replacement occurs. No replacement may happen after any
Phase 2 output on any query has been seen by anyone involved in the
replacement decision.

## 10. Failure criteria and claim discipline

- **B ≤ C** (paired point estimate of B−C nDCG@10 ≤ 0 on test queries): the
  asymmetry claim is **dropped or reframed as a null result**; the paper may
  not present asymmetric banks as an improvement. If B−C > 0 but its 95% CI
  includes 0, the claim is "not established" (inconclusive), reported as such
  — not as support.
- **B far below A:** if A−B nDCG@10 > 0.10 (pre-specified materiality
  threshold), the conclusion is that **query answering is the bottleneck**,
  and the paper's framing must centre that finding rather than retrieval
  quality. Encoding macro-F1 for B below 0.80 is flagged the same way.
- **B below the best baseline** (BM25/E5) on nDCG@10: any practical-superiority
  claim over standard retrieval is dropped; B may still be discussed for
  interpretability/structure if the data support it.
- **No tuning on test:** no change to the query bank, prompts, ranking
  function, weights, baselines, or metrics may be made in response to test-
  query results. Development uses dev queries only. Anything changed after
  seeing test results makes the affected analysis exploratory and must be
  labelled so, with the frozen-protocol result still reported.
- All conditions, baselines, and metrics in §§4–8 are reported regardless of
  outcome; selective reporting of favourable strata/subsets is prohibited.
  Subset analyses beyond the pre-specified per-stratum breakdown are
  exploratory.

## 11. Disclosure

- Queries are **agent-drafted** (text drafting only; no model answered any
  query or contract in Phase 1). Intended categories were fixed at creation,
  before any Phase 2 output existed.
- Combination selection used aggregate ground-truth co-occurrence counts to
  avoid empty qrels (§3); single-clause strata favour rare dimensions. Both
  are design choices to disclose, with the replaceable-subset mechanism (§9)
  as the human-written robustness check.
- Negation/absence queries (e.g. "contracts with X but no Y") are **not** in
  the 80: positive-coverage ranking cannot express absence. They form a
  separate stress subset, designed and frozen before it is run (suggested
  size 12, semantics of intended relevance defined in its own note), reported
  separately and never pooled with the primary metrics.

## Appendix A. Validation summary (Phase 1)

Full detail in `validation.md`; per-query graded counts, strict contract
indices, and full qrels in `qrels-validation.json`; reproducible via
`python3 validate_qrels.py`. Headline numbers on the 410 corpus:

- 80 queries (20/40/20 by stratum), split 20 dev / 60 test, 20 verbatim-name,
  20 replaceable; every dimension intended in exactly 5 queries; no
  non-intended dimension name appears verbatim in any query.
- Strict-relevant counts: single min/median/max = 10/46/99; two = 7/14.5/78;
  three = 5/8/42; overall min 5, median 16, max 99. **Zero** queries have an
  empty strict pool; smallest graded pool (grade ≥ 1) is 10 contracts. No
  query required fixing after combination selection, and no wording was
  changed in response to any retrieval result (none was run).
- Frozen IDF weights (predicted-vector df, §5) range from 1.3316
  (Anti-Assignment, df 294) to 4.9392 (Source Code Escrow, df 7); full table
  in `validation.md`.
