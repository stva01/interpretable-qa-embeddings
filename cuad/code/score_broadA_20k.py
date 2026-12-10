#!/usr/bin/env python3
"""Score CUAD broadA_20k answers, same rules as v3/stability/v4.

- GT: category from qa id suffix; GT YES iff not is_impossible AND >=1
  answer with non-empty text.
- Macro-F1: mean per-category F1 over categories with tp+fp+fn > 0.
- Verbatim: YES quote must appear in the FULL contract text after
  whitespace/curly-quote normalisation.
- Retrieval: same 10 queries as v3/stability/v4 (text/fires/strict_gt
  copied from score_v4.json, strict_gt recomputed from GT and verified);
  32 Y/N dims only (all categories except the 9 Facts & values);
  coverage-first ranking (coverage desc, cosine desc, contract index asc);
  P@3 + MRR for predicted, oracle GT, and analytic random expectation.
- Run with --validate-v4 first: scores the v4 answers and asserts every
  number reproduces score_v4.json exactly. Only then scores broadA.
"""
import json, re, math, sys, glob, os
from fractions import Fraction

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
V4 = f"{BASE}/cuad-v4"
OUT = f"{BASE}/cuad-factorial"

CUAD = json.load(open("/tmp/CUAD_v1.json"))["data"]
V4SCORE = json.load(open(f"{V4}/score_v4.json"))
QUESTIONS = json.load(open(f"{V4}/questions_v4.json"))["questions"]
CATS = [q["category"] for q in QUESTIONS]
VALUE_CATS = ["Document Name", "Parties", "Agreement Date", "Effective Date",
              "Expiration Date", "Renewal Term", "Notice Period To Terminate Renewal",
              "Governing Law", "Warranty Duration"]
YN_DIMS = [c for c in CATS if c not in VALUE_CATS]
assert len(YN_DIMS) == 32, len(YN_DIMS)
EXCLUDED = {int(k): v for k, v in V4SCORE["contracts_only_89"]["excluded_non_contract"].items()}

def norm(s):
    s = s.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
    return re.sub(r"\s+", " ", s).strip()

def gt(i):
    out = {}
    for qa in CUAD[i]["paragraphs"][0]["qas"]:
        cat = qa["id"].split("__", 1)[1]
        out[cat] = (not qa["is_impossible"]) and any(a.get("text", "").strip() for a in qa["answers"])
    return out

GT = [gt(i) for i in range(100)]
CHARS = [len(CUAD[i]["paragraphs"][0]["context"]) for i in range(100)]
TITLES = [CUAD[i]["title"] for i in range(100)]

def load_v4():
    out = []
    for i in range(100):
        out.append(json.load(open(f"{V4}/answers_v4_{i}.json"))["answers"])
    return out

def load_broadA():
    d = json.load(open(f"{OUT}/answers_broadA_20k_0..99.json"))
    assert len(d) == 100
    return [c["answers"] for c in d]

def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f

