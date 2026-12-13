#!/usr/bin/env python3
"""Audit item 10 (prep only, NO model calls): export the old 10 retrieval
queries (cuad-v4/score_v4.json retrieval.queries, hand-assigned `fires`)
into the cuad-retrieval-v2 queries.json format so the existing
answer_queries.py / score.py can run conditions B (asymmetric query bank)
and C (symmetric passage-side bank) on them, plus a config copy whose
output_dir is separate so frozen-80 outputs are never overwritten.

Writes queries_old10.json + config_old10.json next to this script.
Paths in config_old10.json are relative to cuad-retrieval-v2/ (the code's
resolve() base), assuming cuad-audit-2026-12-13/ and cuad-retrieval-v2/
are siblings, as in this workspace. Adjust if the PC layout differs.
"""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.dirname(HERE)


def main():
    v4 = json.load(open(os.path.join(FILES, "cuad-v4", "score_v4.json")))
    old = v4["retrieval"]["queries"]
    frozen = json.load(open(os.path.join(FILES, "cuad-retrieval-v2",
                                         "queries.json")))
    dims = frozen["dimension_order"]
    assert len(dims) == 32
    queries = []
    for qid in sorted(old, key=lambda s: int(s[1:])):
        q = old[qid]
        fires = q["fires"]
        assert all(c in dims for c in fires), (qid, fires)
        queries.append({
            "id": f"OLD{qid}",          # OLDQ1..OLDQ10, no clash with Q001..
            "text": q["text"],
            "intended_categories": fires,
            "intended_bits": [1 if d in fires else 0 for d in dims],
            "stratum": "two",
            "clause_count": len(fires),
            "split": "test",            # score.py primary = split test
            "verbatim_name": None,
            "replaceable": False,
            "source": "cuad-v4/score_v4.json retrieval.queries (hand-assigned fires)",
        })
    out = {
        "metadata": {
            "item": "10 symmetric-bank control + model-answered query bank on old 10 queries (EXPLORATORY)",
            "date": "2026-12-13",
            "warning": ("These 10 queries and their hand assignments were "
                        "used throughout v4/v5/v5.1 development and "
                        "reporting; results here are exploratory / "
                        "continuity only and must never be pooled with or "
                        "substituted for the frozen 80-query Phase 2 "
                        "confirmatory test (protocol.md)."),
            "dimension_order_source": "cuad-retrieval-v2/queries.json",
        },
        "dimension_order": dims,
        "queries": queries,
    }
    with open(os.path.join(HERE, "queries_old10.json"), "w") as f:
        json.dump(out, f, indent=1)

    cfg = copy.deepcopy(json.load(open(os.path.join(
        FILES, "cuad-retrieval-v2", "code", "config.json"))))
    cfg["_comment"] = ("Audit item 10 config: identical to "
                       "cuad-retrieval-v2/code/config.json except "
                       "paths.queries_json and paths.output_dir point at "
                       "the audit folder so frozen-80 outputs in "
                       "cuad-retrieval-v2/outputs/ are never overwritten. "
                       "Paths relative to cuad-retrieval-v2/. No secrets; "
                       "API keys via env vars only.")
    cfg["paths"]["queries_json"] = "../cuad-audit-2026-12-13/queries_old10.json"
    cfg["paths"]["output_dir"] = "../cuad-audit-2026-12-13/outputs_old10"
    with open(os.path.join(HERE, "config_old10.json"), "w") as f:
        json.dump(cfg, f, indent=1)
    print(f"wrote queries_old10.json ({len(queries)} queries) + config_old10.json")


if __name__ == "__main__":
    main()
