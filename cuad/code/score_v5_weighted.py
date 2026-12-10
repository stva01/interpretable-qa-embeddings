#!/usr/bin/env python3
"""Step 5: precision-weighted retrieval for v5.

Weights = per-category precision measured on DEV ONLY (v5 dev answers),
aligned with the 32 Y/N dims. Never from query results, never from test.
Re-ranks and re-scores on test-only and the 410; oracle re-run with the
same weights to confirm it still scores 1.000.

Usage: python3 score_v5_weighted.py
Writes score_v5_weighted.json.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score_v5 as sv

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
V5 = os.path.join(BASE, "cuad-v5")

data, gt = sv.load_gt_all()
split = json.load(open(os.path.join(V5, "split_v5.json")))
dev, test = split["dev"], split["test"]
idx410 = sorted(dev + test)
questions = json.load(open(os.path.join(V5, "questions_v5.json")))
ans_test = sv.load_answers_for(test, V5, "answers_v5_test")
ans_dev = sv.load_answers_for(dev, V5, "answers_v5_dev")
ans_410 = dict(ans_dev)
ans_410.update(ans_test)
queries = sv.load_queries()

# Weights from DEV ONLY: v5 dev per-category precision, in yn_cats order.
dev_score = json.load(open(os.path.join(V5, "score_v5_dev.json")))
# yn order = questions order minus value cats (same order as res['yn_cats'])
yn = [q["category"] for q in questions["questions"]
      if q["category"] not in sv.VALUE_CATS]
weights = [dev_score["per_category"][c]["precision"] for c in yn]
print("weights (dev precision, 32 Y/N dims):")
for c, w in zip(yn, weights):
    print(f"  {c}: {w:.3f}")
assert all(w > 0 for w in weights), "zero weight would drop a dim entirely"

out = {"meta": {
    "method": "per-category precision weights estimated on DEV ONLY "
              "(v5 dev answers); re-rank/re-score on test-only and 410",
    "weights": {c: w for c, w in zip(yn, weights)},
}}
for name, idxs, ans in (("test", test, ans_test), ("410", idx410, ans_410)):
    res = sv.score_subset(data, gt, idxs, ans, questions)
    ret_u = sv.retrieval_subset(res, gt, idxs, queries)
    ret_w = sv.retrieval_subset(res, gt, idxs, queries, weights=weights)
    for label, ret in (("unweighted", ret_u), ("weighted", ret_w)):
        m = ret["means"]
        print(f"{name} {label}: P@3 {m['pred']['P@3']:.4f} MRR {m['pred']['MRR']:.4f} "
              f"nDCG@10 {m['pred']['nDCG@10']:.4f} ONR MRR {m['ONR']['MRR']:.4f} "
              f"P@3 {m['ONR']['P@3']:.4f} | oracle P@3 {m['oracle']['P@3']:.4f} "
              f"MRR {m['oracle']['MRR']:.4f}")
    print(f"{name} per-query weighted vs unweighted P@3:")
    for qid in sorted(queries):
        u = ret_u["queries"][qid]["pred"]["P@3"]
        w = ret_w["queries"][qid]["pred"]["P@3"]
        flag = "  <-- changed" if u != w else ""
        print(f"  {qid}: {u:.3f} -> {w:.3f}{flag}")
    out[name] = {"unweighted": ret_u, "weighted": ret_w}

with open(os.path.join(V5, "score_v5_weighted.json"), "w") as f:
    json.dump(out, f, indent=1)
print("wrote score_v5_weighted.json")
