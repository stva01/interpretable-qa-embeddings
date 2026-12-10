#!/usr/bin/env python3
"""Scorer for the v5 fix plan (dev/test split on contracts 100-509).

Reuses the validated functions of cuad-510/score_510.py (f1, kappa, norm,
load_gt, rank, random_mrr) and adds subset-aware scoring:
  - score_subset: headline / per-category / per-contract / verbatim for an
    explicit list of contract indices (not 0..n-1).
  - retrieval_subset: the same 10 queries on an explicit corpus (subset);
    strict relevance recomputed inside the subset; random baselines recomputed
    for the subset size.
  - retrieval_weighted: same, with per-category precision weights
    (primary = precision-weighted coverage, secondary = precision-weighted
    cosine, tertiary = contract index). Weights must come from DEV only.

Usage:
  python3 score_v5.py --validate   # reproduce score_510.json headline from
                                   # the 510 answers (all 510 contracts)
  python3 score_v5.py --baseline   # broad-A baseline on 410 / dev / test
                                   # -> baseline_410_dev_test.json
"""
import json
import math
import os
import sys

sys.path.insert(0, "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-510")
import score_510 as s510

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
V5 = os.path.join(BASE, "cuad-v5")
V4_SCORE = os.path.join(BASE, "cuad-v4/score_v4.json")
S510_SCORE = os.path.join(BASE, "cuad-510/score_510.json")
QUESTIONS_510 = os.path.join(BASE, "cuad-510/questions_510.json")

VALUE_CATS = s510.VALUE_CATS


def load_answers_for(indices, directory, prefix):
    out = {}
    for i in indices:
        with open(os.path.join(directory, f"{prefix}_{i}.json")) as f:
            out[i] = json.load(f)
    return out


def score_subset(data, gt, indices, answers_by_idx, questions):
    """Score an explicit subset of contracts. answers_by_idx: idx -> answer file."""
    cats = [q["category"] for q in questions["questions"]]
    yn_cats = [c for c in cats if c not in VALUE_CATS]
    TP = FP = FN = TN = 0
    per_cat = {c: {"tp": 0, "fp": 0, "fn": 0, "tn": 0} for c in cats}
    per_contract = {}
    verb_total = verb_ok = 0
    verb_bad = []
    fp_fn = {c: {"fp": [], "fn": []} for c in cats}
    pred_vectors, gt_vectors = [], []
    for i in indices:
        ans = answers_by_idx[i]
        assert ans["contract_index"] == i, f"contract_index mismatch {i}"
        assert ans["title"] == data[i]["title"], f"title mismatch {i}"
        assert [a["category"] for a in ans["answers"]] == cats, f"order mismatch {i}"
        text_norm = s510.norm(data[i]["paragraphs"][0]["context"])
        tp = fp = fn = tn = 0
        pv, gv = [], []
        for a in ans["answers"]:
            c = a["category"]
            pred = a["answer"] == "yes"
            truth = gt[i][c]
            if pred and truth:
                tp += 1; per_cat[c]["tp"] += 1
            elif pred and not truth:
                fp += 1; per_cat[c]["fp"] += 1
                fp_fn[c]["fp"].append({"contract": i, "evidence": a.get("evidence", "")})
            elif not pred and truth:
                fn += 1; per_cat[c]["fn"] += 1
                fp_fn[c]["fn"].append({"contract": i})
            else:
                tn += 1; per_cat[c]["tn"] += 1
            if pred:
                verb_total += 1
                ev = s510.norm(a.get("evidence", ""))
                if ev and ev in text_norm:
                    verb_ok += 1
                else:
                    verb_bad.append({"contract": i, "category": c,
                                     "evidence": a.get("evidence", "")})
            if c in yn_cats:
                pv.append(1 if pred else 0)
                gv.append(1 if truth else 0)
        per_contract[str(i)] = {
            "tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "accuracy": (tp + tn) / 41,
            "chars": len(data[i]["paragraphs"][0]["context"]),
            "title": data[i]["title"],
        }
        TP += tp; FP += fp; FN += fn; TN += tn
        pred_vectors.append(pv)
        gt_vectors.append(gv)
    n = TP + FP + FN + TN
    acc = (TP + TN) / n
    prec = TP / (TP + FP) if TP + FP else 0.0
    rec = TP / (TP + FN) if TP + FN else 0.0
    f1s = []
    per_cat_out = {}
    for c in cats:
        d = per_cat[c]
        f = s510.f1(d["tp"], d["fp"], d["fn"])
        if d["tp"] + d["fp"] + d["fn"] > 0:
            f1s.append(f)
        per_cat_out[c] = {
            "tp": d["tp"], "fp": d["fp"], "fn": d["fn"], "tn": d["tn"],
            "precision": (d["tp"] / (d["tp"] + d["fp"])) if d["tp"] + d["fp"] else 0.0,
            "recall": (d["tp"] / (d["tp"] + d["fn"])) if d["tp"] + d["fn"] else 0.0,
            "f1": f,
        }
    headline = {
        "TP": TP, "FP": FP, "FN": FN, "TN": TN,
        "accuracy": acc, "precision": prec, "recall": rec,
        "f1": s510.f1(TP, FP, FN),
        "macro_f1": sum(f1s) / len(f1s) if f1s else 0.0,
        "macro_f1_n_categories": len(f1s),
        "verbatim": f"{verb_ok}/{verb_total}",
        "verbatim_rate": verb_ok / verb_total if verb_total else 1.0,
        "verbatim_bad": len(verb_bad),
        "all_no_baseline": sum(1 for i in indices for c in cats
                               if not gt[i][c]) / n,
    }
    return {
        "headline": headline, "per_category": per_cat_out,
        "per_contract": per_contract, "fp_fn_examples": fp_fn,
        "verbatim_bad_list": verb_bad,
        "pred_vectors": pred_vectors, "gt_vectors": gt_vectors,
        "yn_cats": yn_cats, "cats": cats,
    }


