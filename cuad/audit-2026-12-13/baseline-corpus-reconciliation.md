# Item 4 — Baseline corpus reconciliation (§6.3, Table 4, Figure 8, abstract retrieval)

Audit of revised draft 2026-12-13 (`cuad-paper/build_paper.py`, `cuad-paper/make_figures.py`,
PDF `cuad-paper-2026-12-13.pdf`). Zero model calls; every value below was read from or
recomputed against the named score file by `audit_numbers.py` in this folder.
Machine-readable version: `baseline-corpus-reconciliation.json`.

Query set for **every** retrieval number in scope: the same 10 hand-set lawyer queries,
strict relevance (both fired categories present in GT labels), coverage-first ranking
for QA. Corpora: test = 270 held-out contracts (`cuad-v5/split_v5.json` test split of
100–509), 410 = dev+test (100–509), 510 = full corpus. Answer versions: broad-A
(510 pass), v5 (4 categories re-answered), v5.1 (v5 with Volume reverted to broad-A).

## Headline finding: §6.3 / Figure 8 numbers are test-270 numbers labelled "410 contracts"

Every number printed in §6.3 and plotted in Figure 8 comes from the **`test` block**
of `cuad-v5/e5_bm25_baseline.json` (270 contracts), **not** its `410` block — while
the prose, caption, and figure axis all say 410:

- §6.3 text (build_paper.py:960): "the same 10 queries, **the same 410 contracts**,
  the same strict relevance."
- Figure 8 caption (build_paper.py:976): "Pilot retrieval baselines **on the test set
  (10 queries, 410 contracts**, strict relevance)."
- Figure 8 y-axis (make_figures.py, fig8): "Score (**test, 10 queries, 410 contracts**)".
  The bars themselves are read from `e5_bm25_baseline.json["test"]`.
- The score file's own `meta.method` also says "same 410 contracts", and both
  producer scripts (`e5_bm25_baseline.py`, `e5_bm25_onnx.py`) carry that line in
  their docstrings — but both scripts compute **both** corpora
  (`for name, indices in (("410", idx410), ("test", test))`), and the paper
  consistently uses the test block.

### §6.3 printed values vs the two file blocks

| §6.3 printed (labelled 410) | `test` block (270) in file | `410` block in file | Verdict |
|---|---|---|---|
| E5 P@3 0.200, MRR 0.410 | 0.200 / 0.410 | 0.133 / 0.390 | printed = **270** |
| BM25 P@3 0.400, MRR 0.525 | 0.400 / 0.525 | 0.433 / 0.637 | printed = **270** |
| QA coverage P@3 0.733, MRR 0.817 | 0.733 / 0.817 | 0.667 / 0.792 | printed = **270** |
| QA ONR(MRR) 0.733; E5 0.142; BM25 0.309 | 0.733 / 0.142 / 0.309 | 0.694 / 0.103 / 0.467 | printed = **270** |
| QA+BM25 RRF P@3 0.733, MRR 0.850 | 0.733 / 0.850 | 0.633 / 0.808 | printed = **270** |
| nDCG@10 QA 0.721 → RRF 0.692 | 0.721 → 0.692 | 0.685 → 0.703 | printed = **270** (on 410 RRF nDCG *rises*) |
| v5.1 cross-ref P@3 0.767, MRR 0.850 | `score_v5.1.json` test (270): 0.767 / 0.850 | `score_v5.1.json` 410: 0.700 / 0.817 | correctly test |

Full precision for both blocks (all four methods, P@3/MRR/nDCG@10/ONR/random) is in
the JSON (`file_blocks`). Figure 8's bar labels (2 dp) are the same test-block values:
E5 0.20/0.41/0.22, BM25 0.40/0.53/0.36, QA 0.73/0.82/0.72, RRF 0.73/0.85/0.69.

**Correct label:** §6.3 and Figure 8 should read "10 queries, **270 held-out test
contracts**" (the numbers are right; the corpus label is wrong). If 410 is wanted
instead, the values must be replaced by the 410 column above — note two qualitative
claims flip on 410: BM25 MRR rises to 0.637 (gap to QA narrows), and RRF nDCG@10
*improves* on QA (0.685 → 0.703) instead of falling. The "QA above both baselines"
claim holds on both corpora.

## The 0.733 / 0.817 / 0.721 row under both labels — resolved

It is one row, not two: **v5 answers, test corpus (270)**.

- Table 4 labels it correctly: "v5 test (n=270)" 0.733 / 0.817 / 0.721,
  ONR(MRR) 0.733, ONR(P@3) 0.690 — exact match to
  `cuad-v5/score_v5_test.json` → `test.retrieval.means`.
- §6.3 prints the same P@3/MRR/nDCG as "QA coverage" under the "410 contracts"
  label, sourced from `e5_bm25_baseline.json["test"]["QA_coverage"]`, which the
  producer script copies verbatim from `score_v5_test.json["test"]`
  (verified: means dicts are exactly equal; likewise the 410 QA_coverage block
  equals `score_v5_test.json["410"]` = 0.667/0.792/0.685).
