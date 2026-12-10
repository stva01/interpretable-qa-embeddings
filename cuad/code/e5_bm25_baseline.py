#!/usr/bin/env python3
"""Step 6: E5 / BM25 retrieval baseline for v5.

Same 10 queries, same 410 contracts (dev+test), same strict relevance
(contract is relevant iff GT says YES to BOTH fired categories).
  - E5: intfloat/e5-base-v2, local CPU compute. Each contract is split into
    <=512-token windows ("passage: " prefix); window embeddings are mean-
    pooled (attention-masked) then averaged into one doc vector, L2-normed.
    Queries embedded with the "query: " prefix. Ranked by cosine.
  - BM25: pure-numpy implementation (k1=1.5, b=0.75), lowercase word tokens
    over full contract text.
  - QA+BM25: reciprocal rank fusion (k=60) over the v5 QA-coverage ranking
    (unweighted) and the BM25 ranking.
  - QA-coverage numbers are copied from score_v5_test.json (410) for the
    side-by-side table; test-only numbers are computed the same way.

Usage: python3 e5_bm25_baseline.py   (downloads e5-base-v2 on first run)
Writes e5_bm25_baseline.json. Progress printed as it goes.
"""
import json
import math
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-510")
import score_510 as s510
import score_v5 as sv

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
V5 = os.path.join(BASE, "cuad-v5")

MAX_LEN = 512
BATCH = 16


def norm_text(s):
    return s510.norm(s)


# ---------- metrics (same definitions as score_v5.retrieval_subset) ----------
def metrics_for_ranking(ranking, strict_set, n_docs):
    """ranking: list of corpus positions, best first. Returns P@3, MRR, nDCG@10."""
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


def summarise(per_query, n_docs):
    """per_query: list of dicts with p3/mrr/ndcg/random_p3/random_mrr.
    Oracle is 1.000 for P@3 and MRR on these queries (verified in scoring)."""
    mean = lambda xs: sum(xs) / len(xs)
    m_p3, m_mrr, m_ndcg = mean([q["P@3"] for q in per_query]), \
        mean([q["MRR"] for q in per_query]), mean([q["nDCG@10"] for q in per_query])
    r_p3, r_mrr = mean([q["random_P@3"] for q in per_query]), \
        mean([q["random_MRR"] for q in per_query])
    onr = lambda m, r, o: (m - r) / (o - r) if o != r else None
    return {"pred": {"P@3": m_p3, "MRR": m_mrr, "nDCG@10": m_ndcg},
            "oracle": {"P@3": 1.0, "MRR": 1.0},
            "random": {"P@3": r_p3, "MRR": r_mrr},
            "ONR": {"MRR": onr(m_mrr, r_mrr, 1.0),
                    "P@3": onr(m_p3, r_p3, 1.0)}}


def run_corpus(name, indices, gt, queries, rank_fns):
    """rank_fns: method -> fn(qid, q) returning a ranking (corpus positions).
    Returns {method: {'queries': {...}, 'means': {...}}}."""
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
        out[method] = {"queries": qout, "means": summarise(per_query, n_docs)}
        m = out[method]["means"]
        print(f"  {name} {method}: P@3 {m['pred']['P@3']:.4f} MRR {m['pred']['MRR']:.4f} "
              f"nDCG@10 {m['pred']['nDCG@10']:.4f} ONR MRR {m['ONR']['MRR']:.4f} "
              f"P@3 {m['ONR']['P@3']:.4f}")
    return out


# ---------- BM25 (pure numpy) ----------
TOKEN_RE = re.compile(r"[a-z0-9]+")


