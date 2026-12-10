#!/usr/bin/env python3
"""Step 2 of the v5 fix plan: build questions_v5.json from questions_510.json.

Only 4 question details change (PT, Price Restrictions, Minimum Commitment,
Volume Restriction). Everything else — category order, the other 37 questions,
global_instruction, chunking_rule — is byte-identical to questions_510.json.

Each revised wording is driven by the triage evidence (triage_v5.md), not by
chasing F1. Rationale per category is recorded in 'changes_vs_510'.
"""
import json

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
SRC = BASE + "/cuad-510/questions_510.json"
OUT = BASE + "/cuad-v5/questions_v5.json"

V5_DETAILS = {
    "Post-Termination Services":
        "Is a party subject to obligations after the termination or expiration "
        "of the contract \u2014 including continuing to supply, provide services "
        "or support after termination; transition or wind-down work performed "
        "after termination, including transferring the servicing, "
        "administration or manufacture of the thing itself; selling off "
        "remaining stock or fulfilling commitments made during the term; a "
        "licence or right of use that survives termination or is converted on "
        "termination; a last-buy, buy-back or purchase option on remaining "
        "stock; payment for services, support or transition work performed "
        "after termination; or record-keeping or audit rights that survive "
        "termination? Say NO if the only post-termination obligation is "
        "returning or destroying materials or copies (including handing back "
        "IP materials); warranty services alone; merely agreeing to cooperate "
        "or not obstruct, without doing transition work; finishing a quota or "
        "shortfall that arose during the term; or merely paying amounts owed "
        "for the period before termination, including accrued amounts, "
        "tail-period payments, termination fees, repayments or refunds, or "
        "survival of a payment duty without any post-termination work.",
    "Price Restrictions":
        "Is there a restriction on the ability of a party to raise or reduce "
        "prices of technology, goods, or services provided? Say YES only if "
        "the clause directly forbids changing a price ('may not change the "
        "price', 'shall not increase') or caps how much a price can change. "
        "Say NO if it only states a price, caps fees relative to third "
        "parties, gives a discretionary right to set or impose prices ('may "
        "establish maximum prices') \u2014 a discretionary right to set a price "
        "is not a restriction on changing it, even when a maximum or minimum "
        "price is named \u2014 requires the parties' mutual agreement to "
        "change a price, or describes how prices are calculated or indexed "
        "(cost or CPI formulas).",
    "Minimum Commitment":
        "Is there a minimum amount that one party must buy, do, or provide "
        "under the contract? Count any minimum \u2014 a minimum purchase "
        "quantity or amount, a minimum number of events, details, quotas, "
        "impressions or deliverables, a minimum spend, a minimum staffing "
        "level, or a minimum percentage. Look for the words 'minimum', 'at "
        "least', or 'not less than' followed by a measurable amount. Say NO "
        "if the only minimum is a financial ratio, an ownership or "
        "availability percentage, a minimum insurance coverage floor, a "
        "minimum period for retaining data or records, a minimum retention "
        "or employment period, a minimum number of operating hours, or a "
        "minimum cash or liquidity covenant. Otherwise say NO only if no "
        "minimum of any kind is stated.",
    "Volume Restriction":
        "Is there a limit on how much of a product or service one party may "
        "use, order, or provide? Count a hard cap on the use, quantity, or "
        "provision of the contracted product or service \u2014 a maximum "
        "number of units, orders, hours of use, emails, appearances, or "
        "similar \u2014 or a fee increase or consent requirement if use of the "
        "contracted product or service exceeds a threshold. Say NO if the cap "
        "or threshold is on a financial amount, an ownership stake, an "
        "offering size, a tally or count unrelated to use of the product or "
        "service, support hours, or an unspecified allowance; or if there is "
        "no stated maximum at all.",
}

