# CUAD pilot — v3 fix log (2026-11-26)

What changed after the alpha (100 contracts, F1 0.858), and why. Every v3
wording below is grounded in the alpha's actual false positives / false
negatives in `cuad-alpha/score_alpha.json` — not guessed. Verbatim-evidence
rule and ~20k-char chunking are UNCHANGED in v3, deliberately: chunk size is
a separate test, kept out so the v2-vs-v3 comparison measures the questions.

## 1. Post-Termination Services (alpha F1 0.64, R 0.54, 16 misses, 5 FPs)

The v2 wording ("continuing services or support") was wrong in both
directions. The 16 misses cluster into: sell-off rights (contracts 52, 85),
buy-back / last-buy options (30, 67, 0), licence survival (27, 91),
post-termination audit or record-keeping (20, 42, 69), orderly transfer of
administration (68), remaining-merchandise transfer (21). The model did not
see these as "services". The 5 FPs are warranty services (41), IP-material
transfer at termination (55), and cooperation clauses (72, 99) — the model
saw these as services, but CUAD says NO. So v3 ENUMERATES what counts
(sell-off, buy-back/last-buy, licence survival, post-termination audit or
records, orderly transfer/transition) and explicitly excludes warranty,
return/destruction, payment, and cooperation. Honest caveat: the boundary is
fuzzy — CUAD's own definition lists "transfer of IP" yet marks the IP
transfer in contract 55 as NO. This is the best reconstruction from the
alpha's errors; some residual disagreement is likely annotation noise.

## 2. Third Party Beneficiary (alpha F1 0.24, P 0.15, 17 FPs, 3 TPs of 5 GT)

All 3 true positives say it the same way: explicitly named as an intended /
third-party beneficiary AND given a right to enforce (contracts 13, 48, 53).
The 17 FPs fall into four traps: (a) clauses that DENY third-party rights
where the model fired on the carve-out ("Except as set forth in ARTICLE 11",
contract 8); (b) indemnity "inure to the benefit of" officers/affiliates
(17, 24, 35, 49, 96); (c) "inure to the benefit of" successors/assigns
(36, 93); (d) explicit enforce rights for affiliates/group companies, which
CUAD still marks NO (55, 78). v3 requires: named beneficiary + able to
enforce the contract itself + not an affiliate, group company, successor,
assign, or indemnified person of a party. Two GT positives will likely stay
missed (61, an assignment clause inexplicably annotated as TPB; 68, a
successor's indemnity benefit) — treated as annotation noise.

## 3. Price Restrictions (alpha F1 0.27, P 0.15, 11 FPs, 0 misses, 2 GT)

The 2 true positives: a direct ban on changing prices (71: "Customer may not
change the price... during any Fiscal Year") and a cap on the size of an
increase (0: margin limit on market-demand rises). The 11 FPs: stated prices
(17), fee caps relative to third parties (27), a discretionary right to
impose prices (30), and cost/CPI indexation formulas (54, 70, 85, 86, 90).
v3: YES only for a direct ban on changing a price or a cap on the size of a
change; NO for stated prices, relative caps, discretionary rights, and
indexation formulas. Caveat: with only 2 positives in 100, the boundary is
thin — contract 37 (a one-year price freeze, GT no) may stay a false
positive, and some of this looks like annotation inconsistency.

## 4. Volume Restriction (alpha F1 0.32, R 0.27, 8 misses)

The misses are hard caps the v2 definition never asked for: max 20 hours /
125 emails (22), appearance limits (5), assistance caps (57), order caps vs
forecast (70), quantity caps (98). v3 counts any hard cap on use, quantity
or activity, not just fee-increase or consent triggers.

## 5. Minimum Commitment (alpha F1 0.62, R 0.46, 15 misses)

The misses are minimums of every kind except purchase quantities: minimum
events (5), minimum details/quotas (8, 57), minimum spend (30, 33), minimum
staffing (82, 85, 90), minimum impressions (92), minimum images (52). v3
broadens to any minimum — look for "minimum", "at least", "not less than" +
a measurable amount.

## 6. Expiration Date (alpha F1 0.81, 24 misses — the biggest miss count)

The misses are contracts whose term is indefinite, perpetual, or
event-based: "continue until termination" (6, 12, 68), "indefinite period"
(62), "unlimited period" (49), "perpetually as long as fees are paid" (91),
"until Acceptance of all Deliverables" (50), "terminate automatically one
year after the closing of any sale" (63). CUAD annotates the term clause
whatever it says, so the model saying NO ("no expiry date") is wrong. v3:
YES for ANY stated term provision — date, length, end condition, or
indefinite/perpetual. NO only if the contract says nothing about its term.

## 7. Competitive Restriction Exception (alpha F1 0.52, 18 FPs)

The model fired on any exception-flavoured language: "free to sell" (0),
exclusivity suspensions (1), waiver provisions (6), "unless..." provisos
(9, 13, 32, 34), "nonexclusive" statements (18), "nothing prevents" (39,
52) — even when no restriction exists to except from. v3: YES only if the
contract actually contains a Non-Compete, Exclusivity, or No-Solicit
restriction AND the clause carves something out from it.

## 8. Effective Date / Agreement Date (12 FPs + 12 misses; 11 misses)

Dates are often blank, redacted, or placeholders, and the model guesses
from "made as of" dates. v3: a blank/redacted/placeholder date is NO; a
signature-block or "made as of" date counts for Agreement Date only, not
Effective Date; an event-defined effective date ("upon the Closing") counts
as Effective Date YES.

## 9. What v3 does NOT change

- Chunking stays ~20k chars. The alpha showed accuracy still falls with
  length (0.957 under 20k → 0.873 over 100k), so smaller chunks (~10k) for
  the longest contracts is a real candidate — but it is a separate test,
  after v3, so the question fixes can be measured cleanly.
- Ranking stays coverage-first. Oracle is perfect; every retrieval miss is
  an answering error.
- Non-contract documents in the first 100 (amendments, excerpts, a Schedule
  13G filing) stay in the corpus for v3, but the v3 scorer should report
  metrics both with and without them, so data artifacts are visible.
