#!/usr/bin/env python3
"""Audit item 12 (prep only, NO judging): stratified sample of ~100 YES
answers from v5.1 test-270, binary-32 categories only.

Population: every (contract, category) cell in test-270 where v5.1 answered
YES on a binary-32 category. Stratification: TP/FP (vs CUAD GT) x category,
with FP deliberately oversampled (30/100 vs ~18% natural share) so the FP
quote-support rate is estimable, and per-category allocation proportional
to sqrt(category YES count within the TP/FP stratum) so rare categories are
represented without letting common ones dominate. Largest-remainder
allocation, capped at availability with redistribution. Seed 20261213.

Output quote-audit-sample.json: each item has `judge_visible` (what a judge
may see: category, category definition, quote) and `hidden_from_judge`
(contract index, title, GT label, TP/FP, verbatim check, hand-check flag).
Do not show hidden_from_judge to the judge. 50 items are flagged
hand_check_50 (35 TP + 15 FP, seeded draw within strata) for Satva.

Run: python3 audit_d_quote_sample.py   (stdlib only, no model calls)
"""
import json
import math
import os
import random
import re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.dirname(HERE)
V5 = os.path.join(FILES, "cuad-v5")
OUT = os.path.join(HERE, "quote-audit-sample.json")
SEED = 20261213
N_TOTAL, N_FP = 100, 30
VALUE_CATS = {"Document Name", "Parties", "Agreement Date", "Effective Date",
              "Expiration Date", "Governing Law",
              "Notice Period To Terminate Renewal", "Renewal Term",
              "Warranty Duration"}


def norm(s):
    s = (s or "").replace("\u2018", "'").replace("\u2019", "'") \
                 .replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s).strip().lower()


def allocate(counts, n):
    """Largest-remainder allocation proportional to sqrt(count), capped."""
    alloc = {c: 0 for c in counts}
    remaining = n
    active = {c: k for c, k in counts.items() if k > 0}
    while remaining > 0 and active:
        weights = {c: math.sqrt(k) for c, k in active.items()}
        tot = sum(weights.values())
        raw = {c: remaining * w / tot for c, w in weights.items()}
        give = {c: min(active[c] - alloc[c], int(math.floor(raw[c])))
                for c in active}
        leftover = remaining - sum(give.values())
        order = sorted(active, key=lambda c: raw[c] - math.floor(raw[c]),
                       reverse=True)
        for c in order:
            if leftover <= 0:
                break
            if alloc[c] + give[c] < active[c]:
                give[c] += 1
                leftover -= 1
        progressed = False
        for c in list(active):
            if give[c] > 0:
                alloc[c] += give[c]
                remaining -= give[c]
                progressed = True
            if alloc[c] >= active[c]:
                del active[c]
        if not progressed:  # all remaining categories capped / zero weight
            break
    return alloc


