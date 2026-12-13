#!/usr/bin/env python3
"""CUAD audit worker B: items 1,2,3,7. Zero model calls; nothing tuned on test.

Item1 broad-A vs v5 vs v5.1 retrieval, same 270 test (+410 context), 10 queries,
      strict relevance (both fired cats in GT), coverage-first ranking.
Item2 ranking ablation coverage/cosine/Jaccard, predicted v5.1 + oracle GT,
      corpora 270 and 410, with tie-bucket stats.
Item3 bootstrap 95% CIs (10,000 resamples, seed 20261213): binary-32 micro-F1
      (v5.1 on 270; broad-A on 510; extras labelled), paired PT F1 delta
      broad-A->v5.1 on 270, query-bootstrap of retrieval means (v5.1 270 primary).
Item7 E5 (existing doc/query vecs, mean-pooled) + BM25 (rerun, pure numpy) +
      QA versions (alone and RRF with BM25) on 270 (+410 context).

Ranking rules (deterministic; final tie-break always contract index ascending):
  coverage: (-coverage, -cosine, contract_index)   [original rule]
  cosine:   (-cosine, -coverage, contract_index)
  jaccard:  (-jaccard, -coverage, -cosine, contract_index)
where coverage = (#fired dims predicted yes)/2, cosine over the 32-dim binary
vectors vs the 2-hot query, jaccard = |pred_yes & fired| / |pred_yes | fired|.

GT: category present iff not is_impossible and >=1 answer with non-empty text.
Binary dims: 41 cats minus the 9 value cats (see VALUE_CATS).
"""
import json, math, os, re
from collections import Counter
import numpy as np

BASE = os.path.expanduser("~/workspace/goals/niche-q2-q3-paper-hunt/files")
OUT = os.path.join(BASE, "cuad-audit-2026-12-13")
SEED = 20261213
N_BOOT = 10000
VALUE_CATS = ["Document Name", "Parties", "Agreement Date", "Effective Date",
              "Expiration Date", "Governing Law",
              "Notice Period To Terminate Renewal", "Renewal Term",
              "Warranty Duration"]
TOKEN_RE = re.compile(r"[a-z0-9]+")
QORDER = [f"Q{i}" for i in range(1, 11)]


def load_json(p):
    with open(p) as f:
        return json.load(f)


# ---------------------------------------------------------------- data load
data = load_json(os.path.join(BASE, "cuad-v5/CUAD_v1.json"))["data"]
gt = []
for entry in data:
    cats = {}
    for qa in entry["paragraphs"][0]["qas"]:
        cat = qa["id"].split("__", 1)[1]
        cats[cat] = (not qa["is_impossible"]) and any(
            a.get("text", "").strip() for a in qa["answers"])
    gt.append(cats)

questions = load_json(os.path.join(BASE, "cuad-510/questions_510.json"))
CATS = [q["category"] for q in questions["questions"]]
YN = [c for c in CATS if c not in VALUE_CATS]
assert len(CATS) == 41 and len(YN) == 32, (len(CATS), len(YN))

split = load_json(os.path.join(BASE, "cuad-v5/split_v5.json"))
DEV, TEST = split["dev"], split["test"]
IDX410 = sorted(DEV + TEST)
assert len(DEV) == 140 and len(TEST) == 270 and IDX410 == list(range(100, 510))

# queries from score_v5.1.json (same 10 as v4/510/e5 baseline)
_s51 = load_json(os.path.join(BASE, "cuad-v5/score_v5.1.json"))
QUERIES = {qid: {"text": q["text"], "fires": q["fires"]}
           for qid, q in _s51["test"]["retrieval"]["queries"].items()}
assert sorted(QUERIES, key=lambda s: int(s[1:])) == QORDER


