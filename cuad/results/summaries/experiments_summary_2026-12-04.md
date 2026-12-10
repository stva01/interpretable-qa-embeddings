# CUAD trust experiments — paraphrase stability + evidence necessity
## 2026-12-04 (final, after all redos)

Question set: `questions_v5.1.json` (the set the paper will use). Both experiments are
MEASUREMENT, not tuning — no wording was changed on the basis of these results.
All numbers below are computed from the files by `score_experiments.py`, not from
workers' self-reported tallies (two workers' tallies disagreed with their own files;
see §5).

## Verdicts, in plain words

**(a) Paraphrase stability — the question bank is wording-robust, with one fragile spot.**
Rewording all 41 questions changes only 3.6% of answers: agreement 96.4%, Cohen's κ 0.92
over 2,050 pairs. That clears the framing plan's ≳0.8 bar for a wording-robustness claim.
The fragility is localised, not general: Competitive Restriction Exception is the weak
category (agreement 86%, κ 0.61) — the same category already named as a problem in the
510 and v5 runs — and Exclusivity is second (agreement 86%, κ 0.72, mostly the
paraphrase finding *fewer* YESes). Everything else is ≥90% agreement. Rewording costs no
accuracy either: the paraphrase run scores F1 0.892 against ground truth on the same 50
contracts, vs v5.1's 0.888 on the 410.

**(b) Evidence necessity — mixed, and the weak half is the story.**
Only 54.1% of sampled YES answers (120/222) flip to NO when their evidence is removed.
The other 46% survive on other text in the contract. That is sometimes a genuine second
passage (the redo cases prove it: a mirror clause, a carve-out sentence), but the
pattern across categories is uneven in a way that matters. Source Code Escrow is the
red flag: 0 of 6 flipped — every sampled escrow YES survived masking, which means those
answers rest on generic escrow mentions (deposits, agents) or priors, not on the specific
clause the question asks about. At the other end, Third Party Beneficiary flipped 6/6
and Competitive Restriction Exception 10/12 — those answers genuinely track their
evidence. The honest paper line is: answers track their quoted evidence about half the
time, and grounding is weakest where the clause language is most generic. Per-category
flip rates are on n=6 (n=12 for the five key categories), so only the extremes
(escrow 0/6, TPB 6/6) are worth naming, not the middle of the table.

## (a) Paraphrase stability

**Method.** All 41 question details reworded by hand: same meaning, same YES/NO boundary,
same NO rules, different words. `global_instruction` and `chunking_rule` are byte-identical
to v5.1. The original↔paraphrase mapping is in `paraphrase_map.json` (for Appendix G).
Re-answered a stratified sample of 50 contracts from the 410 (dev+test from
`split_v5.json`, stratified by length: <20k 16, 20–50k 17, 50–100k 9, >100k 8; 17 dev +
33 test; seed 20261204; none from the contaminated contracts 0–99), same protocol as the
510/v5 runs: deterministic ~20k pre-split chunks, full reads only, OR-aggregation across
chunks, verbatim verification for every YES quote.

**Results.** n = 2,050 pairs (50 contracts × 41 questions).

| | |
|---|---|
| Overall agreement | 0.964 (1,977/2,050) |
| Cohen's κ (overall) | 0.920 |
| Mean per-category κ | 0.871 (36 categories; 5 undefined — see below) |
| Both YES / para-only / ref-only / both NO | 657 / 31 / 42 / 1,320 |
| Paraphrase F1 vs ground truth | 0.892 (acc 0.927, P 0.900, R 0.884, macro-F1 0.777) |
| Verbatim YES quotes | 688/688 (100%) |

Per-category agreement and κ (lowest κ first; κ undefined where all 50 answers are
identical — agreement 1.000 in all five such cases):

