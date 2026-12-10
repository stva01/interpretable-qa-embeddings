#!/usr/bin/env python3
"""Scorer for the CUAD 510 run (broad A wording + 20k chunks).

Usage:
  python3 score_510.py --validate   # reproduce score_v4.json from v4 answers
  python3 score_510.py              # score cuad-510/answers_510_*.json -> score_510.json

Rules (same as v4):
  - GT: category = qa['id'].split('__',1)[1]; GT YES iff not is_impossible AND
    at least one answer has non-empty text.
  - Macro-F1 = mean per-category F1 over categories with tp+fp+fn > 0.
  - Verbatim: YES quote counts if found in the contract text after collapsing
    whitespace to single spaces and curly quotes to straight quotes.
  - Retrieval: same 10 queries as v4 (text/fires read from score_v4.json);
    32 Y/N dims only; coverage-first ranking (coverage desc, cosine desc,
    contract index asc). Strict relevance = both fired categories in GT.
  - Random baselines: P@3 = K/N; MRR = E[1/R] for the first relevant doc in a
    random permutation, P(R=r) = C(N-r, K-1)/C(N, K).
  - nDCG@10: DCG@10 = sum rel_i/log2(i+1); IDCG@10 = same over the ideal
    ranking (all relevant first).
  - ONR(metric) = (metric - random) / (oracle - random) on the means.
  - Cohen's kappa per category and overall (pooled counts).
"""
import json, math, os, re, sys
from fractions import Fraction

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
DATA_PATH = "/tmp/CUAD_v1.json"
V4_SCORE = os.path.join(BASE, "cuad-v4/score_v4.json")
V4_ANS = os.path.join(BASE, "cuad-v4")
OUT_DIR = os.path.join(BASE, "cuad-510")

VALUE_CATS = [
    "Document Name", "Parties", "Agreement Date", "Effective Date",
    "Expiration Date", "Governing Law", "Notice Period To Terminate Renewal",
    "Renewal Term", "Warranty Duration",
]


def norm(s):
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2018", "'").replace("\u2019", "'")
    return re.sub(r"\s+", " ", s).strip()


def load_gt():
    data = json.load(open(DATA_PATH))["data"]
    gt = []
    for entry in data:
        cats = {}
        for qa in entry["paragraphs"][0]["qas"]:
            cat = qa["id"].split("__", 1)[1]
            yes = (not qa["is_impossible"]) and any(
                a.get("text", "").strip() for a in qa["answers"]
            )
            cats[cat] = yes
        gt.append(cats)
    return data, gt


def load_answers(directory, prefix, n):
    out = []
    for i in range(n):
        with open(os.path.join(directory, f"{prefix}_{i}.json")) as f:
            out.append(json.load(f))
    return out


def f1(tp, fp, fn):
    if tp == 0:
        return 0.0
    p = tp / (tp + fp)
    r = tp / (tp + fn)
    return 2 * p * r / (p + r)


