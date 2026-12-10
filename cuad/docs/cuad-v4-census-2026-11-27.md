# CUAD — v4 census (2026-11-27, after the v4 prep)

**Status: PREPARATION — no run, no page change.** Built the morning the v4
prep went to Satva, to test the v4 wording against v3's *actual* errors
before he approves anything. Nothing here runs a model.

**Key move:** the ground-truth labels are fixed across runs, and the alpha
score file (`cuad-alpha/score_alpha.json`, `fp_examples` / `fn_examples`)
lists every alpha FP and FN. That lets the v3 errors be identified exactly
for CRE — no sampling, no guessing.

Sources: `cuad-alpha/score_alpha.json`, `cuad-alpha/POSTTERMINATION_BOUNDARY_2026-11-26.md`,
`cuad-v3/score_v3.json`, `cuad-v3/answers_v3_*.json`,
`cuad-v4-prep-2026-11-27.md` (the v4 wording under test).

## 1. CRE — full census (verified, not sampled)

GT positives for CRE are 16 contracts (alpha: TP 12 + FN 4):
`{5, 8, 20, 33, 36, 38, 47, 50, 55, 57, 71, 72, 78, 82, 83, 92}`.

v3 predicted YES on 31 contracts. Against the fixed GT:
- **True positives (14):** 5, 8, 20, 33, 36, 38, 50, 55, 57, 71, 72, 78, 82, 92
- **False positives (17):** 0, 6, 9, 13, 28, 30, 31, 32, 39, 54, 56, 61, 73, 77, 85, 88, 89
- **False negatives (2):** 47, 83

This reproduces score_v3 exactly (TP 14 / FP 17 / FN 2, F1 0.596), so the
split is confirmed, not inferred.

### What v3's re-answering actually did vs alpha
- Dropped 6 YES predictions, **all 6 were alpha FPs** (1, 17, 18, 25, 34, 52) — clean wins.
- Added 7 new YES predictions: 31, 56, 61, 72, 73, 77, 82 — of which only
  72 and 82 are true positives; the other 5 are new FPs. Net: FP 18 → 17,
  TP 12 → 14. The v3 "restriction must exist" rule mostly worked by
  dropping old FPs, but the re-answering added 5 fresh ones.