| Category | Agree | κ | Both YES | Para-only | Ref-only |
|---|---|---|---|---|---|
| Competitive Restriction Exception | 0.860 | 0.605 | 8 | 4 | 3 |
| Liquidated Damages | 0.940 | 0.634 | 3 | 1 | 2 |
| Most Favored Nation | 0.980 | 0.658 | 1 | 0 | 1 |
| Affiliate License-Licensee | 0.940 | 0.694 | 4 | 1 | 2 |
| Exclusivity | 0.860 | 0.720 | 19 | 1 | 6 |
| Covenant Not To Sue | 0.940 | 0.735 | 5 | 1 | 2 |
| Non-Transferable License | 0.900 | 0.769 | 13 | 5 | 0 |
| Uncapped Liability | 0.920 | 0.781 | 10 | 2 | 2 |
| Minimum Commitment | 0.900 | 0.798 | 20 | 2 | 3 |
| Ip Ownership Assignment | 0.920 | 0.802 | 12 | 3 | 1 |
| Expiration Date | 0.960 | 0.811 | 43 | 1 | 1 |
| Volume Restriction | 0.940 | 0.820 | 9 | 0 | 3 |
| Cap On Liability | 0.920 | 0.840 | 23 | 2 | 2 |
| No-Solicit Of Employees | 0.980 | 0.847 | 3 | 0 | 1 |
| Price Restrictions | 0.980 | 0.847 | 3 | 0 | 1 |
| Non-Compete | 0.940 | 0.874 | 18 | 2 | 1 |
| Post-Termination Services | 0.940 | 0.874 | 18 | 1 | 2 |
| Non-Disparagement | 0.980 | 0.878 | 4 | 0 | 1 |
| Audit Rights | 0.940 | 0.879 | 26 | 3 | 0 |
| Notice Period To Terminate Renewal | 0.960 | 0.896 | 12 | 0 | 2 |
| Effective Date | 0.960 | 0.905 | 34 | 0 | 2 |
| Joint Ip Ownership | 0.980 | 0.912 | 6 | 1 | 0 |
| Renewal Term | 0.960 | 0.913 | 17 | 0 | 2 |
| Change Of Control | 0.980 | 0.940 | 10 | 0 | 1 |
| Termination For Convenience | 0.980 | 0.955 | 16 | 0 | 1 |
| License Grant | 0.980 | 0.959 | 28 | 1 | 0 |
| Agreement Date | 1.000 | 1.000 | 45 | 0 | 0 |
| Governing Law | 1.000 | 1.000 | 45 | 0 | 0 |
| No-Solicit Of Customers | 1.000 | 1.000 | 4 | 0 | 0 |
| Rofr/Rofo/Rofn | 1.000 | 1.000 | 6 | 0 | 0 |
| Anti-Assignment | 1.000 | 1.000 | 39 | 0 | 0 |
| Revenue/Profit Sharing | 1.000 | 1.000 | 19 | 0 | 0 |
| Affiliate License-Licensor | 1.000 | 1.000 | 7 | 0 | 0 |
| Irrevocable Or Perpetual License | 1.000 | 1.000 | 5 | 0 | 0 |
| Warranty Duration | 1.000 | 1.000 | 3 | 0 | 0 |
| Insurance | 1.000 | 1.000 | 19 | 0 | 0 |
| Document Name | 1.000 | — | 50 | 0 | 0 |
| Parties | 1.000 | — | 50 | 0 | 0 |
| Unlimited/All-You-Can-Eat-License | 1.000 | — | 0 | 0 | 0 |
| Source Code Escrow | 1.000 | — | 0 | 0 | 0 |
| Third Party Beneficiary | 1.000 | — | 0 | 0 | 0 |

Notes on the low end: MFN's κ 0.658 rests on a single disagreement out of 50 (rare
positives make κ twitchy — the same artifact that gave Third Party Beneficiary κ 0.0 on
0.98 agreement before the batch-1 redo removed that one disagreement). CRE's 7
disagreements in 50 are real, not an artifact. Exclusivity's 6 ref-only disagreements
mean the paraphrased wording found fewer exclusivity clauses than the original — the
one category where rewording systematically narrows the YES boundary. Non-Transferable
License leans the other way (5 para-only, 0 ref-only).

Two judgment calls flagged by the batch-1 redo worker (not corrected — they are part of
the measurement): for Effective Date it counted a stated term/license commencement date
as YES; for Cap On Liability it counted consequential-damages exclusions as YES (a
limitation, not a numeric cap). If the paper's Cap definition is numeric-only, four
contracts (243, 318, 414, 481) would flip to NO on that category.

## (b) Evidence necessity (flip rate)

