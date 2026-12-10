#!/usr/bin/env python3
"""Score v5.1 (v5 wording for PT/Price/MinCommit + broad-A Volume, swapped
from the 510 answers, zero new calls) on test + 410, vs v5 and the broad-A
baseline. Mirrors score_v5_test.py.

Usage: python3 score_v5.1.py
Writes score_v5.1.json.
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
questions = json.load(open(os.path.join(V5, "questions_v5.1.json")))
ans_test = sv.load_answers_for(test, V5, "answers_v5.1_test")
ans_dev = sv.load_answers_for(dev, V5, "answers_v5.1_dev")
ans_410 = dict(ans_dev)
ans_410.update(ans_test)
queries = sv.load_queries()
base = json.load(open(os.path.join(V5, "baseline_410_dev_test.json")))
v5 = json.load(open(os.path.join(V5, "score_v5_test.json")))

out = {"meta": {
    "run": "v5.1: v5 wording for PT/Price/MinCommit + broad-A Volume "
           "(Volume dimension swapped from 510 answers, zero new calls)",
    "n_test": len(test), "n_410": len(idx410),
    "scorer": "score_v5.py subset scorer (validated)",
    "baseline": "baseline_410_dev_test.json",
    "v5": "score_v5_test.json",
}}
for name, idxs, ans in (("test", test, ans_test), ("410", idx410, ans_410)):
    res = sv.score_subset(data, gt, idxs, ans, questions)
    ret = sv.retrieval_subset(res, gt, idxs, queries)
    kap = sv.kappa_for(res)
    bh, br = base[name]["headline"], base[name]["retrieval"]["means"]
    vh, vr = v5[name]["headline"], v5[name]["retrieval"]["means"]
    h = res["headline"]
    print(f"v5.1 {name} (n={len(idxs)}): acc {h['accuracy']:.4f} "
          f"P {h['precision']:.4f} R {h['recall']:.4f} F1 {h['f1']:.4f} "
          f"macro-F1 {h['macro_f1']:.4f} verbatim {h['verbatim']}")
    print(f"v5   {name}:      acc {vh['accuracy']:.4f} "
          f"P {vh['precision']:.4f} R {vh['recall']:.4f} F1 {vh['f1']:.4f} "
          f"macro-F1 {vh['macro_f1']:.4f} verbatim {vh['verbatim']}")
    print(f"base {name}:      acc {bh['accuracy']:.4f} "
          f"P {bh['precision']:.4f} R {bh['recall']:.4f} F1 {bh['f1']:.4f} "
          f"macro-F1 {bh['macro_f1']:.4f} verbatim {bh['verbatim']}")
    print(f"v5.1 {name} retrieval P@3 {ret['means']['pred']['P@3']:.4f} "
          f"MRR {ret['means']['pred']['MRR']:.4f} "
          f"nDCG@10 {ret['means']['pred']['nDCG@10']:.4f} "
          f"ONR MRR {ret['means']['ONR']['MRR']:.4f} "
          f"P@3 {ret['means']['ONR']['P@3']:.4f}")
    print(f"v5   {name} retrieval P@3 {vr['pred']['P@3']:.4f} "
          f"MRR {vr['pred']['MRR']:.4f} nDCG@10 {vr['pred']['nDCG@10']:.4f} "
          f"ONR MRR {vr['ONR']['MRR']:.4f} P@3 {vr['ONR']['P@3']:.4f}")
    print("Rewritten categories (v5.1 vs v5 vs baseline):")
    for c in ("Post-Termination Services", "Price Restrictions",
              "Minimum Commitment", "Volume Restriction"):
        v = res["per_category"][c]
        vv = v5[name]["per_category"][c]
        b = base[name]["per_category"][c]
        print(f"  {c}: v5.1 tp{v['tp']} fp{v['fp']} fn{v['fn']} "
              f"P {v['precision']:.3f} R {v['recall']:.3f} F1 {v['f1']:.3f} | "
              f"v5 tp{vv['tp']} fp{vv['fp']} fn{vv['fn']} "
              f"P {vv['precision']:.3f} R {vv['recall']:.3f} "
              f"F1 {vv['f1']:.3f} | "
              f"base tp{b['tp']} fp{b['fp']} fn{b['fn']} "
              f"P {b['precision']:.3f} R {b['recall']:.3f} F1 {b['f1']:.3f}")
    print(f"kappa overall v5.1 {kap['overall']:.4f} "
          f"(v5 {v5[name]['kappa']['overall']:.4f}, "
          f"base {base[name]['kappa']['overall']:.4f}), "
          f"mean {kap['mean_kappa']:.4f}")
    if res["verbatim_bad_list"]:
        print(f"verbatim bad: {len(res['verbatim_bad_list'])}")
    print()
    out[name] = {
        "n_contracts": len(idxs),
        "headline": res["headline"],
        "per_category": res["per_category"],
        "per_contract": res["per_contract"],
        "kappa": kap,
        "retrieval": ret,
        "fp_fn_examples": res["fp_fn_examples"],
        "verbatim_bad_list": res["verbatim_bad_list"],
    }

json.dump(out, open(os.path.join(V5, "score_v5.1.json"), "w"), indent=1)
print("wrote score_v5.1.json")