def load_pred(version, indices):
    """version in broadA|v5|v5.1 -> {idx: {cat: bool}}"""
    out = {}
    for i in indices:
        if version == "broadA":
            p = os.path.join(BASE, f"cuad-510/answers_510_{i}.json")
        else:
            split_name = "dev" if i in set(DEV) else "test"
            p = os.path.join(BASE, f"cuad-v5/answers_{version}_{split_name}_{i}.json")
        a = load_json(p)
        assert a["contract_index"] == i
        assert [x["category"] for x in a["answers"]] == CATS, p
        out[i] = {x["category"]: x["answer"] == "yes" for x in a["answers"]}
    return out


PRED = {v: load_pred(v, list(range(510)) if v == "broadA" else IDX410)
        for v in ("broadA", "v5", "v5.1")}


def vec32(pred_dict, i):
    return np.array([1 if pred_dict[i][c] else 0 for c in YN], dtype=float)


def gt_vec32(i):
    return np.array([1 if gt[i][c] else 0 for c in YN], dtype=float)


# ---------------------------------------------------------------- retrieval
def doc_scores(vec, fires):
    """vec: 32-dim binary. Returns coverage, cosine, jaccard."""
    fired = [YN.index(c) for c in fires]
    dot = float(sum(vec[j] for j in fired))
    cov = dot / len(fires)
    vn = math.sqrt(float((vec ** 2).sum()))
    cos = dot / (math.sqrt(len(fires)) * vn) if vn else 0.0
    pred_yes = int(vec.sum())
    union = pred_yes + len(fires) - int(dot)
    jac = dot / union if union else 0.0
    return cov, cos, jac


RULE_KEYS = {
    "coverage": lambda cov, cos, jac, idx: (-cov, -cos, idx),
    "cosine": lambda cov, cos, jac, idx: (-cos, -cov, idx),
    "jaccard": lambda cov, cos, jac, idx: (-jac, -cov, -cos, idx),
}
PRIMARY = {"coverage": 0, "cosine": 1, "jaccard": 2}  # index into (cov,cos,jac)


def rank_docs(vecs_by_idx, indices, fires, rule="coverage"):
    scored = []
    for i in indices:
        cov, cos, jac = doc_scores(vecs_by_idx[i], fires)
        scored.append((RULE_KEYS[rule](cov, cos, jac, i), i, (cov, cos, jac)))
    scored.sort(key=lambda t: t[0])
    return [i for _, i, _ in scored], {i: s for _, i, s in scored}


def metrics(ranking, strict_set):
    top3 = ranking[:3]
    p3 = sum(1 for i in top3 if i in strict_set) / 3
    mrr = 0.0
    for r, i in enumerate(ranking, 1):
        if i in strict_set:
            mrr = 1.0 / r
            break
    dcg = sum((1.0 if i in strict_set else 0.0) / math.log2(r + 1)
              for r, i in enumerate(ranking[:10], 1))
    ideal = min(10, len(strict_set))
    idcg = sum(1.0 / math.log2(r + 1) for r in range(1, ideal + 1))
    return {"top3": top3, "top10": ranking[:10], "P@3": p3, "MRR": mrr,
            "nDCG@10": dcg / idcg if idcg else 0.0}


def retrieval(vecs_by_idx, indices, rule="coverage"):
    per_q = {}
    for qid in QORDER:
        q = QUERIES[qid]
        strict = [i for i in indices if all(gt[i][c] for c in q["fires"])]
        ranking, _ = rank_docs(vecs_by_idx, indices, q["fires"], rule)
        m = metrics(ranking, set(strict))
        per_q[qid] = {"text": q["text"], "fires": q["fires"],
                      "n_strict": len(strict), **m}
    means = {k: float(np.mean([per_q[q][k] for q in QORDER]))
             for k in ("P@3", "MRR", "nDCG@10")}
    return {"per_query": per_q, "means": means}


def vecs_for(version, indices):
    if version == "oracle":
        return {i: gt_vec32(i) for i in indices}
    return {i: vec32(PRED[version], i) for i in indices}


