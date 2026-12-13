#!/usr/bin/env python3
"""Shared loading / metrics for the CUAD retrieval-v2 experiment.

Dimension order is NEVER hardcoded here: it is read from queries.json
(dim_order / dimensions / categories, in that precedence) and cross-checked
against the v5.1 question bank filtered to the 32 binary categories. If
queries.json does not exist yet, the bank order is used and a warning is
printed. Intended bits are read from queries.json; if absent they are
derived from intended_categories and the dimension order.
"""
import hashlib
import json
import math
import os
import sys

import numpy as np

CODE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CODE_DIR)  # cuad-retrieval-v2/


def resolve(path):
    """Absolute as-is; relative: cwd first if it exists there (CLI args),
    else relative to cuad-retrieval-v2/ (config paths)."""
    if path is None:
        return None
    if os.path.isabs(path):
        return path
    if os.path.exists(path):
        return os.path.abspath(path)
    return os.path.normpath(os.path.join(ROOT, path))


def load_config(path=None):
    path = path or os.path.join(CODE_DIR, "config.json")
    with open(path) as f:
        cfg = json.load(f)
    cfg["_config_path"] = os.path.abspath(path)
    return cfg


def out_dir(cfg, *parts):
    d = os.path.join(resolve(cfg["paths"]["output_dir"]), *parts)
    os.makedirs(d, exist_ok=True)
    return d


def warn(msg):
    print(f"WARNING: {msg}", file=sys.stderr, flush=True)


# ---------------------------------------------------------------- bank / dims
def load_bank(cfg):
    """Return (all41_categories, {category: detail}) from the v5.1 bank."""
    with open(resolve(cfg["paths"]["question_bank"])) as f:
        bank = json.load(f)
    qs = bank["questions"] if isinstance(bank, dict) else bank
    cats = [q["category"] for q in qs]
    detail = {q["category"]: q.get("detail", "") for q in qs}
    return cats, detail


def binary_dims_from_bank(cfg):
    cats, _ = load_bank(cfg)
    excluded = set(cfg["value_categories_excluded_from_32"])
    dims = [c for c in cats if c not in excluded]
    if len(dims) != 32:
        warn(f"bank yields {len(dims)} binary dims, expected 32: {dims}")
    return dims


def _queries_payload(cfg, queries_path=None):
    p = resolve(queries_path or cfg["paths"]["queries_json"])
    if not os.path.exists(p):
        return None, p
    with open(p) as f:
        return json.load(f), p


def load_dims(cfg, queries_path=None):
    """Dimension order: queries.json first, bank as cross-check/fallback."""
    bank_dims = binary_dims_from_bank(cfg)
    payload, p = _queries_payload(cfg, queries_path)
    if payload is None:
        warn(f"{p} not found; using v5.1 bank order for the 32 dims. "
             "Re-run once the frozen queries.json exists.")
        return bank_dims
    dims = None
    if isinstance(payload, dict):
        for key in ("dimension_order", "dim_order", "dimensions",
                    "categories", "binary_categories"):
            if isinstance(payload.get(key), list) and payload[key]:
                dims = list(payload[key])
                break
    if dims is None:
        warn("queries.json has no dim_order list; using v5.1 bank order.")
        return bank_dims
    if set(dims) != set(bank_dims):
        warn(f"queries.json dim set differs from bank binary-32.\n"
             f"  only in queries.json: {sorted(set(dims) - set(bank_dims))}\n"
             f"  only in bank:         {sorted(set(bank_dims) - set(dims))}\n"
             "  Proceeding with queries.json order (frozen protocol wins).")
    elif dims != bank_dims:
        warn("queries.json dim ORDER differs from bank order; "
             "using queries.json order everywhere.")
    return dims


