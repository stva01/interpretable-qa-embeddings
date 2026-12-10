#!/usr/bin/env python3
"""Validate + score the two trust experiments.
(a) Paraphrase stability: agreement + Cohen's kappa between the paraphrased
    answers and the v5.1 answers on the same 50 contracts, per category and
    overall. Also the paraphrase answers' F1 vs GT (sanity check) and the
    verbatim rate, via the validated subset scorer.
(b) Evidence necessity: flip rate = fraction of sampled YES answers that flip
    to NO when their evidence span is removed. Overall + per category.
    Plus a diagnostic: for still-YES results, is the quoted evidence actually
    present in the masked text?
Writes score_paraphrase.json and evidence_necessity.json.
"""
import json
import os
import sys

sys.path.insert(0, "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-v5")
import score_v5 as sv
import score_510 as s510

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
EXP = os.path.join(BASE, "cuad-experiments")
V5 = os.path.join(BASE, "cuad-v5")
CHUNKS = os.path.join(BASE, "cuad-510/chunks_510")
norm = s510.norm

split = json.load(open(os.path.join(V5, "split_v5.json")))
dev_set = set(split["dev"])
manifest = json.load(open(os.path.join(BASE, "cuad-510/chunks_510_manifest.json")))
questions_orig = json.load(open(os.path.join(V5, "questions_v5.1.json")))
questions_para = json.load(open(os.path.join(EXP, "questions_paraphrased.json")))
CATS = [q["category"] for q in questions_orig["questions"]]


def load_v51(i):
    prefix = "answers_v5.1_dev" if i in dev_set else "answers_v5.1_test"
    return json.load(open(os.path.join(V5, f"{prefix}_{i}.json")))


# ================= (a) paraphrase =================
sample = json.load(open(os.path.join(EXP, "paraphrase_sample.json")))["contracts"]
para = {}
missing_para = []
for i in sample:
    p = os.path.join(EXP, f"answers_paraphrase_{i}.json")
    if os.path.exists(p):
        para[i] = json.load(open(p))
    else:
        missing_para.append(i)
print(f"(a) paraphrase answers present: {len(para)}/50, missing: {missing_para}")

score_para = {"meta": {"n_contracts": len(sample), "contracts": sample,
                       "reference": "v5.1 answers on the same 50 contracts",
                       "questions": "questions_paraphrased.json"}}
