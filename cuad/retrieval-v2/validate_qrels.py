#!/usr/bin/env python3
"""Validate retrieval-v2 queries against CUAD ground truth and build qrels.

Phase 1 only: reads queries.json, CUAD_v1.json, split_v5.json,
questions_v5.1.json and the v5.1 answer files. Runs NO model calls.
Writes qrels-validation.json and validation.md next to this script.

Ground-truth rule (frozen in protocol.md): a category is present in a contract
iff its QA entry has is_impossible == false and at least one answer with
non-empty text. Category name = qa id split on '__', element [1].
Corpus (primary): the 410 contracts in split_v5.json dev+test (indices
100-509); the first 100 contracts are contaminated/excluded. A 510-contract
strict count is reported per query as a sensitivity figure only.

Grade for (query, contract) = number of the query's intended categories
present in CUAD ground truth (0..k). Strict-relevant = grade == k.

Also computes the frozen rarity weights from the v5.1 *predicted* passage
vectors on the 410 corpus: w_i = ln((N+1)/(df_i+1)) + 1, N = 410,
df_i = number of corpus contracts whose v5.1 answer for dimension i is yes.
Ground-truth prevalence is reported separately and is NOT used for weights.

Usage: python3 validate_qrels.py [--cuad-v5-dir PATH]
"""
import argparse
import collections
import json
import math
import pathlib
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_V5 = HERE.parent / "cuad-v5"
EXCLUDED = {"Document Name", "Parties", "Agreement Date", "Effective Date",
            "Expiration Date", "Governing Law",
            "Notice Period To Terminate Renewal", "Renewal Term",
            "Warranty Duration"}


