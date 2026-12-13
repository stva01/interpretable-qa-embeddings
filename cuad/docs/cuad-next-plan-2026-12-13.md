# CUAD paper — next plan of action

Date: 2026-12-13. Status: proposed, awaiting Satva's approval. No new model calls authorised by this document.

## Verdict

Do not submit the 27-page draft as-is. The answering result and failure-mode
reporting are real; the retrieval claim and the asymmetry claim are not yet
measured strongly enough. The fix is one properly designed query-side
retrieval experiment plus fair baselines and a reporting repair — not another
bank-wording round and not another 510 run.

Recomputed from existing score files (2026-12-13): on the 32 binary
dimensions only, v5.1 held-out test F1 is 0.832 (P 0.822, R 0.841), not the
all-41 headline 0.888. The 510 binary-32 F1 is 0.824. The nine value/date
categories score F1 0.954 on test. Binary-32 becomes the headline; all-41 is
secondary.

## Phase 0 — Reporting repair (0.5–1 day, zero new model calls)

- Swap the headline everywhere: binary-32 F1 0.832 (held-out test) first,
  all-41 0.888 second. Demote the 510 run to a full-corpus diagnostic.
- Verbatim quotes are provenance (the quote exists in the contract), not a
  correctness or evidence-grounding claim. Say exactly that.
- Model provenance audit: record everything actually known about the
  answering runs (dates, prompt files, chunking, aggregation). If the exact
  checkpoint was not recorded, state that plainly; do not invent a pin.
  Replace "workers" with a defined term (independent model answering calls).
- Fix figure order and duplicated captions, byline vs "we", LLM-use
  disclosure, and the code link (repo exists; public vs anonymised is a
  venue decision).
- Literature update from primary sources: CQG-MBQA (ICLR 2025), LISA,
  hierarchical QA embeddings, LEDGAR, ContractEval. Position the asymmetry
  against symmetric banks and distilled answering explicitly.

## Phase 1 — Freeze the retrieval protocol (0.5 day, before any run)

Pre-register in the repo: hypotheses, query set, relevance definition,
ranking rule, baselines, metrics, and success/failure criteria. No tuning on
the test queries.

- Corpus: the 410 contracts with v5.1 vectors (140 dev + 270 test).
  Sensitivity check on all 510 afterwards.
- Queries: 80 natural lawyer-style queries — 20 single-clause, 40
  two-clause, 20 three-clause; half avoiding category names verbatim.
  Ideally 20 written blind by a friend/mentor without the category list.
  Intended categories are fixed at creation time. Negation/absence queries
  go in a separate stress subset (binary presence cannot express NOT).
- Query conditions (the asymmetry test):
  A. hand-set intended bits (query-encoding ceiling);
  B. asymmetric query bank, model-answered (the proposed method);
  C. passage-side questions asked of the query text (symmetric control).
  B vs C is the asymmetry measurement. B vs A is the query-answering loss.
  Also report query-encoding P/R/F1 of B and C against intended bits.
- Ranking: rarity-weighted coverage as the primary score, frozen in
  advance; unweighted coverage and cosine as sensitivity analyses.
- Relevance: graded qrels from CUAD labels (grade = intended categories
  present). Primary nDCG@10; also Recall@10/20, P@5, MRR, strict P@3 for
  comparability. Bootstrap 95% CIs over queries; paired bootstrap for
  B vs C and B vs each baseline. Oracle is a diagnostic ceiling only.

## Phase 2 — Query-side run + fair retrieval baselines (2–3 days)

- Run B and C: 80 queries x 32 questions, batched per query. Pin and record
  model, date, prompts (hash), decoding settings. Note: passage vectors
  came from the earlier runs; B vs C is still a fair within-query-side
  comparison, and A bounds the loss.
- Baselines on the same queries/qrels: BM25; E5 chunk max-similarity
  (not window mean-pooling); one long-context embedder if it fits the
  laptop; BM25/dense top-50 + cross-encoder reranker. LLM relevance
  scoring only if token budget allows, on a candidate pool, order-blinded.
- Failure criteria, decided now: if B does not beat C, the asymmetry claim
  is dropped or reframed as design rationale. If B is far below A, query
  answering is the bottleneck and the paper says so.

## Phase 3 — Supervised baseline + official split (1 day, CPU)

- TF-IDF (word + char n-grams) one-vs-rest logistic regression:
  (a) train on first-100 + dev-140, test on the same held-out 270 —
  apples-to-apples with v5.1; thresholds tuned inside train only.
  (b) official CUAD split: train 408, test 102.
- Fetch the official split files, map to contract indices, and audit overlap
  with the first-100/dev contracts that shaped the bank. Existing answers
  scored on the official 102 are a comparability check with the overlap
  disclosed — not an untouched test. A clean official-test claim would need
  a bank developed only on official train; not worth it unless a venue
  demands it.
- Published CUAD/ContractEval numbers are cited with the task mismatch
  stated (span extraction / risk identification vs presence detection),
  never compared as if identical.

## Phase 4 — Rewrite to venue length (2 days)

- Lead with binary-32 answering, the asymmetry experiment, retrieval with
  CIs, and failure modes. Run history and full banks move to appendices.
- Claims ladder: claim retrieval competitiveness only if the CIs support
  it against the reranker/long-context baselines; otherwise claim the
  interpretability/auditability trade-off with measured costs.
- Reproducibility package: queries, qrels, prompts, scripts, provenance
  table for old runs, pinned settings for new runs, inventory updated.
- Mentor read + one mock-review pass against the original critique.

## Explicitly not doing

- No more bank-wording rounds, no 510 rerun, no new dataset, no
  distillation, no Price Restrictions chase, no evidence-grounding claim,
  no LLM scoring over the full corpus.

## Calendar reality

13–19 Dec: Phase 0 + Phase 1 only (trip starts 20 Dec). 20–28 Dec: no
work. The team paper's 4 Jan ARR deadline and GRE prep outrank this paper;
Phases 2–4 are 5–6 focused working days after those constraints, not a
four-week submission sprint. Submit only when all five hold: asymmetry
measured (B vs C), retrieval CIs reported, supervised baseline in,
binary-32 headline, literature current.