def bm25_scores(docs_tokens, query_tokens, k1=1.5, b=0.75):
    from collections import Counter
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
    import torch
    from transformers import AutoModel, AutoTokenizer

    torch.set_num_threads(4)
    data, gt = s510.load_gt()
    split = json.load(open(os.path.join(V5, "split_v5.json")))
    dev, test = split["dev"], split["test"]
    idx410 = sorted(dev + test)
    queries = sv.load_queries()

    # ---------- E5 embeddings ----------
    print("loading intfloat/e5-base-v2 ...", flush=True)
    tok = AutoTokenizer.from_pretrained("intfloat/e5-base-v2")
    model = AutoModel.from_pretrained("intfloat/e5-base-v2")
    model.eval()

    def embed_texts(texts):
        """Mean-pooled, L2-normalised embeddings for a list of prefixed texts."""
        vecs = []
        for s in range(0, len(texts), BATCH):
            batch = texts[s:s + BATCH]
            enc = tok(batch, padding=True, truncation=True, max_length=MAX_LEN,
                      return_tensors="pt")
            with torch.no_grad():
                out = model(**enc).last_hidden_state
            mask = enc["attention_mask"].unsqueeze(-1).float()
            summed = (out * mask).sum(1)
            counts = mask.sum(1).clamp(min=1e-9)
            emb = summed / counts
            emb = torch.nn.functional.normalize(emb, p=2, dim=1)
            vecs.append(emb.numpy())
            if (s // BATCH) % 200 == 0:
                print(f"    embedded {s + len(batch)}/{len(texts)} windows",
                      flush=True)
        return np.vstack(vecs) if vecs else np.zeros((0, 768))

    def embed_id_windows(windows):
        """Embed pre-tokenised id windows directly (no decode/re-encode roundtrip)."""
        vecs = []
        for s in range(0, len(windows), BATCH):
            batch = windows[s:s + BATCH]
            maxlen = max(len(w) for w in batch)
            pad_id = tok.pad_token_id if tok.pad_token_id is not None else 0
            input_ids = torch.tensor(
                [w + [pad_id] * (maxlen - len(w)) for w in batch])
            attn = torch.tensor(
                [[1] * len(w) + [0] * (maxlen - len(w)) for w in batch])
            with torch.no_grad():
                out = model(input_ids=input_ids,
                            attention_mask=attn).last_hidden_state
            mask = attn.unsqueeze(-1).float()
            summed = (out * mask).sum(1)
            counts = mask.sum(1).clamp(min=1e-9)
            emb = summed / counts
            emb = torch.nn.functional.normalize(emb, p=2, dim=1)
            vecs.append(emb.numpy())
            if (s // BATCH) % 200 == 0:
                print(f"    embedded {s + len(batch)}/{len(windows)} windows",
                      flush=True)
        return np.vstack(vecs) if vecs else np.zeros((0, 768))

    # Build windows per contract: full text -> token ids -> 512-token windows
    # (reserve room for the "passage: " prefix + special tokens: content 504).
    prefix_ids = tok("passage: ", add_special_tokens=False)["input_ids"]
    content_len = MAX_LEN - len(prefix_ids) - 2
    all_windows, win_owner = [], []
    for i in idx410:
        text = data[i]["paragraphs"][0]["context"]
        ids = tok(text, add_special_tokens=False)["input_ids"]
        for w in range(0, len(ids), content_len):
            # tokenizer adds [CLS]/[SEP] itself via add_special_tokens=True
            all_windows.append(ids[w:w + content_len])
            win_owner.append(i)
    print(f"contracts: {len(idx410)}, E5 windows: {len(all_windows)}", flush=True)
    # prepend the passage prefix inside embed call: build full id lists here
    full_windows = []
    for w in all_windows:
        full_windows.append([tok.cls_token_id] + prefix_ids + w +
                            [tok.sep_token_id])
    # Checkpoint: window embeddings are expensive on CPU; cache them so a
    # re-run (or a killed run) can resume without re-embedding.
    win_cache = os.path.join(V5, "e5_win_vecs.npy")
    owner_cache = os.path.join(V5, "e5_win_owner.json")
    if os.path.exists(win_cache) and os.path.exists(owner_cache):
        cached_owner = json.load(open(owner_cache))
        if cached_owner == win_owner:
            win_vecs = np.load(win_cache)
            print(f"loaded {len(win_vecs)} cached window embeddings", flush=True)
        else:
            win_vecs = embed_id_windows(full_windows)
            np.save(win_cache, win_vecs)
            json.dump(win_owner, open(owner_cache, "w"))
    else:
        win_vecs = embed_id_windows(full_windows)
        np.save(win_cache, win_vecs)
        json.dump(win_owner, open(owner_cache, "w"))
        print("saved window embeddings to cache", flush=True)
    # Mean-pool windows per contract, re-normalise.
    doc_vec = {}
    for i in idx410:
        rows = win_vecs[[j for j, o in enumerate(win_owner) if o == i]]
        v = rows.mean(axis=0)
        doc_vec[i] = v / (np.linalg.norm(v) + 1e-12)
    q_vec = {}
    for qid in sorted(queries):
        qv = embed_texts(["query: " + queries[qid]["text"]])[0]
        q_vec[qid] = qv
    print("E5 embeddings done", flush=True)

    # ---------- BM25 ----------
    print("building BM25 index ...", flush=True)
    docs_tokens_410 = {i: TOKEN_RE.findall(data[i]["paragraphs"][0]["context"].lower())
                       for i in idx410}

    # ---------- QA-coverage rankings (v5, unweighted) for RRF ----------
    test_score = json.load(open(os.path.join(V5, "score_v5_test.json")))
    qa_410 = test_score["410"]["retrieval"]["queries"]
    qa_test = test_score["test"]["retrieval"]["queries"]

    def rank_from_scores(scores, indices):
        order = sorted(range(len(indices)), key=lambda p: (-scores[p], indices[p]))
        return order

    out = {"meta": {
        "method": "E5 intfloat/e5-base-v2 (chunked mean-pooled, CPU, local) + "
                  "BM25 (k1=1.5, b=0.75, pure numpy) + QA+BM25 RRF (k=60); "
                  "same 10 queries, same 410 contracts, same strict relevance",
        "e5_windows": len(all_windows),
        "e5_max_len": MAX_LEN,
    }}

    for name, indices, qa_queries in (("410", idx410, qa_410),
                                      ("test", test, qa_test)):
        pos = {i: p for p, i in enumerate(indices)}
        doc_tokens = [docs_tokens_410[i] for i in indices]
        doc_mat = np.vstack([doc_vec[i] for i in indices])
        # QA ranking per query: reconstruct from stored top3? No — need full
        # ranking. Recompute from v5 answers with the scorer's rank function.
        questions = json.load(open(os.path.join(V5, "questions_v5.json")))
        ans = {}
        for i in indices:
            prefix = "answers_v5_dev" if i in dev else "answers_v5_test"
            ans[i] = json.load(open(os.path.join(V5, f"{prefix}_{i}.json")))
        res = sv.score_subset(data, gt, indices, ans, questions)
        yn = res["yn_cats"]
        q_idx = {c: j for j, c in enumerate(yn)}

        def make_rank_fns():
            fns = {}

            def e5_fn(qid, q):
                sims = doc_mat @ q_vec[qid]
                return rank_from_scores(sims, indices)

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

            fns["E5"] = e5_fn
            fns["BM25"] = bm25_fn
            fns["QA+BM25_RRF"] = rrf_fn
            return fns

        print(f"scoring {name} (n={len(indices)}) ...", flush=True)
        out[name] = run_corpus(name, indices, gt, queries, make_rank_fns())
        # QA-coverage reference (from the scored v5 run, same corpus)
        qa = test_score[name]["retrieval"]["means"]
        out[name]["QA_coverage"] = {
            "means": {"pred": qa["pred"], "oracle": qa["oracle"],
                      "random": qa["random"], "ONR": qa["ONR"]}}
        m = qa["pred"]
        print(f"  {name} QA_coverage: P@3 {m['P@3']:.4f} MRR {m['MRR']:.4f} "
              f"nDCG@10 {m['nDCG@10']:.4f} ONR MRR {qa['ONR']['MRR']:.4f} "
              f"P@3 {qa['ONR']['P@3']:.4f}")

    with open(os.path.join(V5, "e5_bm25_baseline.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("wrote e5_bm25_baseline.json")


if __name__ == "__main__":
    main()