if not missing_para:
    # format validation
    for i, a in para.items():
        assert a["contract_index"] == i, f"contract_index mismatch {i}"
        assert [e["category"] for e in a["answers"]] == CATS, f"category order {i}"
        assert len(a["answers"]) == 41
        for e in a["answers"]:
            assert e["answer"] in ("yes", "no"), f"bad answer {i} {e['category']}"
            assert (e["answer"] == "yes") == bool(e["evidence"].strip()), \
                f"evidence/answer mismatch {i} {e['category']}"
    print("(a) format OK: 41 answers, correct order, yes<->evidence consistent")
    # chunk-log validation vs manifest
    for k in range(5):
        log = json.load(open(os.path.join(EXP, f"chunk_log_paraphrase_{k}.json")))
        for ci, files in log.items():
            assert files == manifest[ci]["files"], f"chunk log mismatch batch {k} c{ci}"
    print("(a) chunk logs OK: all match the manifest")
    # verbatim + F1 vs GT via the validated subset scorer
    data, gt = sv.load_gt_all()
    res = sv.score_subset(data, gt, sample, para, questions_para)
    score_para["f1_vs_gt"] = res["headline"]
    score_para["verbatim"] = res["headline"]["verbatim"]
    score_para["verbatim_bad_list"] = res["verbatim_bad_list"]
    score_para["per_category_f1_vs_gt"] = res["per_category"]
    print(f"(a) paraphrase F1 vs GT: {res['headline']['f1']:.4f} "
          f"(acc {res['headline']['accuracy']:.4f}), verbatim {res['headline']['verbatim']}")
    # agreement + kappa vs v5.1
    per_cat = {}
    tot = {"both_yes": 0, "para_only": 0, "ref_only": 0, "both_no": 0}
    for c in CATS:
        by = po = ro = bn = 0
        for i in sample:
            ref = {e["category"]: e["answer"] for e in load_v51(i)["answers"]}[c]
            pr = {e["category"]: e["answer"] for e in para[i]["answers"]}[c]
            if pr == "yes" and ref == "yes":
                by += 1
            elif pr == "yes" and ref == "no":
                po += 1
            elif pr == "no" and ref == "yes":
                ro += 1
            else:
                bn += 1
        n = by + po + ro + bn
        k = s510.kappa(by, po, ro, bn, n)
        per_cat[c] = {"n": n, "both_yes": by, "para_only_yes": po,
                      "ref_only_yes": ro, "both_no": bn,
                      "agreement": (by + bn) / n, "kappa": k}
        tot["both_yes"] += by
        tot["para_only"] += po
        tot["ref_only"] += ro
        tot["both_no"] += bn
    n_all = sum(tot.values())
    overall_k = s510.kappa(tot["both_yes"], tot["para_only"], tot["ref_only"],
                           tot["both_no"], n_all)
    defined = [d["kappa"] for d in per_cat.values() if d["kappa"] is not None]
    score_para["overall"] = {
        "n_pairs": n_all, "both_yes": tot["both_yes"],
        "para_only_yes": tot["para_only"], "ref_only_yes": tot["ref_only"],
        "both_no": tot["both_no"],
        "agreement": (tot["both_yes"] + tot["both_no"]) / n_all,
        "kappa": overall_k,
        "mean_per_category_kappa": sum(defined) / len(defined) if defined else None,
        "n_categories_kappa_defined": len(defined),
    }
    score_para["per_category"] = per_cat
    print(f"(a) overall agreement: {score_para['overall']['agreement']:.4f}, "
          f"kappa: {overall_k}, mean per-cat kappa: "
          f"{score_para['overall']['mean_per_category_kappa']}")
    json.dump(score_para, open(os.path.join(EXP, "score_paraphrase.json"), "w"), indent=1)
    print("wrote score_paraphrase.json")
else:
    print("(a) incomplete — scores not computed")

# ================= (b) evidence necessity =================
items = json.load(open(os.path.join(EXP, "evidence_sample.json")))
results = {}
missing_ev = []
for it in items:
    p = os.path.join(EXP, f"evidence_result_{it['item_id']}.json")
    if os.path.exists(p):
        results[it["item_id"]] = json.load(open(p))
    else:
        missing_ev.append(it["item_id"])
print(f"(b) evidence results present: {len(results)}/{len(items)}, "
      f"missing: {len(missing_ev)}")

score_ev = {"meta": {"n_sampled": len(items),
                     "note": "Original answer was YES for every sampled item. "
                             "Flip = re-ask on masked text answers NO.",
                     "sample_file": "evidence_sample.json"}}
