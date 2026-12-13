# Item 6 — Number consistency audit (abstract + Tables 1–4)

Revised draft 2026-12-13 (`cuad-paper/build_paper.py` + PDF text). Every number in
the abstract and Tables 1–4 was checked against its named score file; Tables 1–3 are
generated programmatically in the build, Table 4 and the abstract are hand-typed, so
generated tables were verified by recomputing from per-category TP/FP/FN and checking
headline/per-category/verbatim internal consistency. Script: `audit_numbers.py`
(this folder). Machine-readable: `number-consistency-audit.json`.
Zero model calls; nothing tuned.

## Mismatches (complete list)

| # | Where | Paper value | File value | Source file | Severity |
|---|---|---|---|---|---|
| 1 | Table 2, κ (510) column, all 41 rows | "—" for every category (PDF-confirmed) | κ per category, e.g. Document Name 0.000, Parties 0.179, Price Restrictions 0.315 (full 41 in JSON; note Figure 2 caption prints κ 0.310 for Price Restrictions — file value 0.31495 rounds to 0.315, a further small mismatch outside Tables 1–4) | `cuad-510/score_510.json` → `kappa.per_category` | **High** — column is empty while caption claims "κ is 0.000 on Document Name and 0.179 on Parties". Cause: build_paper.py reads `per_category[c].get("kappa")`; κ lives under `kappa.per_category`, so every cell falls back to "—". Same bug in Appendix Table C1. Figure 2 reads the correct path and is unaffected. Fix: read `s510["kappa"]["per_category"][c]["kappa"]`. |
| 2 | Abstract (and §1/§3) "13,101 expert clause annotations" | 13,101 | Local `cuad-v5/CUAD_v1.json`: 13,823 answer spans; 6,702 positive (contract,category) pairs; 20,910 QA pairs | no score file | **Low** — unverifiable from local artifacts; 13,101 is the external Atticus table sum (noted in `cuad-asymmetric-question-banks-2026-11-15.md:132`). Not necessarily wrong, but it does not trace to a named file in the repo, unlike every other abstract number. |

That is all. No other abstract or Table 1–4 value disagrees with its file at the
printed precision. (§6.3/Figure 8 corpus mislabelling is item 4, reported in
`baseline-corpus-reconciliation.md`; Table 4 itself is correct.)

## Verbatim counts 3,535 / 1,919 / 6,859 / 3,808 — what each counts, verified

Recounted directly from answer files, and quotes independently re-verified as
occurring in the contract text (whitespace/curly-quote normalisation, lowercased):

| Count | Exactly what it counts | Recount | Quote-in-contract recheck |
|---|---|---|---|
| **3,535** | All-41 YES answers, v5.1 composite, held-out test 270 (`cuad-v5/answers_v5.1_test_*.json`, 270 files). = headline TP+FP (3,134+401) in `score_v5.1.json` test. Printed as 3,535/3,535 (abstract, §4.3, §4.5, Table 1). | 3,535 YES, all with non-empty evidence | 3,535 found, 0 not found |
| **1,919** | Binary-32 subset of the same 3,535 (YES in the 32 Y/N categories; §4.3). = pooled binary TP+FP (1,578+341). Remaining 1,616 are value-9 YES. | 1,919 | (subset of above) |
| **6,859** | All-41 YES answers, broad-A full-corpus pass, 510 contracts (`cuad-510/answers_510_*.json`, 510 files). = TP+FP (5,986+873) in `score_510.json`. Printed 6,859/6,859 (abstract, §4.1, §4.5, Table 1). | 6,859 YES, all with evidence | 6,859 found, 0 not found |
| **3,808** | Binary-32 subset of the 6,859 (§4.1). Remaining 3,051 are value-9 YES. | 3,808 | (subset of above) |