def rank_weighted(vecs, qvec, weights, n_docs):
    """Precision-weighted coverage-first ranking.
    weights: list aligned with the vector dims (0 for non-fired dims is fine).
    Primary = weighted coverage, secondary = weighted cosine, tertiary = index.
    Returns positions (0..n_docs-1), best first."""
    qn = math.sqrt(sum(w * v * v for w, v in zip(weights, qvec)))
    qw = sum(w * v for w, v in zip(weights, qvec))
    scored = []
    for i, v in enumerate(vecs):
        dot_w = sum(w * a * b for w, a, b in zip(weights, qvec, v))
        cov = dot_w / qw if qw else 0.0
        vn = math.sqrt(sum(w * x * x for w, x in zip(weights, v)))
        cos = dot_w / (qn * vn) if qn and vn else 0.0
        scored.append((-cov, -cos, i))
    scored.sort()
    return [i for _, _, i in scored]


def retrieval_subset(res, gt, indices, queries, weights=None):
    """Retrieval on an explicit corpus. indices: contract indices in corpus
    order (aligned with res['pred_vectors']/res['gt_vectors']).
    weights: optional list aligned with res['yn_cats'] (precision weights);
    None = unweighted coverage-first (score_510 behaviour)."""
    yn = res["yn_cats"]
    q_idx = {c: j for j, c in enumerate(yn)}
    n_docs = len(indices)
    w = weights if weights is not None else [1.0] * len(yn)
    out_queries = {}
    p3s, mrrs, ndcgs = [], [], []
    or_p3s, or_mrrs, or_ndcgs = [], [], []
    ra_p3s, ra_mrrs = [], []
    for qid, q in queries.items():
        fires = q["fires"]
        qvec = [0] * len(yn)
        for c in fires:
            qvec[q_idx[c]] = 1
        strict_pos = [p for p, i in enumerate(indices)
                      if all(gt[i][c] for c in fires)]
        k = len(strict_pos)
        strict_set = set(strict_pos)
        if weights is None:
            pred_rank = s510.rank(res["pred_vectors"], qvec, n_docs)
            or_rank = s510.rank(res["gt_vectors"], qvec, n_docs)
        else:
            pred_rank = rank_weighted(res["pred_vectors"], qvec, w, n_docs)
            or_rank = rank_weighted(res["gt_vectors"], qvec, w, n_docs)

        def metrics(ranking):
            top3 = ranking[:3]
            p3 = sum(1 for p in top3 if p in strict_set) / 3
            mrr = 0.0
            for r, p in enumerate(ranking, 1):
                if p in strict_set:
                    mrr = 1.0 / r
                    break
            top10 = ranking[:10]
            dcg = sum((1.0 if p in strict_set else 0.0) / math.log2(r + 1)
                      for r, p in enumerate(top10, 1))
            ideal_n = min(10, k)
            idcg = sum(1.0 / math.log2(r + 1) for r in range(1, ideal_n + 1))
            ndcg = dcg / idcg if idcg else 0.0
            return top3, p3, mrr, ndcg

        top3, p3, mrr, ndcg = metrics(pred_rank)
        _, or_p3, or_mrr, or_ndcg = metrics(or_rank)
        ra_p3 = k / n_docs if n_docs else 0.0
        ra_mrr = s510.random_mrr(n_docs, k)
        p3s.append(p3); mrrs.append(mrr); ndcgs.append(ndcg)
        or_p3s.append(or_p3); or_mrrs.append(or_mrr); or_ndcgs.append(or_ndcg)
        ra_p3s.append(ra_p3); ra_mrrs.append(ra_mrr)
        out_queries[qid] = {
            "text": q["text"], "fires": fires,
            "strict_gt": [indices[p] for p in strict_pos], "n_strict": k,
            "random": {"P@3": ra_p3, "MRR": ra_mrr},
            "pred": {"top3": [indices[p] for p in top3], "P@3": p3, "MRR": mrr,
                     "nDCG@10": ndcg},
            "oracle": {"top3": [indices[p] for p in or_rank[:3]], "P@3": or_p3,
                       "MRR": or_mrr, "nDCG@10": or_ndcg},
        }
    mean = lambda xs: sum(xs) / len(xs) if xs else 0.0
    m_p3, m_mrr, m_ndcg = mean(p3s), mean(mrrs), mean(ndcgs)
    o_p3, o_mrr = mean(or_p3s), mean(or_mrrs)
    r_p3, r_mrr = mean(ra_p3s), mean(ra_mrrs)
    onr = lambda m, r, o: (m - r) / (o - r) if o != r else None
    return {
        "queries": out_queries,
        "means": {
            "pred": {"P@3": m_p3, "MRR": m_mrr, "nDCG@10": m_ndcg},
            "oracle": {"P@3": o_p3, "MRR": o_mrr},
            "random": {"P@3": r_p3, "MRR": r_mrr},
            "ONR": {"MRR": onr(m_mrr, r_mrr, o_mrr),
                    "P@3": onr(m_p3, r_p3, o_p3)},
        },
    }


