#!/usr/bin/env python3
"""Assemble the final score_v5.json from the per-step score files.

Combines: score_v5_dev.json (dev), score_v5_test.json (test + 410),
score_v5_weighted.json (precision-weighted retrieval), and (when present)
e5_bm25_baseline.json (E5/BM25/QA+BM25). The per-category / per-contract
detail lives in the step files; this file carries the headlines, the
rewritten-category tables, retrieval weighted vs unweighted, the oracle
check, and the E5/BM25 baselines.

Usage: python3 assemble_score_v5.py
Writes score_v5.json. Safe to re-run after the E5 job finishes.
"""
import json
import os

V5 = os.path.dirname(os.path.abspath(__file__))
FOUR = ("Post-Termination Services", "Price Restrictions",
        "Minimum Commitment", "Volume Restriction")


def sub(score, name):
    # score_v5_dev.json is flat; score_v5_test.json nests test/410.
    return score[name] if name in score else score


def headline_of(score, name):
    h = sub(score, name)["headline"]
    blk = sub(score, name)
    n = blk.get("n_contracts") or blk["meta"]["n_contracts"]
    return {"n_contracts": n, "TP": h["TP"],
            "FP": h["FP"], "FN": h["FN"], "TN": h["TN"],
            "accuracy": h["accuracy"], "precision": h["precision"],
            "recall": h["recall"], "f1": h["f1"], "macro_f1": h["macro_f1"],
            "verbatim": h["verbatim"], "verbatim_rate": h["verbatim_rate"],
            "kappa_overall": sub(score, name)["kappa"]["overall"],
            "kappa_mean": sub(score, name)["kappa"]["mean_kappa"]}


def four_cats(score, name):
    return {c: sub(score, name)["per_category"][c] for c in FOUR}


def retrieval_of(score, name):
    r = sub(score, name)["retrieval"]["means"]
    return {"pred": r["pred"], "oracle": r["oracle"],
            "random": r["random"], "ONR": r["ONR"]}


def main():
    dev = json.load(open(os.path.join(V5, "score_v5_dev.json")))
    tst = json.load(open(os.path.join(V5, "score_v5_test.json")))
    wtd = json.load(open(os.path.join(V5, "score_v5_weighted.json")))
    base = json.load(open(os.path.join(V5, "baseline_410_dev_test.json")))
    e5_path = os.path.join(V5, "e5_bm25_baseline.json")
    e5 = json.load(open(e5_path)) if os.path.exists(e5_path) else None

    out = {"meta": {
        "run": "v5 fix plan (rewritten wording for PT/Price/MinCommit/Volume; "
               "37 categories carried from 510 answers). Split: contracts "
               "100-509, seed 20261204, dev 140 / test 270.",
        "scorer": "score_v5.py subset scorer (validated by reproducing "
                  "score_510.json exactly)",
        "baseline": "broad-A (510) answers re-scored on the same subsets",
        "e5_bm25_present": e5 is not None,
    }}
    for name, score in (("dev", dev), ("test", tst), ("410", tst)):
        b = base[name]
        out[name] = {
            "v5_headline": headline_of(score, name),
            "baseline_headline": {k: b["headline"][k] for k in
                                  ("TP", "FP", "FN", "TN", "accuracy",
                                   "precision", "recall", "f1", "macro_f1",
                                   "verbatim", "verbatim_rate")} | {
                "kappa_overall": b["kappa"]["overall"],
                "kappa_mean": b["kappa"]["mean_kappa"]},
            "v5_four_categories": four_cats(score, name),
            "baseline_four_categories": {c: b["per_category"][c] for c in FOUR},
            "v5_retrieval_unweighted": retrieval_of(score, name),
            "baseline_retrieval_unweighted": {
                "pred": b["retrieval"]["means"]["pred"],
                "oracle": b["retrieval"]["means"]["oracle"],
                "random": b["retrieval"]["means"]["random"],
                "ONR": b["retrieval"]["means"]["ONR"]},
        }
    # Weighted retrieval (Step 5) + oracle-with-weights check.
    out["retrieval_weighted"] = {}
    for name in ("test", "410"):
        w = wtd[name]["weighted"]["means"]
        u = wtd[name]["unweighted"]["means"]
        out["retrieval_weighted"][name] = {
            "weights": "per-category precision on DEV ONLY (v5 dev answers)",
            "weighted": {"pred": w["pred"], "oracle": w["oracle"],
                         "random": w["random"], "ONR": w["ONR"]},
            "unweighted": {"pred": u["pred"], "oracle": u["oracle"],
                           "random": u["random"], "ONR": u["ONR"]},
            "oracle_with_weights_still_1.000":
                w["oracle"]["P@3"] == 1.0 and w["oracle"]["MRR"] == 1.0,
        }
    # E5 / BM25 (Step 6).
    if e5 is not None:
        out["e5_bm25"] = {}
        for name in ("410", "test"):
            block = {}
            for method in ("E5", "BM25", "QA+BM25_RRF"):
                block[method] = e5[name][method]["means"]
            block["QA_coverage"] = e5[name]["QA_coverage"]["means"]
            out["e5_bm25"][name] = block
        out["e5_bm25"]["method"] = e5["meta"]["method"]
    with open(os.path.join(V5, "score_v5.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("wrote score_v5.json (e5_bm25 present:", e5 is not None, ")")


if __name__ == "__main__":
    main()
