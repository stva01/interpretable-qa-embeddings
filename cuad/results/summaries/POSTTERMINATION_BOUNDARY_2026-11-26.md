# Post-Termination Services — boundary derived from the alpha's annotated positives

**Date:** 2026-11-26 · **Status:** preparation only — no run started, `questions_v3_DRAFT.json` untouched, live page untouched.
**Why this exists:** `FIXLOG_v3_DRAFT.md` says the v3 Post-Termination rewrite is "the least certain rewrite of the eight" and that "the annotated positives for this category should be read to derive the boundary, rather than trusting this sentence." This memo is that read.

## Sources read

- `score_alpha.json` — alpha (100 contracts, 4,100 pairs): Post-Termination Services TP 19 / FP 5 / FN 16 / TN 60; precision 0.792, recall 0.543, F1 0.64.
- All 19 true-positive model evidence quotes (from `answers_alpha_*.json`, predicted YES minus the 5 known FPs) and all 16 false-negative ground-truth spans + all 5 false-positive evidence quotes (from `score_alpha.json` `fp_examples` / `fn_examples`).
- CUAD's published definition, verified 2026-11-26 via LegalBench / CUAD category descriptions: *"Does the clause subject a party to obligations after the termination or expiration of a contract, including any post-termination transition, payment, transfer of IP, wind-down, last-buy, or similar commitments?"* (182/510 positives.)
- V2 wording (`questions_v2.json`) and the v3 draft wording (`questions_v3_DRAFT.json`).

## The catch: v2 redefined the category, and v3 inherits it

CUAD's definition explicitly includes **payment** as a YES example. The v2 question does the opposite — it narrows the category to "CONTINUING TO PROVIDE SERVICES OR SUPPORT" and says **NO** if the only post-termination obligation is paying money owed. The v3 draft keeps that NO-payment rule and adds "continued supply or display". So the bank has been scoring the model against a definition CUAD itself does not use. That is the main reason recall collapsed to 0.543 at scale (v2 pilot recall on this category looked fine at 10 contracts; the alpha exposes it).

## What the lawyers actually count — the 35 positives broken down

**True positives, 19 (model caught these):**
- Continued supply / services / support after termination — 8 (e.g. c9 "continue to manufacture and supply … for up to [**] years thereafter"; c31 support and maintenance "shall survive any termination"; c57 "continue to provide Support Services … for the remaining term"; c87 "up to three (3) months of Fee billable assistance" after termination/expiry).
- Sell-off — 2 (c35, c36: continue selling remaining inventory/cards after termination).
- Transition / transfer of the operation itself — 3 (c39 negotiate a transition services agreement; c48 assist "orderly transfer" of servicing; c54 cooperate to establish own source / transfer manufacture).
- Keep performing another agreement — 1 (c34: perform the Financial Leasing Agreement until the lease expires).
- Furnish information / documents / reports / assistance after termination — 4 (c6, c78, c80, c81).
- Truncated evidence — 1 (c38).

**False negatives, 16 (lawyers YES, v2 wording said NO) — by theme:**
- Sell-off / keep selling remaining stock — 3 (c21 remaining merchandise "automatically transferred to Agent" authorised to sell; c52 six-month "Sell-Off Period" to fulfil commitments; c85 keep inventory "and continue to sell … until depletion").
- Licence / use survives termination — 3 (c27 use licensed domain names/content up to 90 days "to transition to another solution"; c83 grant continues; c91 licence "shall continue, but shall be converted to a perpetual license").
- Buy-back / purchase option on remaining stock — 3 (c30 option to purchase within 30 days after expiry/termination; c47 subcontractor may purchase remaining inventory; c67 supplier may buy back stocks).
- Audit / record-keeping after termination — 3 (c20 audit/inspection after termination; c42 audit right "for one year thereafter"; c69 "maintain complete and accurate records … for at least two (2) years following termination").
- Transfer of administration/servicing — 1 (c68 "effect the orderly and efficient transfer of the administration of the Notes").
- Option-shaped, clause truncated in local files — 2 (c0 option within 30 days of termination; c82 successor-franchise option).
- Unclassifiable — 1 (c76: ground-truth span is only "Upon the termination of this Agreement by either party:").

So of the 16 misses, 13 are explained by four missing YES forms (sell-off, licence survival, buy-back/purchase option, audit/records). None of the 16 is a pure-payment case — see open question below.

