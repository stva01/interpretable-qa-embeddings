#!/usr/bin/env python3
"""Retrieval baselines on the same 80 queries / 410 corpus. Each method
writes its rankings into outputs/baseline_rankings.json
({method: {qid: [contract_index, ...]}}), preserving other methods, so
methods can be run one at a time and score.py picks them all up.

  --methods bm25        pure-numpy BM25 (k1/b from config)
  --methods e5          E5 chunk MAX-similarity (not mean-pooling) via ONNX.
                        Chunk vectors checkpointed per contract to
                        outputs/e5_chunks/<idx>.npz (resumable). --int8
                        selects the int8 ONNX file from config.
  --methods e5large     OPTIONAL larger dense baseline (config
                        baselines.e5_large, default intfloat/e5-large-v2),
                        same chunking/prefixes/max-sim as e5. Off by
                        default: also requires --e5-large (or
                        baselines.e5_large.enabled=true) and a locally
                        exported ONNX file (README section 3a). Rankings
                        saved as e5_large_maxsim (separate chunk cache).
  --methods rerank      cross-encoder rerank of top-50 candidates
                        (config baselines.reranker.candidate_source:
                        bm25|e5|union), ONNX, batched, resumable per query.
  --long-context        OPTIONAL, off by default: long-context embedder via
                        transformers. RAM WARNING printed; needs the heavy
                        optional deps. Also requires --methods longctx.
  --llm-scorer          OPTIONAL, off by default: LLM relevance scoring on
                        the candidate pool only, order-blinded (shuffled,
                        no method labels). Also requires --methods llm.
                        Uses the answering backend from config.
"""
import argparse
import json
import math
import os
import re
import sys
import time
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as cm

TOKEN_RE = re.compile(r"[a-z0-9]+")


def save_rankings(cfg, method, by_q):
    p = os.path.join(cm.out_dir(cfg), "baseline_rankings.json")
    all_r = {}
    if os.path.exists(p):
        with open(p) as f:
            all_r = json.load(f)
    all_r[method] = by_q
    cm.write_json(p, all_r)
    print(f"saved method {method!r} ({len(by_q)} queries) -> {p}")


def load_rankings(cfg):
    p = os.path.join(cm.resolve(cfg["paths"]["output_dir"]),
                     "baseline_rankings.json")
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {}


# ---------------------------------------------------------------------- BM25
def bm25_rankings(cfg, data, corpus, queries):
    k1, b = cfg["baselines"]["bm25"]["k1"], cfg["baselines"]["bm25"]["b"]
    docs = [TOKEN_RE.findall(cm.contract_text(data, i).lower()) for i in corpus]
    counters = [Counter(d) for d in docs]
    doc_lens = np.array([len(d) for d in docs], dtype=float)
    avgdl = doc_lens.mean()
    df = Counter()
    for c in counters:
        df.update(c.keys())
    n = len(docs)
    idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}
    out = {}
    for q in queries:
        scores = np.zeros(n)
        for t in set(TOKEN_RE.findall(q["text"].lower())):
            if t not in idf:
                continue
            tf = np.array([c.get(t, 0) for c in counters], dtype=float)
            scores += idf[t] * tf * (k1 + 1) / (tf + k1 * (1 - b + b * doc_lens / avgdl))
        out[q["id"]] = cm.rank_from_scores(scores, corpus, q["id"])
    return out


# ------------------------------------------------------------------ ONNX E5
def load_tokenizer(model_name_or_dir):
    """Prefer the light `tokenizers` lib; fall back to transformers."""
    try:
        from tokenizers import Tokenizer
        path = model_name_or_dir
        if os.path.isdir(path):
            return ("tokenizers", Tokenizer.from_file(
                os.path.join(path, "tokenizer.json")))
        from huggingface_hub import hf_hub_download
        return ("tokenizers", Tokenizer.from_file(
            hf_hub_download(model_name_or_dir, "tokenizer.json")))
    except Exception:
        from transformers import AutoTokenizer
        return ("transformers", AutoTokenizer.from_pretrained(model_name_or_dir))


def encode_ids(tok, text):
    kind, t = tok
    if kind == "tokenizers":
        return t.encode(text, add_special_tokens=False).ids
    return t(text, add_special_tokens=False)["input_ids"]


