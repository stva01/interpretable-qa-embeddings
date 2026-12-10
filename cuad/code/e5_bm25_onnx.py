#!/usr/bin/env python3
"""Step 6 (ONNX rerun): E5 / BM25 retrieval baseline for v5.

Same method as e5_bm25_baseline.py, but E5 runs under onnxruntime (the
eager-torch run was too slow on this 1.5-core VM) from the locally exported
e5-base-v2.onnx. Doc vectors are checkpointed per contract to
e5_doc_vecs.npz, so a killed run resumes where it left off.

Same 10 queries, same 410 contracts (dev+test), same strict relevance.
  - E5: intfloat/e5-base-v2, <=512-token windows ("passage: " prefix),
    mean-pooled per window, averaged per contract, L2-normalised.
  - BM25: pure-numpy (k1=1.5, b=0.75).
  - QA+BM25: reciprocal rank fusion (k=60) over v5 QA-coverage ranking and BM25.
Writes e5_bm25_baseline.json (overwrites the partial torch attempt's file
only on success).
"""
import json
import math
import os
import re
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-510")
import score_510 as s510
import score_v5 as sv

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
V5 = os.path.join(BASE, "cuad-v5")
MAX_LEN = 512
BATCH = 32
DOC_CACHE = os.path.join(V5, "e5_doc_vecs.npz")
Q_CACHE = os.path.join(V5, "e5_query_vecs.npy")


def metrics_for_ranking(ranking, strict_set, n_docs):
    k = len(strict_set)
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
    return p3, mrr, ndcg


def summarise(per_query):
    mean = lambda xs: sum(xs) / len(xs)
    m_p3 = mean([q["P@3"] for q in per_query])
    m_mrr = mean([q["MRR"] for q in per_query])
    m_ndcg = mean([q["nDCG@10"] for q in per_query])
    r_p3 = mean([q["random_P@3"] for q in per_query])
    r_mrr = mean([q["random_MRR"] for q in per_query])
    onr = lambda m, r, o: (m - r) / (o - r) if o != r else None
    return {"pred": {"P@3": m_p3, "MRR": m_mrr, "nDCG@10": m_ndcg},
            "oracle": {"P@3": 1.0, "MRR": 1.0},
            "random": {"P@3": r_p3, "MRR": r_mrr},
            "ONR": {"MRR": onr(m_mrr, r_mrr, 1.0),
                    "P@3": onr(m_p3, r_p3, 1.0)}}


def run_corpus(name, indices, gt, queries, rank_fns):
    n_docs = len(indices)
    out = {}
    for method, fn in rank_fns.items():
        per_query, qout = [], {}
        for qid in sorted(queries):
            q = queries[qid]
            strict_pos = [p for p, i in enumerate(indices)
                          if all(gt[i][c] for c in q["fires"])]
            strict_set = set(strict_pos)
            k = len(strict_pos)
            ranking = fn(qid, q)
            p3, mrr, ndcg = metrics_for_ranking(ranking, strict_set, n_docs)
            per_query.append({"P@3": p3, "MRR": mrr, "nDCG@10": ndcg,
                              "random_P@3": k / n_docs if n_docs else 0.0,
                              "random_MRR": s510.random_mrr(n_docs, k)})
            qout[qid] = {"text": q["text"], "fires": q["fires"],
                         "n_strict": k, "top3": [indices[p] for p in ranking[:3]],
                         "P@3": p3, "MRR": mrr, "nDCG@10": ndcg}
        out[method] = {"queries": qout, "means": summarise(per_query)}
        m = out[method]["means"]
        print(f"  {name} {method}: P@3 {m['pred']['P@3']:.4f} MRR {m['pred']['MRR']:.4f} "
              f"nDCG@10 {m['pred']['nDCG@10']:.4f} ONR MRR {m['ONR']['MRR']:.4f} "
              f"P@3 {m['ONR']['P@3']:.4f}", flush=True)
    return out


TOKEN_RE = re.compile(r"[a-z0-9]+")


def bm25_scores(docs_tokens, query_tokens, k1=1.5, b=0.75):
    n = len(docs_tokens)
    counters = [Counter(d) for d in docs_tokens]
    df = {}
    doc_lens = np.array([len(d) for d in docs_tokens], dtype=float)
    avgdl = doc_lens.mean()
    for c in counters:
        for t in c:
            df[t] = df.get(t, 0) + 1
    idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}
    scores = np.zeros(n)
    for t in set(query_tokens):
        if t not in idf:
            continue
        w = idf[t]
        tf = np.array([c.get(t, 0) for c in counters], dtype=float)
        denom = tf + k1 * (1 - b + b * doc_lens / avgdl)
        scores += w * (tf * (k1 + 1) / denom)
    return scores


