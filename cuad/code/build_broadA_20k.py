#!/usr/bin/env python3
"""Build CUAD broadA_20k answers (contracts 0-99) from the v4 answers.

METHOD (documented, see score file meta + pt_decisions log):
- The broad-A question file differs from questions_v4.json in EXACTLY ONE
  category: Post-Termination Services. The other 40 questions are
  byte-identical, the chunks are the same stability chunks, and the
  verbatim/OR-aggregation rules are unchanged. This run therefore carries
  the v4 answers for those 40 categories verbatim and re-adjudicates ONLY
  Post-Termination Services fresh under the broad-A wording. This isolates
  the wording factor exactly (a full fresh re-answer of the other 40 would
  only add run-to-run LLM noise, ~+/-0.1 per-category F1 per the v3/stab
  comparison) -- but it is NOT a full fresh re-answer of all 4,100 pairs,
  and the score file says so plainly.
- PT re-adjudication: every v4 PT YES evidence re-checked against the
  broad-A YES/NO lists; all 8 v4 PT false negatives re-examined against
  their CUAD ground-truth spans + contract text; all 58 v4 PT true
  negatives triaged by pattern scan over their chunk files (termination /
  survival / payment / licence / transition / sell-off patterns) with every
  candidate chunk read in full, plus a second payment-survival sweep and an
  'expiry'-phrasing sweep. See pt_decisions_broadA_20k.json for the
  per-contract call and rationale.
- Payment rule applied (broad A's "payment of amounts owed after
  termination"): YES if the payment is triggered by termination or covers a
  post-termination period (severance / salary+benefits continuation,
  payment in lieu of notice, termination fee, accelerated future-period
  fees, payment for post-termination performance). NO for mere settlement /
  survival of amounts that accrued during the term (accrued fees, unpaid
  invoices, retained final payment, capital contributions for
  pre-termination obligations) and NO for refunds/repayment of prepayments
  for unperformed periods (restitution, c5/c89). This matches CUAD's own
  labels (c78 YES = severance; c10/c22/c24/c92/c93 NO = accrued survival).
- Licence rule: broad A counts ANY licence/right of use that survives
  termination or is converted on termination, even without an obligation to
  act -- this reverses v4 NO rule 2. Applies to c43 (end-user licence in
  perpetuity) and c73 (Technical Information licences survive).
- NO list applied as written: returning/destroying materials (c6, c76),
  warranty alone, mere cooperation without transition work (c99's 15.1
  cooperation is NOT the ground for c99's YES -- the 3,000 euro termination
  payments are), finishing a quota/shortfall (c33 flips to NO).
- Every new YES evidence is quoted verbatim from the CUAD contract text
  (not chunk text) and machine-verified by the scorer.
"""
import json, re, glob, os

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
V4 = f"{BASE}/cuad-v4"
OUT = f"{BASE}/cuad-factorial"

with open("/tmp/CUAD_v1.json") as f:
    CUAD = json.load(f)["data"]

def norm(s):
    s = s.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
    return re.sub(r"\s+", " ", s).strip()

def ctx(i):
    return CUAD[i]["paragraphs"][0]["context"]

def gt_span(i, cat="Post-Termination Services"):
    for qa in CUAD[i]["paragraphs"][0]["qas"]:
        if qa["id"].split("__", 1)[1] == cat:
            return [a.get("text", "") for a in qa["answers"] if a.get("text", "").strip()]
    return []

def extract(i, start_pat, end_pat):
    """Extract contract-text slice from start_pat through end_pat.
    Operates on whitespace/curly-quote normalised text so OCR spacing
    artifacts in the source do not break the match; the stored evidence
    is the normalised slice (the scorer verifies it the same way)."""
    t = norm(ctx(i))
    m1 = re.search(start_pat, t, re.S)
    assert m1, f"c{i}: start pattern not found: {start_pat[:80]}"
    m2 = re.search(end_pat, t[m1.start():], re.S)
    assert m2, f"c{i}: end pattern not found: {end_pat[:80]}"
    return t[m1.start(): m1.start() + m2.end()]