def special_ids(tok):
    kind, t = tok
    if kind == "transformers":
        return t.cls_token_id, t.sep_token_id, (t.pad_token_id or 0)
    # BERT-family vocab (E5 / MiniLM): [CLS]=101 [SEP]=102 [PAD]=0
    def tid(s, default):
        i = t.token_to_id(s)
        return default if i is None else i
    return tid("[CLS]", 101), tid("[SEP]", 102), tid("[PAD]", 0)


def onnx_session(path, threads=0):
    import onnxruntime as ort
    so = ort.SessionOptions()
    if threads:
        so.intra_op_num_threads = threads
    so.inter_op_num_threads = 1
    return ort.InferenceSession(path, so, providers=["CPUExecutionProvider"])


def embed_windows(sess, tok, windows, batch):
    """windows: id lists WITH special tokens. Mean-pool + L2-normalise."""
    _, _, pad = special_ids(tok)
    vecs = []
    for s in range(0, len(windows), batch):
        chunk = windows[s:s + batch]
        maxlen = max(len(w) for w in chunk)
        ids = np.array([w + [pad] * (maxlen - len(w)) for w in chunk],
                       dtype=np.int64)
        attn = np.array([[1] * len(w) + [0] * (maxlen - len(w)) for w in chunk],
                        dtype=np.int64)
        hidden = sess.run(["last_hidden_state"],
                          {"input_ids": ids, "attention_mask": attn})[0]
        mask = attn[:, :, None].astype(np.float32)
        emb = (hidden * mask).sum(1) / mask.sum(1).clip(min=1e-9)
        emb /= np.linalg.norm(emb, axis=1, keepdims=True) + 1e-12
        vecs.append(emb.astype(np.float32))
    return np.vstack(vecs) if vecs else np.zeros((0, 0), dtype=np.float32)


def e5_rankings(cfg, data, corpus, queries, use_int8, limit_contracts=None,
                config_key="e5"):
    ec = cfg["baselines"][config_key]
    model_path = cm.resolve(ec["onnx_int8"] if use_int8 else ec["onnx_fp32"])
    if not os.path.exists(model_path):
        raise SystemExit(f"E5 ONNX not found: {model_path}. Copy/export it "
                         f"(see README) or fix config baselines.{config_key} paths.")
    tok = load_tokenizer(ec["model_name"])
    sess = onnx_session(model_path, ec.get("threads", 0))
    cls, sep, _ = special_ids(tok)
    prefix = encode_ids(tok, "passage: ")
    content = ec["max_len"] - len(prefix) - 2
    stride = content - ec.get("stride_tokens", 0)
    cache_name = ec.get("cache_dir") or "e5_chunks"
    if use_int8:
        cache_name += "_int8"
    cache = cm.out_dir(cfg, cache_name)
    todo = corpus[:limit_contracts] if limit_contracts else corpus
    chunk_vecs = {}
    t0 = time.time()
    for n, idx in enumerate(todo):
        p = os.path.join(cache, f"{idx}.npz")
        if os.path.exists(p):
            chunk_vecs[idx] = np.load(p)["vecs"]
            continue
        ids = encode_ids(tok, cm.contract_text(data, idx))
        windows = [[cls] + prefix + ids[s:s + content] + [sep]
                   for s in range(0, max(len(ids), 1), stride)]
        vecs = embed_windows(sess, tok, windows, ec["batch_size"])
        np.savez_compressed(p, vecs=vecs)
        chunk_vecs[idx] = vecs
        if (n + 1) % 25 == 0:
            print(f"  e5 embedded {n + 1}/{len(todo)} contracts "
                  f"({time.time() - t0:.0f}s elapsed)", flush=True)
    if limit_contracts:
        print(f"e5 smoke: embedded {len(todo)} contracts, "
              f"{sum(len(v) for v in chunk_vecs.values())} chunks; "
              "not writing rankings")
        return None
    out = {}
    for q in queries:
        qw = [[cls] + encode_ids(tok, "query: " + q["text"])[:ec["max_len"] - 2]
              + [sep]]
        qv = embed_windows(sess, tok, qw, 1)[0]
        scores = np.array([float((chunk_vecs[i] @ qv).max()) for i in corpus])
        out[q["id"]] = cm.rank_from_scores(scores, corpus, q["id"])
    return out