### Applying the v4 wording literally to v3's 31 evidence quotes
Classifying each quoted evidence by the v4 rules (YES only if a specific
permitted activity is named; NO for scope-definitions (a), whole-restriction
conditions (b), waiver/consent without a named activity (c), no restriction
(d)) predicts: **TP 10, FP 4, FN 6 → precision 0.714, recall 0.625,
F1 ≈ 0.67** (vs v3's 0.596). An improvement, but it trades recall for
precision — and it rests on the strong assumption the model follows the
wording exactly as classified. The run is the test.

### The four true positives the v4 rules would kill
- **c36** — "does not grant Schoolpop any exclusive right to market the
  Cards … outside of the NPO Marketplace" → rule (a) scope → NO, but GT YES.
- **c71** — "In-Flight or Shared Volume Products shall be excluded from the
  exclusivity requirements" → rule (a) → NO, but GT YES.
- **c78** — "nothing shall prevent you from having dealings … in relation to
  any business which is not Restricted Businesses" → rule (a) → NO, but GT YES.
- **c82** — no-solicit exception gated on "prior written consent of such
  employer" → rule (c) → NO, but GT YES.

### The four false positives the v4 rules would keep
- **c31** — names the activity (contacting customers re a non-ASP licence
  sale) but gates it on being "requested to do so by Corio". Rule (c) only
  excludes consent mechanisms that name *no* activity, so c31 survives.
- **c73** — reserved licence to practise methods / make and sell rare-earth
  products (specific activity, Exclusivity present) → survives.
- **c88** — "NETGEAR reserves the right to sell or license Products … to
  customers other than distributors" (specific activity) → survives.
- **c89** — "Licensor also may license such product to IBM" (specific
  activity) → survives.

### The uncomfortable finding
c0 (GT NO: "free to sell … in any market which does not have another
exclusive distributor") and c36 / c71 / c78 (GT YES) are near-identical in
form — all read as scope definitions of exclusivity — but opposite in label.
Rule (a) cannot separate them; no phrasing rule in the v4 draft can. Either
CUAD's own boundary here is fuzzy / partly annotation noise, or the
distinction lives in the full contract text, not the quoted clause.

One hypothesis worth testing, not asserting: the surviving FPs (c73, c88,
c89) are all *licensor-side reservations* — the party who granted the
exclusivity keeping rights for itself — while the kept TPs are permissions
for the *restricted* party (c5 consultant, c50 Conformis, c72 Antares).
But c36 is a counterexample (licensor-side, GT YES), so the hypothesis
needs the full c36 text before it becomes a rule. With only 16 GT
positives, each contract is ~0.03–0.06 of F1 — small-number noise is real.

### The two v3 FNs, c47 and c83
- **c47** (GT text: 5-year no-solicit of employees): the model *did* predict
  the No-Solicit of Employees restriction YES, but found no exception — the
  exception language, if any, sits inside that clause and was missed.
  Adjudicable only from the contract text.
- **c83** (GT text: Biocept may engage other groups in promotion/marketing
  of the Tests): the model predicted *no* restriction at all in this
  contract, so it never looked for an exception. The exception is an
  authorisation carve-out ("Life Technologies will be authorized to
  perform the Professional Component … although Biocept may engage other
  groups"). Also needs the contract text.
Neither is fixable by wording alone from the answer files.

## 2. Post-Termination — 5 of the 7 v3 FPs identified

v3: TP 25 / FP 7 / FN 10. Alpha FPs were c33, c41, c55, c72, c99.
- **Fixed in v3:** c33 (display make-good), c55 (handing back IP materials)
  — both now predicted NO.
- **Still firing in v3:** c41, c72, c99.
- **New in v3:** c5, c43 (v2 said NO correctly).
- **Identified FPs (5 of 7):** c5, c41, c43, c72, c99. Two remain
  unidentified among the other 27 predicted-YES contracts.

What the v4 tightening (two new NO rules) does to these five:
- **c5** (cease using a name/likeness) → caught by NO rule 1 (cessation). ✓
- **c43** (content "may remain in perpetuity") → caught by NO rule 2
  (surviving permission). ✓
- **c99** (bare cooperation "to make possible a transfer") → NOT caught.
  Needs the cooperation rule from the broad A wording ("merely agreeing to
  cooperate or not obstruct, without doing transition work"), which the
  boundary doc already derived and the v4 tightening did not carry over.
- **c41** (transfer of production to NICE) → NOT caught. Its quote is the
  same shape as GT-YES transfer cases (c48 assist orderly transfer of
  servicing; c54 cooperate to transfer manufacture; c68, c71, c90) — on the
  quoted evidence alone it cannot be distinguished from them. Note c41
  *also* contains the warranty-services clause (a known NO form per the
  boundary doc), so the model has two chances to false-fire on this
  contract. Needs contract-text adjudication, as the v4 prep already flags.
- **c72** (sell-off carve-out inside a cessation clause) → NOT caught. The
  v3 quote reads like a YES (right to sell off existing inventory), yet GT
  says NO; the alpha quote for the same contract was bare cooperation (also
  NO). Two different NO reasons across runs for one GT-NO contract — the
  model keeps finding YES-looking text in it. Needs contract text.

Net: the two new NO rules fix 2 of the 5 identifiable FPs; the cooperation
rule (already written in the A wording) would fix a third; c41 and c72 are
not fixed by any drafted rule.

### PT false negatives, for completeness
Of the alpha's 16 FNs, v3 recovered 11 (c0, c20, c27, c30, c52, c67, c68,
c69, c82, c85, c91). Still missed from the
alpha set: c21, c42, c47, c76, c83. Newly missed alpha TPs: c34, c6, c78 (in
the FN examples) and c81 (unlisted; the other unlisted FN is c83).
Recall rose 0.543 → 0.714 while precision was flat (0.792 → 0.781) — the
v3 enumeration bought recall, not precision.

## 3. What this changes for the v4 decision
1. The CRE v4 wording is a precision-for-recall trade (est. F1 0.60 → ~0.67
   on literal application), not a clean win: it would drop 4 true positives
   and keep 4 false positives. The stability re-run matters more than the
   wording for this category — with 16 GT positives, wording gains are
   within a few contracts of noise.
2. Add the cooperation NO rule to the v4 Post-Termination tightening — it is
   already written in the A wording and fixes c99; the two drafted rules
   alone leave 3 of 5 identifiable FPs in place.
3. c41 and c72 (PT) and c47/c83 (CRE FNs) cannot be settled from the answer
   files; they need the contract text / CUAD answers, which are not in this
   workspace.
4. The c0-vs-c36/c71/c78 split suggests the CRE category itself may be
   partly fuzzy in CUAD's labels — worth a sentence in the paper's
   limitations, whatever the v4 run shows.