# ---------------------------------------------------------------- verify
verify = {}
for version, corpus, fname, split_key in [
        ("v5.1", TEST, "cuad-v5/score_v5.1.json", "test"),
        ("v5.1", IDX410, "cuad-v5/score_v5.1.json", "410"),
        ("v5", TEST, "cuad-v5/score_v5_test.json", "test"),
        ("v5", IDX410, "cuad-v5/score_v5_test.json", "410"),
        ("broadA", TEST, "cuad-v5/baseline_410_dev_test.json", "test"),
        ("broadA", IDX410, "cuad-v5/baseline_410_dev_test.json", "410")]:
    got = retrieval(vecs_for(version, corpus), corpus)["means"]
    want = load_json(os.path.join(BASE, fname))[split_key]["retrieval"]["means"]["pred"]
    ok = all(abs(got[k] - want[k]) < 1e-9 for k in got)
    verify[f"{version}_{len(corpus)}"] = {"got": got, "want": want, "match": ok}
    print(f"VERIFY {version} n={len(corpus)}: P@3 {got['P@3']:.4f} "
          f"MRR {got['MRR']:.4f} nDCG {got['nDCG@10']:.4f} match={ok}")
assert all(v["match"] for v in verify.values()), "retrieval reproduction FAILED"

META = {
    "date": "2026-12-13", "zero_model_calls": True,
    "nothing_tuned_on_test": True,
    "queries": {q: QUERIES[q] for q in QORDER},
    "strict_relevance": "both fired categories present in CUAD GT",
    "gt_rule": "present iff not is_impossible and >=1 non-empty answer",
    "binary_dims": YN, "value_cats_excluded": VALUE_CATS,
    "split": "split_v5.json dev140/test270 (contracts 100-509; 0-99 excluded)",
    "ranking_rules": {
        "coverage": "(-coverage, -cosine, contract_index asc) [original]",
        "cosine": "(-cosine, -coverage, contract_index asc)",
        "jaccard": "(-jaccard, -coverage, -cosine, contract_index asc)"},
    "verification": verify,
    "verification_note": ("Task brief cited 'v5.1 410 P@3 0.767/MRR 0.850'; "
                          "in the files those numbers are v5.1 on the 270 test "
                          "split (410: 0.700/0.817). Both reproduced exactly."),
}

# ---------------------------------------------------------------- item 1
item1 = {"meta": META, "corpora": {}}
for cname, corpus in (("test270", TEST), ("context410", IDX410)):
    item1["corpora"][cname] = {}
    for v in ("broadA", "v5", "v5.1"):
        item1["corpora"][cname][v] = retrieval(vecs_for(v, corpus), corpus)
    # per-query deltas broadA->v5.1 and v5->v5.1
    for pair in (("broadA", "v5.1"), ("v5", "v5.1"), ("broadA", "v5")):
        a, b = pair
        item1["corpora"][cname][f"delta_{a}_to_{b}"] = {
            q: {k: item1["corpora"][cname][b]["per_query"][q][k]
                - item1["corpora"][cname][a]["per_query"][q][k]
                for k in ("P@3", "MRR", "nDCG@10")} for q in QORDER}
        item1["corpora"][cname][f"delta_{a}_to_{b}"]["means"] = {
            k: item1["corpora"][cname][b]["means"][k]
            - item1["corpora"][cname][a]["means"][k]
            for k in ("P@3", "MRR", "nDCG@10")}
item1["post_termination_query"] = {
    "qid": "Q5", "fires": QUERIES["Q5"]["fires"],
    "note": "only query firing Post-Termination Services",
    **{c: {v: item1["corpora"][c][v]["per_query"]["Q5"]
           for v in ("broadA", "v5", "v5.1")} for c in item1["corpora"]}}
with open(os.path.join(OUT, "score_broadA_retrieval_270.json"), "w") as f:
    json.dump(item1, f, indent=1)