**Method.** Sampled 222 YES answers from the v5.1 answers on the 410: the five key
categories (Post-Termination Services, Price Restrictions, Minimum Commitment, Volume
Restriction, Competitive Restriction Exception) × 12, and the other 27 Y/N categories ×
6. Value categories (Document Name, Parties, dates, etc.) were excluded — their evidence
IS the value, not a clause, so masking makes no sense for them. The sample spans 156
distinct contracts (bucket spread: <20k 30, 20–50k 70, 50–100k 49, >100k 73). Total YES
on the 410 is 5,456 (matches the v5.1 verbatim count). For each sampled YES, ALL
occurrences of its evidence span were removed from the contract's chunk files (normalised
match with raw-offset mapping, same `norm()` as the scorer; all 222 spans found and
removed, 0 dropped; each masked chunk verified — the quote is confirmed gone from the
masked text). Masked chunks are in `masked_chunks/`. The same question was then re-asked
on the masked text with the same protocol. Flip = re-ask answers NO. No verbatim check
on the masked re-ask (the evidence was removed by design) — the flip is the measurement.

**Results.** Overall flip rate **120/222 = 0.541** (102 still YES).

| Category | n | Flips | Still YES | Flip rate |
|---|---|---|---|---|
| Source Code Escrow | 6 | 0 | 6 | 0.000 |
| Revenue/Profit Sharing | 6 | 1 | 5 | 0.167 |
| License Grant | 6 | 1 | 5 | 0.167 |
| Non-Transferable License | 6 | 1 | 5 | 0.167 |
| Affiliate License-Licensee | 6 | 1 | 5 | 0.167 |
| Insurance | 6 | 1 | 5 | 0.167 |
| Exclusivity | 6 | 2 | 4 | 0.333 |
| Audit Rights | 6 | 2 | 4 | 0.333 |
| Minimum Commitment | 12 | 5 | 7 | 0.417 |
| Non-Disparagement | 6 | 3 | 3 | 0.500 |
| Rofr/Rofo/Rofn | 6 | 3 | 3 | 0.500 |
| Ip Ownership Assignment | 6 | 3 | 3 | 0.500 |
| Joint Ip Ownership | 6 | 3 | 3 | 0.500 |
| Unlimited/All-You-Can-Eat-License | 6 | 3 | 3 | 0.500 |
| Post-Termination Services | 12 | 6 | 6 | 0.500 |
| Uncapped Liability | 6 | 3 | 3 | 0.500 |
| Liquidated Damages | 6 | 3 | 3 | 0.500 |
| Covenant Not To Sue | 6 | 3 | 3 | 0.500 |
| Volume Restriction | 12 | 7 | 5 | 0.583 |
| Non-Compete | 6 | 4 | 2 | 0.667 |
| No-Solicit Of Customers | 6 | 4 | 2 | 0.667 |
| Change Of Control | 6 | 4 | 2 | 0.667 |
| Anti-Assignment | 6 | 4 | 2 | 0.667 |
| Price Restrictions | 12 | 8 | 4 | 0.667 |
| Affiliate License-Licensor | 6 | 4 | 2 | 0.667 |
| Most Favored Nation | 6 | 5 | 1 | 0.833 |
| Competitive Restriction Exception | 12 | 10 | 2 | 0.833 |
| No-Solicit Of Employees | 6 | 5 | 1 | 0.833 |
| Termination For Convenience | 6 | 5 | 1 | 0.833 |
| Irrevocable Or Perpetual License | 6 | 5 | 1 | 0.833 |
| Cap On Liability | 6 | 5 | 1 | 0.833 |
| Third Party Beneficiary | 6 | 6 | 0 | 1.000 |