def kappa_for(res):
    h = res["headline"]
    overall = s510.kappa(h["TP"], h["FP"], h["FN"], h["TN"],
                         h["TP"] + h["FP"] + h["FN"] + h["TN"])
    kappas = []
    for c, d in res["per_category"].items():
        n = d["tp"] + d["fp"] + d["fn"] + d["tn"]
        k = s510.kappa(d["tp"], d["fp"], d["fn"], d["tn"], n)
        if k is not None:
            kappas.append(k)
    return {"overall": overall,
            "mean_kappa": sum(kappas) / len(kappas) if kappas else None,
            "n_defined": len(kappas)}


def load_queries():
    v4 = json.load(open(V4_SCORE))
    return {qid: {"text": q["text"], "fires": q["fires"]}
            for qid, q in v4["retrieval"]["queries"].items()}


def validate():
    data, gt = load_gt_all()
    want = json.load(open(S510_SCORE))
    questions = json.load(open(QUESTIONS_510))
    answers = load_answers_for(list(range(510)), os.path.join(BASE, "cuad-510"),
                               "answers_510")
    res = score_subset(data, gt, list(range(510)), answers, questions)
    ok = True

    def check(name, got, want_v, tol=1e-9):
        nonlocal ok
        good = abs(got - want_v) <= tol if isinstance(want_v, float) else got == want_v
        if not good:
            ok = False
            print(f"  FAIL {name}: got {got!r} want {want_v!r}")
        return good

    print("validating headline vs score_510.json...")
    for k, v in want["headline"].items():
        check(f"headline.{k}", res["headline"][k], v,
              tol=5e-5 if isinstance(v, float) else 0)
    print("validating per-category (41 cells)...")
    for c, d in want["per_category"].items():
        for k in ("tp", "fp", "fn", "tn"):
            check(f"{c}.{k}", res["per_category"][c][k], d[k])
        for k in ("precision", "recall", "f1"):
            check(f"{c}.{k}", res["per_category"][c][k], d[k], tol=5e-5)
    print("validating retrieval means vs score_510.json...")
    queries = load_queries()
    ret = retrieval_subset(res, gt, list(range(510)), queries)
    for k in ("P@3", "MRR", "nDCG@10"):
        check(f"retrieval.pred.{k}", ret["means"]["pred"][k],
              want["retrieval"]["means"]["pred"][k], tol=5e-5)
    check("retrieval.ONR.MRR", ret["means"]["ONR"]["MRR"],
          want["retrieval"]["means"]["ONR"]["MRR"], tol=5e-5)
    check("retrieval.ONR.P@3", ret["means"]["ONR"]["P@3"],
          want["retrieval"]["means"]["ONR"]["P@3"], tol=5e-5)
    print("VALIDATION", "PASSED" if ok else "FAILED")
    return ok