def main():
    import onnxruntime as ort
    from transformers import AutoTokenizer

    data, gt = s510.load_gt()
    split = json.load(open(os.path.join(V5, "split_v5.json")))
    dev, test = split["dev"], split["test"]
    idx410 = sorted(dev + test)
    queries = sv.load_queries()

    tok = AutoTokenizer.from_pretrained("intfloat/e5-base-v2")
    so = ort.SessionOptions()
    so.intra_op_num_threads = 2
    so.inter_op_num_threads = 1
    sess = ort.InferenceSession(
        os.environ.get("E5_ONNX_MODEL",
                       os.path.join(V5, "e5-base-v2.onnx")), so,
        providers=["CPUExecutionProvider"])
    print("ONNX session ready", flush=True)

    def embed_ids(windows):
        """windows: list of id lists (WITHOUT special tokens). Returns
        mean-pooled, L2-normalised embeddings."""
        vecs = []
        for s in range(0, len(windows), BATCH):
            batch = windows[s:s + BATCH]
            maxlen = max(len(w) for w in batch)
            pad_id = tok.pad_token_id if tok.pad_token_id is not None else 0
            input_ids = np.array(
                [w + [pad_id] * (maxlen - len(w)) for w in batch],
                dtype=np.int64)
            attn = np.array(
                [[1] * len(w) + [0] * (maxlen - len(w)) for w in batch],
                dtype=np.int64)
            hidden = sess.run(["last_hidden_state"],
                              {"input_ids": input_ids,
                               "attention_mask": attn})[0]
            mask = attn[:, :, None].astype(np.float32)
            summed = (hidden * mask).sum(axis=1)
            counts = mask.sum(axis=1).clip(min=1e-9)
            emb = summed / counts
            emb = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-12)
            vecs.append(emb.astype(np.float32))
        return np.vstack(vecs) if vecs else np.zeros((0, 768), dtype=np.float32)

    # Sanity check: identical texts -> cosine ~1; different texts -> lower.
    chk = embed_ids([
        [tok.cls_token_id] + tok("query: hello world",
                                 add_special_tokens=False)["input_ids"] + [tok.sep_token_id],
        [tok.cls_token_id] + tok("query: hello world",
                                 add_special_tokens=False)["input_ids"] + [tok.sep_token_id],
        [tok.cls_token_id] + tok("query: quantum chromodynamics lattice gauge",
                                 add_special_tokens=False)["input_ids"] + [tok.sep_token_id],
    ])
    print(f"sanity: identical-text cosine {float(chk[0] @ chk[1]):.4f}, "
          f"unrelated-text cosine {float(chk[0] @ chk[2]):.4f}", flush=True)
    assert float(chk[0] @ chk[1]) > 0.999, "ONNX model sanity check failed"

    prefix_ids = tok("passage: ", add_special_tokens=False)["input_ids"]
    content_len = MAX_LEN - len(prefix_ids) - 2

    # Doc vectors, checkpointed per contract.
    doc_vec = {}
    if os.path.exists(DOC_CACHE):
        z = np.load(DOC_CACHE)
        doc_vec = {int(k): z[k] for k in z.files}
        print(f"loaded {len(doc_vec)} cached doc vectors", flush=True)
    n_todo = [i for i in idx410 if i not in doc_vec]
    print(f"contracts to embed: {len(n_todo)} / {len(idx410)}", flush=True)
    for n, i in enumerate(n_todo):
        text = data[i]["paragraphs"][0]["context"]
        ids = tok(text, add_special_tokens=False)["input_ids"]
        windows = []
        for w in range(0, len(ids), content_len):
            windows.append([tok.cls_token_id] + prefix_ids +
                           ids[w:w + content_len] + [tok.sep_token_id])
        vecs = embed_ids(windows)
        v = vecs.mean(axis=0)
        doc_vec[i] = (v / (np.linalg.norm(v) + 1e-12)).astype(np.float32)
        np.savez(DOC_CACHE, **{str(k): v for k, v in doc_vec.items()})
        if (n + 1) % 50 == 0 or n + 1 == len(n_todo):
            print(f"  embedded {len(doc_vec)}/{len(idx410)} contracts",
                  flush=True)

    # Query vectors.
    qids = sorted(queries)
    if os.path.exists(Q_CACHE):
        q_mat = np.load(Q_CACHE)
    else:
        q_windows = []
        for qid in qids:
            q_windows.append(
                [tok.cls_token_id] +
                tok("query: " + queries[qid]["text"],
                    add_special_tokens=False)["input_ids"] + [tok.sep_token_id])
        q_mat = embed_ids(q_windows)
        np.save(Q_CACHE, q_mat)
    q_vec = {qid: q_mat[j] for j, qid in enumerate(qids)}
    print("E5 embeddings done", flush=True)

    # BM25 index.
    print("building BM25 index ...", flush=True)
    docs_tokens_410 = {i: TOKEN_RE.findall(data[i]["paragraphs"][0]["context"].lower())
                       for i in idx410}

    test_score = json.load(open(os.path.join(V5, "score_v5_test.json")))
    questions = json.load(open(os.path.join(V5, "questions_v5.json")))

    def rank_from_scores(scores, indices):
        return sorted(range(len(indices)),
                      key=lambda p: (-scores[p], indices[p]))

    out = {"meta": {
        "method": "E5 intfloat/e5-base-v2 via locally exported ONNX "
                  "(e5-base-v2.onnx, opset 14, CPU) — chunked mean-pooled "
                  "(<=512-token windows, passage:/query: prefixes); BM25 "
                  "(k1=1.5, b=0.75, pure numpy); QA+BM25 RRF (k=60); same 10 "
                  "queries, same 410 contracts, same strict relevance",
        "e5_max_len": MAX_LEN,
    }}

    for name, indices in (("410", idx410), ("test", test)):
        doc_tokens = [docs_tokens_410[i] for i in indices]
        doc_mat = np.vstack([doc_vec[i] for i in indices])
        ans = {}
        for i in indices:
            prefix = "answers_v5_dev" if i in dev else "answers_v5_test"
            ans[i] = json.load(open(os.path.join(V5, f"{prefix}_{i}.json")))
        res = sv.score_subset(data, gt, indices, ans, questions)
        yn = res["yn_cats"]
        q_idx = {c: j for j, c in enumerate(yn)}

        def make_rank_fns():
            def e5_fn(qid, q):
                return rank_from_scores(doc_mat @ q_vec[qid], indices)

            def bm25_fn(qid, q):
                sc = bm25_scores(doc_tokens,
                                 TOKEN_RE.findall(q["text"].lower()))
                return rank_from_scores(sc, indices)

            def qa_fn(qid, q):
                qvec = [0] * len(yn)
                for c in q["fires"]:
                    qvec[q_idx[c]] = 1
                return s510.rank(res["pred_vectors"], qvec, len(indices))

            def rrf_fn(qid, q):
                r_bm25 = bm25_fn(qid, q)
                r_qa = qa_fn(qid, q)
                k = 60
                score = np.zeros(len(indices))
                for r, p in enumerate(r_bm25):
                    score[p] += 1.0 / (k + r + 1)
                for r, p in enumerate(r_qa):
                    score[p] += 1.0 / (k + r + 1)
                return rank_from_scores(score, indices)

            return {"E5": e5_fn, "BM25": bm25_fn, "QA+BM25_RRF": rrf_fn}

        print(f"scoring {name} (n={len(indices)}) ...", flush=True)
        out[name] = run_corpus(name, indices, gt, queries, make_rank_fns())
        qa = test_score[name]["retrieval"]["means"]
        out[name]["QA_coverage"] = {
            "means": {"pred": qa["pred"], "oracle": qa["oracle"],
                      "random": qa["random"], "ONR": qa["ONR"]}}
        m = qa["pred"]
        print(f"  {name} QA_coverage: P@3 {m['P@3']:.4f} MRR {m['MRR']:.4f} "
              f"nDCG@10 {m['nDCG@10']:.4f} ONR MRR {qa['ONR']['MRR']:.4f} "
              f"P@3 {qa['ONR']['P@3']:.4f}", flush=True)

    with open(os.path.join(V5, "e5_bm25_baseline.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("wrote e5_bm25_baseline.json", flush=True)


if __name__ == "__main__":
    main()