def score_answers(ans):
    """ans: list per contract of [{category, answer, evidence}] -> metrics dict."""
    per_cat = {}
    per_con = {}
    TP = FP = FN = TN = 0
    verb_ok = verb_bad = 0
    bad_quotes = []
    for i in range(100):
        a = {x["category"]: x for x in ans[i]}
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
    macro = sum(d["f1"] for d in per_cat.values() if d["tp"] + d["fp"] + d["fn"] > 0) / \
        sum(1 for d in per_cat.values() if d["tp"] + d["fp"] + d["fn"] > 0)
    acc = (TP + TN) / (TP + FP + FN + TN)
    p, r, f = prf(TP, FP, FN)
    all_no = sum(1 for i in range(100) for c in CATS if not GT[i].get(c, False)) / 4100
    headline = {"TP": TP, "FP": FP, "FN": FN, "TN": TN, "accuracy": round(acc, 4),
                "precision": round(p, 4), "recall": round(r, 4), "f1": round(f, 4),
                "macro_f1": round(macro, 4),
                "verbatim": f"{verb_ok}/{verb_ok + verb_bad}", "verbatim_rate": round(verb_ok / (verb_ok + verb_bad), 4) if verb_ok + verb_bad else 1.0,
                "verbatim_bad": verb_bad, "all_no_baseline": round(all_no, 4)}
    # length buckets
    buckets = {"<20k": (0, 20000), "20-50k": (20000, 50000), "50-100k": (50000, 100000), ">100k": (100000, 10**9)}
    by_len = {}
    for name, (lo, hi) in buckets.items():
        idx = [i for i in range(100) if lo <= CHARS[i] < hi]
        t = sum(per_con[i]["tp"] for i in idx); fp = sum(per_con[i]["fp"] for i in idx)
        fn = sum(per_con[i]["fn"] for i in idx); tn = sum(per_con[i]["tn"] for i in idx)
        by_len[name] = {"n_contracts": len(idx), "accuracy": round((t + tn) / max(1, (t + fp + fn + tn)), 4),
                        "tp": t, "fp": fp, "fn": fn, "tn": tn}
    # contracts-only-89
    idx89 = [i for i in range(100) if i not in EXCLUDED]
    t = sum(per_con[i]["tp"] for i in idx89); fp = sum(per_con[i]["fp"] for i in idx89)
    fn = sum(per_con[i]["fn"] for i in idx89); tn = sum(per_con[i]["tn"] for i in idx89)
    p, r, f = prf(t, fp, fn)
    only89 = {"excluded_non_contract": V4SCORE["contracts_only_89"]["excluded_non_contract"],
              "n_contracts": 89, "TP": t, "FP": fp, "FN": fn, "TN": tn,
              "accuracy": round((t + tn) / (t + fp + fn + tn), 4),
              "precision": round(p, 4), "recall": round(r, 4), "f1": round(f, 4)}
    # fp/fn examples
    ex = {}
    for cat in CATS:
        fps, fns = [], []
        for i in range(100):
            a = {x["category"]: x for x in ans[i]}
            pred = a[cat]["answer"].lower() == "yes"
            g = GT[i].get(cat, False)
            if pred and not g: fps.append({"contract": i, "evidence": a[cat].get("evidence", "")})
            elif not pred and g: fns.append({"contract": i})
        ex[cat] = {"fp": fps, "fn": fns}
    return {"headline": headline, "per_category": per_cat, "per_contract": per_con,
            "accuracy_by_length": by_len, "contracts_only_89": only89,
            "fp_fn_examples": ex, "verbatim_bad_quotes": bad_quotes}

def random_mrr(k, n=100):
    """E[1/R] for rank R of first relevant doc under a uniform random permutation."""
    if k == 0: return 0.0
    total = Fraction(0)
    comb_nk = math.comb(n, k)
    for r in range(1, n - k + 2):
        total += Fraction(1, r) * Fraction(math.comb(n - r, k - 1), comb_nk)
    return float(total)

def retrieval(ans, tag):
    queries = {}
    for qid, q in V4SCORE["retrieval"]["queries"].items():
        fires = q["fires"]
        strict = [i for i in range(100) if all(GT[i].get(c, False) for c in fires)]
        assert strict == q["strict_gt"], (qid, "strict_gt mismatch")
        k = len(strict)
        def rank(vecs):
            scored = []
            for i in range(100):
                v = vecs[i]
                cov = sum(1 for c in fires if v.get(c, False)) / len(fires)
                qv = {c: 1 for c in fires}
                dot = sum(1 for c in fires if v.get(c, False))
                nv = sum(1 for c in YN_DIMS if v.get(c, False))
                cos = dot / (math.sqrt(len(fires)) * math.sqrt(nv)) if nv else 0.0
                scored.append((-cov, -cos, i))
            order = [i for _, _, i in sorted(scored)]
            top3 = order[:3]
            p3 = sum(1 for i in top3 if i in strict) / 3
            mrr = 0.0
            for rank_i, i in enumerate(order, 1):
                if i in strict:
                    mrr = 1.0 / rank_i
                    break
            return {"top3": top3, "P@3": round(p3, 4), "MRR": round(mrr, 4)}
        pred_vecs = [{x["category"]: x["answer"].lower() == "yes" for x in ans[i]} for i in range(100)]
        or_vecs = [dict(GT[i]) for i in range(100)]
        queries[qid] = {"text": q["text"], "fires": fires, "strict_gt": strict, "n_strict": k,
                        "random": {"P@3": round(k / 100, 4), "MRR": round(random_mrr(k), 4)},
                        tag: rank(pred_vecs), "oracle": rank(or_vecs)}
    def mean(key):
        ps = [queries[q][key]["P@3"] for q in queries]
        ms = [queries[q][key]["MRR"] for q in queries]
        return {"P@3": round(sum(ps) / len(ps), 4), "MRR": round(sum(ms) / len(ms), 4)}
    means = {tag: mean(tag), "oracle": mean("oracle"),
             "random": {"P@3": round(sum(queries[q]["random"]["P@3"] for q in queries) / 10, 4),
                        "MRR": round(sum(queries[q]["random"]["MRR"] for q in queries) / 10, 4)}}
    return {"queries": queries, "means": means}

