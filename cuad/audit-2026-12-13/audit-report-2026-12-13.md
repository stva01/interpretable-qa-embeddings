# CUAD audit run — report (2026-12-13)

Ordered as requested: items 4, 5, 6 first, then 1, 2, 3, 7, 8, 9, 10, 11, 12,
then written questions. Zero Muse answering/judging calls were run; nothing
was tuned on the 270 test set. Every number below traces to a named file in
this folder (`cuad-audit-2026-12-13/`) or the score files it cites.
Unfavourable results are reported as-is.

## Item 4 — Baseline corpus reconciliation (`baseline-corpus-reconciliation.md/.json`)

**The big mismatch is a label, not a number.** Every number in §6.3 and
Figure 8 comes from the `test` block (270 contracts) of
`cuad-v5/e5_bm25_baseline.json`, while §6.3 prose, the Figure 8 caption/axis,
and the file's own meta all say 410. Printed E5 0.200/0.410, BM25
0.400/0.525, QA 0.733/0.817, RRF 0.733/0.850 and nDCG 0.721→0.692 are
test-270 values. True 410 values: E5 0.133/0.390, BM25 0.433/0.637, QA
0.667/0.792, RRF 0.633/0.808, nDCG 0.685→0.703 — note RRF nDCG *rises* on
410, flipping that sentence. Fix: relabel §6.3/Figure 8 to the 270 held-out
test (numbers are right), or swap in the 410 values.