def load_queries(cfg, queries_path=None, dims=None):
    """Return list of dicts: id, text, intended_categories, intended_bits
    (np array aligned to dims), stratum, split, flags, raw."""
    dims = dims or load_dims(cfg, queries_path)
    payload, p = _queries_payload(cfg, queries_path)
    if payload is None:
        raise FileNotFoundError(
            f"queries file not found: {p}. It is produced by the protocol "
            "worker; for smoke tests pass --queries smoke/queries_smoke.json")
    raw_list = payload["queries"] if isinstance(payload, dict) else payload
    dim_idx = {c: j for j, c in enumerate(dims)}
    queries, seen = [], set()
    for i, q in enumerate(raw_list):
        qid = str(q.get("id") or q.get("qid") or f"q{i:03d}")
        if qid in seen:
            raise ValueError(f"duplicate query id {qid}")
        seen.add(qid)
        text = q.get("text") or q.get("query") or ""
        cats = list(q.get("intended_categories") or q.get("categories") or [])
        bits = q.get("intended_bits")
        if bits is not None:
            bits = np.array([int(b) for b in bits], dtype=int)
            if len(bits) != len(dims):
                raise ValueError(f"{qid}: intended_bits len {len(bits)} != {len(dims)} dims")
            derived = {dims[j] for j in np.where(bits == 1)[0]}
            if cats and derived != set(cats):
                warn(f"{qid}: intended_bits {sorted(derived)} != "
                     f"intended_categories {sorted(cats)}; bits win.")
            cats = sorted(derived, key=lambda c: dim_idx[c])
        else:
            bits = np.zeros(len(dims), dtype=int)
            for c in cats:
                if c not in dim_idx:
                    raise ValueError(f"{qid}: intended category {c!r} not in dims")
                bits[dim_idx[c]] = 1
        flags = q.get("flags") or {}
        if isinstance(flags, list):
            flags = {f: True for f in flags}
        for extra in ("verbatim_name", "replaceable", "clause_count"):
            if extra in q:
                flags.setdefault(extra, q[extra])
        queries.append({"id": qid, "text": text, "intended_categories": cats,
                        "intended_bits": bits, "stratum": q.get("stratum"),
                        "split": q.get("split"), "flags": flags, "raw": q})
    return queries


def is_primary(q):
    """Stress/negation queries are excluded from primary aggregates."""
    f = q.get("flags") or {}
    return not any(f.get(k) for k in
                   ("stress", "negation", "exclude_from_primary", "stress_subset"))


# ---------------------------------------------------------------- corpus / GT
def load_corpus(cfg):
    with open(resolve(cfg["paths"]["cuad_json"])) as f:
        data = json.load(f)["data"]
    with open(resolve(cfg["paths"]["split_json"])) as f:
        split = json.load(f)
    dev, test = list(split["dev"]), list(split["test"])
    corpus = sorted(dev + test)
    exp = cfg["corpus"]
    if len(dev) != exp["dev_n_expected"] or len(test) != exp["test_n_expected"]:
        warn(f"split sizes dev={len(dev)} test={len(test)}, expected "
             f"{exp['dev_n_expected']}/{exp['test_n_expected']}")
    if any(i < 100 for i in corpus):
        warn("corpus contains first-100 (contaminated) indices!")
    return data, dev, test, corpus


def contract_text(data, idx):
    return data[idx]["paragraphs"][0]["context"]


def gt_bits(data, idx, dims):
    """GT rule: category present iff is_impossible is false and >=1
    non-empty answer. Category = qa id split '__'[1]."""
    present = set()
    for qa in data[idx]["paragraphs"][0]["qas"]:
        if qa.get("is_impossible"):
            continue
        if any((a.get("text") or "").strip() for a in qa.get("answers", [])):
            present.add(qa["id"].split("__")[1])
    return np.array([1 if d in present else 0 for d in dims], dtype=int), present


def gt_matrix(data, indices, dims):
    return np.vstack([gt_bits(data, i, dims)[0] for i in indices])


def passage_bits(cfg, indices, dev_set, dims):
    """v5.1 predicted bits per contract, aligned to dims.
    Answer files: {contract_index, title, answers:[{category, answer, evidence}]}"""
    rows, missing = [], []
    for idx in indices:
        pat = (cfg["paths"]["answers_dev_pattern"] if idx in dev_set
               else cfg["paths"]["answers_test_pattern"])
        p = os.path.join(resolve(cfg["paths"]["answers_dir"]), pat.format(idx=idx))
        if not os.path.exists(p):
            missing.append(idx)
            rows.append(np.zeros(len(dims), dtype=int))
            continue
        with open(p) as f:
            ans = json.load(f)
        by_cat = {a["category"]: str(a.get("answer", "")).strip().lower()
                  for a in ans["answers"]}
        rows.append(np.array([1 if by_cat.get(d) == "yes" else 0 for d in dims],
                             dtype=int))
    if missing:
        warn(f"missing v5.1 answer files for {len(missing)} contracts: {missing[:10]}")
    return np.vstack(rows)