## What the lawyers do NOT count — the 5 false positives

- c33 continued display: CNET "will continue to display Retail Impressions … following the Term … until the required number" is met. Looks like continued performance, lawyers say NO — most plausibly because it cures a shortfall that arose *during* the term (a make-good), not a post-termination service. Single example; do not over-fit, but the draft's "continued supply **or display**" would keep this as a false alarm.
- c41 warranty services: "upon termination … Contractor shall still be obligated to supply warranty services … for the duration of the Warranty Period". Lawyers say NO — warranty is its own CUAD category (Warranty Duration), not this one.
- c55 handing back IP materials: "promptly transfer to the Company all IP Materials in his possession … as at the Termination Date". Lawyers say NO — this is returning materials, not transferring IP *rights*. The draft's "transfer of IP/documentation" as a YES form points the wrong way here; the YES form is transfer of the *operation/service itself* (c48/c54/c68), not handing back materials.
- c72 / c99 bare cooperation: "shall cooperate in the investigation and closure of … complaints" (c72); "cooperate, in good faith, to make possible a transfer … for the provision of the services" (c99). Lawyers say NO. Contrast with TP c48/c54, where cooperation *is* the transition work (transferring servicing/administration/manufacture). Rule: cooperation counts only when it is active transition work, not agreeing to help / not obstructing.

## What the v3 draft would do, estimated

- Would keep ~3 of the 5 false alarms (c33 display, c41 warranty, c55 IP-materials transfer — all match forms the draft lists as YES).
- Would recover maybe 3–5 of the 16 misses (transition c68; arguably sell-off c52/c85 under "continued supply"; maybe some buy-backs under "last-buy"). Licence survival (3) and audit/records (3) are not covered at all.
- Expected F1 roughly 0.65–0.70, barely above the alpha's 0.64. This is an estimate, not a measurement — the v3 run is the test.

## Proposed replacement wording (drop-in for the v3 draft)

> Is a party subject to obligations after the termination or expiration of the contract — including continuing to supply, provide services or support; transition or wind-down work, including transferring the servicing, administration or manufacture of the thing itself; selling off remaining stock or fulfilling commitments made during the term; a licence or right of use that survives termination or is converted on termination; a last-buy, buy-back or purchase option on remaining stock; payment of amounts owed after termination; or record-keeping or audit rights that survive termination? Say NO if the only post-termination obligation is returning or destroying materials or copies (including handing back IP materials); warranty services alone; merely agreeing to cooperate or not obstruct, without doing transition work; or finishing a quota or shortfall that arose during the term.

Expected effect, estimated: recovers up to ~13 of the 16 misses (all but the 3 truncated/unknown), so recall could rise toward ~0.85–0.91; precision depends on the NO list holding the 5 false-alarm patterns. F1 plausibly ~0.80–0.87. Again, an estimate — the re-run measures it.

## The decision Satva has to make: broad vs narrow

- **Option A — broad (the wording above, CUAD-faithful):** maximises F1 against CUAD labels, but the dimension becomes "anything that survives termination" — it overlaps Audit Rights (audit counted here too), licence categories (licence survival), and ROFR (purchase options). As a retrieval dimension it is muddier.
- **Option B — narrow (keep v2's services/support core, add only sell-off + licence survival):** recovers ~6 of 16 misses, F1 maybe ~0.70–0.75, and keeps the dimension semantically clean — but then the gap to CUAD is a *deliberate, documented* label-definition mismatch to discuss in the paper, not an accident. The paper framing would be: "we narrowed the category to its service core; CUAD's label is broader, so F1 understates this dimension."

Either is defensible; what is not defensible is the current state — v2 narrowed the category silently, against CUAD's published definition, without saying so.

## What this memo could NOT settle

- **Payment:** CUAD's definition says payment counts; v2 says it does not; none of the alpha's 16 misses is a clear pure-payment case, so neither side is proven from this data. The v3 run itself is the test — include payment in the YES list (Option A) and watch false alarms on this category, or keep it NO and own the mismatch (Option B).
- **Contracts 0, 76, 82:** ground-truth spans are truncated at 300 characters in `score_alpha.json` and the raw CUAD texts for contracts 10–99 are not stored locally, so the full clauses could not be read. All three look option-shaped; none changes the four main missing YES forms above.
- **Warranty (c41) and display make-good (c33):** one example each — the NO rules for them are the best reading of the data, not proven rules.
