#!/usr/bin/env python3
"""Scoring: A/B/C rankings + any baseline rankings, graded qrels metrics,
query-encoding P/R/F1, bootstrap 95% CIs, paired bootstrap B-vs-C and
B-vs-baselines. Writes outputs/scores.json + outputs/scores.md
(per-query table in both).

Ranking rules for A/B/C (frozen): rarity-weighted coverage PRIMARY
(IDF from predicted-bit prevalence on the 410 corpus), unweighted coverage
and cosine as sensitivity analyses. A = hand-set intended bits (ceiling),
B = asymmetric query bank answers, C = passage-side questions on query text.
Baseline rankings are read from outputs/baseline_rankings.json if present
({method: {qid: [contract_index, ...]}}), produced by baselines.py.
Stress/negation-flagged queries are excluded from primary aggregates and
reported separately.
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as cm


def load_condition_bits(cfg, cond, queries, dims):
    bits, missing = {}, []
    for q in queries:
        p = os.path.join(cm.resolve(cfg["paths"]["output_dir"]),
                         "query_answers", cond, f"{q['id']}.json")
        if not os.path.exists(p):
            missing.append(q["id"])
            continue
        with open(p) as f:
            rec = json.load(f)
        if rec.get("dims") != dims:
            cm.warn(f"{cond}/{q['id']}: stored dims differ from current dims; "
                    "remapping by category name.")
            by = dict(zip(rec["dims"], rec["bits"]))
            bits[q["id"]] = np.array([by.get(d, 0) for d in dims], dtype=int)
        else:
            bits[q["id"]] = np.array(rec["bits"], dtype=int)
    return bits, missing


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config")
    ap.add_argument("--queries")
    ap.add_argument("--bootstrap", type=int, default=None)
    ap.add_argument("--allow-missing", action="store_true",
                    help="score with whatever B/C answers exist (smoke/partial)")
    args = ap.parse_args()

    cfg = cm.load_config(args.config)
    dims = cm.load_dims(cfg, args.queries)
    queries = cm.load_queries(cfg, args.queries, dims)
    data, dev, test, corpus = cm.load_corpus(cfg)
    gt = cm.gt_matrix(data, corpus, dims)
    passage = cm.passage_bits(cfg, corpus, set(dev), dims)
    qrels = cm.qrels_for(cfg, queries, corpus, gt)
    idf = cm.idf_from_prevalence(passage)

    cond_bits = {"A": {q["id"]: q["intended_bits"] for q in queries}}
    for cond in ("B", "C"):
        bits, missing = load_condition_bits(cfg, cond, queries, dims)
        if missing and not args.allow_missing:
            raise SystemExit(f"condition {cond}: {len(missing)} queries not "
                             f"answered yet (e.g. {missing[:5]}). Run "
                             "answer_queries.py first, or --allow-missing.")
        if missing:
            cm.warn(f"condition {cond}: scoring {len(bits)}/{len(queries)} queries")
        cond_bits[cond] = bits

    # rankings[method][qid] = [contract_idx, ...]
    rankings = {}
    for cond, bits_by_q in cond_bits.items():
        for rule in ("rarity_weighted_coverage", "unweighted_coverage", "cosine"):
            name = f"{cond}_{rule}"
            rankings[name] = {}
            for q in queries:
                if q["id"] not in bits_by_q:
                    continue
                qb = bits_by_q[q["id"]]
                if rule == "rarity_weighted_coverage":
                    s = cm.coverage_scores(qb, passage, idf)
                elif rule == "unweighted_coverage":
                    s = cm.coverage_scores(qb, passage)
                else:
                    s = cm.cosine_scores(qb, passage)
                rankings[name][q["id"]] = cm.rank_from_scores(s, corpus, q["id"])
    base_path = os.path.join(cm.resolve(cfg["paths"]["output_dir"]),
                             "baseline_rankings.json")
    if os.path.exists(base_path):
        with open(base_path) as f:
            for method, by_q in json.load(f).items():
                rankings[method] = {qid: [int(i) for i in r]
                                    for qid, r in by_q.items()}
    else:
        cm.warn("no baseline_rankings.json yet; scoring A/B/C only")

    nonstress = [q for q in queries if cm.is_primary(q)]
    # Protocol: confirmatory primary = 60 TEST queries; dev reported
    # separately, never pooled. Smoke files without split fall back to all.
    primary = [q for q in nonstress if q["split"] == "test"] or nonstress
    dev_qs = [q for q in nonstress if q["split"] == "dev"]
    stress = [q for q in queries if not cm.is_primary(q)]
    iters = args.bootstrap or cfg["scoring"]["bootstrap_iters"]
    rng = np.random.default_rng(cfg["scoring"]["seed"])

    def evaluate(qs):
        per_method = {}
        for method, by_q in rankings.items():
            rows = []
            for q in qs:
                if q["id"] not in by_q:
                    continue
                m = cm.query_metrics(by_q[q["id"]], qrels[q["id"]],
                                     int(q["intended_bits"].sum()))
                rows.append({"query_id": q["id"], "stratum": q["stratum"],
                             "intended_categories": q["intended_categories"],
                             "top10": by_q[q["id"]][:10], **m})
            strata = [r["stratum"] for r in rows]
            agg = {k: cm.bootstrap_ci([r[k] for r in rows], iters, rng, strata)
                   for k in cm.METRIC_KEYS}
            per_method[method] = {"aggregate": agg, "per_query": rows}
        return per_method

    results = {"dims": dims, "n_queries": len(queries),
               "n_primary": len(primary), "n_stress": len(stress),
               "corpus_n": len(corpus),
               "idf": {d: float(idf[j]) for j, d in enumerate(dims)},
               "primary": evaluate(primary),
               "stress": evaluate(stress) if stress else {},
               # query dev/test split (queries.json): aggregates per split so
               # the frozen protocol can headline whichever it specifies
               "dev": evaluate(dev_qs) if dev_qs else {},
               "all_nonstress": evaluate(nonstress),
               "by_stratum": {s: evaluate([q for q in primary
                                           if q["stratum"] == s])
                              for s in sorted({q["stratum"] for q in primary
                                               if q["stratum"]})}}

    # query-encoding P/R/F1 for B and C vs intended bits (primary queries)
    results["query_encoding"] = {}
    for cond in ("B", "C"):
        qs = [q for q in primary if q["id"] in cond_bits[cond]]
        if qs:
            results["query_encoding"][cond] = cm.prf(
                np.vstack([cond_bits[cond][q["id"]] for q in qs]),
                np.vstack([q["intended_bits"] for q in qs]))

    # paired bootstrap: B (primary rule) vs C and vs each baseline, nDCG@10
    def ndcg_by_q(method):
        return {r["query_id"]: r["nDCG@10"]
                for r in results["primary"].get(method, {}).get("per_query", [])}

    b = ndcg_by_q("B_rarity_weighted_coverage")
    paired = {}
    for other in rankings:
        if other == "B_rarity_weighted_coverage":
            continue
        o = ndcg_by_q(other)
        common = [qid for qid in b if qid in o]
        if common:
            strata = [next(q["stratum"] for q in primary if q["id"] == qid)
                      for qid in common]
            paired[f"B_vs_{other}"] = cm.paired_bootstrap(
                [b[q] for q in common], [o[q] for q in common], iters, rng,
                strata)
    # Holm correction within the B-vs-baselines family (protocol §7);
    # B_vs_C is the single primary test, uncorrected.
    fam = [k for k in paired if not k.startswith(("B_vs_A", "B_vs_B", "B_vs_C"))]
    order = sorted(fam, key=lambda k: paired[k]["p_two_sided"])
    running = 0.0
    for rank, k in enumerate(order):
        adj = min(1.0, (len(order) - rank) * paired[k]["p_two_sided"])
        running = max(running, adj)
        paired[k]["p_holm_baseline_family"] = running
    results["paired_bootstrap_nDCG@10"] = paired
    enc = results["query_encoding"]
    if "B" in enc and "C" in enc:
        qs = [q for q in primary if q["id"] in cond_bits["B"]
              and q["id"] in cond_bits["C"]]
        results["encoding_macroF1_B_minus_C"] = cm.paired_bootstrap(
            enc["B"]["per_query_F1"], enc["C"]["per_query_F1"], iters, rng,
            [q["stratum"] for q in qs])

    outdir = cm.out_dir(cfg)
    cm.write_json(os.path.join(outdir, "scores.json"), results)

    # markdown summary + per-query table (primary rule / baselines, nDCG@10)
    lines = ["# CUAD retrieval-v2 scores", "",
             f"Queries: {len(queries)} ({len(primary)} primary, "
             f"{len(stress)} stress) · corpus {len(corpus)} · "
             f"bootstrap {iters} iters, seed {cfg['scoring']['seed']}", "",
             "## Aggregate (PRIMARY: test queries, mean [95% CI]; dev/all in scores.json)", "",
             "| method | " + " | ".join(cm.METRIC_KEYS) + " |",
             "|---|" + "---|" * len(cm.METRIC_KEYS)]
    for method, res in results["primary"].items():
        cells = []
        for k in cm.METRIC_KEYS:
            a = res["aggregate"][k]
            cells.append("—" if a["mean"] is None else
                         f"{a['mean']:.3f} [{a['ci95'][0]:.3f}, {a['ci95'][1]:.3f}]")
        lines.append(f"| {method} | " + " | ".join(cells) + " |")
    lines += ["", "## Query encoding vs intended bits (primary)", ""]
    for cond, r in results["query_encoding"].items():
        m = r["micro"]
        lines.append(f"- {cond}: micro P {m['P']:.3f} R {m['R']:.3f} "
                     f"F1 {m['F1']:.3f} (TP {m['TP']} FP {m['FP']} FN {m['FN']}), "
                     f"macro F1/query {r['macro_F1_per_query']:.3f}, "
                     f"exact-match {r['exact_match_rate']:.3f}")
    lines += ["", "## Paired bootstrap, nDCG@10 (B rarity-weighted − other)", ""]
    for name, r in paired.items():
        lines.append(f"- {name}: diff {r['mean_diff']:+.3f} "
                     f"[{r['ci95'][0]:+.3f}, {r['ci95'][1]:+.3f}], "
                     f"p={r['p_two_sided']:.3f}, n={r['n']}")
    methods = list(results["primary"])
    lines += ["", "## Per-query nDCG@10 (primary)", "",
              "| query | stratum | intended | " + " | ".join(methods) + " |",
              "|---|---|---|" + "---|" * len(methods)]
    by_method_q = {m: {r["query_id"]: r for r in
                       results["primary"][m]["per_query"]} for m in methods}
    for q in primary:
        cells = [f"{by_method_q[m][q['id']]['nDCG@10']:.3f}"
                 if q["id"] in by_method_q[m] else "—" for m in methods]
        lines.append(f"| {q['id']} | {q['stratum']} | "
                     f"{', '.join(q['intended_categories'])} | " +
                     " | ".join(cells) + " |")
    with open(os.path.join(outdir, "scores.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {outdir}/scores.json and scores.md")
    for method, res in results["primary"].items():
        a = res["aggregate"]["nDCG@10"]
        if a["mean"] is not None:
            print(f"  {method}: nDCG@10 {a['mean']:.3f} "
                  f"[{a['ci95'][0]:.3f}, {a['ci95'][1]:.3f}] n={a['n']}")


if __name__ == "__main__":
    main()
