# v5 triage — zero-cost cause sort + simulation (Step 1)

**Date:** 2026-12-04. **Run under triage:** 510 (broad A wording + 20k chunks).
**Method:** read-only. No new model calls, no re-answering, no page/GitHub changes.
Sources: `cuad-510/score_510.json` (FP evidence quotes + per-category counts),
`cuad-510/answers_510_<i>.json` (TP evidence quotes), `cuad-510/questions_510.json`
(current wordings), `cuad-v5/split_v5.json` (dev/test lists),
`cuad-v5/baseline_410_dev_test.json` (broad-A baselines). Ground truth from
`/tmp/CUAD_v1.json` via the 510 scorer's `load_gt()` (GT YES iff not impossible
and at least one annotator answer has non-empty text).

## Guardrail compliance

- **Allowed set only: contracts 0–99 (contaminated, wording tuned on them) + the 140
  dev contracts from `split_v5.json` = 240 contracts.** Every FP and TP below was
  filtered by contract index against that set before use.
- **Test set (270 contracts, 100–509 minus dev) was never used:** no test FP/TP
  quote was read, classified, or allowed to influence any conclusion. Test-set
  per-category numbers in `baseline_410_dev_test.json` were not consulted for
  triage (only the 410/dev headline splits were used as cross-checks).
- **Quotes classified:** PT 65 FP + 85 TP = 150; Price Restrictions 11 FP + 5 TP = 16;
  Minimum Commitment 26 FP; Volume Restriction 22 FP. **Total 214 quotes, all from
  the allowed set.** CRE was not triaged or fixed, per instructions.
- Because 0–99 is contaminated, **dev-alone is the honest read**; 0–99 and
  allowed-set numbers are shown for completeness. Price Restrictions has only
  5 TPs in the allowed set — all its numbers are small-n and fragile.

## CUAD's own category descriptions (verbatim, from the dataset question text)

> **Post-Termination Services:** "Is a party subject to obligations after the
> termination or expiration of a contract, including any post-termination
> transition, payment, transfer of IP, wind-down, last-buy, or similar
> commitments?"
> **NOTE:** CUAD's text DOES include "payment", yet lawyers mostly did not
> annotate bare payment clauses as PT — the triage below finds which payment
> clauses they DID mark.

> **Price Restrictions:** "Is there a restriction on the ability of a party to
> raise or reduce prices of technology, goods, or services provided?"

> **Minimum Commitment:** "Is there a minimum order size or minimum amount or
> units per-time period that one party must buy from the counterparty under the
> contract?"
> **NOTE:** "must BUY from the counterparty" is much narrower than our v3 wording
> ("any minimum — buy, do, or provide; staffing, percentages, events").

> **Volume Restriction:** "Is there a fee increase or consent requirement, etc. if
> one party's use of the product/services exceeds certain threshold?"
> **NOTE:** CUAD's text is specifically fee-increase/consent on exceeding a
> threshold, NOT a general hard cap.

## Current wordings under triage (from `questions_510.json`)

- **PT (broad A):** YES for obligations after termination/expiration, including
  continuing supply/services/support; transition/wind-down work incl. transfer
  of servicing/administration/manufacture; selling off stock / fulfilling
  commitments made during the term; a licence/right of use that survives or is
  converted; last-buy / buy-back / purchase option on remaining stock; payment
  of amounts owed after termination; record-keeping/audit surviving. NO if the
  only post-termination obligation is returning/destroying materials; warranty
  services alone; merely cooperating / not obstructing without transition work;
  or finishing a quota/shortfall that arose during the term.
