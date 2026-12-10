#!/usr/bin/env python3
"""Score CUAD middle_35k cell (LONGEST CONTRACTS ONLY), same rules as v3/stability/v4.

- GT: category from qa id suffix; GT YES iff not is_impossible AND >=1
  answer with non-empty text.
- Macro-F1: mean per-category F1 over categories with tp+fp+fn > 0 (on the subset).
- Verbatim: YES quote must appear in the FULL contract text after
  whitespace/curly-quote normalisation.
- Subset: ONLY the 15 contracts over 100k chars (indices
  8, 9, 10, 21, 26, 30, 36, 39, 41, 53, 54, 71, 72, 82, 86) -> 615 pairs.
  v4 subset baseline recomputed from cuad-v4/answers_v4_*.json + GT with the
  identical method. NEVER compare against v4's full-100 numbers.
- Retrieval (HYBRID): 100-contract predicted vectors = v4's vectors for the
  85 contracts NOT re-answered + new 35k vectors for the 15 longest.
  Same 10 queries as v3/stability/v4; 32 Y/N dims only; coverage-first
  ranking (coverage desc, cosine desc, contract index asc); P@3 + MRR for
  predicted, oracle GT, analytic random expectation.
- Run with --validate-v4 first: scores the v4 answers and asserts every
  number reproduces score_v4.json exactly. Only then scores middle_35k.
"""
import json, re, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score_broadA_20k as sb

BASE = sb.BASE
V4 = sb.V4
OUT = sb.OUT
CATS = sb.CATS
GT = sb.GT
CHARS = sb.CHARS
TITLES = sb.TITLES
V4SCORE = sb.V4SCORE
prf = sb.prf
norm = sb.norm
CUAD = sb.CUAD

LONGEST = [8, 9, 10, 21, 26, 30, 36, 39, 41, 53, 54, 71, 72, 82, 86]

def load_middle():
    out = {}
    for i in LONGEST:
        d = json.load(open(f"{OUT}/answers_middle_35k_{i}.json"))
        assert d["contract_index"] == i and len(d["answers"]) == 41, (i, len(d["answers"]))
        out[i] = d["answers"]
    return out