if not missing_ev:
    # format + identity validation
    for it in items:
        r = results[it["item_id"]]
        assert r["item_id"] == it["item_id"], it["item_id"]
        assert r["contract_index"] == it["contract"], it["item_id"]
        assert r["category"] == it["category"], it["item_id"]
        assert r["answer"] in ("yes", "no"), it["item_id"]
        assert (r["answer"] == "yes") == bool(r["evidence"].strip()), it["item_id"]
    print("(b) format OK: item/contract/category match, yes<->evidence consistent")
    # chunk-log validation vs batch manifests
    # (batches 3, 6, 9 were redone in halves — no single log; halves validated below)
    for k in range(10):
        if k in (3, 6, 9):
            continue
        log = json.load(open(os.path.join(EXP, f"chunk_log_evidence_{k}.json")))
        batch = json.load(open(os.path.join(EXP, f"evidence_batch_{k}.json")))
        by_id = {b["item_id"]: b["read_files"] for b in batch}
        for iid, files in log.items():
            assert files == by_id[iid], f"chunk log mismatch batch {k} {iid}"
    print("(b) chunk logs OK: all match the batch manifests")
    # batch-1 redo log (2 exposed items, redone separately)
    redo1 = os.path.join(EXP, "chunk_log_evidence_1_redo2.json")
    if os.path.exists(redo1):
        log = json.load(open(redo1))
        batch = json.load(open(os.path.join(EXP, "evidence_batch_1_redo2.json")))
        by_id = {b["item_id"]: b["read_files"] for b in batch}
        for iid, files in log.items():
            assert files == by_id[iid], f"chunk log mismatch batch1-redo {iid}"
        print("(b) batch-1 redo chunk log OK")
    # redo2 log (4 items whose quotes were the removed span verbatim)
    redo2 = os.path.join(EXP, "chunk_log_evidence_redo2.json")
    if os.path.exists(redo2):
        log = json.load(open(redo2))
        batch = json.load(open(os.path.join(EXP, "evidence_batch_redo2.json")))
        by_id = {b["item_id"]: b["read_files"] for b in batch}
        for iid, files in log.items():
            assert files == by_id[iid], f"chunk log mismatch redo2 {iid}"
        print("(b) redo2 chunk log OK")
    # split redo logs (batches 3, 6 and 9 redone in halves; batch 7's 4 exposed items)
    for tag in ("3a", "3b", "6a", "6b", "9a", "9b", "7_redo4"):
        p = os.path.join(EXP, f"chunk_log_evidence_{tag}.json")
        if os.path.exists(p):
            log = json.load(open(p))
            batch = json.load(open(os.path.join(EXP, f"evidence_batch_{tag}.json")))
            by_id = {b["item_id"]: b["read_files"] for b in batch}
            for iid, files in log.items():
                assert files == by_id[iid], f"chunk log mismatch batch {tag} {iid}"
            print(f"(b) batch {tag} redo chunk log OK")
    # flip rates
    per_cat = {}
    flips = 0
    for it in items:
        r = results[it["item_id"]]
        flipped = (r["answer"] == "no")
        flips += int(flipped)
        d = per_cat.setdefault(it["category"], {"n": 0, "flips": 0, "still_yes": 0})
        d["n"] += 1
        d["flips"] += int(flipped)
        d["still_yes"] += int(not flipped)
    for c, d in per_cat.items():
        d["flip_rate"] = d["flips"] / d["n"]
    score_ev["overall"] = {"n": len(items), "flips": flips,
                           "still_yes": len(items) - flips,
                           "flip_rate": flips / len(items)}
    score_ev["per_category"] = per_cat
    print(f"(b) overall flip rate: {flips}/{len(items)} = {flips/len(items):.4f}")
    # diagnostic: still-YES quotes must be present in the masked text
    bad_quotes = []
    for it in items:
        r = results[it["item_id"]]
        if r["answer"] != "yes":
            continue
        masked_text = ""
        for p in it["read_files"]:
            masked_text += open(p, encoding="utf-8", errors="replace").read() + "\n"
        if norm(r["evidence"]) not in norm(masked_text):
            bad_quotes.append({"item_id": it["item_id"], "contract": it["contract"],
                               "category": it["category"],
                               "evidence": r["evidence"][:120]})
    score_ev["still_yes_quote_not_in_masked_text"] = bad_quotes
    print(f"(b) still-YES quotes not found in masked text: {len(bad_quotes)}")
    # per-item results (without the original evidence quote, to keep this file lean)
    score_ev["items"] = [
        {"item_id": it["item_id"], "contract": it["contract"],
         "category": it["category"],
         "flipped": results[it["item_id"]]["answer"] == "no",
         "result_answer": results[it["item_id"]]["answer"],
         "result_evidence": results[it["item_id"]]["evidence"],
         "n_occurrences_masked": it["n_occurrences_masked"]}
        for it in items
    ]
    json.dump(score_ev, open(os.path.join(EXP, "evidence_necessity.json"), "w"), indent=1)
    print("wrote evidence_necessity.json")
else:
    print("(b) incomplete — flip rates not computed")