# ------------------------------------------------------------------ reranker
def _e5_windows(cfg, tok, text):
    ec = cfg["baselines"]["e5"]
    cls, sep, _ = special_ids(tok)
    prefix = encode_ids(tok, "passage: ")
    content = ec["max_len"] - len(prefix) - 2
    stride = content - ec.get("stride_tokens", 0)
    ids = encode_ids(tok, text)
    return ids, [(s, ids[s:s + content])
                 for s in range(0, max(len(ids), 1), stride)]


def rerank_rankings(cfg, data, corpus, queries):
    """Protocol §8.4: rerank E5 top-50; cross-encoder scores query vs the
    contract's top-3 chunks by E5 similarity; contract score = max chunk
    score; outside-pool contracts keep E5 order below the pool."""
    rc = cfg["baselines"]["reranker"]
    existing = load_rankings(cfg)
    if "e5_maxsim" not in existing and "e5_maxsim_int8" not in existing:
        raise SystemExit("rerank needs e5 rankings first (run --methods e5)")
    e5_name = "e5_maxsim" if "e5_maxsim" in existing else "e5_maxsim_int8"
    onnx_path = cm.resolve(rc["onnx_path"])
    if not os.path.exists(onnx_path):
        raise SystemExit(
            f"cross-encoder ONNX not found: {onnx_path}. Export it once "
            "(heavy deps, see README 'Cross-encoder export') or fix config.")
    tok = load_tokenizer(cm.resolve(rc["tokenizer_dir"]))
    sess = onnx_session(onnx_path)
    cls, sep, pad = special_ids(tok)
    # E5 chunk vectors + query vectors to pick top-3 chunks per candidate
    ec = cfg["baselines"]["e5"]
    e5_sess = onnx_session(cm.resolve(
        ec["onnx_int8"] if e5_name.endswith("int8") else ec["onnx_fp32"]))
    e5_tok = load_tokenizer(ec["model_name"])
    chunk_cache = cm.out_dir(cfg, "e5_chunks_int8" if e5_name.endswith("int8")
                             else "e5_chunks")
    cache = cm.out_dir(cfg, "rerank_scores")
    out = {}
    for q in queries:
        cand = existing[e5_name][q["id"]][:rc["top_k"]]
        p = os.path.join(cache, f"{q['id']}.json")
        if os.path.exists(p):
            scored = json.load(open(p))
            if set(map(int, scored)) >= set(cand):
                ranked = sorted(cand, key=lambda i: (-scored[str(i)], i))
                out[q["id"]] = ranked + [i for i in existing[e5_name][q["id"]]
                                         if i not in cand]
                continue
        qw = [[cls] + encode_ids(e5_tok, "query: " + q["text"])[:510] + [sep]]
        qv = embed_windows(e5_sess, e5_tok, qw, 1)[0]
        qids = encode_ids(tok, q["text"])[:128]
        pairs, pair_owner = [], []
        for idx in cand:
            vecs = np.load(os.path.join(chunk_cache, f"{idx}.npz"))["vecs"]
            top = np.argsort(-(vecs @ qv))[:rc.get("top_chunks", 3)]
            _, windows = _e5_windows(cfg, e5_tok, cm.contract_text(data, idx))
            for ci in top:
                dids = windows[int(ci)][1]
                seq = ([cls] + qids + [sep] + dids)[:rc["max_len"] - 1] + [sep]
                pairs.append(seq)
                pair_owner.append(idx)
        scores = {}
        for s0 in range(0, len(pairs), rc["batch_size"]):
            chunk = pairs[s0:s0 + rc["batch_size"]]
            maxlen = max(len(w) for w in chunk)
            ids = np.array([w + [pad] * (maxlen - len(w)) for w in chunk],
                           dtype=np.int64)
            attn = np.array([[1] * len(w) + [0] * (maxlen - len(w))
                             for w in chunk], dtype=np.int64)
            feed = {"input_ids": ids, "attention_mask": attn}
            if "token_type_ids" in {i.name for i in sess.get_inputs()}:
                feed["token_type_ids"] = np.zeros_like(ids)
            logits = sess.run(None, feed)[0]
            vals = logits[:, 0] if logits.ndim == 2 else logits.ravel()
            for idx, v in zip(pair_owner[s0:s0 + rc["batch_size"]], vals):
                scores[str(idx)] = max(scores.get(str(idx), -1e9), float(v))
        cm.write_json(p, scores)
        ranked = sorted(cand, key=lambda i: (-scores[str(i)], i))
        out[q["id"]] = ranked + [i for i in existing[e5_name][q["id"]]
                                 if i not in cand]
        print(f"  rerank {q['id']}: {len(cand)} candidates x "
              f"top-{rc.get('top_chunks', 3)} chunks", flush=True)
    return out