def main():
    data = json.load(open(os.path.join(V5, "CUAD_v1.json")))["data"]
    split = json.load(open(os.path.join(V5, "split_v5.json")))
    test = split["test"]
    bank = json.load(open(os.path.join(V5, "questions_v5.1.json")))["questions"]
    detail = {q["category"]: q.get("detail", "") for q in bank}
    cats = [q["category"] for q in bank if q["category"] not in VALUE_CATS]

    population = []  # dicts with contract, category, quote, gt, tp_fp
    for i in test:
        gt_present = set()
        for qa in data[i]["paragraphs"][0]["qas"]:
            if qa.get("is_impossible"):
                continue
            if any((a.get("text") or "").strip() for a in qa.get("answers", [])):
                gt_present.add(qa["id"].split("__")[1])
        ans = json.load(open(os.path.join(V5, f"answers_v5.1_test_{i}.json")))
        assert ans["contract_index"] == i
        text_norm = norm(data[i]["paragraphs"][0]["context"])
        for a in ans["answers"]:
            c = a["category"]
            if c in VALUE_CATS or a["answer"] != "yes":
                continue
            gt = c in gt_present
            quote = a.get("evidence", "") or ""
            population.append({
                "contract_index": i, "title": data[i]["title"],
                "category": c, "quote": quote,
                "gt_label": "present" if gt else "absent",
                "tp_fp": "TP" if gt else "FP",
                "quote_verbatim_in_contract": bool(norm(quote))
                    and norm(quote) in text_norm,
                "quote_empty": not quote.strip(),
            })

    by_stratum_cat = defaultdict(list)
    for item in population:
        by_stratum_cat[(item["tp_fp"], item["category"])].append(item)

    rng = random.Random(SEED)
    sampled = []
    allocation = {}
    for stratum, n in (("TP", N_TOTAL - N_FP), ("FP", N_FP)):
        counts = {c: len(by_stratum_cat.get((stratum, c), [])) for c in cats}
        alloc = allocate(counts, n)
        allocation[stratum] = {c: alloc[c] for c in cats if alloc[c] > 0}
        for c in cats:
            pool = sorted(by_stratum_cat.get((stratum, c), []),
                          key=lambda x: x["contract_index"])
            rng.shuffle(pool)
            sampled.extend(pool[:alloc[c]])

    assert len(sampled) == N_TOTAL, len(sampled)
    # hand-check 50: seeded draw within TP/FP strata (35 TP + 15 FP)
    rng2 = random.Random(SEED + 1)
    tp_items = [x for x in sampled if x["tp_fp"] == "TP"]
    fp_items = [x for x in sampled if x["tp_fp"] == "FP"]
    rng2.shuffle(tp_items); rng2.shuffle(fp_items)
    hand = {id(x) for x in tp_items[:35] + fp_items[:15]}

    # shuffle presentation order so TP/FP/category blocks are not visible
    rng3 = random.Random(SEED + 2)
    rng3.shuffle(sampled)

    items = []
    for k, x in enumerate(sampled, 1):
        items.append({
            "sample_id": f"QA{k:03d}",
            "judge_visible": {
                "category": x["category"],
                "category_definition": detail[x["category"]],
                "quote": x["quote"],
            },
            "hidden_from_judge": {
                "contract_index": x["contract_index"],
                "title": x["title"],
                "gt_label": x["gt_label"],
                "tp_fp": x["tp_fp"],
                "quote_verbatim_in_contract": x["quote_verbatim_in_contract"],
                "quote_empty": x["quote_empty"],
                "hand_check_50": id(x) in hand,
            },
        })

    pop_tp = sum(1 for x in population if x["tp_fp"] == "TP")
    pop_fp = len(population) - pop_tp
    out = {
        "item": "12 quote-support audit sample (prep only; not judged)",
        "date": "2026-12-13",
        "seed": SEED,
        "scope": ("v5.1 YES answers on test-270, binary-32 categories only "
                  "(9 value categories excluded: quote support for a value "
                  "is a different question)"),
        "population": {"n_yes_binary32": len(population),
                       "n_tp": pop_tp, "n_fp": pop_fp,
                       "fp_share_natural": pop_fp / len(population)},
        "sample": {"n": len(items),
                   "n_tp": sum(1 for x in sampled if x["tp_fp"] == "TP"),
                   "n_fp": sum(1 for x in sampled if x["tp_fp"] == "FP"),
                   "fp_oversampled_deliberately": True,
                   "categories_represented": len({x["category"] for x in sampled}),
                   "hand_check_50_n": sum(1 for it in items
                                          if it["hidden_from_judge"]["hand_check_50"])},
        "stratification": ("TP/FP x category; 70 TP + 30 FP; within each "
                           "stratum per-category allocation proportional to "
                           "sqrt(category YES count), largest-remainder, "
                           "capped at availability; seeded random draw "
                           "within category; presentation order shuffled "
                           "(seed+2). Hand-check 50 = seeded draw (seed+1) "
                           "of 35 TP + 15 FP from the sample."),
        "allocation_by_stratum_category": allocation,
        "blinding": ("Judge sees judge_visible only. hidden_from_judge "
                     "(GT label, TP/FP, contract, verbatim flag) must not "
                     "be shown to the judge or used in the prompt."),
        "items": items,
    }
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print(f"population YES binary32={len(population)} TP={pop_tp} FP={pop_fp}")
    print(f"sample n={len(items)} TP={out['sample']['n_tp']} "
          f"FP={out['sample']['n_fp']} cats={out['sample']['categories_represented']} "
          f"hand50={out['sample']['hand_check_50_n']}")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