def score_subset(ans_by_contract, contracts):
    """ans_by_contract: dict contract_index -> [{category, answer, evidence}].
    contracts: list of indices to score. Returns metrics dict on len(contracts)*41 pairs."""
    per_cat = {}
    per_con = {}
    TP = FP = FN = TN = 0
    verb_ok = verb_bad = 0
    bad_quotes = []
    for i in contracts:
        a = {x["category"]: x for x in ans_by_contract[i]}
        assert len(a) == 41, (i, len(a))
        ctp = cfp = cfn = ctn = 0
        for cat in CATS:
            pred = a[cat]["answer"].lower() == "yes"
            g = GT[i].get(cat, False)
            if pred and g: tp, fp, fn, tn = 1, 0, 0, 0
            elif pred and not g: tp, fp, fn, tn = 0, 1, 0, 0
            elif not pred and g: tp, fp, fn, tn = 0, 0, 1, 0
            else: tp, fp, fn, tn = 0, 0, 0, 1
            TP += tp; FP += fp; FN += fn; TN += tn
            ctp += tp; cfp += fp; cfn += fn; ctn += tn
            d = per_cat.setdefault(cat, {"tp": 0, "fp": 0, "fn": 0, "tn": 0})
            d["tp"] += tp; d["fp"] += fp; d["fn"] += fn; d["tn"] += tn
            if pred:
                ev = a[cat].get("evidence", "")
                if ev and norm(ev) in norm(CUAD[i]["paragraphs"][0]["context"]):
                    verb_ok += 1
                else:
                    verb_bad += 1
                    bad_quotes.append({"contract": i, "category": cat, "evidence": ev[:200]})
        per_con[i] = {"tp": ctp, "fp": cfp, "fn": cfn, "tn": ctn,
                      "accuracy": round((ctp + ctn) / 41, 4), "chars": CHARS[i], "title": TITLES[i]}
    for cat, d in per_cat.items():
        p, r, f = prf(d["tp"], d["fp"], d["fn"])
        d["precision"] = round(p, 4); d["recall"] = round(r, 4); d["f1"] = round(f, 4)
    n_macro = sum(1 for d in per_cat.values() if d["tp"] + d["fp"] + d["fn"] > 0)
    macro = sum(d["f1"] for d in per_cat.values() if d["tp"] + d["fp"] + d["fn"] > 0) / n_macro
    acc = (TP + TN) / (TP + FP + FN + TN)
    p, r, f = prf(TP, FP, FN)
    n_pairs = len(contracts) * 41
    all_no = sum(1 for i in contracts for c in CATS if not GT[i].get(c, False)) / n_pairs
    headline = {"TP": TP, "FP": FP, "FN": FN, "TN": TN, "accuracy": round(acc, 4),
                "precision": round(p, 4), "recall": round(r, 4), "f1": round(f, 4),
                "macro_f1": round(macro, 4), "macro_f1_n_categories": n_macro,
                "verbatim": f"{verb_ok}/{verb_ok + verb_bad}",
                "verbatim_rate": round(verb_ok / (verb_ok + verb_bad), 4) if verb_ok + verb_bad else 1.0,
                "verbatim_bad": verb_bad, "all_no_baseline": round(all_no, 4)}
    ex = {}
    for cat in CATS:
        fps, fns = [], []
        for i in contracts:
            a = {x["category"]: x for x in ans_by_contract[i]}
            pred = a[cat]["answer"].lower() == "yes"
            g = GT[i].get(cat, False)
            if pred and not g: fps.append({"contract": i, "evidence": a[cat].get("evidence", "")})
            elif not pred and g: fns.append({"contract": i})
        ex[cat] = {"fp": fps, "fn": fns}
    return {"headline": headline, "per_category": per_cat, "per_contract": per_con,
            "fp_fn_examples": ex, "verbatim_bad_quotes": bad_quotes}