CHANGES_VS_510 = {
    "Post-Termination Services": {
        "change": "Bare-payment limb removed. Payment counts ONLY when it is "
                  "payment for services, support or transition work performed "
                  "after termination; merely paying amounts owed for the period "
                  "before termination (accrued amounts, tail-period payments, "
                  "termination fees, repayments/refunds, survival of a payment "
                  "duty without post-termination work) is now an explicit NO. "
                  "Transition limb now says work 'performed after termination' "
                  "(notice-period work, c41, is not post-termination). All other "
                  "limbs (continuing supply/services, transition, sell-off, "
                  "licence survival, buy-back, audit/records) and NO rules kept.",
        "triage_evidence": "Payment-only is 40/65 (62%) of PT false alarms in "
                           "the allowed set; only 16/85 TPs are payment-only. "
                           "No clean sub-form separates payment-only TPs from "
                           "FPs (near-identical accrued-obligation clauses on "
                           "both sides) — residual label noise remains.",
        "simulation_dev": "Flip payment-only predicted-YES to NO: dev P 0.586 "
                          "-> 0.719, R 0.927 -> 0.745, F1 0.718 -> 0.732 "
                          "(TP 51->41, FP 36->16, FN 4->14). Precision-for-recall "
                          "trade, small F1 gain. Simulation assumes the model "
                          "answers the same on the retained limbs.",
    },
    "Price Restrictions": {
        "change": "YES limbs unchanged (direct forbids and caps on change). NO "
                  "rules sharpened: a discretionary right to set prices is now "
                  "explicitly not a restriction even when a maximum/minimum price "
                  "is named; a change requiring the parties' mutual agreement is "
                  "now an explicit NO. Freeze/cap limb NOT dropped.",
        "triage_evidence": "Only 3/11 FPs are the out-of-scope forms the v3 "
                           "wording already excludes (discretionary c30/c470, "
                           "mutual-agreement c338) — the model fired anyway, so "
                           "the NO rules were not biting. The other 8 FPs are "
                           "freeze/cap or direct forbids that look genuine; 4/5 "
                           "TPs are also freeze/cap, so the form cannot separate "
                           "them. The 'restricted party must otherwise set the "
                           "price itself' hypothesis was considered and NOT "
                           "adopted (untested, evidence base 5 TPs, fixes ~1 FP).",
        "simulation_dev": "Flip only the discretionary + mutual-agreement FPs "
                          "(S-Price): dev P 0.250 -> 0.300, R 0.600 unchanged, "
                          "F1 0.353 -> 0.400 (FP 9->7). Dropping freeze/cap "
                          "zeroes dev F1 (TP 3->0) — negative result recorded.",
    },
    "Minimum Commitment": {
        "change": "Broad 'any minimum' core KEPT. Added a targeted NO list for "
                  "the FP causes that (nearly) never appear among TPs: financial "
                  "ratio, ownership/availability percentage, minimum insurance "
                  "coverage floor, minimum data-retention period, minimum "
                  "retention/employment period, minimum operating hours, minimum "
                  "cash/liquidity covenant. NOT rewritten as literally 'must buy "
                  "from the counterparty'.",
        "triage_evidence": "26 FPs in allowed set: events/deliverables 8, "
                           "other non-purchase thresholds 10, percentages 5, "
                           "staffing 1, genuine purchase 2. A literal 'must buy' "
                           "rewrite would remove ~24/26 FPs but also ~33/66 TPs "
                           "(lawyers mark staffing/event/impression minimums "
                           "about half the time) — likely a net F1 loss.",
        "simulation_dev": "No simulation run (cause-sort only). Expected "
                          "direction: precision up from 0.667 on dev, recall "
                          "largely kept (excluded causes are near-absent among "
                          "TPs).",
    },
    "Volume Restriction": {
        "change": "Hard-cap limb KEPT, with a scope condition added: the cap "
                  "must be on the use, quantity, or provision of the contracted "
                  "product or service. Same scope condition applied to the "
                  "fee/consent limb (threshold must be on use of the product/"
                  "service, not support hours or an unspecified allowance). "
                  "Explicit NO list for financial amounts, ownership stakes, "
                  "offering sizes, unrelated tallies/counts, support hours, "
                  "unspecified allowances. NOT narrowed to CUAD's literal "
                  "fee/consent text.",
        "triage_evidence": "22 FPs in allowed set: other (financial/ownership/"
                           "offering-size/counting) 11, hard caps 9, fee/consent "
                           "2. CUAD's literal fee/consent text describes only "
                           "~1/30 TPs (29/30 TPs are hard caps), so narrowing to "
                           "it would collapse the category. The 11 'other' FPs "
                           "never appear among TPs.",
        "simulation_dev": "No simulation run (cause-sort only). Expected "
                          "direction: precision up from 0.611 on dev via the 11 "
                          "excluded 'other' FPs; the 9 hard-cap FPs on plausible "
                          "things will likely remain (no clean separating rule).",
    },
}


def main():
    q = json.load(open(SRC))
    old = {item["category"]: item["detail"] for item in q["questions"]}
    changed = []
    for item in q["questions"]:
        c = item["category"]
        if c in V5_DETAILS:
            assert item["detail"] == old[c]
            item["detail"] = V5_DETAILS[c]
            item["v5_changed"] = True
            changed.append(c)
    assert sorted(changed) == sorted(V5_DETAILS), changed
    q["version"] = "v5"
    q["changes_vs_510"] = CHANGES_VS_510
    with open(OUT, "w") as f:
        json.dump(q, f, indent=1)
    # Verify: only the 4 details + version/changes fields differ from the source.
    q2 = json.load(open(SRC))
    assert [i["category"] for i in q["questions"]] == [i["category"] for i in q2["questions"]]
    assert q["global_instruction"] == q2["global_instruction"]
    assert q["chunking_rule"] == q2["chunking_rule"]
    for a, b in zip(q["questions"], q2["questions"]):
        if a["category"] in V5_DETAILS:
            assert a["detail"] == V5_DETAILS[a["category"]]
            assert b["detail"] == old[a["category"]]
            assert a["detail"] != b["detail"]
        else:
            assert a["detail"] == b["detail"], a["category"]
            assert "v5_changed" not in a
    print(f"wrote {OUT}")
    print(f"changed categories: {changed}")
    print("verified: category order, global_instruction, chunking_rule, and the "
          "other 37 details are identical to questions_510.json")


if __name__ == "__main__":
    main()
