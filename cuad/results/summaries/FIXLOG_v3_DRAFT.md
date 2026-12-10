# CUAD — v3 draft fix log (DRAFT, 2026-11-26)

**Status: DRAFT — not authorised, not run.** Prepared the morning after the
alpha test (100 contracts, 4,100 pairs) so Satva can approve, edit, or reject
it before anything runs. The alpha itself is complete and scored; the full
510 run is NOT started.

Source of every number below:
`~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-alpha/score_alpha.json`
(headline, per-category, `fp_examples` / `fn_examples`).
Question bank draft:
`~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-alpha/questions_v3_DRAFT.json`
(full 41 questions, v2 copied, 8 definitions amended, each marked
`v3_changed`).

## Alpha headline (for context)

Accuracy 0.913, precision 0.862, recall 0.854, F1 0.858, macro-F1 0.743 —
TP 1,076 / FP 172 / FN 184 / TN 2,668. Down from the 10-contract v2 pilot
(F1 0.906), as expected at scale; still above the v1 pilot (0.872).
Evidence verbatim 98.4% (1,228/1,248).
Retrieval on 100 contracts: P@3 0.767 / MRR 0.900 vs oracle 1.000 / 1.000
and random 0.127 / 0.291 — every retrieval miss is an answering error, so
ranking is NOT touched in v3.

## The 8 rewrites, each tied to its alpha errors

### 1. Third Party Beneficiary — F1 0.24 (P 0.15, R 0.60; 17 FP, 2 FN)
Worst category. The model fires whenever a third party is *mentioned* —
e.g. contract 8: "no Person other than Dova or Valeant … shall be deemed
an intended beneficiary" (a disclaimer, fired as YES), and contract 17:
an indemnity "inure[ing] to the benefit of its several officers and
governors". CUAD counts it only when a non-party gets an explicit right
to enforce. v3 requires an expressly granted enforceable right, and
says NO for mere mentions, indemnity benefits, and "no third-party
beneficiary" disclaimers.

### 2. Price Restrictions — F1 0.27 (P 0.154, R 1.00; 11 FP, 0 FN)
Only 2 true positives in 100 contracts, and the model fired on any price
term — e.g. contract 17: shares "for resale … only at the public
offering price(s)" (a stated price, not a restriction), contract 27: a
fee cap vs unaffiliated third parties. v3 requires a restriction on the
*ability to change* prices (cannot raise/reduce, consent needed, price
freeze); a stated price, fee, or fee cap is NO.

### 3. Volume Restriction — F1 0.32 (P 0.375, R 0.273; 5 FP, 8 FN)
The v2 definition ("fee increase or consent if use exceeds a threshold")
is too narrow: it misses hard caps the lawyers count, e.g. contract 5
("not more than [*****] days" for appearances) and contract 22 ("limited
to a maximum of twenty (20) hours, or … one hundred twenty five (125)
emails"). v3 counts any hard cap on amount/volume/use. Guard added:
a minimum payment / pricing tier tied to volume is NO (that was a
false-alarm pattern, e.g. contract 69).

### 4. Minimum Commitment — F1 0.62 (P 0.929, R 0.464; 1 FP, 15 FN)
Precision is fine; recall is the problem. It misses minima that are not
orders: contract 5 (minimum golf events per year), contract 8
("Quarterly Minimum Details" for sales reps). v3 broadens to any minimum
— events, calls/details, quarterly minima, royalty floors/advances,
quotas, guarantees — not only minimum order size/units per period.

### 5. Post-Termination Services — F1 0.64 (P 0.792, R 0.543; 5 FP, 16 FN)
The v2 fix overshot: precision fixed (1.00 on the 10-contract pilot)
but recall collapsed at scale. Honest caveat: the boundary is genuinely
ambiguous in CUAD's annotations — 16 misses vs 5 false alarms, and at
least one false alarm (contract 41, warranty services after termination)
is a clause the lawyers count as NO while the v2 wording arguably
counts as YES. v3 keeps the payment/return exclusion but re-lists the
surviving-action forms (transition, wind-down, continued supply/display,
last-buy, transfer of IP/documentation). **Before the v3 run, the
annotated positives for this category should be read to derive the
boundary, rather than trusting this sentence.** This is the least certain
rewrite of the eight.

### 6. Expiration Date — F1 0.81 (P 0.949, R 0.70; 3 FP, 24 FN)
Largest FN count in the alpha. Term-length phrasing is now caught (v2),
but event-based endings are still missed: contract 6 ("will continue
until termination as provided below"), contract 7 (terminates if the
SPA is terminated), contract 12 ("unless terminated as set forth in
Section 6"). v3 counts any stated end point — date, term length, OR
event-based/conditional ending. NO only if no end point of any kind
is stated.

### 7. Competitive Restriction Exception — F1 0.52 (P 0.40, R 0.75; 18 FP, 4 FN)
Largest FP count. The model fires on any carve-out-ish language, e.g.
contract 0 ("free to sell … in any market which does not have another
exclusive distributor") and contract 1 (exclusivity "shall not apply …
during any period of Special Suspension"). v3 requires the exception to
attach to a restriction that actually exists in the *same* contract:
only YES if the contract also contains Non-Compete / Exclusivity /
No-Solicit AND the clause carves something out of it.

### 8. Affiliate License-Licensor — F1 0.50 (P 0.333, R 1.00; 6 FP, 0 FN)
Still over-fires at scale (v2 direction wording was not enough).
False alarms are licences granted by the licensor itself, e.g.
contract 8 (Valeant's right to use Dova's trademarks) and contract 26
(a grant to purchaser licensees). v3 tightens the grantor: the licence
must come FROM the licensor's *affiliate* as grantor — a grant by the
licensor itself is NO here.

## Also in the draft (not a category rewrite)

- **Global date rule** (added to `global_instruction`): a blank, redacted
  or "_____ day of _____" date is NO; a signature-block date counts for
  Agreement Date only, not Effective/Expiration Date. Agreement Date had
  11 FN / 1 FP in the alpha, Effective Date 12 FP / 12 FN — the date
  categories are noisy in both directions, and this rule targets the
  clearest pattern (blank dates, signature-block dates).
- **Chunking — proposed, not changed:** accuracy by contract length was
  <20k chars 0.957, 20–50k 0.908, 50–100k 0.891, >100k 0.873. Worst
  contracts: 86 (0.732, 233k chars, heavily redacted), 85 (0.756).
  Option for the v3 run: ~10k-char chunks, or a second pass, for the
  longest contracts. Not baked into the draft — needs a call, since it
  roughly doubles the calls on long contracts.
- **Data hygiene flag (no action taken):** a few of the 100 are not
  ordinary contracts — amendments, SOW excerpts, a Schedule 13G filing —
  whose ground truth refers to a full agreement. Worth flagging on the
  page rather than silently dropping them.

## What v3 does NOT change

- The other 33 question definitions (v2 wording kept as-is).
- The verbatim-evidence rule and the ~20k-char chunking rule (v2).
- Ranking: coverage-first, then cosine — retrieval misses are answering
  errors (oracle is perfect), so no ranking work.
- The page: alpha results are NOT yet on
  satva.is-a.dev/fyp-research/cuad-draft1 (v2 numbers are live there).
  Choice for Satva: put alpha on the page first, or run v3 first and
  publish alpha + v3 together.

## Suggested next step (needs his word)

1. He approves/edits this draft (or picks page-first).
2. Write v3 questions, re-run the alpha on the same 100 contracts,
   score v3 vs v2 per category — especially the eight above.
3. Only then decide on the full 510 run.