def qrels_for(cfg, queries, corpus, gt):
    """Graded qrels: grade = # intended categories present (GT).
    If config paths.qrels_json is set and exists, it overrides:
    {qid: {contract_index: grade}}."""
    p = cfg["paths"].get("qrels_json")
    if p and os.path.exists(resolve(p)):
        with open(resolve(p)) as f:
            raw = json.load(f)
        return {qid: {int(k): int(v) for k, v in d.items()}
                for qid, d in raw.items()}
    pos = {idx: j for j, idx in enumerate(corpus)}
    out = {}
    for q in queries:
        grades = gt @ q["intended_bits"]
        out[q["id"]] = {corpus[j]: int(grades[j]) for j in range(len(corpus))}
    return out


# ---------------------------------------------------------------- ranking
TIE_SEED = 20261213


def rank_from_scores(scores, corpus, query_id=None, tie_break="sha"):
    """Protocol §5 tie-break: score desc, then ascending SHA-256 hex of
    "20261213|<query_id>|<contract_index>". tie_break="index" is the
    sensitivity variant (contract index ascending)."""
    if tie_break == "sha" and query_id is not None:
        order = sorted(
            range(len(corpus)),
            key=lambda j: (-float(scores[j]),
                           hashlib.sha256(
                               f"{TIE_SEED}|{query_id}|{corpus[j]}".encode()
                           ).hexdigest()))
    else:
        order = sorted(range(len(corpus)),
                       key=lambda j: (-float(scores[j]), corpus[j]))
    return [corpus[j] for j in order]


def coverage_scores(query_bits, passage, idf=None):
    q = np.asarray(query_bits, dtype=float)
    if q.sum() == 0:
        return np.zeros(passage.shape[0])
    w = q if idf is None else q * idf
    return (passage @ w) / w.sum()


def idf_from_prevalence(passage):
    """Rarity weights from predicted-bit prevalence on the corpus:
    idf_d = log((N+1)/(df_d+1)) + 1."""
    n = passage.shape[0]
    df = passage.sum(axis=0).astype(float)
    return np.log((n + 1.0) / (df + 1.0)) + 1.0


def cosine_scores(query_bits, passage):
    q = np.asarray(query_bits, dtype=float)
    nq = np.linalg.norm(q)
    if nq == 0:
        return np.zeros(passage.shape[0])
    denom = np.linalg.norm(passage, axis=1) * nq
    return np.where(denom > 0, (passage @ q) / np.maximum(denom, 1e-12), 0.0)


# ---------------------------------------------------------------- metrics
def query_metrics(ranking, qrel, n_intended):
    """Protocol §6: nDCG@10 gain 2^grade-1; Recall@10/20, P@5, MRR and
    strict P@3 are all STRICT-relevant (grade == n_intended) based.
    Grade>=1 variants kept as *_graded extras."""
    grades = [qrel.get(idx, 0) for idx in ranking]
    strict = [1 if (n_intended > 0 and g == n_intended) else 0 for g in grades]
    n_strict = sum(1 for g in qrel.values() if n_intended > 0 and g == n_intended)
    n_rel = sum(1 for g in qrel.values() if g >= 1)

    def dcg(gs, k):
        return sum((2 ** g - 1) / math.log2(r + 1)
                   for r, g in enumerate(gs[:k], 1))

    ideal = sorted(qrel.values(), reverse=True)
    idcg = dcg(ideal, 10)
    mrr = next((1.0 / r for r, s_ in enumerate(strict, 1) if s_), 0.0)
    return {
        "nDCG@10": dcg(grades, 10) / idcg if idcg else 0.0,
        "Recall@10": sum(strict[:10]) / n_strict if n_strict else 0.0,
        "Recall@20": sum(strict[:20]) / n_strict if n_strict else 0.0,
        "P@5": sum(strict[:5]) / 5,
        "MRR": mrr,
        "strict_P@3": sum(strict[:3]) / 3,
        "Recall@10_graded": (sum(1 for g in grades[:10] if g >= 1) / n_rel
                             if n_rel else 0.0),
        "n_relevant": n_rel, "n_strict": n_strict,
    }


