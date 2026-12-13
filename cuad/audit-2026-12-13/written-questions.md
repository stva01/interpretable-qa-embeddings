# CUAD audit — written questions (2026-12-13, zero model calls)

Script: `score_noncontract_impact.py` → `score_noncontract_impact.json`
(same folder). GT from `cuad-v5/CUAD_v1.json` (YES iff not `is_impossible`
and ≥1 non-empty span). Binary-32 = 41 − 9 value/metadata categories
(Document Name, Parties, Agreement/Effective/Expiration Date, Renewal Term,
Notice Period To Terminate Renewal, Governing Law, Warranty Duration).

## Q1. Non-CUAD contract data for a contamination check? Memorization evidence?

**No usable non-CUAD contract corpus exists in the workspace.** Searched
goal files, repo staging, and workspace directory/filename space for other
contract datasets: LEDGAR and ContractEval appear only as literature
citations verified 2026-12-13 (`cuad-paper/literature-verification-2026-12-13.md`;
ContractEval is itself CUAD-based, so it would not be an independent check
anyway); no LEDGAR/MAUD/ContractNLI data files; retrieval-v2 `queries.json`
is synthetic lawyer queries, not contracts; other goals' data (MTOP/HWU64)
is intent classification, not contracts. A contamination check on
non-CUAD contracts would need new data **and** new answering calls — not
possible under zero calls, and not present to run later without acquiring
a corpus (e.g. LEDGAR provisions or post-cutoff/private contracts with
labels).

**Memorization evidence in outputs: none found; absence is weak evidence.**
- Verbatim audit (script, normalised quote-in-own-contract check):
  510 run 6,859/6,859 YES quotes verbatim; v5.1 410: 5,456/5,456; v4:
  1,246/1,246. Early runs before the verification pass: alpha 1,228/1,248
  (98.4%), v3 1,212/1,241 (97.7%), stability 1,221/1,270 (96.1%) under
  this script's normalisation (whitespace/curly-quote/case). The
  non-verbatim residue is near-verbatim, not foreign text: mean word
  8-gram overlap with the contract itself is 99.7% (alpha), 99.6% (v3),
  99.3% (stability); no quote has zero overlap; examples are
  party-correct clauses with small edits/OCR-type deviations. No quote
  was found that reads as recalled text from a different document, and
  no answer cites outside knowledge — answer files have no rationale
  field at all (`category/answer/evidence` only), so reasoning, if any,
  is unobservable in the artifacts.
- What this does **not** show: verbatim presence proves the quote exists
  in the contract, not that the answer depended on reading it (the
  evidence-necessity experiment flipped only 54.1% of YES answers when
  the quoted span was removed — consistent with other clauses, priors,
  or memorization; it cannot distinguish them). CUAD contracts are public
  SEC filings and CUAD itself is public since 2021, so pretraining
  exposure is a priori plausible for any large model; the protocol
  (chunk-only brief, chunk logs, deviation redos) evidences what workers
  were instructed/shown, not what the underlying model had seen in
  training. **Conclusion: contamination can neither be confirmed nor
  ruled out from workspace artifacts; only a labelled non-CUAD /
  post-cutoff contract set with fresh answering could test it.**

## Q2. Label-noise rate for the five worst categories (dev triage)

Five worst by v5.1 **test** F1 (`score_v5.1.json`, n=270):
Price Restrictions 0.276 (TP4/FP17/FN4), Most Favored Nation 0.316
(3/2/11), Competitive Restriction Exception 0.531 (17/15/15),
Volume Restriction 0.574 (27/29/11; broad-A answers via swap),
Uncapped Liability 0.655 (37/20/19).

Triage (`cuad-v5/triage_v5.md`, 2026-12-04) covers only PT/Price/Min/Volume
on the **allowed set** (0–99 contaminated + 140 dev = 240; test never
used), classifying evidence quotes from the 510 broad-A answers. So it
supports numbers for **two of the five**; for the other three the honest
rate is **unknown from triage**.

- **Price Restrictions — candidate convention-mismatch up to ~half of
  predicted YES; proven noise much smaller.** Allowed set: TP5/FP11/FN2.
  8 of 11 FPs "look like genuine restrictions under CUAD's own text"
  (5 freeze/cap + 3 direct forbids lawyers did not mark); only 3 of 11
  are out-of-scope forms the wording already excluded (model error, not
  label noise). Candidate rate: 8/16 predicted-YES = 50% (dev alone:
  7 of 12, after removing the 2 dev out-of-scope FPs c338/c470 from
  dev FP9). But triage itself gives distinguishing features for several
  of the 8 (costs vs price c37, 90-day/3-month short freezes c310/c299,
  relative-parity c431, franchisor-set price c479), so 8 is an upper
  bound on "genuine-looking", not adjudicated wrong labels. The one
  near-identical opposite-label pair is c369 (FP) vs c337 (TP).
  FN2 were not classified. Small-n: 5 TPs allowed, 3 dev.