Also verified: Table 1's other verbatim cells — v5 test 3,513/3,513 (recount of
`answers_v5_test_<i>.json` over the 270 test indices: 3,513 YES, 1,897 binary) and
v5.1 (410) 5,456/5,456 (dev+test answer files: 5,456 YES). Early-run cells
(alpha 1228/1248, v3 1212/1241, stability 1221/1270, v4 1246/1246, broad-A
1257/1257) match their headline fields and denominators equal TP+FP in each file;
their numerators were not recounted from answer files (out of scope, denominators
and internal consistency check out).

## Abstract — every number

Verified against files (full table with sources in JSON `abstract`): 510 contracts;
41/32/9 categories; v5.1 = 38 carried + 3 re-answered; 270 test; binary-32
F1 0.832 / P 0.822 / R 0.841 (pooled from `score_v5.1.json` test per-category);
all-41 0.888; value-9 0.954; Post-Termination 0.661 (broad-A baseline test,
`baseline_410_dev_test.json`) → 0.765 (v5.1 test), corpus-matched at 270;
510 binary-32 0.824; 6,859/6,859 and 3,535/3,535 (above); paraphrase 3.6% change /
agreement 0.964 / κ 0.920 (`score_paraphrase.json` overall, 50 contracts);
retrieval P@3 0.767 / MRR 0.850 / oracle 1.000 (v5.1 test); E5 P@3 0.200 /
BM25 P@3 0.400 (test-270 block of `e5_bm25_baseline.json` — corpus-matched, see
item 4); Price Restrictions F1 0.345 at 510; 32 dimensions.
Unverifiable-as-a-result (correctly framed): 80-query planned test; ±0.1
per-category variance (qualitative, §5.1, not re-verified here); 13,101 (mismatch #2).

## Table 1 — recomputed, all rows match PDF

Binary-32/value-9 recomputed by pooling per-category counts (v3 TN derived as in
build); all-41 from headline and independently recomputed — agree in every row;
headline TP/FP/FN equal per-category sums in every row; verbatim denominators equal
TP+FP. Printed values (binary-32 F1 / all-41 F1 / verbatim): alpha 0.798/0.858/
1228/1248; v3 0.827/0.881/1212/1241; stability 0.811/0.877/1221/1270; v4
0.827/0.885/1246/1246; broad-A 0.830/0.886/1257/1257; 510 0.824/0.883/6859/6859;
v5 test 0.832/0.888/3513/3513; v5.1 test 0.832/0.888/3535/3535; v5.1 (410)
0.834/0.889/5456/5456. P/R and macro columns likewise recompute to the printed
3 dp (JSON `table1_recomputed`). Sources: `cuad-alpha/score_alpha.json`,
`cuad-v3/score_v3.json`, `cuad-stability/score_stab.json`, `cuad-v4/score_v4.json`,
`cuad-factorial/score_broadA_20k.json`, `cuad-510/score_510.json`,
`cuad-v5/score_v5_test.json`, `cuad-v5/score_v5.1.json`.

## Table 2 — all cells match except κ column (mismatch #1)

41 rows: TP/FP/FN, precision, recall, F1 (510) from `score_510.json` per-category —
P/R/F1 arithmetic from TP/FP/FN verified for all 41 (no bad categories); F1 (v5.1
test) column matches `score_v5.1.json` test per-category. Only the κ column is
broken (all dashes; true values in JSON).

## Table 3 — recomputed, matches

Four rewritten categories, P/R/F1, all n=270 test: v5 from `score_v5_test.json`,
broad-A baseline from `baseline_410_dev_test.json`, v5.1 from `score_v5.1.json`.
E.g. Post-Termination 0.721/0.815/0.765 (v5 = v5.1) vs baseline 0.522/0.902/0.661;
Volume v5 0.529/0.474/0.500 vs baseline = v5.1 0.482/0.711/0.574. Full values in
JSON `table3_recomputed`; all match the generated table.

## Table 4 — hand-typed, all rows match (detail in item 4)

510 / v5 test / v5.1 test / v5.1 (410) / oracle / random rows all match their
score-file blocks at 3 dp, labels correct. See
`baseline-corpus-reconciliation.md`.