def load_gt_all():
    return s510.load_gt()


def baseline():
    data, gt = load_gt_all()
    split = json.load(open(os.path.join(V5, "split_v5.json")))
    dev, test = split["dev"], split["test"]
    idx410 = sorted(dev + test)
    questions = json.load(open(QUESTIONS_510))
    answers = load_answers_for(idx410, os.path.join(BASE, "cuad-510"), "answers_510")
    queries = load_queries()
    out = {
        "meta": {
            "run": "broad-A baseline on held-out contracts (re-scored from "
                   "score_510 answers, zero new calls)",
            "contracts_410": "100-509 (410 contracts; 0-99 excluded as "
                             "contaminated)",
            "split": "split_v5.json (seed 20261204, stratified by length)",
            "scorer": "score_v5.py subset scorer, validated by reproducing "
                      "score_510.json headline + per-category + retrieval "
                      "means exactly",
        }
    }
    for name, idxs in (("410", idx410), ("dev", dev), ("test", test)):
        res = score_subset(data, gt, idxs, answers, questions)
        ret = retrieval_subset(res, gt, idxs, queries)
        kap = kappa_for(res)
        out[name] = {
            "n_contracts": len(idxs),
            "headline": res["headline"],
            "per_category": res["per_category"],
            "kappa": kap,
            "retrieval": ret,
        }
        h = res["headline"]
        print(f"baseline {name} (n={len(idxs)}): acc {h['accuracy']:.4f} "
              f"P {h['precision']:.4f} R {h['recall']:.4f} F1 {h['f1']:.4f} "
              f"macro-F1 {h['macro_f1']:.4f} verbatim {h['verbatim']}")
        print(f"  retrieval P@3 {ret['means']['pred']['P@3']:.4f} MRR "
              f"{ret['means']['pred']['MRR']:.4f} nDCG@10 "
              f"{ret['means']['pred']['nDCG@10']:.4f} ONR MRR "
              f"{ret['means']['ONR']['MRR']:.4f} P@3 {ret['means']['ONR']['P@3']:.4f} "
              f"(oracle P@3 {ret['means']['oracle']['P@3']:.4f})")
    with open(os.path.join(V5, "baseline_410_dev_test.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("wrote baseline_410_dev_test.json")


if __name__ == "__main__":
    if "--validate" in sys.argv:
        sys.exit(0 if validate() else 1)
    if "--baseline" in sys.argv:
        baseline()
    else:
        print("usage: score_v5.py [--validate | --baseline]")
