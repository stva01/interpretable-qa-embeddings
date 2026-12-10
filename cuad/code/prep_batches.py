#!/usr/bin/env python3
"""Batching for the two trust experiments.
- evidence_sample.json: make read_files absolute; shuffle items (fixed seed)
  and split into 10 worker batches; write REDACTED per-worker manifests
  (item_id, contract, category, read_files only -- NO evidence quote, NO
  original answer, so workers cannot anchor on them).
- paraphrase sample: split the 50 contracts into 5 worker batches of 10.
"""
import json
import os
import random

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
EXP = os.path.join(BASE, "cuad-experiments")
CHUNKS = os.path.join(BASE, "cuad-510/chunks_510")

items = json.load(open(os.path.join(EXP, "evidence_sample.json")))
for it in items:
    abs_read = []
    for p in it["read_files"]:
        if p.startswith("masked_chunks/"):
            abs_read.append(os.path.join(EXP, p))
        elif p.startswith("chunks_510/"):
            abs_read.append(os.path.join(BASE, "cuad-510", p))
        else:
            raise ValueError(f"unexpected read path {p}")
    it["read_files"] = abs_read
    it["masked_chunks"] = {
        k: os.path.join(EXP, v) for k, v in it["masked_chunks"].items()
    }
json.dump(items, open(os.path.join(EXP, "evidence_sample.json"), "w"), indent=1)
print("evidence_sample.json rewritten with absolute paths;", len(items), "items")

rng = random.Random(20261204)
order = list(items)
rng.shuffle(order)
NB = 10
batches = [order[i::NB] for i in range(NB)]  # round-robin -> even category mix
for k, b in enumerate(batches):
    redacted = [
        {"item_id": it["item_id"], "contract_index": it["contract"],
         "category": it["category"], "read_files": it["read_files"]}
        for it in b
    ]
    json.dump(redacted, open(os.path.join(EXP, f"evidence_batch_{k}.json"), "w"), indent=1)
    cats = sorted(set(it["category"] for it in b))
    print(f"evidence_batch_{k}: {len(b)} items, {len(cats)} categories, "
          f"contracts {min(it['contract'] for it in b)}..{max(it['contract'] for it in b)}")

sample = json.load(open(os.path.join(EXP, "paraphrase_sample.json")))
contracts = sample["contracts"]
assert len(contracts) == 50
pbatches = [sorted(contracts[i::5]) for i in range(5)]
json.dump(pbatches, open(os.path.join(EXP, "paraphrase_batches.json"), "w"), indent=1)
for k, b in enumerate(pbatches):
    print(f"paraphrase_batch_{k}: {len(b)} contracts {b}")