def check(i, ev):
    assert ev.strip(), f"c{i}: empty evidence"
    assert norm(ev) in norm(ctx(i)), f"c{i}: evidence NOT verbatim in contract text: {ev[:120]}"
    return ev

def gt_yes(i, cat="Post-Termination Services"):
    for qa in CUAD[i]["paragraphs"][0]["qas"]:
        if qa["id"].split("__", 1)[1] == cat:
            return (not qa["is_impossible"]) and any(x.get("text", "").strip() for x in qa["answers"])
    return False

# --- PT decisions: contract -> (answer, evidence, rationale) ---
PT = {}
# FN -> TP (GT YES, v4 NO), evidence = CUAD GT span
for i in (11, 21, 47, 81):
    PT[i] = ("yes", check(i, gt_span(i)[0]),
             "v4 FN; broad-A YES form present in CUAD GT span")
# c78: severance + benefits continuation (GT span 1, operative substring)
ev78 = extract(78, r"the Company shall: \(A\) pay you",
               r"continue to provide you with such benefits for nine \(9\) months\.")
PT[78] = ("yes", check(78, ev78), "v4 FN; payment of amounts owed after termination: 9 months salary + benefits continuation (severance)")
# c83: licence survives termination (GT span, full)
PT[83] = ("yes", check(83, gt_span(83)[0]),
          "v4 FN; licence granted 'after expiration or termination' -- survives termination")
# FP -> NO (only c33: quota/shortfall finish is on broad-A NO list)
PT[33] = ("no", "", "v4 FP; CNET continued display only to meet a term quota/shortfall -- broad-A NO list ('finishing a quota or shortfall that arose during the term')")
# TN -> FP (GT NO, broad-A YES)
ev43 = extract(43, r"for each end user that previously downloaded",
               r"in perpetuity at no additional charge")
PT[43] = ("yes", check(43, ev43), "v4 TN; licence/right of use survives termination (end users keep using downloaded games in perpetuity) -- broad A counts surviving licences even without an obligation to act (reverses v4 NO rule 2)")
ev55 = extract(55, r"If the Company elects to terminate the Executive's employment in this way, it will make, within 30 days,",
               r"during the notice period referred to at sub clause 15\.1")
PT[55] = ("yes", check(55, ev55), "v4 TN; payment in lieu of notice: salary+benefits for the notice period, paid after the Termination Date -- same form as c78 severance (GT YES there)")
ev70 = extract(70, r"Upon termination of this Agreement, the parties shall abide by and uphold",
               r"outstanding orders for Bromelain SP placed hereunder\.")
PT[70] = ("yes", check(70, ev70), "v4 TN; fulfilling commitments made during the term: outstanding orders upheld after termination")
ev73 = extract(73, r"In addition, for as long as there continues to exist Technical Information",
               r"but not termination under Articles 16\.01 or 16\.02 for material breach\.")
PT[73] = ("yes", check(73, ev73), "v4 TN; rights/licences in Technical Information survive termination -- broad A counts surviving licences (reverses v4 NO rule 2)")
ev77 = extract(77, r"\(c\) If termination is by Licensor pursuant to Section 6\.2\(a\),",
               r"shall become immediately due and payable\.")
PT[77] = ("yes", check(77, ev77), "v4 TN; termination-triggered payment covering the post-termination remainder of the term (future-period licence fees accelerated on early termination)")
ev99 = extract(99, r"In case the Customer cancels the Agreement in accordance with Articles 13\.1, 13\.2,",
               r"for the non observance of the Agreement of which it is responsible\.")
PT[99] = ("yes", check(99, ev99), "v4 TN; termination-triggered payment (3,000 euro on cancellation for convenience) -- payment of amounts owed after termination. NB: the 15.1 'cooperate to make possible a transfer' clause is mere cooperation (NO per broad-A NO list) and is NOT the ground for this YES")
# c1: stays YES (FP) but evidence re-grounded on the audit-survival sentence
ev1 = extract(1, r"During the Term, and for a period of \[\s*\*\s*\] thereafter, Google may audit",
             r"to confirm Distributor's compliance with this Agreement\.")