for c in ("test270", "context410"):
    for v in ("broadA", "v5", "v5.1"):
        m = item1["corpora"][c][v]["means"]
        q5 = item1["corpora"][c][v]["per_query"]["Q5"]
        print(f"ITEM1 {c} {v}: P@3 {m['P@3']:.4f} MRR {m['MRR']:.4f} "
              f"nDCG {m['nDCG@10']:.4f} | Q5 P@3 {q5['P@3']:.3f} "
              f"MRR {q5['MRR']:.3f} nDCG {q5['nDCG@10']:.3f} top3 {q5['top3']}")

# ---------------------------------------------------------------- item 2
def tie_stats(vecs_by_idx, indices, fires, rule):
    scores = {i: doc_scores(vecs_by_idx[i], fires) for i in indices}
    prim = Counter(round(scores[i][PRIMARY[rule]], 12) for i in indices)
    buckets = sorted(prim.values(), reverse=True)
    tied = [b for b in buckets if b > 1]
    top_val = max(scores[i][PRIMARY[rule]] for i in indices)
    return {
        "n_docs": len(indices),
        "n_primary_buckets": len(buckets),
        "n_tied_buckets_size_gt1": len(tied),
        "n_docs_in_tied_buckets": int(sum(tied)),
        "max_bucket_size": int(buckets[0]),
        "top_primary_value": float(top_val),
        "top_bucket_size": int(prim[round(top_val, 12)]),
        "bucket_sizes_desc": [int(b) for b in buckets],
        "full_key_ties": 0,  # contract index is unique final key
    }


item2 = {"meta": META, "corpora": {}}
for cname, corpus in (("test270", TEST), ("context410", IDX410)):
    item2["corpora"][cname] = {}
    for src in ("v5.1", "oracle"):
        vecs = vecs_for(src, corpus)
        item2["corpora"][cname][src] = {}
        for rule in ("coverage", "cosine", "jaccard"):
            r = retrieval(vecs, corpus, rule)
            ties = {q: tie_stats(vecs, corpus, QUERIES[q]["fires"], rule)
                    for q in QORDER}
            r["tie_stats_per_query"] = ties
            r["tie_stats_mean_over_queries"] = {
                k: float(np.mean([ties[q][k] for q in QORDER]))
                for k in ("n_primary_buckets", "n_tied_buckets_size_gt1",
                          "n_docs_in_tied_buckets", "max_bucket_size",
                          "top_bucket_size")}
            item2["corpora"][cname][src][rule] = r
            m = r["means"]; t = r["tie_stats_mean_over_queries"]
            print(f"ITEM2 {cname} {src} {rule}: P@3 {m['P@3']:.4f} "
                  f"MRR {m['MRR']:.4f} nDCG {m['nDCG@10']:.4f} | mean top-bucket "
                  f"{t['top_bucket_size']:.1f} max-bucket {t['max_bucket_size']:.1f} "
                  f"docs-in-tied {t['n_docs_in_tied_buckets']:.1f}")
with open(os.path.join(OUT, "score_ranking_ablation.json"), "w") as f:
    json.dump(item2, f, indent=1)

# ---------------------------------------------------------------- item 3
rng = np.random.default_rng(SEED)


def f1_from_counts(tp, fp, fn):
    tp, fp, fn = np.asarray(tp, float), np.asarray(fp, float), np.asarray(fn, float)
    denom = 2 * tp + fp + fn
    return np.where(denom > 0, 2 * tp / np.maximum(denom, 1e-12), 0.0)


def per_contract_counts(version, indices, cats):
    """(n,3) TP/FP/FN per contract over cats."""
    rows = []
    for i in indices:
        tp = fp = fn = 0
        for c in cats:
            p, g = PRED[version][i][c], gt[i][c]
            tp += p and g; fp += p and not g; fn += (not p) and g
        rows.append([tp, fp, fn])
    return np.array(rows, dtype=float)