# ------------------------------------------------------- optional: long-ctx
def longctx_rankings(cfg, data, corpus, queries):
    lc = cfg["baselines"]["long_context"]
    print("RAM WARNING: long-context embedder loads a full transformer in "
          "fp32 on CPU; expect several GB RAM and slow throughput on 16GB. "
          "This is optional and off by default.", flush=True)
    import torch  # heavy optional dep, imported only behind the flag
    from transformers import AutoModel, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(lc["model_name"], trust_remote_code=True)
    model = AutoModel.from_pretrained(lc["model_name"], trust_remote_code=True)
    model.eval()

    def embed(texts):
        vecs = []
        with torch.no_grad():
            for s in range(0, len(texts), lc["batch_size"]):
                enc = tok(texts[s:s + lc["batch_size"]], padding=True,
                          truncation=True, max_length=lc["max_len"],
                          return_tensors="pt")
                h = model(**enc).last_hidden_state
                m = enc["attention_mask"][:, :, None].float()
                v = (h * m).sum(1) / m.sum(1).clip(min=1e-9)
                vecs.append((v / v.norm(dim=1, keepdim=True)).numpy())
        return np.vstack(vecs)

    cache = cm.out_dir(cfg, "longctx_chunks")
    doc_vec = {}
    for idx in corpus:  # one vector per contract (long context, truncated)
        p = os.path.join(cache, f"{idx}.npy")
        if os.path.exists(p):
            doc_vec[idx] = np.load(p)
        else:
            doc_vec[idx] = embed([cm.contract_text(data, idx)])[0]
            np.save(p, doc_vec[idx])
    mat = np.vstack([doc_vec[i] for i in corpus])
    out = {}
    for q in queries:
        qv = embed([q["text"]])[0]
        out[q["id"]] = cm.rank_from_scores(mat @ qv, corpus, q["id"])
    return out