- So the 410-labelled occurrence is the mislabel; there is no 410-corpus row with
  these values anywhere in the files. The actual v5-on-410 row is
  0.667 / 0.792 / 0.685, ONR(MRR) 0.694, ONR(P@3) 0.611.

Provenance cross-checks (all pass, in JSON `provenance_checks`): E5/BM25/RRF test
top-3 contract indices all lie inside the test split; 410 top-3s all inside 100–509;
per-query `n_strict` in the test block matches `score_v5.1.json` test queries and in
the 410 block matches its 410 queries. The test block really is a re-ranking within
the 270 (BM25 IDF / E5 doc matrix restricted to the subset), not a slice of the 410
ranking.

Answer-version note (correctly disclosed in §6.3): the QA side of §6.3/Figure 8 is
**v5**, not v5.1 — RRF fuses BM25 with the v5 coverage ranking. E5/BM25 themselves
have no answer version. §6.3 states this accurately; only the corpus size is wrong.

## Abstract retrieval comparison — resolved

Abstract: "P@3 0.767 and MRR 0.850 **on held-out test** … scores above a dense
baseline (E5, P@3 0.200) and a lexical baseline (BM25, P@3 0.400) on the same
10 queries."

- 0.767/0.850 = v5.1, test 270 (`score_v5.1.json` test retrieval). ✓
- E5 0.200 / BM25 0.400 = `e5_bm25_baseline.json` **test** block (270), not the
  410 block (0.133 / 0.433). So despite §6.3's "410" label, the abstract comparison
  is in fact **corpus-matched at 270** — the feared 270-vs-410 mismatch does not
  exist in the numbers, only in §6.3/Figure 8's labelling.
- Residual mismatches in the abstract sentence: (a) it does not state the baselines'
  corpus, so a reader following §6.3 will believe they are 410 numbers — fix by
  adding "on the same held-out test set" or fixing §6.3's label; (b) answer-version
  asymmetry is invisible: QA number is v5.1 while the baseline file's QA row is v5
  (E5/BM25 values themselves are version-free, so the comparison QA-vs-E5/BM25 is
  clean; only a reader comparing against §6.3's QA 0.733 needs the v5/v5.1 note,
  which §6.3 does give).
- Oracle 1.000: stored oracle P@3/MRR = 1.0 in every block. ✓

## Table 4 — every row verified, labels correct

Table 4 is hand-typed in build_paper.py:918–932; all rows match their files exactly
at 3 dp (JSON `table4`):

| Row as printed | Source file / block | Corpus | Version | Match |
|---|---|---|---|---|
| 510 (broad-A) 0.567/0.745/0.637, ONR 0.628/0.496 | `cuad-510/score_510.json` retrieval.means | 510 | broad-A | ✓ |
| v5 test (n=270) 0.733/0.817/0.721, ONR 0.733/0.690 | `cuad-v5/score_v5_test.json` test | 270 | v5 | ✓ |
| v5.1 test (n=270) 0.767/0.850/0.728, ONR 0.782/0.728 | `cuad-v5/score_v5.1.json` test | 270 | v5.1 | ✓ |
| v5.1 (410) 0.700/0.817/0.692, ONR 0.730/0.650 | `cuad-v5/score_v5.1.json` 410 | 410 | v5.1 | ✓ |
| Oracle 1.000/1.000/1.000 | oracle fields, all blocks | — | GT | ✓ (nDCG oracle not stored; 1.000 by construction) |
| Random 0.141/0.313 | `score_v5.1.json` test random | 270 | — | ✓ caption attributes correctly; caption's 510 random 0.140/0.314 also verified |

Adjacent (not in item-4 scope, flagged because it touches the same row): §6.1's
precision-weighted sentence ("nDCG@10 0.730 vs 0.721; slightly negative on the 410")
comes from `cuad-v5/score_v5_weighted.json`, whose unweighted test row is the **v5**
row (0.733/0.817/0.721) — so that comparison is v5-based inside a v5.1 paragraph.
Values themselves verify (weighted test nDCG 0.730, P@3/MRR unchanged; 410 weighted
nDCG 0.672 < unweighted 0.685). It needs a "v5" qualifier, not new numbers.

## Bottom line for item 4

1. **Mislabelled:** §6.3 prose, Figure 8 caption, Figure 8 axis, and
   `e5_bm25_baseline.json` meta all say 410; the numbers are 270-test. Fix the label
   (recommended — test is the cleaner corpus) or swap in the 410 values above.
2. **Not mismatched:** abstract 0.767 vs E5 0.200 / BM25 0.400 is corpus-matched
   (all 270); Table 4 is fully correct as printed.
3. **Version caveat already disclosed:** §6.3/Figure 8 QA = v5; abstract/Table 4
   headline QA = v5.1. Keep the disclosure when fixing the corpus label.
