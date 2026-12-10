#!/usr/bin/env python3
"""Prep for experiment (a) paraphrase stability.
- Validates questions_paraphrased.json against questions_v5.1.json.
- Writes paraphrase_map.json (original + paraphrased per category, for Appendix G).
- Draws a stratified 50-contract sample from the 410 (dev+test), by length
  bucket, fixed seed. Writes paraphrase_sample.json.
"""
import json
import os
import random

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
EXP = os.path.join(BASE, "cuad-experiments")
V5 = os.path.join(BASE, "cuad-v5")

orig = json.load(open(os.path.join(V5, "questions_v5.1.json")))
para = json.load(open(os.path.join(EXP, "questions_paraphrased.json")))

# --- validation ---
assert para["global_instruction"] == orig["global_instruction"], "global_instruction differs"
assert para["chunking_rule"] == orig["chunking_rule"], "chunking_rule differs"
oc = [q["category"] for q in orig["questions"]]
pc = [q["category"] for q in para["questions"]]
assert oc == pc, f"category order mismatch: {set(oc) ^ set(pc)}"
assert len(pc) == 41, f"expected 41 questions, got {len(pc)}"
for o, p in zip(orig["questions"], para["questions"]):
    assert p["detail"].strip(), f"empty paraphrase for {p['category']}"
    assert p["detail"] != o["detail"], f"paraphrase identical to original for {p['category']}"
print("paraphrase file OK: 41 categories, same order, global/chunking identical, all details reworded")

# --- mapping for the appendix ---
mapping = [
    {"category": o["category"], "original": o["detail"], "paraphrased": p["detail"]}
    for o, p in zip(orig["questions"], para["questions"])
]
json.dump(mapping, open(os.path.join(EXP, "paraphrase_map.json"), "w"), indent=1)
print("wrote paraphrase_map.json (41 rows)")

# --- stratified 50-contract sample from the 410 ---
split = json.load(open(os.path.join(V5, "split_v5.json")))
idx410 = sorted(split["dev"] + split["test"])
manifest = json.load(open(os.path.join(BASE, "cuad-510/chunks_510_manifest.json")))

def bucket(chars):
    if chars < 20000:
        return "<20k"
    if chars < 50000:
        return "20-50k"
    if chars < 100000:
        return "50-100k"
    return ">100k"

by_bucket = {"<20k": [], "20-50k": [], "50-100k": [], ">100k": []}
for i in idx410:
    by_bucket[bucket(manifest[str(i)]["chars"])].append(i)
print("410 bucket counts:", {k: len(v) for k, v in by_bucket.items()})

# proportional to 50: <20k 16, 20-50k 17, 50-100k 9, >100k 8
target = {"<20k": 16, "20-50k": 17, "50-100k": 9, ">100k": 8}
rng = random.Random(20261204)
sample = []
for b, n in target.items():
    sample.extend(sorted(rng.sample(by_bucket[b], n)))
sample = sorted(sample)
dev_set = set(split["dev"])
sample_info = {
    "seed": 20261204,
    "n": len(sample),
    "target_per_bucket": target,
    "contracts": sample,
    "bucket_of": {str(i): bucket(manifest[str(i)]["chars"]) for i in sample},
    "n_dev": sum(1 for i in sample if i in dev_set),
    "n_test": sum(1 for i in sample if i not in dev_set),
    "chars_of": {str(i): manifest[str(i)]["chars"] for i in sample},
}
json.dump(sample_info, open(os.path.join(EXP, "paraphrase_sample.json"), "w"), indent=1)
print("sample n =", len(sample), "dev =", sample_info["n_dev"], "test =", sample_info["n_test"])
print("sample bucket counts:",
      {b: sum(1 for i in sample if sample_info["bucket_of"][str(i)] == b) for b in target})
print("sample contracts:", sample)
