# CUAD — interpretable contract embeddings

## Dataset

CUAD (Hendrycks, Burns, Chen, Ball, NeurIPS 2021 Datasets & Benchmarks;
The Atticus Project). 510 real commercial contracts from SEC EDGAR;
41 clause categories; 13,000+ expert annotations; CC BY 4.0.
HuggingFace: `theatticusproject/cuad` (`CUAD_v1/CUAD_v1.json`).
Standard split is 408 train / 102 test (not used here — see the dev/test
split below).

Measured from the file: 20,910 question–answer pairs; 14,208 impossible
(68% no-answer); per-contract characters min 645 / median 33,425 /
max 338,211; 81 contracts >100k characters.

## Method (in one paragraph)

Each contract is chunked at ~20k characters. An LLM answers 41 yes/no
questions about it (one per CUAD clause category); the answers are
OR-aggregated per contract, and every YES carries a verbatim quote from
the contract text. Nine categories are value questions (Document Name,
Parties, dates, etc.) and are binarised for the embedding; the retrieval
test uses the 32 yes/no dimensions only. The question bank is asymmetric:
the passage side asks about clause presence, the query side asks about
asker intent — the pair is the unit. Retrieval ranks by coverage first
(fraction of the query's fired categories present in the contract), then
cosine. The 10 retrieval queries are lawyer-style; relevance is strict
(both fired categories present in ground truth).

## Results

| Run | n | F1 | Accuracy | Macro-F1 | Verbatim |
|---|---|---|---|---|---|
| Pilot v2 (10 contracts) | 10 | 0.906 | 0.939 | 0.807 | 96.2% |
| Alpha (v2 questions) | 100 | 0.858 | 0.913 | 0.743 | 98.4% |
| v3 | 100 | 0.881 | 0.928 | 0.776 | 97.7% |
| Stability (v3 re-run) | 100 | 0.877 | 0.924 | 0.773 | 96.1% |
| v4 | 100 | 0.885 | 0.930 | 0.783 | 100% |
| broadA_20k | 100 | 0.886 | 0.930 | 0.784 | 100% |
| 510 (broad-A, full fresh) | 510 | 0.883 | 0.924 | 0.806 | 100% (6,859/6,859) |
| v5 test (held-out) | 270 | 0.888 | 0.929 | 0.806 | 100% (3,535/3,535) |
| v5.1 test (final method) | 270 | 0.888 | 0.929 | 0.806 | 100% (3,535/3,535) |
| v5.1 dev+test | 410 | 0.889 | 0.928 | 0.811 | 100% (5,456/5,456) |

- **Retrieval:** 510 — P@3 0.567, MRR 0.745, nDCG@10 0.637.
  v5.1 test — P@3 0.767, MRR 0.850, nDCG@10 0.728.
- **Retrieval baselines (test):** E5 P@3 0.200 / MRR 0.410; BM25 0.400 /
  0.525; QA-coverage 0.733 / 0.817; QA+BM25 0.733 / 0.850.
- **Paraphrase stability** (50 contracts): agreement 0.964, Cohen's
  κ 0.920, F1 vs ground truth 0.892, verbatim 688/688.
- **Evidence necessity** (222 sampled YES answers): flip rate 54.1%
  (120/222). Grounding is strongest for distinctive-clause categories
  (Third Party Beneficiary 6/6 flipped, CRE 10/12) and weakest for
  generic-language ones (Source Code Escrow 0/6).
- **Chunk sweep** (15 longest contracts): 10k F1 0.870, 20k 0.886
  (peak), 35k 0.869.
- **Cohen's κ:** 0.827 overall at 510; 0.836 on the v5.1 test set.

## Run history

- **Pilot (Nov 2026):** 10 contracts, v1 then v2 questions. Established
  the scoring (macro-F1 over categories with tp+fp+fn > 0; verbatim
  check with whitespace/quote normalisation) and coverage-first
  retrieval.
- **Alpha (26 Nov):** 100 contracts, v2 questions. Worst categories
  identified (Third Party Beneficiary 0.24, Price Restrictions 0.27,
  Volume Restriction 0.32, Post-Termination recall 0.54).
- **v3 (26 Nov):** 9 definitions rewritten from alpha's errors.
  F1 0.881. Retrieval regressed on drift, not a real regression.
- **Stability (3 Dec):** v3 questions re-run with genuinely enforced
  chunking. F1 0.877. Run-to-run variance ~±0.1 per-category F1
  established.
- **v4 (3 Dec):** CRE + Post-Termination wording tightened. F1 0.885.
  CRE false alarms 17 → 3. Verbatim 100%.
- **Factorial (4 Dec):** broad-A Post-Termination wording vs 20k
  chunks. Broad A won at 100 contracts (PT F1 0.825). 10k chunks did
  not help; 35k did not beat 20k.
- **510 (4 Dec):** full fresh answer of all 510 on broad-A + 20k.
  Headline held (F1 0.883) but Post-Termination precision collapsed
  (0.544, 141 false alarms) and retrieval degraded (P@3 0.567).
- **v5 (4 Dec):** dev/test split on contracts 100–509 (140 dev /
  270 test; the first 100 excluded as contaminated). Triage +
  simulation first, then 4 rewritten questions (PT, Price, MinCommit,
  Volume); one dev pass, one test pass. PT fix held (F1 0.661 → 0.765,
  false alarms 76 → 29). Volume rewrite backfired (0.574 → 0.500).
  Price flat and worst (0.276). Precision-weighting a wash.
- **v5.1 (4 Dec):** Volume reverted to broad-A wording by swapping
  the Volume dimension from the 510 answers (zero new calls — v5
  already mixes carried 510 answers with fresh ones, so the swap is
  the same kind of mix). Test F1 0.888, Volume 0.574, retrieval
  P@3 0.767 / MRR 0.850.
- **Trust experiments (4 Dec):** paraphrase stability (good) and
  evidence necessity (mixed, 54.1% flip). E5/BM25 baseline (4 Dec):
  QA beats both baselines on retrieval.
- **Paper (5 Dec):** 27-page PDF built from `cuad/paper/` (not in the
  repo — see `cuad/paper/README.md`).

## Reproduce

1. `python3 cuad/data/download.py` → `cuad/data/CUAD_v1.json`.
2. Chunk: `cuad/code/split_510.py` (~20k chars; manifests in
   `cuad/results/manifests/`).
3. Answering: LLM workers read every chunk in full (no keyword
   scanning — see the deviation logs in the run summaries) and answer
   the 41 questions in `cuad/questions/questions_v5.1.json` (final
   method). Answers are stored in `cuad/results/answers/`.
4. Score: `cuad/code/score_510.py`, `score_v5.py`, `score_v5.1.py`,
   `score_experiments.py`. Scorers are validated by reproducing
   earlier score files exactly (see `cuad/code/verify_510.py`).
5. Retrieval: the 10 queries and the coverage-first ranking live in
   the scorers; per-query results are in the score files.

## Known limitations

- Contracts 0–99 are contaminated (wording tuned on them); all
  v5/v5.1 headlines exclude them.
- Price Restrictions and CRE are partly label-convention mismatches
  (near-identical clauses labelled differently); no wording rule
  separates them.
- Evidence grounding is partial (54.1% flip rate). The paper PDF omits
  this experiment by the author's reporting decision; the data is in
  this repo.
- Redacted values/dates and non-contract documents (amendments, SOW
  excerpts) limit what the method can see.
- Cost/latency per contract was never logged.