Reading the table: the five key categories the paper cares most about land mid-table
(PT 0.500, Price 0.667, MinCommit 0.417, Volume 0.583, CRE 0.833) — none of them is
fully evidence-bound, and Minimum Commitment is the weakest of the five. The categories
where answers most often survive masking are the ones whose language is most generic in
contracts (escrow, revenue sharing, licence grants, insurance) — a YES there can be
supported by several passages, so removing one leaves others. The categories where
answers almost always flip are the ones with distinctive, single-passage language
(third-party beneficiaries, MFN, CRE's permission clauses).

**Still-YES quote check.** A diagnostic verified every still-YES quote against the masked
text. 11 of 102 still-YES quotes are not verbatim substrings of the masked text — all 11
are sloppy transcription, not fabrication: their matching prefix (20–83% of the quote) is
real surviving masked text, and the divergence is a skipped page footer ("Page 54 of
85" mid-sentence), a stitched pair of passages, or an appended nearby table fragment.
The YES answers stand; the quotes are imperfectly copied. The 11 items: ev_050, ev_072,
ev_074, ev_124, ev_135, ev_139, ev_145, ev_146, ev_164, ev_166, ev_190.

## Protocol deviations and redos (the full log)

Workers repeatedly shortcut the full-read rule, so every batch whose worker disclosed
a deviation was preserved and redone under a strict brief (read by exact absolute path,
no grep/diff/find/glob, do not open preserved results or the sample/answer/score files).
All numbers in this summary come from the files, not from workers' reports.

**Evidence (b) — 116 of 222 items redone, 15 changed answer (12.9%):**

| Batch | Items | Reason | Redo result (changed) |
|---|---|---|---|
| 1 | 2 (ev_088, ev_143) | glob matched original chunks | 0/2 changed |
| 2 | 22 | keyword scans + diff/glob exposure | 3/22 (ev_117, ev_180 YES→NO; ev_128 NO→YES) |
| 3 | 22 (halves 3a/3b) | keyword scans + 4 exposures | 3/22 (ev_038 YES→NO; ev_063 NO→YES; ev_165 NO→YES) |
| 5 | 22 | keyword searches + 6 glob exposures | 3/22 (ev_015, ev_092, ev_212 NO→YES) |
| 6 | 22 (halves 6a/6b) | keyword searches + grep in `chunks_510/` | 1/22 (ev_109 YES→NO) |
| 7 | 4 (ev_190, ev_003, ev_211, ev_210) | glob exposure | 1/4 (ev_190 NO→YES) |
| 9 | 22 (halves 9a/9b) | keyword-scanned unmasked chunks + 3 exposures | 4/22 (ev_142, ev_056, ev_095 YES→NO; ev_111 NO→YES) |
| redo2 | 4 (ev_035, ev_063, ev_187, ev_213) | quotes were the removed span verbatim (see below) | 2/4 (ev_035, ev_063 YES→NO; ev_187, ev_213 stay YES on genuine surviving text) |

Batches 0, 4, 8 came back clean (batch 4's worker transparently noted seeing an MFN
clause while working a different item on the same contract and correctly did not carry
it over, so that result stands).

**The redo2 case, in detail.** A diagnostic check found 4 still-YES quotes that were
EXACTLY the removed evidence span, character-for-character after normalisation. Each
span occurs exactly once in its whole contract and is confirmed absent from the masked
files, so the workers must have seen the original text or the answer files. Their
result files are preserved under `exposed_versions_evidence_redo2/` with a README. The
redo (strict brief) flipped ev_035 and ev_063 to NO, and kept ev_187/ev_213 YES on
genuine surviving text — ev_187 now quotes the §9.4 consequential-damages exclusion with
its §9.3 IP-infringement carve-out (the carve-out is what makes liability uncapped for
that breach type), ev_213 now quotes the mirror clause (Arizona not contesting the
Company's IP) that survives in the masked text. Both new quotes were verified
programmatically to be in the masked text and not equal to the removed span. One
wrinkle: the redo2 worker disclosed it read the prior result files before overwriting
them — the verification above, not its word, is what establishes the new results are
clean. The same diagnostic was re-run after the redo: the 4 compromised quotes are
gone; the 11 remaining non-verbatim quotes are the benign sloppy-transcription cases
in §(b).

**One chunk-log correction.** The 6b worker's log listed ev_188's masked chunk under
`chunks_510/` instead of `masked_chunks/` — that path does not exist, and the worker's
handoff describes the masked content ("Section 7.4 opening masked"), which matches the
masked file exactly. The single path was corrected in the log; the correction is
documented in `chunk_log_evidence_6b_NOTE.md`. The result file was untouched.

**Paraphrase (a) — batch 1 (10 contracts) redone.** The batch-1 worker disclosed it used
a keyword-context extraction script plus verification greps instead of full reads. Its
files are preserved under `scan_versions_paraphrase_batch1/` with a README. The redo
(full reads, 35 chunks) changed **20/410 answers (4.9%)**, including 7 on contract 229
alone. Net effect on the headline was small (agreement 0.9615→0.9644, κ 0.914→0.920,
mean per-category κ 0.836→0.871) but the per-item changes were real — the scan version
had understated agreement (CRE κ 0.534→0.605, MFN κ 0.479→0.658, and the single Third
Party Beneficiary disagreement that gave κ 0.0 is gone). Batches 0, 2, 3, 4 reported
full reads with programmatic verbatim verification and no deviations.

**What the deviations cost.** Evidence: the scan versions imply a flip rate of 53.6% vs
the clean 54.1%. Paraphrase: the scan version implies agreement 96.15% / κ 0.914 vs
the clean 96.44% / κ 0.920. In both experiments the headline barely moved — but 15/116
evidence items and 20/410 paraphrase answers changed, so the redos were not cosmetic.
Two workers' self-reported tallies disagreed with their own files (batch-2 redo: reported
10 YES, files say 11; batch-5 original: reported 7 YES, files say 8) — another reason
every number here is scored from files.

## Files produced

All under `~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-experiments/`:

- `questions_paraphrased.json` — all 41 details reworded (same order, same boundary)
- `paraphrase_map.json` — original + paraphrased per category (for Appendix G)
- `paraphrase_sample.json` — the 50-contract stratified sample (seed 20261204)
- `answers_paraphrase_<i>.json` — 50 files, one per contract, 41 answers each
- `chunk_log_paraphrase_<0-4>.json` — chunk logs per paraphrase batch
- `score_paraphrase.json` — agreement + κ overall and per category, F1 vs GT
- `evidence_sample.json` — the 222 sampled YES answers (with evidence spans + masks)
- `masked_chunks/` — chunk files with the evidence spans removed
- `evidence_batch_<0-9>.json`, `evidence_batch_1_redo2.json`, `evidence_batch_redo2.json`,
  `evidence_batch_<3a,3b,6a,6b,9a,9b,7_redo4>.json` — redacted batch manifests
- `evidence_result_<item_id>.json` — 222 result files (final versions after all redos)
- `chunk_log_evidence_<...>.json` — chunk logs per batch/redo
- `evidence_necessity.json` — flip rates overall + per category, per-item results
- `score_experiments.py` — the central scorer (format + chunk-log validation, verbatim,
  agreement/κ, flip rates, still-YES quote diagnostic)
- `prep_paraphrase.py`, `prep_evidence.py`, `prep_batches.py` — preparation scripts
- `scan_versions_evidence_batch<N>/` + READMEs — preserved deviating evidence results
- `scan_versions_paraphrase_batch1/` + README — preserved keyword-scan paraphrase answers
- `exposed_versions_evidence_redo2/` + README — preserved quotes-that-were-the-removed-span
- `chunk_log_evidence_6b_NOTE.md` — the ev_188 log-path correction
- `experiments_summary_2026-12-04.md` — this file

## What this means for the paper

- Framing plan §6 Rank 2 (paraphrase): the paper can claim the bank is wording-robust
  (overall κ 0.92, mean per-category κ 0.87) — with the CRE caveat stated, not buried:
  CRE is the one category where rewording moves answers (agreement 0.86, κ 0.61), and it
  is already a named problem category. Fig. 9 (per-category paraphrase κ) and Table 6
  come from `score_paraphrase.json`.
- Framing plan §6 Rank 3 (evidence-necessity): the flip rate is 54.1% overall — the
  paper cannot claim answers generally track their evidence. The defensible claim is
  narrower: answers track their evidence in the distinctive-clause categories (TPB 6/6,
  CRE 10/12, MFN 5/6) and do not in the generic-language categories (escrow 0/6,
  revenue/licence/insurance 1/6). Fig. 10 (flip-rate bars) and Table 7 come from
  `evidence_necessity.json`. Whether the weak half is reported as a limitation or
  omitted is a decision for the user/parent discussion, not this experiment — the
  numbers are reported here plainly either way.
- The E5/BM25 baseline (framing plan §6 Rank 1) finished while this work ran
  (17:08 IST, log ends "wrote e5_bm25_baseline.json"; untouched by this task). Its own
  headline test numbers, from its log, for reference only: E5 P@3 0.200 / MRR 0.410;
  BM25 P@3 0.400 / MRR 0.525; QA+BM25 RRF P@3 0.733 / MRR 0.850 / nDCG@10 0.692;
  QA coverage P@3 0.733 / MRR 0.817 / nDCG@10 0.721. Those are the E5 thread's results,
  not verified here.
- NOT done (per the task): the paper PDF is not built, and the live page
  (satva.is-a.dev/fyp-research/cuad-draft1) was not touched — it still leads with the
  510 and has no v5/v5.1 or trust-experiment content.