def boot_f1(counts):
    n = len(counts)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    # count-matrix matmul: (B,n) one-hot counts @ (n,3)
    cm = np.zeros((N_BOOT, n))
    np.add.at(cm, (np.repeat(np.arange(N_BOOT), n), idx.ravel()), 1)
    sums = cm @ counts
    vals = f1_from_counts(sums[:, 0], sums[:, 1], sums[:, 2])
    tot = counts.sum(0)
    return vals, float(f1_from_counts(tot[0], tot[1], tot[2]))


def ci(vals):
    return {"ci95_percentile": [float(np.percentile(vals, 2.5)),
                                float(np.percentile(vals, 97.5))],
            "boot_mean": float(vals.mean()), "boot_sd": float(vals.std(ddof=1))}


item3 = {"meta": {**META, "bootstrap": {
    "n_resamples": N_BOOT, "seed": SEED, "rng": "numpy default_rng(PCG64)",
    "ci": "percentile 2.5/97.5",
    "contract_resampling": "contracts resampled with replacement, same n; "
                           "micro-F1 recomputed from summed TP/FP/FN"}}}

for label, version, indices in [
        ("binary32_microF1_v5.1_test270", "v5.1", TEST),
        ("binary32_microF1_broadA_all510", "broadA", list(range(510))),
        ("binary32_microF1_v5.1_context410_extra", "v5.1", IDX410),
        ("binary32_microF1_broadA_test270_extra", "broadA", TEST),
        ("binary32_microF1_v5_test270_extra", "v5", TEST)]:
    counts = per_contract_counts(version, indices, YN)
    vals, point = boot_f1(counts)
    item3[label] = {"version": version, "n_contracts": len(indices),
                    "dims": 32, "point": point,
                    "tp_fp_fn": counts.sum(0).astype(int).tolist(), **ci(vals)}
    print(f"ITEM3 {label}: F1 {point:.4f} CI {item3[label]['ci95_percentile']}")

# paired PT delta broadA -> v5.1 on same 270
ca = per_contract_counts("broadA", TEST, ["Post-Termination Services"])
cb = per_contract_counts("v5.1", TEST, ["Post-Termination Services"])
n = len(TEST)
idx = rng.integers(0, n, size=(N_BOOT, n))
cm = np.zeros((N_BOOT, n))
np.add.at(cm, (np.repeat(np.arange(N_BOOT), n), idx.ravel()), 1)
sa, sb = cm @ ca, cm @ cb
fa = f1_from_counts(sa[:, 0], sa[:, 1], sa[:, 2])
fb = f1_from_counts(sb[:, 0], sb[:, 1], sb[:, 2])
delta = fb - fa
pa = float(f1_from_counts(*ca.sum(0))); pb = float(f1_from_counts(*cb.sum(0)))
item3["paired_PT_F1_delta_broadA_to_v5.1_test270"] = {
    "category": "Post-Termination Services", "n_contracts": n,
    "broadA": {"point": pa, "tp_fp_fn": ca.sum(0).astype(int).tolist(), **ci(fa)},
    "v5.1": {"point": pb, "tp_fp_fn": cb.sum(0).astype(int).tolist(), **ci(fb)},
    "delta_point": pb - pa, **ci(delta),
    "p_delta_le_0": float((delta <= 0).mean()),
    "p_delta_lt_0": float((delta < 0).mean())}
print(f"ITEM3 PT delta {pb-pa:.4f} CI {ci(delta)['ci95_percentile']} "
      f"P(delta<=0)={(delta<=0).mean():.4f} (broadA {pa:.4f} -> v5.1 {pb:.4f})")