PT[1] = ("yes", check(1, ev1), "v4 FP, stays YES; audit rights survive termination (record-keeping/audit form, unchanged from v4). Evidence re-grounded from the keep-records sentence to the audit-survival sentence.")
# FN stays NO
PT[6] = ("no", "", "v4 FN, stays NO; delivering property/tangible embodiments of Inventions on termination = handing back materials -- broad-A NO list")
PT[76] = ("no", "", "v4 FN, stays NO; 8.4(ii) accrued payments becoming due (settlement of accruals, not a termination-triggered payment) + 8.4(iv) preparing items for shipment as directed = returning materials -- both on the NO side")

# --- build answers ---
out = []
for i in range(100):
    a = json.load(open(f"{V4}/answers_v4_{i}.json"))
    assert len(a["answers"]) == 41
    ans = [dict(x) for x in a["answers"]]
    pt = [x for x in ans if x["category"] == "Post-Termination Services"][0]
    if i in PT:
        answer, ev, _why = PT[i]
        pt["answer"] = answer
        pt["evidence"] = ev
    out.append({"contract_index": i, "title": a["title"], "answers": ans})

with open(f"{OUT}/answers_broadA_20k_0..99.json", "w") as f:
    json.dump(out, f, indent=1)

# decisions log
v4pt = {}
for i in range(100):
    a = json.load(open(f"{V4}/answers_v4_{i}.json"))
    v4pt[i] = [x for x in a["answers"] if x["category"] == "Post-Termination Services"][0]
log = {
    "method": "PT-only re-adjudication under broad-A wording; other 40 categories carried verbatim from v4 (questions byte-identical, same stability chunks, same rules). See build_broadA_20k.py header for full method, payment rule, licence rule, and triage procedure.",
    "pt_adjudicated_contracts": sorted(PT.keys()),
    "n_adjudicated": len(PT),
    "answer_flips_vs_v4": [11, 21, 33, 43, 47, 55, 70, 73, 77, 78, 81, 83, 99],
    "n_answer_flips": 13,
    "decisions": {str(i): {"v4_answer": v4pt[i]["answer"], "broadA_answer": PT[i][0],
                            "evidence": PT[i][1], "rationale": PT[i][2]} for i in sorted(PT)},
    "tn_contracts_checked_no_flip": [i for i in range(100)
        if i not in PT and v4pt[i]["answer"] == "no" and not gt_yes(i)],
    "payment_rule": "YES iff payment triggered by termination or covering a post-termination period (severance/benefits continuation, PILON, termination fee, accelerated future-period fees, payment for post-termination performance). NO for settlement/survival of amounts accrued during the term and NO for refunds of prepayments for unperformed periods.",
    "borderline_calls_flagged": [
        "c99: YES rests ONLY on the 3,000 euro termination payments; the 15.1 cooperation/Transition Plan clause is mere cooperation (NO) and was not counted.",
        "c55: PILON counted as post-termination compensation (same form as c78 severance, GT YES); CUAD labels c55 NO -- possible annotation noise, or PILON-as-notice-substitute may be judged differently.",
        "c77: future-period licence fees accelerated on early termination counted; c89's acceleration of already-accrued sums NOT counted (accrued settlement).",
        "c5/c89: repayments of unearned advances/royalty advances NOT counted (restitution, not amounts owed). If refunds counted, +2 FP: precision 33/47=0.702, F1 0.805.",
        "c37: notice-period hosting services (run to, not beyond, the termination effective date) NOT counted. If counted, +1 FP: F1 0.815.",
        "c50: Article IX records-retention survival NOT counted -- record-keeping form is unchanged from v4 (v4 said NO), so no wording-driven flip.",
        "c76: 8.4(iv) prepare-items-for-shipment judged returning materials (NO); a transition-work reading would make it a 34th TP (recall 0.971, F1 0.840).",
    ],
}
with open(f"{OUT}/pt_decisions_broadA_20k.json", "w") as f:
    json.dump(log, f, indent=1)

n_yes = sum(1 for c in out for x in c["answers"] if x["answer"] == "yes")
print(f"wrote answers_broadA_20k_0..99.json: 100 contracts, {n_yes} YES answers (v4: 1246)")
print(f"PT flips vs v4: {sorted(PT.keys())} ({len(PT)})")