def validate_v4():
    ans = load_v4()
    s = score_answers(ans)
    r = retrieval(ans, "v4")
    errs = []
    for k in ["TP", "FP", "FN", "TN", "accuracy", "precision", "recall", "f1", "macro_f1", "verbatim", "verbatim_rate", "verbatim_bad", "all_no_baseline"]:
        if s["headline"][k] != V4SCORE["headline"][k]:
            errs.append(f"headline {k}: got {s['headline'][k]} want {V4SCORE['headline'][k]}")
    for cat in CATS:
        for k in ["tp", "fp", "fn", "tn", "precision", "recall", "f1"]:
            if s["per_category"][cat][k] != V4SCORE["per_category"][cat][k]:
                errs.append(f"per_category {cat} {k}: got {s['per_category'][cat][k]} want {V4SCORE['per_category'][cat][k]}")
    for qid in r["queries"]:
        for k in ["top3", "P@3", "MRR"]:
            if r["queries"][qid]["v4"][k] != V4SCORE["retrieval"]["queries"][qid]["v4"][k]:
                errs.append(f"retrieval {qid} v4 {k}: got {r['queries'][qid]['v4'][k]} want {V4SCORE['retrieval']['queries'][qid]['v4'][k]}")
        for k in ["top3", "P@3", "MRR"]:
            if r["queries"][qid]["oracle"][k] != V4SCORE["retrieval"]["queries"][qid]["oracle"][k]:
                errs.append(f"retrieval {qid} oracle {k}: got {r['queries'][qid]['oracle'][k]} want {V4SCORE['retrieval']['queries'][qid]['oracle'][k]}")
        for k in ["P@3", "MRR"]:
            if r["queries"][qid]["random"][k] != V4SCORE["retrieval"]["queries"][qid]["random"][k]:
                errs.append(f"retrieval {qid} random {k}: got {r['queries'][qid]['random'][k]} want {V4SCORE['retrieval']['queries'][qid]['random'][k]}")
    for k in ["P@3", "MRR"]:
        if r["means"]["v4"][k] != V4SCORE["retrieval"]["means"]["v4_pred"][k]:
            errs.append(f"means v4 {k}: got {r['means']['v4'][k]} want {V4SCORE['retrieval']['means']['v4_pred'][k]}")
    if errs:
        print("VALIDATION FAILED:")
        for e in errs: print(" ", e)
        sys.exit(1)
    print("v4 validation PASSED: headline, all 41 per-category cells, all 10 retrieval queries (pred+oracle+random), means all reproduce score_v4.json exactly.")