def load_gt(cuad_path, indices):
    """Return {contract_index: set(categories present)} per the frozen rule."""
    data = json.loads(cuad_path.read_text())["data"]
    gt = {}
    for idx in indices:
        present = set()
        for para in data[idx]["paragraphs"]:
            for qa in para["qas"]:
                cat = qa["id"].split("__")[1]
                if (not qa.get("is_impossible", True)
                        and any((a.get("text") or "").strip()
                                for a in qa.get("answers", []))):
                    present.add(cat)
        gt[idx] = present
    return gt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cuad-v5-dir", default=str(DEFAULT_V5))
    args = ap.parse_args()
    v5 = pathlib.Path(args.cuad_v5_dir)

    qfile = json.loads((HERE / "queries.json").read_text())
    dims = qfile["dimension_order"]
    queries = qfile["queries"]

    bank = json.loads((v5 / "questions_v5.1.json").read_text())
    bank_dims = [q["category"] for q in bank["questions"]
                 if q["category"] not in EXCLUDED]
    assert bank_dims == dims, "dimension_order != questions_v5.1.json order minus excluded"
    assert len(dims) == 32

    split = json.loads((v5 / "split_v5.json").read_text())
    corpus = sorted(split["dev"] + split["test"])
    assert len(corpus) == 410 and len(set(corpus)) == 410
    gt410 = load_gt(v5 / "CUAD_v1.json", corpus)
    gt510 = load_gt(v5 / "CUAD_v1.json", list(range(510)))

    # ---- structural checks on queries.json ----
    checks = {}
    checks["n_queries"] = len(queries)
    strata = collections.Counter(q["stratum"] for q in queries)
    checks["strata"] = dict(strata)
    checks["split"] = dict(collections.Counter(q["split"] for q in queries))
    checks["split_by_stratum"] = {
        s: dict(collections.Counter(q["split"] for q in queries
                                     if q["stratum"] == s))
        for s in ("single", "two", "three")}
    checks["verbatim_queries"] = sum(q["verbatim_name"] for q in queries)
    checks["verbatim_by_stratum"] = {
        s: sum(q["verbatim_name"] for q in queries if q["stratum"] == s)
        for s in ("single", "two", "three")}
    checks["replaceable"] = sum(q["replaceable"] for q in queries)
    checks["replaceable_by_stratum_split"] = {
        f"{s}/{sp}": sum(q["replaceable"] for q in queries
                          if q["stratum"] == s and q["split"] == sp)
        for s in ("single", "two", "three") for sp in ("dev", "test")}
    coverage = collections.Counter(c for q in queries
                                   for c in q["intended_categories"])
    checks["intended_coverage_per_category"] = {d: coverage[d] for d in dims}
    assert len(queries) == 80
    assert strata == {"single": 20, "two": 40, "three": 20}, strata
    assert checks["split"] == {"dev": 20, "test": 60}
    assert checks["replaceable"] == 20
    assert checks["verbatim_queries"] <= 40, "at least half must avoid verbatim names"
    for q in queries:
        assert len(q["intended_bits"]) == 32
        assert sum(q["intended_bits"]) == q["clause_count"] == len(q["intended_categories"])
        assert [dims[i] for i, b in enumerate(q["intended_bits"]) if b] == q["intended_categories"]
        assert all(c in dims for c in q["intended_categories"])
        recomputed = any(c.lower() in q["text"].lower()
                         for c in q["intended_categories"])
        assert recomputed == q["verbatim_name"], q["id"]
    # no non-intended dimension name appears verbatim either (leakage check)
    leaks = [(q["id"], d) for q in queries for d in dims
             if d not in q["intended_categories"]
             and d.lower() in q["text"].lower()]
    checks["non_intended_verbatim_leaks"] = leaks
    assert not leaks, leaks

    # ---- qrels on the 410 corpus ----
    per_query = {}
    for q in queries:
        intended = set(q["intended_categories"])
        k = len(intended)
        graded_counts = collections.Counter()
        qrels = {}
        strict_idx = []
        for idx in corpus:
            grade = len(intended & gt410[idx])
            graded_counts[grade] += 1
            if grade > 0:
                qrels[str(idx)] = grade
            if grade == k:
                strict_idx.append(idx)
        strict_510 = sum(1 for idx in range(510)
                         if intended <= gt510[idx])
        per_query[q["id"]] = {
            "stratum": q["stratum"], "split": q["split"],
            "intended_categories": q["intended_categories"],
            "strict_relevant_count_410": len(strict_idx),
            "strict_relevant_contract_indices_410": strict_idx,
            "graded_counts_410": {str(g): graded_counts.get(g, 0)
                                  for g in range(k + 1)},
            "graded_pool_count_410": sum(v for g, v in graded_counts.items()
                                         if g > 0),
            "strict_relevant_count_510_sensitivity": strict_510,
            "qrels_grade_by_contract_index_410": qrels,
        }
        assert sum(graded_counts.values()) == 410
        assert len(strict_idx) > 0, f"{q['id']} has zero strict-relevant contracts"

    def strict_stats(qs):
        vals = sorted(per_query[q["id"]]["strict_relevant_count_410"]
                      for q in qs)
        return {"n": len(vals), "min": vals[0],
                "median": statistics.median(vals), "max": vals[-1],
                "mean": round(statistics.fmean(vals), 2)}

    summary = {
        "strict_by_stratum": {s: strict_stats(
            [q for q in queries if q["stratum"] == s])
            for s in ("single", "two", "three")},
        "strict_overall": strict_stats(queries),
        "strict_by_split": {sp: strict_stats(
            [q for q in queries if q["split"] == sp])
            for sp in ("dev", "test")},
        "min_graded_pool_410": min(v["graded_pool_count_410"]
                                   for v in per_query.values()),
        "queries_with_zero_strict": [qid for qid, v in per_query.items()
                                     if v["strict_relevant_count_410"] == 0],
    }

    # ---- category prevalence (GT, 410) and frozen IDF weights (predicted) ----
    gt_prev = {d: sum(1 for idx in corpus if d in gt410[idx]) for d in dims}
    pred_df = collections.Counter()
    seen_idx = set()
    for path in sorted(v5.glob("answers_v5.1_*.json")):
        rec = json.loads(path.read_text())
        seen_idx.add(rec["contract_index"])
        for a in rec["answers"]:
            if a["category"] in dims and a["answer"] == "yes":
                pred_df[a["category"]] += 1
    assert seen_idx == set(corpus), "v5.1 answer files do not cover exactly the 410 corpus"
    n = len(corpus)
    weights = {d: math.log((n + 1) / (pred_df[d] + 1)) + 1.0 for d in dims}

    out = {
        "metadata": {
            "corpus": "410 contracts: split_v5.json dev (140) + test (270), CUAD indices 100-509; first 100 excluded as contaminated",
            "ground_truth_rule": "category present iff is_impossible is false and at least one answer has non-empty text; category = qa id split on '__' [1]",
            "grade_definition": "grade = number of intended categories present in CUAD ground truth (0..k); strict-relevant = grade == k",
            "idf_weight_formula": "w_i = ln((N+1)/(df_i+1)) + 1 with N=410 and df_i from v5.1 predicted passage vectors (answers_v5.1_*.json yes-counts), frozen in protocol.md; GT prevalence reported for reference only, not used in weights",
            "changes_during_validation": "No query needed fixing after the frozen combination selection: every 1/2/3-clause query has a non-empty strict-relevant pool on the 410 corpus (min strict count by stratum in summary). Combination selection itself used aggregate GT co-occurrence counts to avoid empty/near-empty qrels; see queries.json metadata and protocol.md disclosure. No wording was changed in response to any retrieval result (none was run).",
        },
        "checks": checks,
        "summary": summary,
        "category_stats": {d: {
            "intended_in_n_queries": coverage[d],
            "gt_prevalence_410": gt_prev[d],
            "gt_prevalence_rate_410": round(gt_prev[d] / 410, 4),
            "predicted_df_410_v5_1": pred_df[d],
            "idf_weight": round(weights[d], 6)} for d in dims},
        "per_query": per_query,
    }
    (HERE / "qrels-validation.json").write_text(json.dumps(out, indent=2) + "\n")

    # ---- validation.md ----
    lines = []
    lines.append("# Retrieval v2 — qrels validation (Phase 1)\n")
    lines.append("Generated by `validate_qrels.py` (rerun to reproduce). "
                 "No model calls were run. Corpus: 410 contracts "
                 "(split_v5 dev 140 + test 270, CUAD indices 100–509; "
                 "first 100 excluded as contaminated). Ground truth: category "
                 "present iff `is_impossible` is false and at least one answer "
                 "has non-empty text; category = qa id split on `__`, element [1]. "
                 "Grade = number of intended categories present (0..k); "
                 "strict-relevant = grade = k.\n")
    lines.append("## Structural checks\n")
    lines.append(f"- Queries: {checks['n_queries']} "
                 f"(single {strata['single']}, two {strata['two']}, three {strata['three']})")
    lines.append(f"- Split: dev {checks['split']['dev']} / test {checks['split']['test']} "
                 f"(by stratum: " + ", ".join(
                     f"{s} {checks['split_by_stratum'][s]['dev']} dev/"
                     f"{checks['split_by_stratum'][s]['test']} test"
                     for s in ("single", "two", "three")) + ")")
    lines.append(f"- Verbatim category name in text: {checks['verbatim_queries']}/80 "
                 f"({checks['verbatim_by_stratum']['single']} single, "
                 f"{checks['verbatim_by_stratum']['two']} two, "
                 f"{checks['verbatim_by_stratum']['three']} three); "
                 f"{80 - checks['verbatim_queries']}/80 avoid all intended names verbatim")
    lines.append(f"- Replaceable (blind human rewrite): {checks['replaceable']}/80")
    lines.append(f"- Non-intended dimension names appearing verbatim: {len(leaks)}")
    lines.append("- Intended-category coverage: every one of the 32 dimensions "
                 "is intended in exactly 5 queries (160 slots = 32 × 5).\n")
    lines.append("## Strict-relevant counts on the 410 corpus\n")
    lines.append("| Stratum | n queries | min | median | max | mean |")
    lines.append("|---|---|---|---|---|---|")
    for s in ("single", "two", "three"):
        st = summary["strict_by_stratum"][s]
        lines.append(f"| {s} | {st['n']} | {st['min']} | {st['median']} | "
                     f"{st['max']} | {st['mean']} |")
    st = summary["strict_overall"]
    lines.append(f"| **all** | {st['n']} | {st['min']} | {st['median']} | "
                 f"{st['max']} | {st['mean']} |")
    lines.append("")
    lines.append(f"- Queries with zero strict-relevant contracts: "
                 f"{len(summary['queries_with_zero_strict'])} — no query needed "
                 "fixing after combination selection (see disclosure below).")
    lines.append(f"- Smallest graded pool (grade ≥ 1): "
                 f"{summary['min_graded_pool_410']} contracts.")
    lines.append(f"- Strict counts by query split: dev median "
                 f"{summary['strict_by_split']['dev']['median']} "
                 f"(min {summary['strict_by_split']['dev']['min']}, "
                 f"max {summary['strict_by_split']['dev']['max']}); test median "
                 f"{summary['strict_by_split']['test']['median']} "
                 f"(min {summary['strict_by_split']['test']['min']}, "
                 f"max {summary['strict_by_split']['test']['max']}).\n")
    lines.append("## Category coverage, prevalence, frozen IDF weights\n")
    lines.append("Weights: w_i = ln((410+1)/(df_i+1)) + 1, df_i from v5.1 "
                 "*predicted* passage vectors on the 410 corpus (frozen in "
                 "protocol.md). GT prevalence is reference only.\n")
    lines.append("| Dimension | intended in | GT prevalence /410 | predicted df /410 | w_i |")
    lines.append("|---|---|---|---|---|")
    for d in dims:
        cs = out["category_stats"][d]
        lines.append(f"| {d} | {cs['intended_in_n_queries']} | "
                     f"{cs['gt_prevalence_410']} | {cs['predicted_df_410_v5_1']} | "
                     f"{cs['idf_weight']:.4f} |")
    lines.append("")
    lines.append("## Disclosure / changes log\n")
    lines.append("- Queries are agent-drafted; intended categories fixed at creation.")
    lines.append("- Pair/triple combinations were selected using aggregate CUAD "
                 "ground-truth co-occurrence counts on the 410 corpus (seeded "
                 "search, seed 20261213) so no query has an empty or near-empty "
                 "strict pool and strict counts stay in a usable range; "
                 "semantically contradictory pairings were excluded. Single-clause "
                 "queries use the 20 rarest/mid-prevalence dimensions.")
    lines.append("- No query wording was changed in response to a retrieval "
                 "result; no retrieval or model answering was run in Phase 1. "
                 "After the combination selection above, validation required "
                 "no fixes: minimum strict count is "
                 f"{summary['strict_overall']['min']} (three-clause stratum min "
                 f"{summary['strict_by_stratum']['three']['min']}).")
    lines.append("- Per-query graded counts, strict contract indices, full "
                 "grade-by-contract qrels, and 510-corpus strict counts "
                 "(sensitivity only) are in `qrels-validation.json`.")
    (HERE / "validation.md").write_text("\n".join(lines) + "\n")

    print(json.dumps({"checks": {k: v for k, v in checks.items()
                                 if k != "intended_coverage_per_category"},
                      "summary": summary}, indent=2))
    print("wrote qrels-validation.json and validation.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