- **Volume Restriction — definition mismatch, not measurable as noise.**
  Allowed set FP22 (cause-sort only; TP30, FN14 not triaged): 11/22 are
  financial/ownership/offering/counting caps (wording-scope error —
  fixable, not label noise), 9/22 hard caps on plausible quantities and
  2/22 fee/consent (CUAD's own form) are the hard residue. Candidate
  mismatch 11/52 predicted-YES = 21%. Systemically, 29/30 TPs are hard
  caps while CUAD's category text describes only fee/consent — lawyers'
  marking convention diverges from CUAD's own description, which is a
  convention gap, not a per-label noise rate. No near-identical pair is
  named for Volume.
- **Most Favored Nation — unknown.** Not triaged. Test error is
  recall-driven (FN11 vs FP2), the opposite profile from Price; nothing
  in triage/summaries adjudicates whether the 11 missed MFN clauses are
  label-convention or model misses.
- **Competitive Restriction Exception — unknown from triage** (explicitly
  "CRE was not triaged or fixed, per instructions"). Separate earlier
  evidence (v4 census, first-100 v3): near-identical scope clauses with
  opposite labels (c0 GT-NO vs c36/c71/c78 GT-YES) — at least that
  quartet is boundary-inconsistent, but no rate over the 510/test
  population is measured.
- **Uncapped Liability — unknown.** Not triaged; balanced FP20/FN19 on
  test with no cause-sort anywhere in the summaries.

Denominator/selection warnings (apply to Price/Volume numbers above):
triage conditions on predicted YES (FP+TP for Price, FP only for Volume);
FN and TN were not adjudicated, so no population label-noise rate
(noise / all labels) can be computed — only shares within predicted
positives. The allowed set mixes contaminated 0–99 with dev; dev-alone
is the honest read and is tiny for Price. Classification was by an agent
reading evidence quotes, not full contracts or GT spans, and
"genuine-looking" ≠ lawyer error: a consistent unstated convention
(e.g. short promotional freezes excluded) produces the same table as
random noise. Quote the Price figure only as "up to 8 of 11 allowed-set
false alarms are genuine-looking restrictions lawyers did not mark",
never as "50% label noise".

## Q3. CRE census — how many contracts beyond the four were examined?

`cuad-v4-census-2026-11-27.md` classified **all 31** v3 predicted-YES CRE
evidence quotes (14 TP + 17 FP) against the drafted v4 wording, and
discussed the 2 FNs (c47, c83) — 33 distinct contracts in the union
(GT positives 16). Whichever "four" is meant — the near-identical quartet
(c0 FP vs c36/c71/c78 TP) or the four TPs v4 rules would kill
(c36/c71/c78/c82) — the census examined **27 further predicted-YES
contracts plus the 2 FNs = 29 contracts beyond the four**. Caveats: this
superseded the v4 prep's sample of 3 FPs; examination was of evidence
quotes + GT lists, not full contract texts (c47/c83 explicitly
"adjudicable only from the contract text", not adjudicated); no CRE
contracts beyond the first 100 were census-examined.

## Q4. The 11 non-contracts in the first 100; F1 impact of excluding them

Source list: `cuad-v3/score_v3.json` → `contracts_only_89.excluded_non_contract`
(reused by stability/v4/factorial scorers). Indices: **7** (JV amendment),
**13** (SAMPLE NDA/non-compete template), **58** (Second Amendment),
**59** (Amendment No. 1), **60** (Pelican SOW excerpt 1), **64** (addendum),
**66** (Schedule 13G SEC filing), **87** (Pelican SOW excerpt 2),
**88** (distributor amendment tail fragment), **89** (First Amendment),
**90** (Amendment No. 2). Full labels + CUAD titles in
`score_noncontract_impact.json`.

Micro-F1 including → excluding the 11 (Δ = excl − incl), recomputed from
answer files + GT; reproduces known headlines (v3 all-41 0.881→0.881,
alpha 0.858→0.857, 510 0.8828):

| Run | all-41 incl → excl (Δ) | binary-32 incl → excl (Δ) |
|---|---|---|
| alpha/v2 first-100 | 0.8581 → 0.8573 (−0.0008) | 0.7976 → 0.7984 (+0.0008) |
| v3 first-100 | 0.8812 → 0.8810 (−0.0002) | 0.8269 → 0.8290 (+0.0021) |
| stability first-100 | 0.8767 → 0.8764 (−0.0003) | 0.8114 → 0.8128 (+0.0014) |
| v4 first-100 | 0.8851 → 0.8842 (−0.0009) | 0.8274 → 0.8282 (+0.0008) |
| 510 answers, first-100 subset | 0.8789 → 0.8801 (+0.0012) | 0.8182 → 0.8214 (+0.0032) |
| **510 full (510 → 499)** | **0.8828 → 0.8831 (+0.0003)** | **0.8241 → 0.8247 (+0.0006)** |

Conclusion: exclusion is immaterial to micro-F1 everywhere (|Δ| ≤ 0.003;
510 Δ +0.0003 all-41, +0.0006 binary-32). Macro-F1 moves slightly more on
first-100 runs (v3 all-41 −0.013, binary-32 −0.017 — rare categories lose
support) and negligibly on the 510 (−0.0003/−0.0006). The 11 documents
are a reporting footnote, not a results driver; no headline depends on
keeping or dropping them.