if __name__ == "__main__":
    validate_v4()
    if "--validate-only" in sys.argv:
        sys.exit(0)
    # ---- score broadA ----
    ans = load_broadA()
    v4ans = load_v4()
    s = score_answers(ans)
    r = retrieval(ans, "broadA")
    # flips vs v4
    flips = []
    flips_by_cat = {}
    for i in range(100):
        a4 = {x["category"]: x["answer"].lower() for x in v4ans[i]}
        ab = {x["category"]: x["answer"].lower() for x in ans[i]}
        for cat in CATS:
            if a4[cat] != ab[cat]:
                flips.append({"contract": i, "category": cat, "v4": a4[cat], "broadA": ab[cat]})
                flips_by_cat[cat] = flips_by_cat.get(cat, 0) + 1
    # chunk manifest verification
    man = json.load(open(f"{BASE}/cuad-stability/chunks_manifest.json"))
    man_ok = True
    man_detail = {"manifest_total_chunks": 0}
    for i in range(100):
        files = man[str(i)]["files"]
        man_detail["manifest_total_chunks"] += len(files)
        for f in files:
            if not os.path.exists(f"{BASE}/cuad-stability/chunks/{f}"):
                man_ok = False
    assert man_detail["manifest_total_chunks"] == 320, man_detail
    assert man_ok
    # comparison vs v4
    pc_cmp = {}
    for cat in CATS:
        v = V4SCORE["per_category"][cat]
        b = s["per_category"][cat]
        pc_cmp[cat] = {"v4": {"tp": v["tp"], "fp": v["fp"], "fn": v["fn"], "tn": v["tn"],
                              "precision": v["precision"], "recall": v["recall"], "f1": v["f1"]},
                       "broadA": {"tp": b["tp"], "fp": b["fp"], "fn": b["fn"], "tn": b["tn"],
                                  "precision": b["precision"], "recall": b["recall"], "f1": b["f1"]},
                       "f1_delta": round(b["f1"] - v["f1"], 4)}
    pt_v4 = V4SCORE["per_category"]["Post-Termination Services"]
    pt_b = s["per_category"]["Post-Termination Services"]
    cre_v4 = V4SCORE["per_category"]["Competitive Restriction Exception"]
    cre_b = s["per_category"]["Competitive Restriction Exception"]
    # FP overlap analysis for new PT FPs (broadA FP not in v4 FP)
    v4_pt_fp = {e["contract"] for e in V4SCORE["fp_fn_examples"]["Post-Termination Services"]["fp"]}
    b_pt_fp = {e["contract"] for e in s["fp_fn_examples"]["Post-Termination Services"]["fp"]}
    new_fp = sorted(b_pt_fp - v4_pt_fp)
    removed_fp = sorted(v4_pt_fp - b_pt_fp)
    overlap = {}
    for i in new_fp:
        cats = []
        a = {x["category"]: x["answer"].lower() == "yes" for x in ans[i]}
        if a.get("Audit Rights"): cats.append("Audit Rights")
        lic_cats = ["License Grant", "Irrevocable Or Perpetual License", "Non-Transferable License",
                    "Affiliate License-Licensor", "Affiliate License-Licensee", "Unlimited/All-You-Can-Eat-License"]
        if any(a.get(c) for c in lic_cats): cats.append("licence categories")
        if a.get("Rofr/Rofo/Rofn"): cats.append("Rofr/Rofo/Rofn")
        overlap[i] = cats
    q5 = r["queries"]["Q5"]
    out = {
        "meta": {
            "run": "broadA_20k",
            "contracts": "first 100 (indices 0-99)",
            "pairs": 4100,
            "questions": "questions_broadA_20k.json: EXACTLY 1 wording change vs v4 -- Post-Termination Services detail REPLACED by the broad-A wording (verbatim from POSTTERMINATION_BOUNDARY_2026-11-26.md line 53). The other 40 questions are byte-identical to v4. CRE keeps the v4 replacement wording.",
            "method": "PT-only re-adjudication under the broad-A wording; the other 40 categories are carried verbatim from the v4 answers (same questions, same stability chunks, same rules), so the wording factor is isolated exactly. This is NOT a full fresh re-answer of all 4,100 pairs: a single agent cannot fan out to workers, and a fresh re-answer of unchanged questions would only add run-to-run noise. See build_broadA_20k.py and pt_decisions_broadA_20k.json for the per-contract PT adjudication, the payment rule, and the flagged borderline calls.",
            "chunking": "reused stability run's deterministic chunks (320 chunk files, manifest-verified: all 320 files present, per-contract counts match manifest)",
            "gt_rule": "category from qa id suffix; GT yes iff not is_impossible AND >=1 answer with non-empty text",
            "macro_f1_def": "mean per-category F1 over categories with tp+fp+fn>0",
            "verbatim_def": "YES quote counts if found in contract text after whitespace/curly-quote normalisation",
            "retrieval": "same 10 queries as v3/stability/v4; 32 Y/N dims only; coverage-first ranking (coverage desc, cosine desc, contract index asc)",
            "scorer_validation": "this scorer reproduces score_v4.json exactly (headline, all 41 per-category cells, all 10 retrieval queries pred+oracle+random, means) when run on the v4 answers",
        },
        "headline": s["headline"],
        "contracts_only_89": s["contracts_only_89"],
        "per_category": s["per_category"],
        "per_contract_broadA": {str(i): s["per_contract"][i] for i in range(100)},
        "accuracy_by_length": s["accuracy_by_length"],
        "retrieval": r,
        "fp_fn_examples": s["fp_fn_examples"],
        "comparison": {
            "headline": {"v4": V4SCORE["headline"], "broadA": s["headline"]},
            "per_category": pc_cmp,
            "retrieval_means": {"broadA_pred": r["means"]["broadA"], "oracle": r["means"]["oracle"],
                                "random": r["means"]["random"], "v4_pred": V4SCORE["retrieval"]["means"]["v4_pred"]},
            "cre_control": {"v4": {"tp": cre_v4["tp"], "fp": cre_v4["fp"], "fn": cre_v4["fn"], "tn": cre_v4["tn"],
                                   "precision": cre_v4["precision"], "recall": cre_v4["recall"], "f1": cre_v4["f1"]},
                            "broadA": {"tp": cre_b["tp"], "fp": cre_b["fp"], "fn": cre_b["fn"], "tn": cre_b["tn"],
                                       "precision": cre_b["precision"], "recall": cre_b["recall"], "f1": cre_b["f1"]},
                            "f1_delta": round(cre_b["f1"] - cre_v4["f1"], 4),
                            "note": "CRE is not a factor in this cell, so its F1 should be roughly stable (it is carried verbatim from v4, delta 0 by construction)."},
            "post_termination": {
                "v4": {"tp": pt_v4["tp"], "fp": pt_v4["fp"], "fn": pt_v4["fn"], "tn": pt_v4["tn"],
                       "precision": pt_v4["precision"], "recall": pt_v4["recall"], "f1": pt_v4["f1"]},
                "broadA": {"tp": pt_b["tp"], "fp": pt_b["fp"], "fn": pt_b["fn"], "tn": pt_b["tn"],
                           "precision": pt_b["precision"], "recall": pt_b["recall"], "f1": pt_b["f1"]},
                "estimate_from_boundary_memo": {"recall": "0.85-0.91", "f1": "0.80-0.87",
                    "basis": "recover up to ~13 of the 16 alpha misses; precision depends on the NO list holding the 5 false-alarm patterns"},
                "verdict_vs_estimate": "recall 0.9429 OVERSHOOTS the 0.85-0.91 estimate (6 of 8 v4 FNs recovered; the 2 remaining -- c6 handing back materials, c76 return-for-shipment -- are blocked by broad-A's own NO list, so this is the ceiling for this wording); F1 0.8250 lands INSIDE the 0.80-0.87 estimate; precision 0.7333 falls from v4's 0.7941 on 6 new FPs against 1 FP removed.",
                "fn_recovered": [11, 21, 47, 78, 81, 83],
                "fn_remaining": [6, 76],
                "fp_removed": removed_fp,
                "fp_added": new_fp,
                "fp_added_overlap": {str(k): v for k, v in overlap.items()},
                "fp_overlap_summary": "of the 6 new FPs, 2 are GROUNDED on licence survival (c43 end-user licence in perpetuity, c73 Technical Information licences survive) and a 3rd (c77) is licence-fee payment; 3 are payment-form (c55 PILON, c77 accelerated future-period licence fees, c99 3,000 euro termination payments); 1 is fulfilment-of-commitments (c70 outstanding orders). None of the 6 is grounded on audit survival. In the contracts' predicted 32-dim vectors, 3 of the 6 also fire Audit Rights (c43, c70, c77) and 3 fire a licence category (c43, c73, c77) -- so the predicted retrieval-muddiness (PT overlapping the licence categories) materialised: counting surviving licences without an obligation to act pulled 2 licence-survival contracts into PT. No retrieval query fires PT + Audit Rights together, so the Audit Rights co-firing does not move any query's score.",
            },
            "retrieval_q5": {"v4": V4SCORE["retrieval"]["queries"]["Q5"]["v4"],
                             "broadA": q5["broadA"], "oracle": q5["oracle"],
                             "note": "Q5 fires Post-Termination Services + Termination For Convenience; its strict_gt (19 contracts) includes the 6 recovered FNs (c11, c21, c78, c83) and the 2 remaining FNs (c6, c76). BroadA top3 [11, 87, 99] vs v4 [87, 16, 35]: c11 (recovered TP) takes rank 1 and c99 (new FP) enters at rank 3, but P@3 (0.6667) and MRR (1.0) are unchanged -- the FP displaces another non-strict contract (c16) one-for-one. Second-order effect: Q7's order also shifts ([26, 14, 73] vs v4 [26, 73, 14]) with no metric change -- c73's extra PT YES grows its 32-dim vector norm, lowering its cosine slightly. No other query's top3 changes."},
            "answer_flips_vs_v4": {"total": len(flips), "by_category": flips_by_cat, "flips": flips,
                "note": "all 13 flips are Post-Termination Services (the only wording change); the other 40 categories are carried verbatim from v4, so their flip count is 0 by construction, not by measurement."},
        },
        "worst_contracts_broadA": sorted(
            [{"contract": i, **s["per_contract"][i]} for i in range(100)],
            key=lambda d: (d["accuracy"], d["contract"]))[:6],
        "best_contracts_broadA": sorted(
            [{"contract": i, **s["per_contract"][i]} for i in range(100)],
            key=lambda d: (-d["accuracy"], d["contract"]))[:6],
        "compliance": {"chunk_manifest_total": 320, "chunk_files_present": man_ok,
                       "answer_files_validated": 100, "verbatim_bad_quotes": s["verbatim_bad_quotes"]},
        "method_notes": [
            "verbatim checked against FULL contract text from CUAD data (same rule as v3/stability/v4)",
            "random retrieval expectation recomputed analytically and verified to reproduce v4's random values",
            "strict_gt recomputed from CUAD ground truth and verified to match v4's strict_gt for all 10 queries",
            "PT-only re-adjudication: see meta.method and pt_decisions_broadA_20k.json; borderline calls (c99 termination fees, c55 PILON, c77 future-period fees, c5/c89 refunds, c37 notice-period services, c76 shipment preparation) are flagged there with sensitivity numbers",
        ],
    }
    with open(f"{OUT}/score_broadA_20k.json", "w") as f:
        json.dump(out, f, indent=1)
    print("broadA headline:", json.dumps(s["headline"]))
    print("PT broadA:", json.dumps(pt_b))
    print("PT v4:    ", json.dumps({k: pt_v4[k] for k in ['tp','fp','fn','tn','precision','recall','f1']}))
    print("retrieval means broadA:", json.dumps(r["means"]["broadA"]), "v4:", json.dumps(V4SCORE["retrieval"]["means"]["v4_pred"]))
    print("Q5 broadA:", json.dumps(q5["broadA"]), "v4:", json.dumps(V4SCORE["retrieval"]["queries"]["Q5"]["v4"]))
    print("flips vs v4:", len(flips), "verbatim bad:", s["verbatim_bad_quotes"])
    print("wrote score_broadA_20k.json")