- **Price (v3):** YES only if the clause directly forbids changing a price
  ("may not change the price", "shall not increase") or caps how much a price
  can change. NO if it only states a price, caps fees relative to third parties,
  gives a discretionary right to set/impose prices ("may establish maximum
  prices"), or describes how prices are calculated/indexed (cost or CPI formulas).
- **Minimum Commitment (v3):** YES for any minimum — purchase quantity/amount,
  events, details, quotas, impressions, deliverables, spend, staffing level, or
  percentage. Look for "minimum" / "at least" / "not less than" + measurable
  amount. NO only if no minimum of any kind is stated.
- **Volume Restriction (v3):** YES for a hard cap on use/quantity/activity
  (max hours, emails, appearances, orders, units) OR a fee increase / consent
  requirement if use exceeds a threshold. NO if no stated maximum at all.

## Actuals on the allowed set (recomputed from answers + GT; dev cross-checked against `baseline_410_dev_test.json`)

| Category | Set | TP | FP | FN | P | R | F1 |
|---|---|---|---|---|---|---|---|
| PT | allowed (240) | 85 | 65 | 5 | 0.567 | 0.944 | 0.708 |
| PT | dev (140) | 51 | 36 | 4 | 0.586 | 0.927 | 0.718 |
| PT | 0–99 (100) | 34 | 29 | 1 | 0.540 | 0.971 | 0.694 |
| Price | allowed (240) | 5 | 11 | 2 | 0.313 | 0.714 | 0.435 |
| Price | dev (140) | 3 | 9 | 2 | 0.250 | 0.600 | 0.353 |
| Price | 0–99 (100) | 2 | 2 | 0 | 0.500 | 1.000 | 0.667 |
| MinCommit | allowed (240) | 66 | 26 | 11 | 0.717 | 0.857 | 0.781 |
| MinCommit | dev (140) | 42 | 21 | 7 | 0.667 | 0.857 | 0.750 |
| Volume | allowed (240) | 30 | 22 | 14 | 0.577 | 0.682 | 0.625 |
| Volume | dev (140) | 22 | 14 | 11 | 0.611 | 0.667 | 0.638 |

For reference, the full-510 numbers: PT P 0.544 / R 0.923 / F1 0.684 (TP 168, FP 141,
FN 14); Price P 0.233 / R 0.667 / F1 0.345 (TP 10, FP 33, FN 5); MinCommit
P 0.663 / R 0.824 / F1 0.735 (TP 136, FP 69, FN 29); Volume P 0.528 / R 0.695 /
F1 0.600 (TP 57, FP 51, FN 25).

---

# 1. Post-Termination Services (full depth)

## 1a. False alarms in the allowed set — cause table (n = 65)

| Cause | FP | Share of FPs |
|---|---|---|
| **Payment-only** (accrued amounts / tail-period payments / survival of payment obligations, NO service or transition work) | **40** | 62% |
| Licence survival (a licence / right of use that continues after termination) | 6 | 9% |
| Buy-back / last-buy | 0 | 0% |
| Audit / records (keep books, allow inspection after termination) | 3 | 5% |
| Transition / wind-down services (genuine-looking transfer, handover, close-out or continued-supply work) | 6 | 9% |
| Other | 10 | 15% |

Other, broken down: blanket survival lists with no quoted content (4: c50, c75,
c171, c385); indemnity survival (2: c7, c28); sell-off / fulfil orders accepted
pre-termination (2: c16, c310); unused trade value usable after expiry (1: c137);
continuing obligations on certificates still in force (1: c386).

**Headline:** payment-only is the dominant FP cause by far — 40 of 65 (62%).
The broad-A payment limb is the problem, exactly as suspected.

### 1a(i). Payment-only FPs (40)

- [1] "Google shall within [ * ] following such expiration or termination pay to Distributor any undisputed amounts which have accrued from the time of the most recent payment to Distributor through the date of termination or expiration of this Agreement."
- [2] "in spite of the cancellation, shall still pay the aforesaid penalty to the Buyers without delay"
- [3] "no termination of this Agreement for any reason whatsoever shall relieve the Customer of the obligation to pay all amounts due to i-on and to make such payments on a timely basis."
- [5] "Upon such termination, CONSULTANT shall be required to repay ADAMS GOLF for that period of the Agreement not performed by CONSULTANT."
- [8] "in consideration of the promotion services performed by Valeant during the Term, with respect to the Tail Period, Dova shall make payments to Valeant in an amount equal to [***] of the amounts that would have been payable by Dova to Valeant with respect to such Tail Period pursuant to Section 6.1 had the Agreement not been so terminated."
- [10] "Notwithstanding any such termination set forth in Section 11 hereof, the obligations set forth in Section 4 hereof shall survive and remain in full force and effect until all amounts payable under said Section 4 shall have been paid in full"
- [24] "Each Party's rights to be paid and each Party's obligations to pay all amounts due hereunder, as well as Sections 3 through 10 shall survive termination of this Agreement."
- [45] "Affiliate will continue to receive Commission payments for all Approved Accounts placed during the term of this Agreement."
- [49] "fees earned up to the date termination will remain payable only if the related orders are not cancelled or returned."
- [63] "the termination of this Agreement pursuant to this paragraph 8 shall not relieve either party of any obligation it may owe to the other party hereunder that existed prior to, and remains outstanding as of, the Termination Date."
- [70] "Upon termination of this Agreement, the parties shall abide by and uphold any and all rights or obligations accrued or existing as of the termination date, including, without limitation with respect to outstanding orders for Bromelain SP placed hereunder."
- [72] "Any termination or expiration of this Agreement shall not affect any outstanding obligations or payments due hereunder prior to such termination or expiration, nor shall it prejudice any other remedies that the Parties may have under this Agreement or Applicable Laws (except as otherwise provided in this Agreement)."
- [74] "provided, further, that upon termination of this Agreement in accordance with paragraph 7 hereof, the rights of any policyholder as provided for under this paragraph 8 shall terminate effective as of the Termination Date, except with respect to the obligation of AIG (if any) to make capital contributions to the Company pursuant to paragraphs 1, 3 and 4 of this Agreement solely to the extent such obligation arose prior to, and remained unsatisfied as of, the Termination Date"
- [77] "If termination is by Licensor pursuant to Section 6.2(a), all License Fees that would have been payable through the end of the then- current Term had the Agreement not been terminated early shall become immediately due and payable."
- [86] "any outstanding and/or due amounts by either Party to the other Party under this Agreement shall be promptly paid"
- [89] "Upon the expiration or any termination of this Agreement, Licensor shall repay to Licensee the aggregate amount of all Royalty Advances then outstanding."
- [92] "All payments that have accrued prior to the termination or expiration of this Agreement will be payable in full within thirty (30) days thereof"
- [93] "The obligation of the Fund to make the payments required by this Section shall survive the termination of this Agreement and remain in full force and effect until all such payments shall have been made in full"
- [95] "This Agreement will terminate upon the termination of the Advisory Agreement except the Investment Adviser's Right of Recovery set forth in section 1.5 herein"
- [96] "Payments on Early Termination. For the purpose of Section 6(e) of this Agreement: (i) Market Quotation will apply. (ii) The Second Method will apply"
- [156] "Furthermore, ESSI agrees that such termination shall not relieve it of its obligation to provide consideration as contemplated hereunder."
- [157] "The Termination Payment, if any, shall be payable by the Company in eight (8) equal payments to be made quarterly, commencing thirty (30) days after the termination date."
- [173] "All undisputed payments that have accrued prior to the termination or expiration of this Agreement will be payable in full within thirty (30) days thereof."
- [176] "Interest shall continue to accrue notwithstanding termination or expiry of this Agreement for any cause whatsoever."
- [255] "If this Agreement is so terminated by Sponsor, Sponsor shall be entitled to a pro rata refund of any payments under this Agreement."
- [256] "CONSULTANT shall receive a termination fee equal to twelve (12) months compensation hereunder at the then current monthly rate, including any stock compensation."
- [265] "Termination shall not, however, relieve either party of any obligations incurred prior to the termination, including, without limitation, the obligation of the Distributor to pay JRVS for Products purchased prior to such termination."
- [275] "The expiration or termination of this Agreement for any reason shall not release either Party from any liability that, at the time of such expiration or termination, has already accrued to the other Party or that is attributable to a period prior to such expiration or termination."
- [276] "All payments that would be due pursuant to Sections 5(b) - (d) up to the date of any termination or expiration of this Agreement will be payable in full within thirty (30) days following such termination or expiration."
- [299] "Upon termination for reasons other than material breach by iPass, all fees and expenses (including but not limited to any minimum monthly commitments) to be paid by Channel Partner to iPass shall become due and payable immediately."
- [353] "In the event the Offering is terminated for any reason not attributable to the action or inaction of the Agent, the Agent shall be paid the fees due to the date of such termination pursuant to subparagraphs (a) and (d) below."
- [365] "the Client shall promptly pay the Developer according to the terms of Exhibit A for Services rendered before the effective date of the termination"
- [406] "All payment obligations hereunder shall survive the termination of this Agreement in accordance with their respective terms."
- [446] "Party B shall pay one-month freight as liquidated damages in case of termination of the Agreement without consent."
- [464] "The rights and obligations of the parties hereto under Sections 5.3 [PAYMENTS AND REPORTS], 5.4 [PAYMENTS AND REPORTS], 9, 10, 11, 12, 14, and 15 shall survive the expiration or termination of this Agreement and continue in full force and effect notwithstanding such expiration or termination."
- [488] "The Company shall only be obliged to pay the Fees agreed to but not yet paid as of the date of termination, with such payment to be made within 30 days of the date of termination."
- [492] "Upon termination as provided for in this Agreement, ABW will pay all charges for services and fees for the entire month in which that termination becomes effective."
- [493] "Distributor shall not be relieved of (i) its obligation to pay any monies due, or to become due, as of or after the date of termination, and (ii) any other obligation set forth in this Agreement which is to take effect after the date of termination."
- [502] "Upon termination of this Agreement by the Dolphins pursuant to paragraph 8.1(a), any and all payments then or later due to the Dolphins shall become due and payable in full immediately, and no portion of any prior payments made to the Dolphins shall be refundable."
- [504] "If the settlement of the Offered Shares by the Agent is not consummated for any reason other than solely because of the termination of this Agreement pursuant to Section 9 hereof, the Company will reimburse the Agent for all out-of-pocket expenses (including fees and disbursements of counsel) reasonably incurred by them in connection with the placement of the Offered Shares, and the respective obligations of the Transaction Entities and the Manager, on the one hand, and the Agent, on the other hand, pursuant to Section 8 hereof shall remain in effect."

Within payment-only, the sub-forms are: accrued amounts payable after
termination (~19), survival of payment obligations (~9), termination / early-
termination fees and accelerated fees (~5: c96, c157, c256, c299, c446),
repayments/refunds (~4: c5, c89, c255, c504), tail-period / trailing payments
(~2: c8, c45), interest accrual (1: c176). No sub-form is safe: every one of
them appears as an FP.

### 1a(ii). Licence-survival FPs (6)

- [43] "for each end user that previously downloaded a Zynga game that includes WPT's Licensed Property, and stored such Zynga game within such end user's device, WPT grants a license and right to continue to use, activate, operate, perform, store, use and display that game on the end user's device in perpetuity at no additional charge"
- [73] "In addition, for as long as there continues to exist Technical Information of use by Investor in its business, any rights or licenses Investor has in Technical Information under this Agreement shall survive termination of this IP Agreement under Article 16.00 but not termination under Articles 16.01 or 16.02 for material breach."
- [191] "If either party terminates this Agreement prior to its expiration, Rogers shall be entitled to continue to distribute and exhibit all Licensed Programs then being distributed and exhibited on the ROD Service, in each case, for a period of sixty (60) days from the effective date of termination or the expiry of the relevant License Period, whichever is earlier, and, in such event, Rogers shall continue to be bound by its payment obligations set forth herein in respect of such Licensed Programs."
- [338] "Integrity hereby grants to TL the right to use its \"Integrity Music\" name and logo (\"the Integrity Trademarks') in connection with the products produced during the Term of this Agreement for as long as the parties continue to sell and distribute such products at no additional cost to TL, and in accordance with the terms and conditions contained herein."
- [390] "Enterprise License, Reseller Agreement and Source Code License shall survive for the term provided therein subject to any right of early termination provided therein"
- [474] "Sections 2(a), 2(b), 2(c), 2(d), 3, and 11 shall survive the expiration or termination of this Agreement: (i) in perpetuity with respect to Titles for which the licenses granted in Section 2(a) are perpetual"

### 1a(iii). Buy-back / last-buy FPs (0)

None. The buy-back/last-buy limb produced zero false alarms in the allowed set.

### 1a(iv). Audit / records FPs (3)

- [214] "SpinRecords.com shall maintain such books of account and records which support each statement for at least two years after the termination or expiration of this contract or after the final payment made by SpinRecords.com to NETTAXI, whichever is later."
- [380] "All books and records relative to Bizzingo's obligations hereunder shall be maintained and made accessible to Theismann for inspection at a location in the United States for at least one year after termination of this Agreement."
- [383] "will be forwarded to Go Call by check, along with an extended accounting of all pagers and customers until September 1, 2000, unless otherwise instructed by Go Call."

### 1a(v). Transition / wind-down services FPs (6)

- [41] "During the notice period, Contractor will continue performance of the Manufacturing Outsourcing Services regarding all PO's received according to the Forecast and will, simultaneously, assist NICE and cooperate with it in the transfer of the Manufacturing Outsourcing Services to NICE or anyone designated by NICE and NICE will continue in performing all its obligations hereunder." — NOTE: the work is during the *notice period*, i.e. before termination takes effect.
- [99] "In case of expiration or termination of the present Agreement, the Customer and EIT will cooperate, in good faith, to make possible a transfer, in due form to the Customer or to a third party, chosen by the Customer, for the provision of the services defined in this Agreement. For that purpose, the parties will develop, with enough time in advance and with the necessary haste, a Transition Plan where the actions and measures to be taken will be defined" — NOTE: a duty to agree a transition *plan* and cooperate; no party is obliged to *do* transition work itself.
- [175] "The purpose of Disengagement is: (a) to enable the BSP or its nominee to perform the Disengaged Services from the end of the Disengagement Period; and (b) to eliminate or minimise any disruption to the Services (including the Disengaged Services) as a result of the handover of the Disengaged Services to the BSP or its nominee."
- [224] "In the event this Agreement is terminated for any reason, ESTABLISHMENT shall promptly cease performing any work not necessary for the orderly close out of the affected Purchase Order(s) or for the fulfillment of regulatory requirements."
- [286] "Upon discontinuation of hosting of the Co-Branded Service, PlanetCAD will transfer to Dassault Systemes the Dassault Systemes Customer Databases upon Dassault Systemes' request."
- [384] "Upon termination of this Agreement, Party B will arrange appropriate transfer of all matters relating to the operation and construction of the Cooperation Channel to Party A."

### 1a(vi). Other FPs (10)

- [7] (indemnity survival) "the Nissin Parties agree to cause each of VNBJ and VNBZ to comply with Sections 4.3.2 and 4.3.3 of the JV Agreement with respect to the indemnification or reimbursement, as applicable, of all Directors and Officers"
- [16] (sell-off / fulfil orders) "The rights and obligations of the Parties under this Agreement will survive the expiration or earlier termination of this Agreement with respect to any (i) products purchased and sold under this Agreement during the Term and products sold after the Term for orders accepted during the Term"
- [28] (indemnity survival) "HERC shall defend, indemnify and hold THC, HSI, and their affiliates, and each of their officers, directors, agents, and employees harmless from and against all costs, expenses, taxes (including interest and penalties, and determined without regard to the tax attributes of any indemnitee) and losses (including reasonable attorney fees and costs) incurred from claims of third parties (including any taxing authority) against either THC, HSI or any of their affiliates stemming from any of the activities contemplated under this Agreement"
- [50] (blanket survival) "The provisions of Articles V, VI, VII and IX and Sections 8.3, 8.4, 10.1, 10.2, 10.5 - 10.13 and 10.15, together with any provisions required for the interpretation or enforcement of any of the foregoing, shall survive the termination or expiration of this Agreement"
- [75] (blanket survival) "Upon termination of this Agreement in its entirety pursuant to Section 3.1, all obligations of the Parties hereto shall terminate, except for the provisions of Section 2.2, and the entirety of Sections 4, 5 and 6, which shall survive any termination or expiration of this Agreement."
- [137] (unused value after expiry) "If any portion of the Annual Trade Value is not used at the end of the Term, Club shall be permitted to use such unused amount within twelve (12) months following expiration of this Agreement."
- [171] (blanket survival) "Articles 7.2, 7.3,7.4, 8, 9, 10, 11, 12, 13, 14 shall survive any termination or expiration of this Agreement."
- [310] (fulfil orders) "Except upon termination due to Distributors breach of this agreement, Erchonia will complete delivery of all purchase orders accepted by it prior to termination of this agreement; provided that Distributor shall remain liable for full payment of all such orders."
- [385] (blanket survival) "Sections 7, 8, 13 and 16 hereof shall survive termination of this Agreement and Agent's appointment hereunder."
- [386] (continuing obligations on live instruments) "the Parties shall be obligated to fulfill their obligations under the Transaction Documents to which they are a party with respect to any Certificate that remains in force."

## 1b. True positives in the allowed set — same classification (n = 85)

| Cause | TP | Share of TPs |
|---|---|---|
| **Payment-only** | **16** | 19% |
| Licence survival | 9 | 11% |
| Buy-back / last-buy | 6 | 7% |
| Audit / records | 6 | 7% |
| Transition / wind-down services | 30 | 35% |
| Other | 18 | 21% |

Other TPs, broken down: sell-off / continued sale of inventory (14: c0, c20,
c36, c38, c39, c52, c85, c108, c158, c205, c292, c417, c432, c473); fulfil
pre-termination orders (2: c11, c345); perform a separate agreement to expiry
(1: c34); ambiguous data-maintenance quote (1: c337).

**The key question — how many TPs are payment-only? 16 of 85 (19%).** So the
payment limb does real work for lawyers, but only in a minority of marked
cases: 5 in 6 PT TPs rest on something other than bare payment. The
payment-only TPs are listed first below.

### 1b(i). Payment-only TPs (16)

- [6] "Company shall be obliged to pay, within thirty (30) days after receipt of Consultant's final statement, all amounts owing to Consultant for unpaid Services completed by Consultant and related expenses, if any, in accordance with the provisions of Section 1 hereof"
- [21] "Upon the occurrence of the Closing, Agent shall assume the obligation to pay (a) $2,000,000 (the \"503(b)(9) Cap\") on account of claims against Merchant under section 503(b)(9) of the Bankruptcy Code (\"503(b)(9) Claims\") and (b) $8,000,000 (the \"Stub Rent Cap\") on account of claims against Merchant on account of stub rent (\"Stub Rent\")."
- [42] "Following termination, Impresse shall provide VerticalNet with a final accounting with respect to this Agreement and tender payment of amounts due under Article 4 [THE COMMERCIAL TERMS] at the next scheduled payment date."
- [76] "all payments owing from EMV to Manufacturer shall become immediately due and payable upon termination"
- [78] "If your employment with the Company is terminated for any reason, the Company shall pay or provide to you (or to your authorised representative or estate) (i) any Salary earned through the Termination Date (as defined below); (ii) unpaid expense reimbursements (subject to, and in accordance with, paragraph 6 of this Agreement); and (iii) any vested benefits you may have under any employee benefit plan of the Company through the Termination Date, which vested benefits shall be paid and/or provided in accordance with the terms of such employee benefit plans (collectively, the \"Accrued Benefits\")."
- [81] "Within fifteen (15) days of any termination of this Agreement, Customer shall pay to eGain all unpaid fees accrued prior to termination."
- [129] "Notwithstanding termination of this Agreement, each party shall pay to the other, within five (5) days after the effective date of such termination, any and all fees (including costs and expenses) owed hereunder as of such termination."
- [149] "upon expiration or termination Sekisui shall remain liable to pay Qualigen all Financing Payments then due under the Development Plan based upon the milestones that Qualigen has completed by the date of such expiration or termination"
- [211] "Upon termination of this Agreement, (a) each Party's liability for any charges, payments or expenses due to the other Party that accrued prior to the date of termination shall not be extinguished by termination, and such amounts (if not otherwise due on an earlier date) shall be immediately due and payable on the termination date"
- [271] "Termination or expiration of this Agreement shall not relieve a Party of any liability for any breach that occurred, or of any obligation to make payment that accrued, before or on the effective date of such termination or expiration, nor prejudice either Party's right to obtain performance of any obligation provided for in this Agreement that survives termination or expiration."
- [273] "Notwithstanding the foregoing, the right to payments accruing prior to the termination or expiration shall survive termination or expiration of this Agreement."
- [291] "Notwithstanding any termination of this Agreement for any reason, AGI has earned and shall be entitled to retain all royalties paid prior to termination and, in addition AGI shall be entitled to payment from the Company of all compensation and unreimbursed expenses, if any, outstanding as of the date of termination."
- [322] "each party's liability for any charges, payments or expenses due to the other party that accrued prior to the date of termination shall not be extinguished by termination, and such amounts (if not otherwise due on an earlier date) shall be immediately due and payable on the termination date"
- [350] "any payment obligations of the Parties hereunder accrued prior to the date of termination"
- [363] "Termination or expiration of this Agreement if by reason of material breach by Co-Host shall not affect any of Co-Host's payment obligations, all of which survive termination of this Agreement"
- [487] "Termination of this JV Agreement shall not relieve the Parties of their obligations due at the time of such termination, nor shall such termination prejudice any claim of either Party accrued, or to accrue, on account of any default or breach by the other Party."

**No clean sub-form separates the 16 payment-only TPs from the 40 payment-only
FPs.** Accrued-amounts-payable appears on both sides (TP c81/c129/c211/c322 vs
FP c1/c92/c173/c276); generic "obligations accrued / not relieved" appears on
both sides (TP c271/c487 vs FP c63/c275). c211/c322 (TP) and c63/c275 (FP) are
near-identical "accrued liability survives" clauses with opposite labels —
that is label noise at the boundary, not a wording distinction. One weak
signal: the TPs skew toward *specific, quantified or immediately-due* payment
(c6 final statement, c21 fixed caps, c76/c129/c211/c322 immediately due,
c149 milestone payments), while the FPs skew toward *generic survival*
language ("shall survive", "shall not relieve", "obligations ... remain in
full force"). But c273/c350/c363 (TP) are generic-survival too, so the signal
is not a rule.

### 1b(ii). Licence-survival TPs (9)

- [27] "Upon termination (but not expiration) of this Agreement for any reason, Licensee shall be entitled to use the Licensed Domain Names and Licensed Content for a limited period of time, not to exceed ninety (90) days, during which it shall diligently work to transition to another solution."
- [35] "then the licenses and appointments described in Section 2 shall remain in effect with respect to such unsold Product units (and such Section 2 shall not terminate) until the earlier of (i) the date on which the last Product in Reseller's inventory is sold to a Customer and/or End User, or (ii) 1 year from the date of the termination of this Agreement."
- [83] "To the extent any Development owned by Life Technologies relates directly to the practice of, or constitutes an improvement to, the Assay, Life Technologies hereby grants to Biocept, during the Term of this Agreement, and, except in the case of termination of this Agreement by Life Technologies for Biocept's uncured material breach, after expiration or termination of this Agreement, a non-exclusive, worldwide, royalty-free, fully-paid license, including the right to sublicense, under Life Technologies' Intellectual Property Rights in such Developments, solely to develop, make, have made, use, sell, have sold, offer for sale, import, perform and provide the Assay."
- [91] "If this Agreement is terminated by Sparkling, due to Garman's default, the license herein granted shall continue, but shall be converted to a perpetual license pursuant to which Sparkling shall not be required to pay any further fees to Garman hereunder, and Garman shall immediately return all fees paid under this Agreement for services not yet rendered"
- [170] "for a period of six (6) months following the effective date of expiration or termination, PAPA JOHN'S shall have the right to continue to use, display and distribute copies of Materials which bear the Celebrity Endorsement and which were printed and published, or irrevocably booked for publication or display with a third party, prior to the effective date of expiration or termination"
- [187] "Termination of this Agreement shall not affect the rights and obligations of the Parties accrued prior to termination hereof nor any license grants then in existence"
- [236] "if the Agreement is terminated for any reason other than Berkshire's material breach, then for thirty (30) days following such termination, Berkshire may continue to use any printed material already produced under this Agreement."
- [379] "Any end-user licenses of the Software granted under the terms of this Agreement will survive the end of the Term in accordance with the terms of the applicable end-user license agreement."
- [418] "the licenses granted to BLI from Ginkgo pursuant to Section 9.2 (Grants to BLI) and the licenses granted to Ginkgo from BLI in Section 9.1.1 (Scope of Grants) and 9.1.2 (License Grant to Exploit [***]) shall survive and become perpetual, irrevocable, and royalty-free"

### 1b(iii). Buy-back / last-buy TPs (6)

- [67] "the Supplier may buy from the Distributor all or any stocks of Products for the current market value for those Products."
- [82] "The Franchisee grants to BKC or its designee upon termination or expiration of this Agreement, the option to purchase all usable paper goods, containers and printed menus bearing any of the Burger King Marks or trade names at the price paid by the Franchisee and to purchase the Franchisee's restaurant equipment, furniture, fixtures and signs at fair market value."
- [270] "AIRSOPURE shall have the right, but not the duty, to be exercised by notice of intent to do so within 30 days after termination or expiration, to purchase any or all signs, advertising materials, supplies and inventory and any other items bearing AIRSOPURE's Licensed Marks, at Your cost or at fair market value, whichever is less."
- [298] "Aura shall have the right but not the obligation to purchase any or all Products then in Aura's possession at the invoiced price(s). In the event that Aura does not elect to purchase said Products, Aura, at its cost, shall return all such non-purchased Products to Zanotti."
- [470] "Within thirty (30) days after expiration or non-renewal under this Agreement and/or default under your lease/sublease for the premises, we shall buy from you (and/or your affiliates) all assets of the Franchised Business."
- [479] "Upon the termination or expiration of the Franchise, we will have the option, but not the obligation, exercisable for thirty (30) days upon written notice to you, to purchase at fair market value all of the assets of the Franchise, including all approved equipment, fixtures, furniture and signs and all supplies, materials, and other items imprinted with any Mark, and to take an assignment of the lease for the Premises and any other lease or concession agreement necessary for the operation of the Franchise."

### 1b(iv). Audit / records TPs (6)

- [30] "We have the right, both during and after the Term of this Agreement, to inspect, copy and audit your books and records, your federal, state and local tax returns, and any other forms, reports, information or data that we may reasonably designate."
- [100] "During the term and for a period of three (3) years following the termination or expiration of this Agreement, the Reseller shall maintain complete books of accounts and records consistent with sound business and accounting principles and practices consistently applied."
- [102] "Inktomi shall keep true and accurate books and records, in accordance with Generally Accepted Accounting Principles (\"GAAP\"), relating to all costs and expenses for which Inktomi is entitled to charge Microsoft pursuant to Section 4.1 above, throughout the Term and for eighteen (18) additional months thereafter. Inktomi will permit Microsoft to have access to, and to make copies of, all such books and records for purposes of auditing and verifying such costs and expenses, provided that Microsoft shall give Inktomi reasonable notice prior to each requested audit and shall perform such audit during normal business hours at Inktomi's office(s) where such records are normally kept."
- [185] "The Parties (including Online BVI on behalf of the Online Group) agree to maintain records (i) of all information reasonably necessary to verify all calculations to be made under Section 8.3.2, and (ii) supporting, verifying and necessary to demonstrate the calculation and collection of fees and/or revenue, as well as any deductions thereto, and payments made hereunder, including, without limitation, budgets, purchase orders, expense records, invoices, correspondence, banking and financial and other records pertaining to the determination of Gross Revenue, Direct Expenses and Adjusted Net Revenue, during the term of this Agreement and for a period of two (2) years following the expiration or termination hereof."
- [452] "CAPSUGEL agrees to retain all such Records for a period of five (5) years after the expiration of the Term or after termination of this Agreement."
- [490] "Affiliate shall have the right, at its sole cost and expense, during the Term and for one (1) year thereafter, to examine during normal business hours the books and records of Network for up to the prior calendar year and the then-current calendar year solely to the extent reasonably necessary to verify the Revenue Share Records."

### 1b(v). Transition / wind-down services TPs (30)

- [9] "PPI shall during the remainder of the Term and for a period of up to [**] ([**]) years thereafter continue to manufacture and supply the Product to EKR at cost without mark-up until such time that EKR can secure an FDA approved manufacturing facility for the Product."
- [31] "Commerce One's support and maintenance obligation of the Software and MarketSite.net Service shall continue after termination or expiration of this Agreement with respect to all Software Users granted access to the Software and MarketSite.net Service prior to termination or expiration of this Agreement."
- [48] "In the event that the Servicer resigns or is terminated hereunder, the Servicer shall use its commercially reasonable efforts to and shall cooperate with the Owner and take other reasonable steps requested by the Owner to assist in the orderly and efficient transfer of the administration of the Serviced Assets to the successor Servicer."
- [53] "On its resignation or termination, the Servicer will cooperate with the Issuer, the Owner Trustee, the Indenture Trustee and the Successor Servicer in effecting (i) the termination of its rights and obligations under this Agreement and (ii) an orderly transition of such rights and obligations to the Successor Servicer."
- [54] "MediWound's ability to do so, by transferring MediWound's applicable Third Party manufacturing relationships to Vericel"
- [57] "Reseller shall retain all Customer Agreements with Customers and TouchStar shall continue to provide Support Services under such Customer Agreements for the remaining term of such Customer Agreements."
- [68] "the Contractor shall use its best efforts to effect the orderly and efficient transfer of the administration of the Notes to the Company or other party designated by the Company to assume responsibility for such administration"
- [69] "HSNS shall have the right to access and use the Application solely to provide Outsourcing Services, but only to the extent necessary to provide Outsourcing Services through the remaining unexpired term of an applicable Agreement with the Outsourcing Customer"
- [71] "at Customer's option and pursuant to Customer's instructions, Manufacturer shall provide Customer with sufficient inventory of such terminated Product to ensure business continuity according to then-current terms and pricing (subject to Section 3) until the earlier of: (i) Customer's identification of, and securing of Regulatory Approval for, another supplier of such terminated Product or (ii) unless otherwise set forth in the applicable Facility Addendum as the \"Inventory Tail Period\" for such Product, a time period that reflects Customer's reasonable needs of such Product as mutually agreed upon by the Parties in good faith."
- [80] "reclamation of a Terminal Party's capacity will not release the Terminal Party from providing, operating and maintaining its respective Terminal Station until a reasonable agreement is negotiated in order to ensure the continuous operation of the said Terminal Party's Terminal Station after reclamation of its capacity"
- [87] "developer will, as requested by and at additional cost to Client, provide up to three (3) months of Fee billable assistance (collectively, the Termination Assistance Services) in transitioning from Developer to an alternative software service provider"
- [90] "Fleet shall continue to supply the Product under the then current terms and conditions of this Agreement for as long as is necessary to enable the transfer of the manufacture of the Product to Columbia or a third party supplier in accordance with Section 12.3 (e)"
- [123] "will fill and level all pits, mounds, ruts, and shall restore the surface to as near its original condition as is reasonably practicable within ninety (90) days after termination of the provisions of this AGREEMENT related only to the Property."
- [177] "continue to conduct such Clinical Trials being conducted by or on behalf of SFJ or an Affiliate as of the effective date of termination for up to [***] to enable such transfer to be completed without interruption of any such Clinical Trial"
- [216] "Such license shall also include Zogenix's agreement to use Commercially Reasonable Efforts to enable Distributor to establish manufacturing capability for the Product in or for the Territory at Distributor's cost."
- [245] "Exact intends for Pfizer to continue providing Advertising services for the Product pursuant to Section 3.2(d). Thereafter, the Parties will use good faith efforts to agree to the Advertising services that will be provided by Pfizer during the Tail Period in accordance with Section 3.2(d) and Exhibit 8.8(b)."
- [268] "upon timely written request of SIGA, use Commercially Reasonable Efforts to assign any Customer Contract identified in such notice then in force to SIGA."
- [279] "Termination under Subsection 4(a) shall trigger a phase-out period during which Reseller may continue to provide products and services to Customers. Such phase-out period shall be the longer of (i) the remaining term of the agreement between the Reseller and its Customers, and (ii) 18 months."
- [290] "Upon any termination or expiration of the Term the Parties will cooperate in good faith to promote a smooth customer transition, and in any event, Company will, at ACSI's option, continue to operate the Mirror Company Site and offer Spoken-Word Audio Products through the Spoken-Word Audio Sub-Section in accordance with the terms of this Agreement for a period of up to six (6) months following such termination."
- [340] "Licensee may retain sufficient copies of the Master Copy of each Licensed Product in object code form to enable Licensee to meet its maintenance and support obligations to its Customers, if any."
- [369] "WLI shall provide, at no cost to Power2Ship, reasonable training, including but not limited to, training of Power2Ship's sales and technical personnel, to enable Power2Ship to meets its obligations under this Agreement, including its obligation to provide service or support to end-users following termination of this Agreement."
- [421] "Upon termination, Consultant agrees to perform the necessary information transfer required at the time."
- [427] "the Company shall be obligated to provide MBE with data reasonably necessary for MBE to convert or implement the non-Company systems, procedures and practices."
- [430] "Upon the termination of this Agreement, Operator shall cooperate in the transition of operations to Owner or a successor operator and upon Owner's request, will promptly deliver all books and records and other property (including, without limitation, intellectual property) of Owner to Owner or the successor operator, as applicable."
- [436] "In the event of any termination of the Project by University, (a) University agrees to complete Phase I and II of the Project, and (b) ArTara will continue to provide annual funding until the completion of Phase II."
- [437] "In case of termination of the Agreement, NLS and Eurofarma shall immediately work on a transition out plan, with activities and timelines agreed by the Parties to ensure a proper handover of the Licensed Product so that its market position and the obligations to prescribers, patients and regulatory authorities are fulfilled in accordance with Eurofarma best practices."
- [440] "upon termination or expiration of this Agreement, any releasable Product in Heritage's possession shall be promptly delivered to Premier within [***]."
- [463] "each party will provide full cooperation and execute necessary documents and make necessary filings with any Government authorities and/or judicial bodies to ensure that JVC can be voluntarily wound up in the most time and cost efficient manner. The Parties agree that during the pendency of the winding up, the JVC will be allowed to use the Technical Know How to the extent the same is necessary for the purpose of implementing any orders pending in favour of its customers."
- [478] "Supplier shall promptly cooperate with Customer to transfer and transition supply of the Products to a Third Party supplier. Upon Customer's request, Supplier shall cooperate with Customer in the transfer of technology and know-how necessary to Manufacture Products to such Third Party supplier, including providing Customer and the Third Party supplier with reasonable access to the Facilities and consulting services related to Manufacturing of the Product."
- [489] "If so requested by Client in connection with a planned or potential continuation of the business, EFS shall cooperate with Client and its affiliates in order to transfer any remaining operations to them or any other entity that Client may so designate without interruption of the Playboy Commerce Business' availability."

### 1b(vi). Other TPs (18)

Sell-off / continued sale (14):

- [0] "the Distributor may continue to sell any Products in the Market which are in its inventory"
- [20] "IntriCon shall have a right after termination to continue selling existing products that include the Dynamic Hearing Technology as long as IntriCon pays the appropriate royalties in accordance with the payment clauses in section 4.9"
- [36] "Upon termination of this Agreement, Schoolpop shall have the right to continue to sell any Cards in its possession for a period of three (3) months following the effective date of termination, subject to compliance with the applicable terms and conditions set forth herein"
- [38] "DIALOG and/or its Affiliates may continue to Sell Licensed Products to such customer through the term of the Wind Down Period and for the remainder of the term of such Continuing Obligation, provided that in no event may DIALOG or its Affiliates Sell Licensed Products to such customer pursuant to this Section 15.4(b) for a period longer than [***] after the effective date of termination of this Agreement."
- [39] "Vyera shall have the right to sell or otherwise dispose of any inventory of any Licensed Product on hand at the time of such termination or in the process of manufacturing provided that, Vyera shall be responsible for the payment of all obligations under Article 8 with respect to any sales of Licensed Product that occur during the subject wind-down period"
- [52] "LEA shall, for a period of six (6) months (\"Sell-Off Period\") following the effective date of termination of the license granted by T&B hereunder, have the right to fulfill commitments made to customers during the Term."
- [85] "Upon termination of this Agreement for any reason, ALFA AESAR may i) return its current inventory of Products for reimbursement by NTC or ii) keep its current inventory of Products and continue to sell such Products pursuant to the terms hereof until depletion of inventory."
- [108] "ending on the last day of the [***] following the effective date of such termination, to sell any inventory of Product affected by such termination that remains on hand as of the effective date of the termination, so long as Aimmune pays to Xencor all amounts payable hereunder (including milestones) applicable to said subsequent sales, as applicable, in accordance with the terms and conditions set forth in this Agreement and otherwise complies with the terms set forth in this Agreement."
- [158] "After termination of this contract, there shall be a sell-off period (defined in APPENDIX 2) following the date of termination of this contract."
- [205] "Any Endorsed Products that may have been manufactured by or for Company prior to the termination or expiration of the Contract Period may be sold by Company during the ninety (90) day period next following the date of termination or expiration"
- [292] "the Company will have the right to dispose of its inventory of Products existing at the time of termination or expiration of this Agreement and the right to use the name, likeness, image and personal identification of the Professional in connection with the disposition of such inventory. The right granted in this section shall expire six (6) months after the termination or expiration of this Agreement."
- [417] "After early termination of this Agreement (other than a termination based on a breach of Sections 5 or 8 by Integra) and continuing for a period of eighteen (18) months thereafter, Integra and its Affiliates may Sell any Treated Integra Product and Partially Treated Integra Product in its inventory in the Field, and may, with respect to all components which, prior to the effective date of termination, were ordered or manufactured with the anticipation of being included as Treated Integra Product or Partially Treated Integra Product, complete their manufacture and sell them as though they had been inventory on the effective date of termination, subject to payment of all amounts payable to PcoMed for such Sales under this Agreement."
- [432] "Notwithstanding Paragraph 15(b), in the event of termination of this Agreement, Licensee shall have a period of ***** from the date of such termination (unless such termination occurs less than ***** prior to the expiration of this Agreement in which case the time period shall be shortened accordingly so as not to exceed the date of expiration) in which to sell-off existing inventory of Wireless Products already in the Distribution Channels (\"Sell Off Period\")."
- [473] "For a period of six (6) months at the end of the Term (the \"Sell-off Period\"); provided that the Agreement was not terminated by Wade as permitted herein, Naked will have the right to continue to sell the Wade Products (defined below) for which orders have already been placed at the end of the Term on the terms and conditions herein."

Fulfil pre-termination orders (2):

- [11] "Should the Agreement expire during the period of performance, all remaining Work of each Purchase Order will be completed under the terms of the Agreement then in effect on the date of award for each respective Purchase Order, unless modified in writing by mutual consent of the parties"
- [345] "in the event the Agreement terminates for any reason other than a breach hereof by Distributor, Company shall be obligated to process orders accepted by Company prior to the effective date of such termination or expiration or within Ninety (90) days thereafter."

Other (2):

- [34] "After the termination of this Agreement, Party B shall strictly perform the Financial Leasing Agreement signed with the Driver User until the lease expires." (perform a separate agreement to expiry)
- [337] "direction, such copies of BNL data maintained on the VIIP system in a format and in a manner as designated by BNL." (ambiguous truncated quote; data maintenance/transfer)

## 1c. PT simulation — flip every payment-only predicted-YES to NO

**Simulation rule:** every predicted-YES whose evidence quote was classified
payment-only in §1a/§1b (40 FPs + 16 TPs in the allowed set) is flipped to NO.
Nothing else changes. This is the counterfactual of a revised wording that
removes the payment limb entirely (i.e. bare payment after termination no
longer counts).

**Caveat (important):** the simulation assumes the model would answer the same
on the non-payment limbs — i.e. that removing the payment limb does not change
how it judges transition, licence, buy-back, audit or sell-off evidence, and
that no payment-only contract also contains a non-payment limb the model
missed. In a real re-run the model re-reads the whole clause under the new
wording, so the realised numbers will differ somewhat.

| Set | | TP | FP | FN | P | R | F1 |
|---|---|---|---|---|---|---|---|
| Allowed (240) | Actual | 85 | 65 | 5 | 0.567 | 0.944 | 0.708 |
| Allowed (240) | **Simulated** | **69** | **25** | **21** | **0.734** | **0.767** | **0.750** |
| Dev (140) | Actual | 51 | 36 | 4 | 0.586 | 0.927 | 0.718 |
| Dev (140) | **Simulated** | **41** | **16** | **14** | **0.719** | **0.745** | **0.732** |
| 0–99 (100) | Actual | 34 | 29 | 1 | 0.540 | 0.971 | 0.694 |
| 0–99 (100) | **Simulated** | **28** | **9** | **7** | **0.757** | 0.800 | **0.778** |

**Reading:** dropping the payment limb trades 16 TPs for 40 FPs in the allowed
set. Precision jumps +0.17 (dev: +0.13), recall falls −0.18 (dev: −0.18), and
F1 improves only modestly: allowed +0.042 (0.708 → 0.750), **dev +0.014
(0.718 → 0.732)**. On dev the gain is small because dev's payment-only
TP:FP ratio (10:20) is less favourable than 0–99's (6:20). The payment limb
is worth removing — precision is the binding problem (0.54–0.59) and the
recall cushion is large (0.93–0.97) — but it is not a free win: expect PT
recall to land around 0.75, and the F1 gain on truly unseen contracts is
likely small. The residual 25 FPs (allowed) are licence survival (6),
transition (6), blanket survival / indemnity / sell-off (10) and audit (3) —
a second round would be needed to move precision further, and there is no
clean wording lever for those (see §1b(i) label-noise note and the transition
FPs c41/c99, which look genuine yet are labelled NO).

---

# 2. Price Restrictions (full depth)

## 2a. False alarms in the allowed set — cause table (n = 11)

| Cause | FP | Share |
|---|---|---|
| Price-freeze / cap clauses | 5 | 45% |
| "Permission needed to sell at another price" (change requires agreement/consent) | 1 | 9% |
| Discretionary price-setting (a party *may* set/impose prices) | 2 | 18% |
| Price calculation / indexing | 0 | 0% |
| Genuine direct forbids / caps (direct "may not / shall not" price language) | 3 | 27% |

**Headline:** only 3 of 11 FPs (discretionary [30], [470] + mutual-agreement
[338]) are the out-of-scope forms the v3 wording already tries to exclude —
and the model fired on them anyway, so the v3 NO rules are not biting.
The other 8 FPs *look like* genuine restrictions under CUAD's own text:
5 are freezes/caps and 3 are direct forbids. Lawyers did not mark them.

### 2a(i). Price-freeze / cap FPs (5)

- [37] "TrueLink agrees that the costs for any Hosting Services will not increase for a period of one year from the date of this Agreement" — a 1-year freeze, but on *costs*, not on a price charged.
- [299] "Channel Partner shall be charged a maximum rate of [***] per User (\"Special Pricing\") for all Business Entities signed up by Channel Partner during the first three (3) full calendar months following the Effective Date (\"Introductory Period\")." — a stated maximum rate, limited to a 3-month introductory period.
- [310] "provided that Erchonia agrees that the prices listed in Exhibit A shall not be increased during the first 90 days of this agreement." — a direct freeze, but only 90 days.
- [369] "The Unit prices and monthly License Fees of $[*] can't be increased by WLI under the terms of this Agreement." — a direct forbid on increasing prices/fees, no time limit stated.
- [390] "Payments to Entrust for the support services identified in the Enterprise License as of the Effective Date shall be three hundred thousand U.S. dollars (U.S. $300,000.00) for the calendar year 1997 and shall not increase by more than inflation as measured by the Canadian CPI for any one-year renewal period." — a cap expressed via a CPI index (also a price-calculation/indexing element).

### 2a(ii). Permission-needed FP (1)

- [338] "Any change in the suggested retail selling price will be mutually agreed by the parties." — price can only change by mutual agreement.

### 2a(iii). Discretionary price-setting FPs (2)

- [30] "We may, from time to time, but only to the extent permitted by law, establish and impose maximum and minimum prices for the goods and services that you are permitted to sell or offer to sell."
- [470] "You agree that we may set reasonable restrictions on the maximum and minimum prices you may charge for the Approved Products and Services offered and sold at the Franchised Business under this Agreement."

Both are exactly the form the v3 wording says is NO ("may establish maximum
prices") — the model answered YES anyway.

### 2a(iv). Price calculation / indexing FPs (0)

None classified here; c390's CPI element is noted under freeze/cap.

### 2a(v). Genuine direct forbid / cap FPs (3)

- [216] "Distributor and its Affiliates and Sub-distributors shall not sell the Product in combination with or as part of a bundle with other products, or offer packaged arrangements to customers that include the Product, in such a manner as to disproportionately discount the selling price of the Product as compared with the weighted-average discount applied to the other products" — forbids a *discounting practice* (bundling), not a price change.
- [431] "Designated Sponsor Products sold by Sponsor with the Promotion offer may not be sold at a higher list price than the same (or substantially similar) product(s) that do not contain the Promotion offer." — a relative-price parity rule, not a cap on changing a price.
- [479] "If we establish such prices for any services or products, you agree not to exceed or reduce that price, but will charge the price for the service or product that we establish." — the franchisor sets the price; the franchisee must charge exactly it. There is no price the franchisee sets and is then restricted from changing.

## 2b. True positives in the allowed set — same classification (n = 5)

| Cause | TP |
|---|---|
| Price-freeze / cap clauses | 4 |
| Genuine direct forbids / caps | 1 |
| Permission needed | 0 |
| Discretionary price-setting | 0 |
| Price calculation / indexing | 0 |

- [0] (freeze/cap) "any increase in price based upon market demand shall not be so great as to deprive Distributor of its normal and customary profit margin."
- [71] (genuine direct forbid) "Customer may not change the price of Buy-Sell -29- Source: UPJOHN INC, 10-12G, 1/21/2020 materials during any Fiscal Year."
- [239] (freeze/cap) "the Price may not increase more than the [***] for such period or [***]%, whichever is higher."
- [337] (freeze/cap) "VIP may adjust the rates in Schedule A to VIP's then current standard rates for such services, provided that it provides BNL with notice of any such adjustment not less ~han thirty (30) days prior to any such adjustment and that such rates shall not increase by more than ten ( 10% ) percent per year"
- [345] (freeze/cap) "such increase does not exceed 5% of the preceding year's Prices"

**The freeze/cap form does not separate TP from FP.** 4 of 5 TPs are
freeze/cap clauses, and so are 5 of 11 FPs. The near-identical pair c369 (FP:
"Unit prices ... can't be increased") vs c337 (TP: "rates shall not increase
by more than 10% per year") shows the boundary is not in the wording form —
it is in what is being priced and for how long (fees vs rates, a stated
schedule vs a party's own price, short promotional freezes vs ongoing caps),
and partly in label noise. No cause in this table can be dropped without
taking TPs with it, except the discretionary + permission forms.

## 2c. Price simulation — drop the over-broad limbs

**Simulation rule (S-Price), defined from the cause analysis:** flip to NO any
predicted-YES whose evidence is (i) a discretionary right to set/impose
prices (c30, c470) or (ii) a change-requires-mutual-agreement clause (c338).
These are the two forms the v3 wording already labels NO but the model still
fires on; the simulation assumes a revised wording with explicit, sharper NO
rules for exactly these two forms catches them. No TP is flipped: none of the
5 TPs is in either form (all 5 are direct caps/forbids). FN unchanged.

| Set | | TP | FP | FN | P | R | F1 |
|---|---|---|---|---|---|---|---|
| Allowed (240) | Actual | 5 | 11 | 2 | 0.313 | 0.714 | 0.435 |
| Allowed (240) | **Simulated** | **5** | **8** | **2** | **0.385** | **0.714** | **0.500** |
| Dev (140) | Actual | 3 | 9 | 2 | 0.250 | 0.600 | 0.353 |
| Dev (140) | **Simulated** | **3** | **7** | **2** | **0.300** | **0.600** | **0.400** |
| 0–99 (100) | Actual | 2 | 2 | 0 | 0.500 | 1.000 | 0.667 |
| 0–99 (100) | **Simulated** | **2** | **1** | **0** | **0.667** | **1.000** | **0.800** |

Flipped contracts: allowed 3 (c30 in 0–99; c338, c470 in dev); dev 2 (c338, c470).

**Negative result — the freeze/cap limb cannot be dropped.** Sensitivity check
(flipping the freeze/cap FPs as well): allowed set TP 5→1, FP 11→3, FN 2→6,
P 0.250 / R 0.143 / F1 0.182; **dev TP 3→0, F1 0.000**. The freeze/cap limb
*is* the TP-bearing limb (4 of 5 TPs). The 5 freeze/cap FPs and 3 genuine-
forbid FPs must be addressed some other way than by deleting the limb — or
accepted as residual error. After S-Price, the 8 remaining FPs (allowed) are
all freeze/cap or genuine-forbid forms that lawyers simply did not mark;
precision would still be only 0.385.

**Caveat:** same as PT — the simulation assumes the model answers the same on
the retained limbs under a revised wording, and that the sharper NO rules
actually catch c30/c338/c470 on a re-run. Small-n warning: with 3 dev TPs, a
single TP lost or gained swings dev F1 by ~0.1.

---

# 3. Minimum Commitment (cause-sort only, FPs n = 26)

| Cause | FP | Share |
|---|---|---|
| "At least" thresholds that are NOT purchase commitments — events / deliverables | 8 | 31% |
| "At least" thresholds that are NOT purchase commitments — percentages (financial ratios, ownership %, availability/uptime %) | 5 | 19% |
| "At least" thresholds that are NOT purchase commitments — staffing levels | 1 | 4% |
| "At least" thresholds that are NOT purchase commitments — other (operating hours, insurance floors, liquidity/financial covenants, marketing spend, shipping volume, funding, supply-to-provide, data retention) | 10 | 38% |
| Genuine minimum purchase / payment | 2 | 8% |

- **Events / deliverables (8):** [236] "Auriemma will participate in one (1) recording session annually during the Services Period of not more than two (2) hours, not including travel time, to record a radio advertising spot at a date and location to be mutually agreed upon;"; [255] "Sponsor a minimum of three (3) \"live\" power buy announcements (\"Live Ads\") during the course of three (3) telecasts."; [281] "Preparation, maintenance and running of one (1) T-1 C5 Corvette race vehicle to race in:"; [380] "Make himself available for four (4) sessions for production of photographs, or radio, television, video or other multi-media programming for use in Bizzingo's advertising or promotional materials, with each such session not exceeding eight (8) hours."; [411] "Developer must submit one or more site(s) for approval, enter into binding leases or purchase agreements and open to the public the number of El Pollo Loco® Restaurant(s) on such approved sites each calendar year as required on the Development Schedule, all as set forth on Exhibit \"B\" attached hereto and made a part hereof."; [437] "The Joint Steering Committee shall meet a minimum of four times per calendar year at least once in person and otherwise by video- or telephone conference."; [462] "drkoop.com shall, during the Initial Term (as defined below) provide * * * advertising banner and e-commerce tile impressions consisting of Sponsor Advertising Content* * * shall be delivered during each month of the Initial Term."; [473] "Athlete will participate in at least one (1) scheduled Advisory Board meeting by phone or in-person, provided that such meeting is held in Miami on a date acceptable to Wade."
- **Percentages (5):** [63] "The Specified Minimum Percentage shall initially equal 350% of the Company's Company Action Level RBC."; [95] "the Trust and the Investment Adviser have determined that it is appropriate and in the best interests of the Fund and its shareholders to maintain the Fund's daily \"Net Investment Income\" (as defined in paragraph 1.1 below) at or in excess of zero"; [99] "Network Availability Workdays in South African work schedule 8H-20H 98% availability Monthly"; [127] "As used herein, the \"Minimum Ownership Threshold\" shall mean beneficial ownership equal to or greater than 2.0% of the issued and outstanding shares of Common Stock."; [464] "The ebix Insurance Center shall be operational and fully functionally at least ninety nine percent (99.0%) of the time during the Term, without taking into account scheduled downtime and maintenance which shall not exceed in the aggregate, one (1) hour in any one (1) month period."
- **Staffing (1):** [102] "Inktomi will assign two (2) full-time Inktomi employees exclusively dedicated to maintenance duties hereunder."
- **Other non-purchase thresholds (10):** [86] "the operation by the Company of at least one (1) Aircraft"; [108] "provided, that any such clinical trials insurance coverage shall, prior to the First Commercial Sale of a Product, in no event be less than [***] Dollars ($[***]) per loss occurrence, and product liability insurance coverage shall, after such First Commercial Sale, in no event be less than [***] Dollars ($[***]) per loss occurrence." (insurance floor); [114] "Such office shall be open at least forty (40) hours per week for the conduct of business between Grantee and its customers." (operating hours); [185] "the Online Group shall at a minimum (i) promote the availability of the Company-Skype Branded Application to all visitors of the Online BVI Web Site" (promotional duty); [214] "each party contributing a monthly investment of not less than $20,000 per month, in cash expenditure or in-kind contribution toward the marketing effort(s)." (marketing spend, not buying from the counterparty); [218] "Prime will, during the term of the Credit Agreement, maintain liquidity consisting of unused revolver availability\" under the Credit Agreement dated December!, 2002, as amended, with Prime et aland Guaranty, and/or unrestricted cash and cash equivalents of $25,000,000." (liquidity covenant); [427] "and all MBE Centers together fail to ship at least [***]* packages" (shipment volume); [436] "During the term of the Project in accordance with the Project Plan, ArTara will provide thirty thousand dollars (US $30,000) per year in funding for the Project, taking into consideration the time spent by University employees required for the Project." (funding, not purchase); [461] "HDS will provide Celebrity with a one (1) year complimentary supply (i.e., at least 365 caplets) of Clotamin product during the Term." (minimum to *provide*, not buy); [483] "PRESERVE ALL PPA DATA FOR A MINIMUM OF TWO YEARS FOLLOWING THE COMPILATION OF DATA." (retention period).
- **Genuine minimum purchase / payment (2):** [89] "\"Annual Royalty Advance Requirement\" shall mean (i) $1,000,000 in respect of Licensee's fiscal year beginning April 1, 1999, (ii) $2,000,000 in respect of Licensee's fiscal year beginning April 1, 2000" (minimum royalty advance — a minimum payment, not a purchase of goods); [270] "You will purchase from AIRSOPURE and AIRSOPURE will sell to You for resale or lease at the Center to customers in the Exclusive Territory an opening order of Products having an aggregate cost to You of from $5,000.00 to $10,000.00, by mutual agreement, based on market conditions." (a genuine opening purchase order — but one-off, not a per-period minimum; GT NO).

**Expected direction (and the tension in it):** aligning the wording with
CUAD's "must buy from the counterparty" would remove 24 of 26 FPs. But a
rough cause-sort of the 66 allowed-set TPs shows about half of them are NOT
"must buy" either — roughly 33 purchase/payment minimums vs ~33 non-purchase
minimums (staffing 3, events/impressions/deliverables ~19, percentages and
financial floors ~7, quotas/generic ~3, plus a minimum-to-supply). A literal
"must buy" narrowing would therefore trade ~24 FPs for ~33 TPs — likely a net
F1 loss, not a win. The finer line, if step 2 wants one, is to exclude the FP
causes that (nearly) never appear among TPs — financial-ratio/ownership/
availability percentages, insurance floors, data-retention periods, operating
hours, liquidity covenants — while keeping staffing, events and deliverable
minimums, which lawyers do mark. The 2 "genuine" FPs are a warning that even
genuine-looking purchase minimums (a one-off opening order; a royalty
advance) are sometimes not marked.

---

# 4. Volume Restriction (cause-sort only, FPs n = 22)

| Cause | FP | Share |
|---|---|---|
| Hard caps on use / quantity / activity | 9 | 41% |
| Fee increase / consent requirement on exceeding a threshold (CUAD's own form) | 2 | 9% |
| Other (financial, ownership, offering-size and counting caps — not use of the product/service) | 11 | 50% |

- **Hard caps (9):** [1] "\"Maximum Distribution Commitment\" means [* ] , as may be increased by Google pursuant to Clause 4.2 (Maximum Distribution Commitment)."; [3] "up to 150 MB of mirrored computer storage on the Hosting Computer"; [69] "HSNS may make a reasonable number of copies (not more than five (5)) of the Application for archival purposes"; [85] "\"Research Quantities\" means, in the case of nanomaterials and coated nanomaterials, quantities purchased and distributed in individual orders of 54 kilograms or less, and, in the case of dispersions of nanomaterials, quantities purchased and distributed in individual orders of 60 kilograms or less."; [173] "Client may have up to twenty (20) different advertising banners in rotation for display during any one week."; [265] "in no events shall exceed three such units."; [281] "Torvec will provide to Vendor the use of up to 2 Differential units to be used in the T-1 C5 Corvette for testing, evaluation and racing purposes.."; [315] "In no event shall any Purchase Order: require delivery of more than [*] units of [*] and [*] units of [*] in any [*] (the \"Porex Capacity Limitations\")."; [379] "Distributor may distribute, license and sell up to 20% of the Product purchased from WGT directly to end-users in the Territory."
- **Fee increase / consent on exceeding (2):** [385] "Additional fees will apply if the annual allowances below are exceeded" — the threshold/allowance detail sits elsewhere in the clause; the model fired on the fee sentence alone. [472] "telephone support as reasonably requested by MORPHO at the rate of $100 per hour for all hours in excess of 40 hours in any one-year term" — an hourly rate for excess support hours; the "use" being exceeded is support time, not use of the product/service.
- **Other (11):** [68] "have an aggregate principal amount up to $50,000,000" (debt principal); [92] "not more than three (3) Impressions per Channel page will count towards delivery of guaranteed Impressions" (a counting rule, not a use limit); [95] "Any Expense Waiver recovery payment by the Fund to the Investment Adviser shall not cause the Operating Expense for the Fund's full year of operations to exceed 1.25% of the Fund's average daily net assets" (expense ratio); [96] "Calculation Amount: The lesser of (a) USD 20,000,000.00 and (b) the aggregate Principal Balance (as defined in the Pooling and Servicing Agreement) of the Class I-A-22 Certificates as of the last day of the relevant Calculation Period" (financial calculation); [127] "the Marathon Parties and their Affiliates, in the aggregate, may acquire beneficial ownership of up to 12.5% of the Company's outstanding shares of Common Stock" (share ownership); [176] "T-Mobile may without liability limit at its own discretion the availability of all or any of the Hosting Services above the level of the traffic forecasts of Hosting Services as defined in article 5 and Appendix 4" (a discretionary right to limit availability, no fee/consent); [177] "SFJ will be obligated to pay or incur up to One Hundred Twenty Million U.S. Dollars ($120,000,000.00) of Development Costs (\"Maximum Development Costs\") in accordance with the funding schedule set forth in Section 4.2." (funding cap); [196] "Lightbridge shall have a right of first refusal to participate in such Project as a sub- contractor to Lloyds, and shall be entitled to perform such work which would generate up to twenty-five percent (25%) of the total fees payable to Lloyds as general contractor under the Project." (work-share cap); [203] "owning, controlling or otherwise having any beneficial or other ownership interest in more than 12% in the aggregate of the shares of Common Stock outstanding at such time" (share ownership); [494] "the aggregate Purchase Price for all Equipment purchased in connection with any Schedule must be less than, or equal to, the Maximum Aggregate Capitalized Lessor's Cost specified in Section 2:05" (financial cap); [504] "up to a total of 400,000 shares (the \"Offered Shares\") of its 8.250% Series A Cumulative Redeemable Preferred Stock, par value $0.01 per share (the \"Series A Preferred Stock\") as set forth below." (offering size).

**Expected direction (and the tension in it):** CUAD's description is
fee-increase/consent on exceeding a threshold — but the TP evidence shows
lawyers mark hard caps far more often: 29 of the 30 allowed-set TPs are hard
caps (hours, emails, units, servers, devices, impressions, inventory value)
and only ~1 is a fee-on-exceeding form. Narrowing the wording to CUAD's
literal text would collapse the category. The fix direction is the opposite
of narrowing to CUAD: **keep the hard-cap limb, but require the cap to be on
the use, quantity or provision of the contracted product/service** — which
removes the 11 "other" FPs (financial, ownership, offering-size, counting
caps), a form that never appears among the TPs. The 2 fee-on-exceeding FPs
show even CUAD's own form misfires when the threshold is on support hours or
an unspecified allowance, so that limb should also require the threshold to be
on use of the product/service itself. The 9 hard-cap FPs (storage MB, archival
copies, order kg, banners, test units, per-order delivery caps, distribution
share) are the genuinely hard cases — they are caps on *something* the
contract is about, and no wording form separates them cleanly from the TP
hard caps.

---

# 5. Wording implications (plain terms — NOT final v5 wordings; step 2 writes those)

- **Post-Termination Services:** drop the bare-payment limb. Saying "payment of
  amounts owed after termination counts" is what produces 62% of the false
  alarms, and lawyers mostly do not mark bare payment — accrued amounts,
  survival of payment duties, termination fees and refunds are nearly all
  unmarked. Keep the transition/wind-down, licence-survival, buy-back and
  audit limbs: they carry 69 of 85 TPs. Expect recall to fall from ~0.93 to
  ~0.75 and precision to rise from ~0.59 to ~0.72 on dev; the F1 gain on dev
  is small (+0.014), so this is a precision-for-recall trade, not a free win.
  Do not also try to fix the residual licence/transition/audit FPs in the same
  wording pass — there is no clean form separating them from TPs (see the
  near-identical TP/FP pairs), and two transition FPs (c41 notice-period work,
  c99 a duty to agree a plan) suggest the "work must actually happen after
  termination, and must be work the party itself does" line is worth stating
  explicitly, but it will not move many contracts.
- **Price Restrictions:** sharpen the NO rules the v3 wording already has
  instead of deleting a limb. Say explicitly that a mere right to set or impose
  prices, and a rule that a price can only change by mutual agreement, do not
  count. Do NOT drop the freeze/cap limb — it carries 4 of 5 TPs, and dropping
  it zeroes dev F1. After the fix, expect precision ~0.30 on dev (from 0.25)
  with recall unchanged; the remaining 8 FPs are direct freezes/forbids that
  lawyers did not mark, and there is no wording form that separates them from
  the TPs — the distinction seems to be whether the restricted party otherwise
  sets its own price, versus a price set by the counterparty, a stated rate, or
  a short promotional freeze. That may be statable as a rule ("the party must
  otherwise set the price itself"), but it is untested and the evidence base
  is 5 TPs, so treat it as a hypothesis for step 2, not a finding.
- **Minimum Commitment:** do not rewrite the wording as literally "must buy
  from the counterparty". That would remove ~24 of 26 FPs but also ~33 of 66
  TPs, because lawyers mark staffing, event, impression, quota and spend
  minimums about half the time. The safer direction is a targeted exclusion
  list for the FP causes that (nearly) never appear among TPs: financial-ratio
  / ownership / availability percentages, insurance floors, data-retention
  periods, operating hours and liquidity covenants. Keep the broad "any
  minimum" core. Note the two genuine-looking FPs (one-off opening order;
  royalty advance) as a warning that even genuine purchase minimums are
  sometimes unmarked.
- **Volume Restriction:** do not narrow to CUAD's literal fee/consent text —
  that describes only ~1 of 30 TPs. Keep the hard-cap limb and add a scope
  condition: the cap must be on how much of the contracted product or service a
  party may use, order or provide. That excludes the 11 financial/ownership/
  offering-size/counting-cap FPs, which never appear among TPs. Apply the same
  scope condition to the fee/consent limb (the threshold must be on use of the
  product/service, not on support hours or an unspecified allowance). The 9
  hard-cap FPs on plausible things (storage, copies, order sizes, banners,
  test units) have no clean separating rule and will likely remain.

## Caveats and limits

- Both simulations assume the model answers the same on the retained limbs
  under a revised wording. A real re-run re-reads each clause, so realised
  numbers will differ; the simulations are directional estimates, not
  predictions.
- Dev is the honest read (140 contracts); 0–99 is contaminated (wording was
  tuned on it), so its larger simulated gains (PT F1 0.694 → 0.778) should not
  be quoted as expected performance.
- Price Restrictions rests on 5 TPs in the allowed set (3 in dev). Every Price
  number here is fragile: one TP gained or lost moves dev F1 by ~0.1.
- Label noise at the boundary is real: PT c211/c322 (TP) vs c63/c275 (FP) are
  near-identical accrued-obligation clauses with opposite labels; Price c369
  (FP) vs c337 (TP) are near-identical "shall not increase" caps. Some
  residual error is unfixable by wording.
- The TP cause-sort for MinCommit (~33 purchase / ~33 non-purchase) and Volume
  (29/30 hard caps) is a rough secondary count from the TP evidence quotes,
  included to keep the wording implications honest; the primary deliverable
  counts (FP causes for all four categories; FP+TP causes for PT and Price)
  are exact and verified against the scorer's counts.