METRIC_KEYS = ["nDCG@10", "Recall@10", "Recall@20", "P@5", "MRR", "strict_P@3"]


def _resample_idx(n, iters, rng, strata=None):
    """Protocol §7: stratified by stratum when strata given."""
    if not strata:
        return rng.integers(0, n, size=(iters, n))
    groups = {}
    for j, s_ in enumerate(strata):
        groups.setdefault(s_, []).append(j)
    parts = []
    for members in groups.values():
        m = np.array(members)
        parts.append(m[rng.integers(0, len(m), size=(iters, len(m)))])
    return np.hstack(parts)


def bootstrap_ci(values, iters, rng, strata=None):
    v = np.asarray(values, dtype=float)
    if len(v) == 0:
        return {"mean": None, "ci95": [None, None], "n": 0}
    idx = _resample_idx(len(v), iters, rng, strata)
    means = v[idx].mean(axis=1)
    return {"mean": float(v.mean()),
            "ci95": [float(np.percentile(means, 2.5)),
                     float(np.percentile(means, 97.5))],
            "n": int(len(v))}


def paired_bootstrap(a, b, iters, rng, strata=None):
    """Paired stratified bootstrap of mean(a-b); p with +1/(B+1) correction
    (protocol §7)."""
    d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    if len(d) == 0:
        return {"mean_diff": None, "ci95": [None, None], "p_two_sided": None, "n": 0}
    idx = _resample_idx(len(d), iters, rng, strata)
    means = d[idx].mean(axis=1)
    p = 2.0 * min((float((means <= 0).sum()) + 1) / (iters + 1),
                  (float((means >= 0).sum()) + 1) / (iters + 1))
    return {"mean_diff": float(d.mean()),
            "ci95": [float(np.percentile(means, 2.5)),
                     float(np.percentile(means, 97.5))],
            "p_two_sided": min(p, 1.0), "n": int(len(d))}


def prf(pred_bits, gold_bits):
    """Micro + macro P/R/F1 for query encoding (rows = queries)."""
    p, g = np.asarray(pred_bits), np.asarray(gold_bits)
    tp = int(((p == 1) & (g == 1)).sum())
    fp = int(((p == 1) & (g == 0)).sum())
    fn = int(((p == 0) & (g == 1)).sum())
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    per_dim = []
    for j in range(p.shape[1]):
        tpj = int(((p[:, j] == 1) & (g[:, j] == 1)).sum())
        fpj = int(((p[:, j] == 1) & (g[:, j] == 0)).sum())
        fnj = int(((p[:, j] == 0) & (g[:, j] == 1)).sum())
        pj = tpj / (tpj + fpj) if tpj + fpj else 0.0
        rj = tpj / (tpj + fnj) if tpj + fnj else 0.0
        per_dim.append(2 * pj * rj / (pj + rj) if pj + rj else 0.0)
    per_query_f1 = []
    for i in range(p.shape[0]):
        tpi = int(((p[i] == 1) & (g[i] == 1)).sum())
        fpi = int(((p[i] == 1) & (g[i] == 0)).sum())
        fni = int(((p[i] == 0) & (g[i] == 1)).sum())
        per_query_f1.append(2 * tpi / (2 * tpi + fpi + fni)
                            if 2 * tpi + fpi + fni else 1.0)
    return {"micro": {"P": prec, "R": rec, "F1": f1, "TP": tp, "FP": fp, "FN": fn},
            "macro_F1_per_query": float(np.mean(per_query_f1)) if per_query_f1 else 0.0,
            "macro_F1_per_dim": float(np.mean(per_dim)) if per_dim else 0.0,
            "exact_match_rate": float(np.mean([bool((p[i] == g[i]).all())
                                               for i in range(p.shape[0])]))
            if p.shape[0] else 0.0,
            "per_query_F1": per_query_f1}


def sha256_text(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def write_json(path, obj):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1)
    os.replace(tmp, path)  # atomic: a killed run never leaves half a file
