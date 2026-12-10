#!/usr/bin/env python3
"""Merge step for the v5 fix plan: assemble full 41-answer files from
  (a) the 510 answers for the 37 UNCHANGED categories (carried verbatim), and
  (b) the workers' fresh answers for the 4 REWRITTEN categories.

Workers write raw 4-answer files:
  cuad-v5/answers_v5_{dev|test}_raw_<i>.json
  {"contract_index": i, "title": ..., "answers": [{category, answer, evidence} x4]}

This script merges them into the scored artifacts:
  cuad-v5/answers_v5_{dev|test}_<i>.json  (full 41 answers, questions-file order)

It asserts:
  - the raw file has exactly the 4 rewritten categories, in questions-file order
  - the 37 carried answers are byte-identical to answers_510_<i>.json
  - the merged file has 41 answers in the questions_v5.json order
  - every YES has non-empty evidence, every NO has empty evidence
  - title and contract_index match the manifest
The verbatim check itself lives in the scorer (score_v5.py), single source
of truth; this script does not re-judge evidence.

Usage:
  python3 merge_v5.py dev    # merge dev raw files -> answers_v5_dev_<i>.json
  python3 merge_v5.py test   # merge test raw files -> answers_v5_test_<i>.json
  python3 merge_v5.py --selftest   # merge 510 answers into themselves (validates
                                  # the merge logic: output must equal input)
"""
import json
import os
import sys

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
V5 = os.path.join(BASE, "cuad-v5")
DIR510 = os.path.join(BASE, "cuad-510")

REWRITTEN = [
    "Post-Termination Services",
    "Price Restrictions",
    "Minimum Commitment",
    "Volume Restriction",
]


def merge_one(idx, split_name, questions):
    cats = [q["category"] for q in questions["questions"]]
    assert cats.index(REWRITTEN[0]) >= 0
    raw_path = os.path.join(V5, f"answers_v5_{split_name}_raw_{idx}.json")
    base_path = os.path.join(DIR510, f"answers_510_{idx}.json")
    with open(raw_path) as f:
        raw = json.load(f)
    with open(base_path) as f:
        base = json.load(f)
    assert raw["contract_index"] == idx, f"raw contract_index {idx}"
    assert base["contract_index"] == idx, f"base contract_index {idx}"
    # Titles compared NFC-normalised: the same title can be stored precomposed
    # (É U+00C9) or decomposed (E + U+0301) in different files. The merged
    # file always takes the 510 title, which the 510 scorer validated vs data.
    import unicodedata
    assert unicodedata.normalize("NFC", raw["title"]) == unicodedata.normalize(
        "NFC", base["title"]), f"title mismatch {idx}"
    raw_cats = [a["category"] for a in raw["answers"]]
    assert raw_cats == [c for c in cats if c in REWRITTEN], (
        f"raw categories {idx}: {raw_cats}")
    fresh = {a["category"]: a for a in raw["answers"]}
    merged = []
    for a in base["answers"]:
        c = a["category"]
        if c in REWRITTEN:
            merged.append(fresh[c])
        else:
            merged.append(a)
    assert [a["category"] for a in merged] == cats, f"order mismatch {idx}"
    for a in merged:
        if a["answer"] == "yes":
            assert a.get("evidence", "").strip(), f"YES without evidence {idx} {a['category']}"
        else:
            assert a["answer"] == "no", f"bad answer value {idx} {a['category']}"
            assert a.get("evidence", "") == "", f"NO with evidence {idx} {a['category']}"
    # carried answers must be byte-identical to the 510 file
    base_by_cat = {a["category"]: a for a in base["answers"]}
    for a in merged:
        if a["category"] not in REWRITTEN:
            assert a == base_by_cat[a["category"]], f"carried answer changed {idx} {a['category']}"
    out = {"contract_index": idx, "title": base["title"], "answers": merged}
    out_path = os.path.join(V5, f"answers_v5_{split_name}_{idx}.json")
    with open(out_path, "w") as f:
        json.dump(out, f, indent=1)
    return out_path


def selftest():
    questions = json.load(open(os.path.join(V5, "questions_v5.json")))
    cats = [q["category"] for q in questions["questions"]]
    # Build fake raw files from the 510 answers themselves (dev contracts),
    # merge, and require the output to equal the 510 input exactly.
    split = json.load(open(os.path.join(V5, "split_v5.json")))
    for idx in split["dev"][:5]:
        base = json.load(open(os.path.join(DIR510, f"answers_510_{idx}.json")))
        raw = {"contract_index": idx, "title": base["title"],
               "answers": [a for a in base["answers"] if a["category"] in REWRITTEN]}
        with open(os.path.join(V5, f"answers_v5_dev_raw_{idx}.json"), "w") as f:
            json.dump(raw, f, indent=1)
        merge_one(idx, "dev", questions)
        merged = json.load(open(os.path.join(V5, f"answers_v5_dev_{idx}.json")))
        assert merged == base, f"selftest mismatch {idx}"
        os.remove(os.path.join(V5, f"answers_v5_dev_raw_{idx}.json"))
        os.remove(os.path.join(V5, f"answers_v5_dev_{idx}.json"))
    print("SELFTEST PASSED (5 dev contracts merge back to the 510 files exactly)")


def main():
    if "--selftest" in sys.argv:
        selftest()
        return
    split_name = sys.argv[1]
    assert split_name in ("dev", "test"), "usage: merge_v5.py [dev|test|--selftest]"
    questions = json.load(open(os.path.join(V5, "questions_v5.json")))
    split = json.load(open(os.path.join(V5, "split_v5.json")))
    idxs = split[split_name]
    missing = []
    for idx in idxs:
        if not os.path.exists(os.path.join(V5, f"answers_v5_{split_name}_raw_{idx}.json")):
            missing.append(idx)
    if missing:
        print(f"MISSING raw files for {split_name}: {len(missing)} e.g. {missing[:10]}")
        sys.exit(1)
    for idx in idxs:
        merge_one(idx, split_name, questions)
    print(f"merged {len(idxs)} contracts -> answers_v5_{split_name}_<i>.json")


if __name__ == "__main__":
    main()