- The 0.733/0.817/0.721 row is one row: v5 answers, test 270
  (`score_v5_test.json`, copied into the baseline file's test QA_coverage).
  Table 4 labels it correctly; §6.3's 410 label is the error. v5-on-410 is
  0.667/0.792/0.685.
- Abstract 0.767/0.850 (v5.1 test) vs E5 0.200 / BM25 0.400 is
  corpus-matched at 270; no numeric mismatch, but the abstract should state
  the baselines' corpus.
- Table 4 is fully correct. Adjacent flag: §6.1's weighted sentence
  (0.730 vs 0.721) is v5-based inside a v5.1 paragraph; needs a "v5"
  qualifier.

## Item 5 — Timeline audit (`timeline-audit.md`)

- **Volume revert after test results: evidenced.** 2026-12-04 UTC: dev
  scored 14:50 (Volume 0.464 vs 0.638 baseline), test scored 15:06 (0.500 vs
  0.574), revert discussion 16:31–16:35, `swap_volume_v51.py` 16:34:48,
  `score_v5.1.json` 16:35:13.
- **v5.1 specified after test: evidenced.** No pre-test fallback contingency
  exists in triage/framing. v5.1 is a post-hoc, test-informed composite —
  mitigated by separate reporting, unedited v5 numbers, zero new answering,
  and Satva's explicit instruction to reuse older numbers. The paper must
  keep saying this plainly.
- **Q1–Q6 written after pilot errors: evidenced** (2026-11-16; Q5 built on
  known Post-Termination over-firing, Q4/Q6 on known misses), fixed before
  alpha/510/v5.
- **Q7–Q10 pre-registration: unknown.** First appear 2026-11-25 in alpha
  retrieval; no prior design record found. Cherry-picking is not supported:
  adding them lowered mean P@3 0.834 → 0.767.

## Item 6 — Number consistency (`number-consistency-audit.md/.json`)

Only two mismatches in abstract + Tables 1–4:

1. **High: Table 2 κ column is all "—"** (41 rows, PDF-confirmed) while the
   caption claims κ values. Cause: build reads `per_category[c].get("kappa")`;
   κ lives under `kappa.per_category`. Same bug in Appendix C1. Figure 2 is
   unaffected except its caption κ 0.310 for Price Restrictions (file:
   0.315).
2. **Low: abstract "13,101 annotations"** traces to no local file
   (`CUAD_v1.json`: 13,823 spans / 6,702 positive pairs); it is the external
   Atticus sum.

Verbatim counts verified by recount and quote-in-contract recheck:
3,535 = all-41 YES, v5.1 test 270 (3,535/3,535 found); 1,919 = its
binary-32 subset; 6,859 = all-41 YES, broad-A 510 (6,859/6,859 found);
3,808 = its binary-32 subset. Everything else in abstract/Tables 1–4
verifies against named score files.

## Item 1 — Broad-A retrieval, same 270 split (`score_broadA_retrieval_270.json`)

Coverage-first, strict relevance, 10 hand-set queries. Implementation first
reproduced known values exactly (v5.1 test270 0.767/0.850/0.728; v5
0.733/0.817/0.721).

| Corpus | Version | P@3 | MRR | nDCG@10 | Q5 Post-Term. P@3/MRR/nDCG |
|---|---|---|---|---|---|
| test270 | broad-A | 0.700 | 0.733 | 0.672 | 0.333/0.500/0.224 |
| test270 | v5 | 0.733 | 0.817 | 0.721 | 0.667/1.000/0.596 |
| test270 | v5.1 | 0.767 | 0.850 | 0.728 | 0.667/1.000/0.651 |
| 410 | broad-A→v5.1 | 0.633→0.700 | 0.742→0.817 | 0.643→0.692 | 0.333/0.500/0.217 → 0.667/1.000/0.562 |

Same-split before/after for the Post-Termination fix is now measured: gains
concentrate in Q5 (nDCG +0.427) and Q7; v5→v5.1 gain is Q1 P@3 only.

## Item 2 — Ranking ablation (`score_ranking_ablation.json`)

Deterministic keys stated in file. P@3/MRR/nDCG@10:

| Corpus/src | Coverage | Cosine | Jaccard |
|---|---|---|---|
| 270 v5.1 | **0.767/0.850/0.728** | 0.567/0.581/0.495 | 0.467/0.554/0.364 |
| 270 oracle GT | **1.000/1.000/1.000** | 0.700/0.753/0.729 | 0.533/0.655/0.582 |
| 410 v5.1 | **0.700/0.817/0.692** | 0.433/0.550/0.466 | 0.400/0.456/0.339 |
| 410 oracle GT | **1.000/1.000/1.000** | 0.633/0.703/0.702 | 0.533/0.654/0.534 |

"Cosine misleads" is now measured, including with oracle vectors. Caveat
measured too: coverage has 3 primary buckets; mean top bucket 38.5 docs on
270, so the cosine secondary key does the real ordering inside it.

## Item 3 — Bootstrap CIs (`score_bootstrap_cis.json`)

10,000 resamples, seed 20261213, percentile intervals.

- Binary-32 micro-F1 v5.1 test270: **0.832 [0.817, 0.846]**; broad-A 510:
  **0.824 [0.813, 0.834]**.
- Paired Post-Termination delta broad-A→v5.1 (same 270): 0.661→0.765,
  **Δ +0.104 [0.042, 0.169], P(Δ≤0)=0.0005**.
- Retrieval query-bootstrap v5.1 270: P@3 0.767 [0.633, 0.900], MRR 0.850
  [0.700, 1.000], nDCG 0.728 [0.604, 0.841]. Only 10 queries; widths
  ~0.24–0.30 are a lower bound on uncertainty.

## Item 7 — Baselines on 270 (`score_baselines_270.json`)

| Method (270) | P@3 | MRR | nDCG@10 |
|---|---|---|---|
| E5 mean-pooled | 0.200 | 0.410 | 0.217 |
| BM25 | 0.400 | 0.525 | 0.361 |
| QA broad-A / +RRF | 0.700/0.733 | 0.733/0.850 | 0.672/0.704 |
| QA v5 / +RRF | 0.733/0.733 | 0.817/0.850 | 0.721/0.692 |
| QA v5.1 / +RRF | **0.767/0.733** | **0.850/0.833** | **0.728/0.700** |

Null, plainly: RRF with BM25 does not beat QA v5.1 alone on 270. Larger
dense model not downloaded/run here; `e5-large-v2` added as off-by-default
PC config/runbook option with labelled RAM/time estimates.

## Item 8 — Classifier baseline (`score_classifier_baseline_dev270.json`)

Train dev-140 only, thresholds by 5-fold OOF inside dev, test-270 binary-32:

| Model | Micro P/R/F1 | Macro F1 |
|---|---|---|
| TF-IDF OvR logistic | 0.400/0.742/**0.520** | 0.467 |
| Logistic on E5 doc vectors | 0.410/0.730/**0.526** | 0.402 |
| v5.1 QA embeddings | 0.822/0.841/**0.832** | 0.773 |

Interpretability cost is negative against this floor (−0.31 micro F1), but
caveats are real: 140 training docs, whole-contract features, one
pre-specified config. This is a dev-only floor, not a supervised ceiling;
Phase-3 train-240/chunk-level/tuned runs may close some gap.

## Item 9 — Provenance recovery (`provenance-recovery.md`)

Partial only. Evidenced: answering 2026-11-16→2026-12-04 by parallel agent
workers in the Muse agent environment, with per-pass dates. Model,
checkpoint and decoding are **not recorded anywhere** searched. Do not write
"a Claude model" — no Claude/Anthropic evidence was found; Muse ≠ Claude.
Paper-safe wording is supplied in the file. No credentials encountered.

## Items 10–12 — Model-call items, prepared not run (`model-call-items-plan.md`)

- **10. Old-10 B/C control:** ready (`queries_old10.json`,
  `config_old10.json`, isolated outputs, dry-run verified). 20 calls,
  ~58k input tokens. Exploratory vs the frozen 80-query Phase 2; B-bank
  wording must match Phase 2.
- **11. Pinned re-run test-270:** ready script reusing exact chunk files;
  861 chunk-calls, ~6.28M input tokens measured. API cost formula with
  labelled illustrative tiers; Ollama 7–8B estimate 18–36 h on Satva's PC
  (pilot first). Resolves replication/variance; does not resolve bank prior
  exposure or Volume-swap provenance.
- **12. Quote-support audit:** sample drawn, not judged
  (`quote-audit-sample.json`, seed 20261213): 100 YES = 70 TP + 30 FP
  oversampled, all 32 categories, 50 flagged for Satva hand-check, rubric +
  blinded judge script dry-run verified.

Blocker for all three: one pinned model decision (ideally identical across
10/11/12 and Phase 2 B/C), plus B-bank wording pin.

## Written questions (`written-questions.md`)

- **Contamination:** no non-CUAD contract corpus in workspace. No
  memorization evidence found (verbatim 6,859/6,859 at 510; early
  non-verbatim quotes near-verbatim, party-correct, no outside citation),
  but CUAD/SEC data is public and verbatim ≠ dependence — contamination is
  neither confirmed nor ruled out without new labelled non-CUAD data.
- **Label noise, five worst test categories** (Price 0.276, MFN 0.316, CRE
  0.531, Volume 0.574, Uncapped 0.655): triage covers only Price + Volume.
  Price 8/11 allowed-set FPs genuine-looking (upper bound 8/16 predicted
  YES); Volume 11/22 FPs hard-cap/fee convention residue. MFN/CRE/Uncapped
  unknown from triage. No population rate is computable from triage design.
- **CRE census:** 31 predicted-YES quotes classified + 2 FNs = 29 contracts
  beyond either "four"; quotes/GT only, first-100 only.
- **11 non-contracts:** indices 7, 13, 58, 59, 60, 64, 66, 87, 88, 89, 90.
  Excluding them is immaterial: 510 all-41 F1 0.8828→0.8831, binary-32
  0.8241→0.8247 (`score_noncontract_impact.json`).

## Files

All score/audit files and scripts are in `cuad-audit-2026-12-13/`
(audit_numbers.py, audit_b_items_1_2_3_7.py, score_noncontract_impact.py,
audit_d_*.py). Mirrored to repo staging `cuad/audit-2026-12-13/` with
inventory regenerated; not pushed — parent pushes to satva-ai.