# ------------------------------------------------------- optional: LLM scorer
def llm_rankings(cfg, data, corpus, queries, allow_mock):
    import answer_queries as aq
    lc = cfg["baselines"]["llm_scorer"]
    existing = load_rankings(cfg)
    # B/C rankings recomputed from stored query answers (rarity coverage)
    dims = cm.load_dims(cfg)
    dev_set = set(cm.load_corpus(cfg)[1])
    passage = cm.passage_bits(cfg, corpus, dev_set, dims)
    idf = cm.idf_from_prevalence(passage)
    for cond in ("B", "C"):
        by_q = {}
        for q in queries:
            p = os.path.join(cm.resolve(cfg["paths"]["output_dir"]),
                             "query_answers", cond, f"{q['id']}.json")
            if os.path.exists(p):
                bits = np.array(json.load(open(p))["bits"], dtype=int)
                by_q[q["id"]] = cm.rank_from_scores(
                    cm.coverage_scores(bits, passage, idf), corpus, q["id"])
        if by_q:
            existing[cond] = by_q
    pool_src = [m for m in lc.get("pool_sources", ["B", "C", "bm25", "e5_maxsim"])
                if m in existing]
    if not pool_src:
        raise SystemExit("llm scorer needs B/C answers and/or bm25/e5 "
                         "rankings for the candidate pool first")
    print(f"llm pool sources: {pool_src} (top-{lc['candidate_top_k']} each; "
          "pool-restricted metrics, reported separately per protocol)")
    backend = aq.make_backend(cfg, cfg["answering"]["backend"], allow_mock)
    rng = np.random.default_rng(lc["seed"])
    cache = cm.out_dir(cfg, "llm_scores")
    out = {}
    for q in queries:
        cand = []
        for s in pool_src:
            for idx in existing[s][q["id"]][:lc["candidate_top_k"]]:
                if idx not in cand:
                    cand.append(idx)
        p = os.path.join(cache, f"{q['id']}.json")
        scores = json.load(open(p)) if os.path.exists(p) else {}
        order = list(cand)
        rng.shuffle(order)  # order-blinded: no method/rank labels shown
        for idx in order:
            if str(idx) in scores:
                continue
            excerpt = cm.contract_text(data, idx)[:lc["doc_chars"]]
            user = (f"Search request: \"{q['text']}\"\n\nContract excerpt:\n"
                    f"{excerpt}\n\nRate how well this contract matches the "
                    "request: 0 = no match, 1 = partial, 2 = good, "
                    "3 = exact. Reply with ONLY the number.")
            r = backend.complete("You rate contract search relevance.",
                                 user, 0.0, 8, cfg["answering"]["timeout_s"])
            m = re.search(r"[0-3]", r["text"])
            scores[str(idx)] = int(m.group(0)) if m else 0
            cm.write_json(p, scores)  # checkpoint every candidate
        ranked = sorted(cand, key=lambda i: (-scores[str(i)], i))
        rest = [i for i in existing[pool_src[0]][q["id"]] if i not in cand]
        out[q["id"]] = ranked + rest
        print(f"  llm {q['id']}: {len(cand)} candidates scored", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config")
    ap.add_argument("--queries")
    ap.add_argument("--methods", default="bm25",
                    help="comma list: bm25,e5,e5large,rerank,longctx,llm")
    ap.add_argument("--int8", action="store_true",
                    help="E5: use int8 ONNX (config baselines.e5.onnx_int8)")
    ap.add_argument("--e5-large", action="store_true",
                    help="enable optional larger dense baseline "
                         "(config baselines.e5_large; RAM/time heavy)")
    ap.add_argument("--long-context", action="store_true",
                    help="enable optional long-context embedder (RAM-heavy)")
    ap.add_argument("--llm-scorer", action="store_true",
                    help="enable optional LLM relevance scorer (candidate pool)")
    ap.add_argument("--allow-mock", action="store_true")
    ap.add_argument("--limit-contracts", type=int, default=None,
                    help="smoke: embed only first N contracts (e5), no rankings")
    ap.add_argument("--limit-queries", type=int, default=None)
    args = ap.parse_args()

    cfg = cm.load_config(args.config)
    dims = cm.load_dims(cfg, args.queries)
    queries = cm.load_queries(cfg, args.queries, dims)
    if args.limit_queries:
        queries = queries[:args.limit_queries]
    data, dev, test, corpus = cm.load_corpus(cfg)
    methods = args.methods.split(",")

    if "bm25" in methods:
        t0 = time.time()
        save_rankings(cfg, "bm25", bm25_rankings(cfg, data, corpus, queries))
        print(f"bm25 done in {time.time() - t0:.0f}s")
    if "e5" in methods:
        use_int8 = args.int8 or cfg["baselines"]["e5"].get("use_int8", False)
        r = e5_rankings(cfg, data, corpus, queries, use_int8,
                        args.limit_contracts)
        if r is not None:
            save_rankings(cfg, "e5_maxsim_int8" if use_int8 else "e5_maxsim", r)
    if "e5large" in methods:
        lc = cfg["baselines"].get("e5_large")
        if not lc:
            raise SystemExit("baselines.e5_large missing from config "
                             "(see README section 3a)")
        if not (args.e5_large or lc.get("enabled")):
            raise SystemExit("e5large is off by default: pass --e5-large "
                             "(RAM/time warning in README section 3a)")
        use_int8 = args.int8 or lc.get("use_int8", False)
        r = e5_rankings(cfg, data, corpus, queries, use_int8,
                        args.limit_contracts, config_key="e5_large")
        if r is not None:
            save_rankings(cfg, "e5_large_maxsim_int8" if use_int8
                          else "e5_large_maxsim", r)
    if "rerank" in methods:
        save_rankings(cfg, "rerank_top50", rerank_rankings(cfg, data, corpus, queries))
    if "longctx" in methods:
        if not (args.long_context or cfg["baselines"]["long_context"]["enabled"]):
            raise SystemExit("longctx is off by default: pass --long-context "
                             "(RAM warning applies)")
        save_rankings(cfg, "longctx", longctx_rankings(cfg, data, corpus, queries))
    if "llm" in methods:
        if not (args.llm_scorer or cfg["baselines"]["llm_scorer"]["enabled"]):
            raise SystemExit("llm scorer is off by default: pass --llm-scorer")
        save_rankings(cfg, "llm_scorer",
                      llm_rankings(cfg, data, corpus, queries, args.allow_mock))


if __name__ == "__main__":
    main()