# query bootstrap of retrieval means
for label, version, corpus in [
        ("retrieval_query_bootstrap_v5.1_test270", "v5.1", TEST),
        ("retrieval_query_bootstrap_broadA_test270_extra", "broadA", TEST),
        ("retrieval_query_bootstrap_v5_test270_extra", "v5", TEST),
        ("retrieval_query_bootstrap_v5.1_context410_extra", "v5.1", IDX410)]:
    r = retrieval(vecs_for(version, corpus), corpus)
    per_q = {q: {k: r["per_query"][q][k] for k in ("P@3", "MRR", "nDCG@10")}
             for q in QORDER}
    qidx = rng.integers(0, 10, size=(N_BOOT, 10))
    entry = {"version": version, "n_contracts": len(corpus), "n_queries": 10,
             "warning": "only 10 queries: CIs are wide and discrete; treat as "
                        "a lower bound on uncertainty, not precision",
             "per_query": per_q, "means": r["means"]}
    for k in ("P@3", "MRR", "nDCG@10"):
        arr = np.array([per_q[q][k] for q in QORDER])
        vals = arr[qidx].mean(1)
        entry[k] = {**ci(vals),
                    "ci_width": float(np.percentile(vals, 97.5)
                                      - np.percentile(vals, 2.5))}
    item3[label] = entry
    print(f"ITEM3 {label}: " + " ".join(
        f"{k} {r['means'][k]:.3f} CI[{entry[k]['ci95_percentile'][0]:.3f},"
        f"{entry[k]['ci95_percentile'][1]:.3f}]" for k in ("P@3", "MRR", "nDCG@10")))
with open(os.path.join(OUT, "score_bootstrap_cis.json"), "w") as f:
    json.dump(item3, f, indent=1)

# ---------------------------------------------------------------- item 7
def bm25_scores(docs_tokens, query_tokens, k1=1.5, b=0.75):
    n = len(docs_tokens)
    counters = [Counter(d) for d in docs_tokens]
    doc_lens = np.array([len(d) for d in docs_tokens], dtype=float)
    avgdl = doc_lens.mean()
    df = Counter()
    for c in counters:
        df.update(c.keys())
    idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}
    scores = np.zeros(n)
    for t in set(query_tokens):
        if t not in idf:
            continue
        tf = np.array([c.get(t, 0) for c in counters], dtype=float)
        scores += idf[t] * tf * (k1 + 1) / (tf + k1 * (1 - b + b * doc_lens / avgdl))
    return scores


def rank_from_scores(scores, indices):
    return [indices[p] for p in sorted(range(len(indices)),
                                       key=lambda p: (-scores[p], indices[p]))]


def retrieval_from_rankings(rankings, indices):
    per_q = {}
    for qid in QORDER:
        strict = {i for i in indices
                  if all(gt[i][c] for c in QUERIES[qid]["fires"])}
        per_q[qid] = {"text": QUERIES[qid]["text"], "fires": QUERIES[qid]["fires"],
                      "n_strict": len(strict), **metrics(rankings[qid], strict)}
    return {"per_query": per_q,
            "means": {k: float(np.mean([per_q[q][k] for q in QORDER]))
                      for k in ("P@3", "MRR", "nDCG@10")}}


doc_npz = np.load(os.path.join(BASE, "cuad-v5/e5_doc_vecs.npz"))
e5_doc = {int(k): doc_npz[k] for k in doc_npz.files}
q_mat = np.load(os.path.join(BASE, "cuad-v5/e5_query_vecs.npy"))
qids_sorted = sorted(QUERIES)  # lexicographic: Q1,Q10,Q2,... (as in e5_bm25_onnx.py)
e5_q = {qid: q_mat[j] for j, qid in enumerate(qids_sorted)}
print(f"E5 doc vecs: {len(e5_doc)} contracts {min(e5_doc)}-{max(e5_doc)}, "
      f"dim {next(iter(e5_doc.values())).shape}; query vecs {q_mat.shape} "
      f"order {qids_sorted}")