def kappa(tp, fp, fn, tn, n):
    if n == 0:
        return None
    po = (tp + tn) / n
    pe = ((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / (n * n)
    if pe == 1.0:
        return None
    return (po - pe) / (1 - pe)


def score_answers(data, gt, answers, questions):
    cats = [q["category"] for q in questions["questions"]]
    yn_cats = [c for c in cats if c not in VALUE_CATS]
    TP = FP = FN = TN = 0
    per_cat = {c: {"tp": 0, "fp": 0, "fn": 0, "tn": 0} for c in cats}
    per_contract = {}
    verb_total = verb_ok = 0
    verb_bad = []
    fp_fn = {c: {"fp": [], "fn": []} for c in cats}
    pred_vectors = []  # 32-dim yes/no per contract, in yn_cats order
    gt_vectors = []
    for i, ans in enumerate(answers):
        assert ans["contract_index"] == i, f"contract_index mismatch {i}"
        assert ans["title"] == data[i]["title"], f"title mismatch {i}"
        assert [a["category"] for a in ans["answers"]] == cats, f"order mismatch {i}"
        text_norm = norm(data[i]["paragraphs"][0]["context"])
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
                ev = norm(a.get("evidence", ""))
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
        f = f1(d["tp"], d["fp"], d["fn"])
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
        "f1": f1(TP, FP, FN),
        "macro_f1": sum(f1s) / len(f1s) if f1s else 0.0,
        "macro_f1_n_categories": len(f1s),
        "verbatim": f"{verb_ok}/{verb_total}",
        "verbatim_rate": verb_ok / verb_total if verb_total else 1.0,
        "verbatim_bad": len(verb_bad),
        "all_no_baseline": sum(1 for i in range(len(gt)) for c in cats
                               if not gt[i][c]) / n,
    }
    return {
        "headline": headline, "per_category": per_cat_out,
        "per_contract": per_contract, "fp_fn_examples": fp_fn,
        "verbatim_bad_list": verb_bad,
        "pred_vectors": pred_vectors, "gt_vectors": gt_vectors,
        "yn_cats": yn_cats, "cats": cats,
    }


def rank(vecs, qvec, n_docs):
    """Coverage-first ranking. Returns list of contract indices, best first."""
    scored = []
    qn = math.sqrt(sum(v * v for v in qvec))
    for i, v in enumerate(vecs):
        dot = sum(a * b for a, b in zip(qvec, v))
        cov = dot / sum(qvec) if sum(qvec) else 0.0
        vn = math.sqrt(sum(x * x for x in v))
        cos = dot / (qn * vn) if qn and vn else 0.0
        scored.append((-cov, -cos, i))
    scored.sort()
    return [i for _, _, i in scored]


def random_mrr(n_docs, k_rel):
    """E[1/R] for first relevant doc in a random permutation."""
    if k_rel == 0:
        return 0.0
    total = 0.0
    comb_nk = math.comb(n_docs, k_rel)
    for r in range(1, n_docs - k_rel + 2):
        total += (1.0 / r) * math.comb(n_docs - r, k_rel - 1) / comb_nk
    return total


def retrieval(res, gt, queries, n_docs):
    yn = res["yn_cats"]
    q_idx = {c: j for j, c in enumerate(yn)}
    out_queries = {}
    p3s, mrrs, ndcgs = [], [], []
    or_p3s, or_mrrs, or_ndcgs = [], [], []
    ra_p3s, ra_mrrs = [], []
    for qid, q in queries.items():
        fires = q["fires"]
        qvec = [0] * len(yn)
        for c in fires:
            qvec[q_idx[c]] = 1
        strict = [i for i in range(n_docs)
                  if all(gt[i][c] for c in fires)]
        k = len(strict)
        strict_set = set(strict)
        pred_rank = rank(res["pred_vectors"], qvec, n_docs)
        or_rank = rank(res["gt_vectors"], qvec, n_docs)

        def metrics(ranking):
            top3 = ranking[:3]
            p3 = sum(1 for i in top3 if i in strict_set) / 3
            mrr = 0.0
            for r, i in enumerate(ranking, 1):
                if i in strict_set:
                    mrr = 1.0 / r
                    break
            top10 = ranking[:10]
            dcg = sum((1.0 if i in strict_set else 0.0) / math.log2(r + 1)
                      for r, i in enumerate(top10, 1))
            ideal_n = min(10, k)
            idcg = sum(1.0 / math.log2(r + 1) for r in range(1, ideal_n + 1))
            ndcg = dcg / idcg if idcg else 0.0
            return top3, p3, mrr, ndcg

        top3, p3, mrr, ndcg = metrics(pred_rank)
        _, or_p3, or_mrr, or_ndcg = metrics(or_rank)
        ra_p3 = k / n_docs if n_docs else 0.0
        ra_mrr = random_mrr(n_docs, k)
        p3s.append(p3); mrrs.append(mrr); ndcgs.append(ndcg)
        or_p3s.append(or_p3); or_mrrs.append(or_mrr); or_ndcgs.append(or_ndcg)
        ra_p3s.append(ra_p3); ra_mrrs.append(ra_mrr)
        out_queries[qid] = {
            "text": q["text"], "fires": fires,
            "strict_gt": strict, "n_strict": k,
            "random": {"P@3": ra_p3, "MRR": ra_mrr},
            "pred": {"top3": top3, "P@3": p3, "MRR": mrr, "nDCG@10": ndcg},
            "oracle": {"top3": or_rank[:3], "P@3": or_p3, "MRR": or_mrr,
                       "nDCG@10": or_ndcg},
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


def kappa_table(res, n_docs):
    h = res["headline"]
    overall = kappa(h["TP"], h["FP"], h["FN"], h["TN"],
                    h["TP"] + h["FP"] + h["FN"] + h["TN"])
    per_cat = {}
    kappas, kappas_yn = [], []
    for c, d in res["per_category"].items():
        n = d["tp"] + d["fp"] + d["fn"] + d["tn"]
        k = kappa(d["tp"], d["fp"], d["fn"], d["tn"], n)
        per_cat[c] = {"tp": d["tp"], "fp": d["fp"], "fn": d["fn"],
                      "tn": d["tn"], "gt_pos": d["tp"] + d["fn"],
                      "f1": d["f1"], "kappa": k}
        if k is not None:
            kappas.append(k)
            if c in res["yn_cats"]:
                kappas_yn.append(k)
    return {
        "overall": overall,
        "mean_kappa": sum(kappas) / len(kappas) if kappas else None,
        "mean_kappa_yn_dims": sum(kappas_yn) / len(kappas_yn) if kappas_yn else None,
        "n_defined": len(kappas),
        "per_category": per_cat,
    }


def length_buckets(res, data):
    buckets = {"<20k": [], "20-50k": [], "50-100k": [], ">100k": []}
    for i, pc in res["per_contract"].items():
        c = pc["chars"]
        b = "<20k" if c < 20000 else "20-50k" if c < 50000 else \
            "50-100k" if c < 100000 else ">100k"
        buckets[b].append(pc)
    out = {}
    for b, pcs in buckets.items():
        n = len(pcs)
        if n == 0:
            out[b] = {"n_contracts": 0}
            continue
        tp = sum(p["tp"] for p in pcs); fp = sum(p["fp"] for p in pcs)
        fn = sum(p["fn"] for p in pcs); tn = sum(p["tn"] for p in pcs)
        out[b] = {"n_contracts": n, "TP": tp, "FP": fp, "FN": fn, "TN": tn,
                  "accuracy": (tp + tn) / (41 * n),
                  "f1": f1(tp, fp, fn)}
    return out


def validate():
    data, gt = load_gt()
    v4 = json.load(open(V4_SCORE))
    questions = json.load(open(os.path.join(BASE, "cuad-v4/questions_v4.json")))
    answers = load_answers(V4_ANS, "answers_v4", 100)
    res = score_answers(data[:100], gt[:100], answers, questions)
    ok = True

    def check(name, got, want, tol=1e-9):
        nonlocal ok
        good = abs(got - want) <= tol if isinstance(want, float) else got == want
        if not good:
            ok = False
            print(f"  FAIL {name}: got {got!r} want {want!r}")
        return good

    print("validating headline...")
    for k, v in v4["headline"].items():
        check(f"headline.{k}", res["headline"][k], v,
              tol=5e-5 if isinstance(v, float) else 0)
    print("validating per-category (41 cells)...")
    for c, d in v4["per_category"].items():
        for k in ("tp", "fp", "fn", "tn"):
            check(f"{c}.{k}", res["per_category"][c][k], d[k])
        for k in ("precision", "recall", "f1"):
            check(f"{c}.{k}", res["per_category"][c][k], d[k], tol=5e-5)
    print("validating per-contract...")
    for i, d in v4["per_contract_v4"].items():
        for k in ("tp", "fp", "fn", "tn"):
            check(f"contract {i}.{k}", res["per_contract"][i][k], d[k])
        check(f"contract {i}.accuracy", res["per_contract"][i]["accuracy"],
              d["accuracy"], tol=5e-5)
    print("validating length buckets...")
    for b, d in v4["accuracy_by_length"].items():
        check(f"bucket {b}", res_buckets(res, data)[b]["accuracy"],
              d["accuracy"], tol=5e-5)
    print("validating retrieval...")
    queries = {qid: {"text": q["text"], "fires": q["fires"]}
               for qid, q in v4["retrieval"]["queries"].items()}
    ret = retrieval(res, gt[:100], queries, 100)
    for qid, q in v4["retrieval"]["queries"].items():
        rq = ret["queries"][qid]
        check(f"{qid}.strict_gt", rq["strict_gt"], q["strict_gt"])
        check(f"{qid}.random.P@3", rq["random"]["P@3"], q["random"]["P@3"], tol=5e-5)
        check(f"{qid}.random.MRR", rq["random"]["MRR"], q["random"]["MRR"], tol=5e-4)
        check(f"{qid}.pred.top3", rq["pred"]["top3"], q["v4"]["top3"])
        check(f"{qid}.pred.P@3", rq["pred"]["P@3"], q["v4"]["P@3"], tol=5e-5)
        check(f"{qid}.pred.MRR", rq["pred"]["MRR"], q["v4"]["MRR"], tol=5e-5)
        check(f"{qid}.oracle.top3", rq["oracle"]["top3"], q["oracle"]["top3"])
    check("means.pred.P@3", ret["means"]["pred"]["P@3"],
          v4["retrieval"]["means"]["v4_pred"]["P@3"], tol=5e-5)
    check("means.pred.MRR", ret["means"]["pred"]["MRR"],
          v4["retrieval"]["means"]["v4_pred"]["MRR"], tol=5e-5)
    print("validating nDCG@10 vs metrics_extra (mean 0.7263)...")
    check("means.pred.nDCG@10", ret["means"]["pred"]["nDCG@10"], 0.7263, tol=5e-4)
    print("validating kappa vs metrics_extra (overall 0.8345)...")
    kap = kappa_table(res, 100)
    check("kappa.overall", kap["overall"], 0.8345, tol=5e-4)
    check("kappa.mean", kap["mean_kappa"], 0.6841, tol=5e-4)
    print("VALIDATION", "PASSED" if ok else "FAILED")
    return ok


def res_buckets(res, data):
    return length_buckets(res, data)


def main():
    if "--validate" in sys.argv:
        sys.exit(0 if validate() else 1)
    data, gt = load_gt()
    questions = json.load(open(os.path.join(BASE,
        "cuad-factorial/questions_broadA_20k.json")))
    answers = load_answers(OUT_DIR, "answers_510", 510)
    res = score_answers(data, gt, answers, questions)
    v4 = json.load(open(V4_SCORE))
    queries = {qid: {"text": q["text"], "fires": q["fires"]}
               for qid, q in v4["retrieval"]["queries"].items()}
    ret = retrieval(res, gt, queries, 510)
    kap = kappa_table(res, 510)
    buckets = length_buckets(res, data)
    score = {
        "meta": {
            "run": "510",
            "contracts": "all 510 (indices 0-509)",
            "pairs": 510 * 41,
            "questions": "questions_510.json: copy of questions_broadA_20k.json "
                         "(broad A Post-Termination wording + v4 CRE wording + "
                         "v4 everything else). Full fresh answer of every "
                         "contract, all 41 questions.",
            "chunking": "deterministic pre-split ~20k chars at paragraph "
                        "boundaries (chunks_510/ + chunks_510_manifest.json, "
                        "1631 chunks); contracts 0-99 byte-identical to the "
                        "stability run's chunks; workers answered ONLY from "
                        "chunk files, OR-aggregated per contract.",
            "gt_rule": "category from qa id suffix; GT yes iff not "
                       "is_impossible AND >=1 answer with non-empty text",
            "macro_f1_def": "mean per-category F1 over categories with "
                            "tp+fp+fn>0",
            "verbatim_def": "YES quote counts if found in contract text "
                           "after whitespace/curly-quote normalisation",
            "retrieval": "same 10 queries as v4; 32 Y/N dims only; "
                         "coverage-first ranking (coverage desc, cosine desc, "
                         "contract index asc)",
            "scorer_validation": "this scorer reproduces score_v4.json "
                                 "exactly (headline, all 41 per-category "
                                 "cells, all 100 per-contract cells, length "
                                 "buckets, all 10 retrieval queries) before "
                                 "scoring the 510",
        },
        "headline": res["headline"],
        "per_category": res["per_category"],
        "per_contract_510": res["per_contract"],
        "accuracy_by_length": buckets,
        "retrieval": ret,
        "kappa": kap,
        "fp_fn_examples": res["fp_fn_examples"],
        "verbatim_bad_list": res["verbatim_bad_list"],
        "worst_contracts": sorted(
            ((i, d["accuracy"]) for i, d in res["per_contract"].items()),
            key=lambda x: x[1])[:15],
        "best_contracts": sorted(
            ((i, d["accuracy"]) for i, d in res["per_contract"].items()),
            key=lambda x: -x[1])[:15],
    }
    with open(os.path.join(OUT_DIR, "score_510.json"), "w") as f:
        json.dump(score, f, indent=1)
    h = res["headline"]
    print(f"510 headline: TP {h['TP']} FP {h['FP']} FN {h['FN']} TN {h['TN']}")
    print(f"accuracy {h['accuracy']:.4f} precision {h['precision']:.4f} "
          f"recall {h['recall']:.4f} F1 {h['f1']:.4f} macro-F1 "
          f"{h['macro_f1']:.4f} verbatim {h['verbatim']}")
    print(f"retrieval P@3 {ret['means']['pred']['P@3']:.4f} MRR "
          f"{ret['means']['pred']['MRR']:.4f} nDCG@10 "
          f"{ret['means']['pred']['nDCG@10']:.4f}")
    print(f"kappa overall {kap['overall']:.4f} mean {kap['mean_kappa']:.4f}")
    print(f"ONR MRR {ret['means']['ONR']['MRR']:.4f} "
          f"P@3 {ret['means']['ONR']['P@3']:.4f}")


if __name__ == "__main__":
    main()