if __name__ == "__main__":
    sb.validate_v4()
    if "--validate-only" in sys.argv:
        sys.exit(0)

    mid = load_middle()
    v4all = sb.load_v4()
    v4sub = {i: v4all[i] for i in LONGEST}

    s_mid = score_subset(mid, LONGEST)
    s_v4 = score_subset(v4sub, LONGEST)

    # cross-check v4 subset against score_v4.json's own per-contract table + >100k bucket
    cross_errs = []
    for i in LONGEST:
        want = V4SCORE["per_contract_v4"][str(i)]
        got = s_v4["per_contract"][i]
        for k in ["tp", "fp", "fn", "tn", "accuracy"]:
            if got[k] != want[k]:
                cross_errs.append(f"v4 subset c{i} {k}: got {got[k]} want {want[k]}")
    b100 = V4SCORE["accuracy_by_length"][">100k"]
    if (s_v4["headline"]["TP"], s_v4["headline"]["FP"], s_v4["headline"]["FN"], s_v4["headline"]["TN"]) != (b100["tp"], b100["fp"], b100["fn"], b100["tn"]):
        cross_errs.append(f"v4 >100k bucket mismatch: got {(s_v4['headline']['TP'], s_v4['headline']['FP'], s_v4['headline']['FN'], s_v4['headline']['TN'])} want {(b100['tp'], b100['fp'], b100['fn'], b100['tn'])}")
    if s_v4["headline"]["accuracy"] != b100["accuracy"]:
        cross_errs.append(f"v4 >100k accuracy mismatch: got {s_v4['headline']['accuracy']} want {b100['accuracy']}")
    if cross_errs:
        print("V4 SUBSET CROSS-CHECK FAILED:")
        for e in cross_errs: print(" ", e)
        sys.exit(1)
    print("v4 subset cross-check PASSED: per-contract tp/fp/fn/tn/accuracy for all 15 reproduce score_v4.json per_contract_v4, and the subset headline reproduces the v4 >100k bucket exactly.")

    # ---- hybrid retrieval: v4 vectors for 85 unchanged + 35k vectors for 15 longest ----
    hybrid = []
    for i in range(100):
        hybrid.append(mid[i] if i in LONGEST else v4all[i])
    r = sb.retrieval(hybrid, "hybrid_35k")

    # ---- flips vs v4 on the 15 ----
    flips = []
    flips_by_cat = {}
    for i in LONGEST:
        a4 = {x["category"]: x["answer"].lower() for x in v4all[i]}
        am = {x["category"]: x["answer"].lower() for x in mid[i]}
        for cat in CATS:
            if a4[cat] != am[cat]:
                flips.append({"contract": i, "category": cat, "v4": a4[cat], "middle_35k": am[cat]})
                flips_by_cat[cat] = flips_by_cat.get(cat, 0) + 1

    # ---- chunk manifest verification (pre-split ~35k chunks) ----
    man = json.load(open(f"{OUT}/chunks_35k_manifest.json"))
    man_total = 0
    man_ok = True
    man_counts = {}
    for i in LONGEST:
        entry = man[str(i)]
        man_counts[i] = len(entry["files"])
        man_total += len(entry["files"])
        assert entry["n_chunks"] == len(entry["files"]), (i, entry["n_chunks"], len(entry["files"]))
        for f, cc in zip(entry["files"], entry["chunk_chars"]):
            p = f"{OUT}/chunks_35k/{f}"
            if not os.path.exists(p):
                man_ok = False
            else:
                actual = len(open(p).read())
                if actual != cc:
                    man_ok = False
                    print(f"  MANIFEST MISMATCH {f}: file {actual} chars vs manifest {cc}")
    assert man_total == 77, man_total
    assert set(man_counts) == set(LONGEST)

    # ---- comparison tables ----
    pc_cmp = {}
    for cat in CATS:
        v = s_v4["per_category"][cat]
        m = s_mid["per_category"][cat]
        pc_cmp[cat] = {"v4_subset": {"tp": v["tp"], "fp": v["fp"], "fn": v["fn"], "tn": v["tn"],
                                     "precision": v["precision"], "recall": v["recall"], "f1": v["f1"]},
                       "middle_35k": {"tp": m["tp"], "fp": m["fp"], "fn": m["fn"], "tn": m["tn"],
                                      "precision": m["precision"], "recall": m["recall"], "f1": m["f1"]},
                       "f1_delta": round(m["f1"] - v["f1"], 4)}
    per_con_cmp = {}
    for i in LONGEST:
        v = s_v4["per_contract"][i]
        m = s_mid["per_contract"][i]
        per_con_cmp[str(i)] = {"chars": CHARS[i], "title": TITLES[i],
                               "v4_accuracy": v["accuracy"], "middle_35k_accuracy": m["accuracy"],
                               "accuracy_delta": round(m["accuracy"] - v["accuracy"], 4),
                               "v4": {"tp": v["tp"], "fp": v["fp"], "fn": v["fn"], "tn": v["tn"]},
                               "middle_35k": {"tp": m["tp"], "fp": m["fp"], "fn": m["fn"], "tn": m["tn"]}}
    h_v4 = s_v4["headline"]
    h_m = s_mid["headline"]
    headline_delta = {k: round(h_m[k] - h_v4[k], 4) for k in ["accuracy", "precision", "recall", "f1", "macro_f1"]}
    pt_v4 = s_v4["per_category"]["Post-Termination Services"]
    pt_m = s_mid["per_category"]["Post-Termination Services"]
    cre_v4 = s_v4["per_category"]["Competitive Restriction Exception"]
    cre_m = s_mid["per_category"]["Competitive Restriction Exception"]
    q5 = r["queries"]["Q5"]
    out = {
        "meta": {
            "run": "middle_35k",
            "contracts": "ONLY the 15 contracts over 100k chars among indices 0-99: 8, 9, 10, 21, 26, 30, 36, 39, 41, 53, 54, 71, 72, 82, 86",
            "pairs": 615,
            "questions": "questions_middle_35k.json: byte-identical copy of questions_v4.json (middle Post-Termination wording + 3 NO rules, CRE v4 replacement). NO wording change in this cell.",
            "chunking": "pre-split ~35k chunks from chunks_35k/ + chunks_35k_manifest.json (77 files, 15 contracts, chunks <=35000 chars, paragraph boundaries). Workers read each chunk's full text and answered per chunk, OR-aggregated per contract. No re-splitting, no keyword-targeted full-text reads.",
            "gt_rule": "category from qa id suffix; GT yes iff not is_impossible AND >=1 answer with non-empty text",
            "macro_f1_def": "mean per-category F1 over categories with tp+fp+fn>0 (on the 15-contract subset)",
            "verbatim_def": "YES quote counts if found in contract text after whitespace/curly-quote normalisation",
            "retrieval": "HYBRID corpus: 100-contract predicted vectors = v4's vectors for the 85 contracts NOT re-answered + new 35k vectors for the 15 longest. Same 10 queries as v3/stability/v4; 32 Y/N dims only; coverage-first ranking (coverage desc, cosine desc, contract index asc). Only 15 of 100 vectors changed.",
            "scorer_validation": "this scorer reproduces score_v4.json exactly (headline, all 41 per-category cells, all 10 retrieval queries pred+oracle+random, means) when run on the v4 answers; the v4 subset baseline also reproduces score_v4.json per_contract_v4 for all 15 contracts and the v4 >100k accuracy bucket exactly.",
            "scope_note": "Third point in the chunk-size sweep on the same 15 longest contracts (10k: accuracy 0.8894 / F1 0.8702; 20k = v4 subset: accuracy 0.9024 / F1 0.8855; 35k: this run). Questions identical to v4 in all three points, so chunk size is the only variable. No 510 run, no live-page or GitHub changes.",
        },
        "headline": h_m,
        "v4_subset_headline": h_v4,
        "per_category": s_mid["per_category"],
        "per_category_v4_subset": s_v4["per_category"],
        "per_contract_middle_35k": {str(i): s_mid["per_contract"][i] for i in LONGEST},
        "per_contract_v4_subset": {str(i): s_v4["per_contract"][i] for i in LONGEST},
        "accuracy_by_length": {">100k": {"n_contracts": 15,
                                          "middle_35k": {"accuracy": h_m["accuracy"], "tp": h_m["TP"], "fp": h_m["FP"], "fn": h_m["FN"], "tn": h_m["TN"]},
                                          "v4_subset": {"accuracy": h_v4["accuracy"], "tp": h_v4["TP"], "fp": h_v4["FP"], "fn": h_v4["FN"], "tn": h_v4["TN"]}}},
        "retrieval": r,
        "fp_fn_examples": s_mid["fp_fn_examples"],
        "fp_fn_examples_v4_subset": s_v4["fp_fn_examples"],
        "comparison": {
            "headline": {"v4_subset": h_v4, "middle_35k": h_m, "deltas": headline_delta,
                         "note": "Subset-vs-subset only (615 pairs each). Do NOT compare against v4's full-100 headline."},
            "per_contract_accuracy": per_con_cmp,
            "per_category": pc_cmp,
            "post_termination": {
                "v4_subset": {"tp": pt_v4["tp"], "fp": pt_v4["fp"], "fn": pt_v4["fn"], "tn": pt_v4["tn"],
                              "precision": pt_v4["precision"], "recall": pt_v4["recall"], "f1": pt_v4["f1"]},
                "middle_35k": {"tp": pt_m["tp"], "fp": pt_m["fp"], "fn": pt_m["fn"], "tn": pt_m["tn"],
                               "precision": pt_m["precision"], "recall": pt_m["recall"], "f1": pt_m["f1"]},
                "f1_delta": round(pt_m["f1"] - pt_v4["f1"], 4)},
            "competitive_restriction_exception": {
                "v4_subset": {"tp": cre_v4["tp"], "fp": cre_v4["fp"], "fn": cre_v4["fn"], "tn": cre_v4["tn"],
                              "precision": cre_v4["precision"], "recall": cre_v4["recall"], "f1": cre_v4["f1"]},
                "middle_35k": {"tp": cre_m["tp"], "fp": cre_m["fp"], "fn": cre_m["fn"], "tn": cre_m["tn"],
                               "precision": cre_m["precision"], "recall": cre_m["recall"], "f1": cre_m["f1"]},
                "f1_delta": round(cre_m["f1"] - cre_v4["f1"], 4)},
            "retrieval_means": {"hybrid_35k_pred": r["means"]["hybrid_35k"], "oracle": r["means"]["oracle"],
                                "random": r["means"]["random"], "v4_pred": V4SCORE["retrieval"]["means"]["v4_pred"],
                                "note": "HYBRID: only 15 of 100 vectors changed, so most queries cannot move much; movement concentrates in queries whose top ranks involve the 15 longest."},
            "retrieval_q5": {"v4": V4SCORE["retrieval"]["queries"]["Q5"]["v4"],
                             "hybrid_35k": q5["hybrid_35k"], "oracle": q5["oracle"],
                             "note": "Q5 fires Post-Termination Services + Termination For Convenience."},
            "answer_flips_vs_v4": {"total": len(flips), "of_615": len(flips),
                                   "by_category": flips_by_cat, "flips": flips},
        },
        "worst_contracts_middle_35k": sorted(
            [{"contract": i, **s_mid["per_contract"][i]} for i in LONGEST],
            key=lambda d: (d["accuracy"], d["contract"]))[:5],
        "best_contracts_middle_35k": sorted(
            [{"contract": i, **s_mid["per_contract"][i]} for i in LONGEST],
            key=lambda d: (-d["accuracy"], d["contract"]))[:5],
        "compliance": {"chunk_manifest_total": man_total, "chunk_manifest_counts": {str(k): v for k, v in man_counts.items()},
                       "chunk_files_present_and_char_counts_match": man_ok,
                       "answer_files_validated": 15, "verbatim_bad_quotes": s_mid["verbatim_bad_quotes"],
                       "contracts_answered": LONGEST},
        "method_notes": [
            "verbatim checked against FULL contract text from CUAD data (same rule as v3/stability/v4); 14 quotes fixed in the verification pass (hyphenation/page-number/OCR artefacts), 0 flips to NO needed",
            "random retrieval expectation recomputed analytically and verified to reproduce v4's random values",
            "strict_gt recomputed from CUAD ground truth and verified to match v4's strict_gt for all 10 queries",
            "subset headline deltas are on 615 pairs; per-contract accuracy deltas are on 41 pairs each, so a single answer flip moves a contract's accuracy by 0.0244",
        ],
    }
    with open(f"{OUT}/score_middle_35k.json", "w") as f:
        json.dump(out, f, indent=1)
    print("middle_35k subset headline:", json.dumps(h_m))
    print("v4 subset headline:      ", json.dumps(h_v4))
    print("headline deltas:", json.dumps(headline_delta))
    print("PT subset v4:", json.dumps({k: pt_v4[k] for k in ['tp','fp','fn','tn','precision','recall','f1']}))
    print("PT subset 35k:", json.dumps({k: pt_m[k] for k in ['tp','fp','fn','tn','precision','recall','f1']}))
    print("CRE subset v4:", json.dumps({k: cre_v4[k] for k in ['tp','fp','fn','tn','precision','recall','f1']}))
    print("CRE subset 35k:", json.dumps({k: cre_m[k] for k in ['tp','fp','fn','tn','precision','recall','f1']}))
    print("retrieval means hybrid_35k:", json.dumps(r["means"]["hybrid_35k"]), "v4:", json.dumps(V4SCORE["retrieval"]["means"]["v4_pred"]))
    print("Q5 hybrid_35k:", json.dumps(q5["hybrid_35k"]), "v4:", json.dumps(V4SCORE["retrieval"]["queries"]["Q5"]["v4"]))
    print("flips vs v4 on the 15:", len(flips), "of 615; verbatim bad:", s_mid["verbatim_bad_quotes"])
    print("chunk manifest:", man_total, "files, all present and char counts match:", man_ok)
    print("wrote score_middle_35k.json")