item7 = {"meta": {**META,
                  "e5": "existing cuad-v5/e5_doc_vecs.npz (contracts 100-509, "
                        "768-dim, mean-pooled e5-base-v2) subset to corpus; "
                        "e5_query_vecs.npy rows in lexicographic qid order "
                        f"{qids_sorted}; cosine, tie contract index asc",
                  "bm25": "rerun pure numpy k1=1.5 b=0.75, [a-z0-9]+ tokens, "
                          "IDF computed within each corpus (as original)",
                  "rrf": "QA coverage ranking + BM25, RRF k=60, tie index asc",
                  "larger_dense_model": "NOT downloaded/run. Added off-by-default "
                  "option: cuad-retrieval-v2/code/config.json baselines.e5_large "
                  "(intfloat/e5-large-v2), baselines.py --methods e5large "
                  "--e5-large, README section 3a with export steps and labelled "
                  "estimates (~1.3GB fp32 ONNX, RAM ~3-5GB fp32, ~1.5-3h fp32 "
                  "on i7-1355U/16GB; int8 ~1.5-3GB, ~45-120min). BGE-large "
                  "noted as non-drop-in (different prefixing)."},
         "corpora": {}}
for cname, corpus in (("test270", TEST), ("context410", IDX410)):
    doc_tokens = [TOKEN_RE.findall(data[i]["paragraphs"][0]["context"].lower())
                  for i in corpus]
    doc_mat = np.vstack([e5_doc[i] for i in corpus])
    rankings = {
        "E5_meanpooled": {q: rank_from_scores(doc_mat @ e5_q[q], corpus)
                          for q in QORDER},
        "BM25": {q: rank_from_scores(
            bm25_scores(doc_tokens, TOKEN_RE.findall(QUERIES[q]["text"].lower())),
            corpus) for q in QORDER},
    }
    for v in ("broadA", "v5", "v5.1"):
        vecs = vecs_for(v, corpus)
        qa_rank = {q: rank_docs(vecs, corpus, QUERIES[q]["fires"])[0]
                   for q in QORDER}
        rankings[f"QA_{v}"] = qa_rank
        rrf = {}
        for q in QORDER:
            score = {i: 0.0 for i in corpus}
            for ranking in (rankings["BM25"][q], qa_rank[q]):
                for r, i in enumerate(ranking):
                    score[i] += 1.0 / (60 + r + 1)
            rrf[q] = sorted(corpus, key=lambda i: (-score[i], i))
        rankings[f"QA_{v}+BM25_RRF"] = rrf
    item7["corpora"][cname] = {m: retrieval_from_rankings(r, corpus)
                               for m, r in rankings.items()}
    for m, r in item7["corpora"][cname].items():
        mm = r["means"]
        print(f"ITEM7 {cname} {m}: P@3 {mm['P@3']:.4f} MRR {mm['MRR']:.4f} "
              f"nDCG {mm['nDCG@10']:.4f}")

# verify item7 against existing e5_bm25_baseline.json (v5 QA rows)
old = load_json(os.path.join(BASE, "cuad-v5/e5_bm25_baseline.json"))
v7 = {}
for cname, oldkey in (("test270", "test"), ("context410", "410")):
    for mine, theirs in (("E5_meanpooled", "E5"), ("BM25", "BM25"),
                         ("QA_v5+BM25_RRF", "QA+BM25_RRF"),
                         ("QA_v5", "QA_coverage")):
        got = item7["corpora"][cname][mine]["means"]
        want = old[oldkey][theirs]["means"]["pred"]
        ok = all(abs(got[k] - want[k]) < 1e-9 for k in got)
        v7[f"{cname}_{mine}"] = {"got": got, "want": want, "match": ok}
        print(f"VERIFY7 {cname} {mine}: match={ok}")
item7["verification_vs_e5_bm25_baseline"] = v7
assert all(v["match"] for v in v7.values()), "item7 reproduction FAILED"
with open(os.path.join(OUT, "score_baselines_270.json"), "w") as f:
    json.dump(item7, f, indent=1)
print("DONE")
