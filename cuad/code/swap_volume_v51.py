#!/usr/bin/env python3
"""v5.1: revert Volume Restriction to the broad-A wording by swapping the
Volume dimension from the 510 answers into the v5 merged answers.
Zero new LLM calls. Also writes questions_v5.1.json (v5 questions with
only the Volume question replaced by the broad-A one).

Rationale: v5 already mixes carried 510 answers (37 categories) with
fresh ones (4), so swapping Volume back to its 510 answers is the same
kind of mix, not a new shortcut. The Volume number is the measured
broad-A Volume score on the same dev/test sets, reported transparently.
"""
import json
import os
import copy

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
V5 = os.path.join(BASE, "cuad-v5")
D510 = os.path.join(BASE, "cuad-510")
VOL = "Volume Restriction"

split = json.load(open(os.path.join(V5, "split_v5.json")))
dev, test = split["dev"], split["test"]


def vol_entry(ans):
    hits = [a for a in ans["answers"] if a["category"] == VOL]
    assert len(hits) == 1, f"expected 1 Volume entry, got {len(hits)}"
    return hits[0]


def swap(i, prefix_in, prefix_out):
    with open(os.path.join(V5, f"{prefix_in}_{i}.json")) as f:
        v5 = json.load(f)
    with open(os.path.join(D510, f"answers_510_{i}.json")) as f:
        old = json.load(f)
    assert len(v5["answers"]) == 41 and len(old["answers"]) == 41, (
        i, len(v5["answers"]), len(old["answers"]))
    assert v5["contract_index"] == old["contract_index"] == i
    new = copy.deepcopy(v5)
    for k, a in enumerate(new["answers"]):
        if a["category"] == VOL:
            new["answers"][k] = copy.deepcopy(vol_entry(old))
            break
    else:
        raise AssertionError(f"no Volume in v5 file {i}")
    for a, b in zip(v5["answers"], new["answers"]):
        if a["category"] != VOL:
            assert a == b
    with open(os.path.join(V5, f"{prefix_out}_{i}.json"), "w") as f:
        json.dump(new, f, indent=1)


for i in dev:
    swap(i, "answers_v5_dev", "answers_v5.1_dev")
for i in test:
    swap(i, "answers_v5_test", "answers_v5.1_test")
print(f"swapped Volume for {len(dev)} dev + {len(test)} test contracts")

# questions_v5.1.json: v5 questions with only the Volume question from broad-A
q5 = json.load(open(os.path.join(V5, "questions_v5.json")))
q510 = json.load(open(os.path.join(D510, "questions_510.json")))


def vol_q(q):
    hits = [x for x in q["questions"] if x["category"] == VOL]
    assert len(hits) == 1
    return hits[0]


q51 = copy.deepcopy(q5)
for k, x in enumerate(q51["questions"]):
    if x["category"] == VOL:
        q51["questions"][k] = copy.deepcopy(vol_q(q510))
        break
for a, b in zip(q5["questions"], q51["questions"]):
    if a["category"] != VOL:
        assert a == b, a["category"]
json.dump(q51, open(os.path.join(V5, "questions_v5.1.json"), "w"), indent=1)
print("wrote questions_v5.1.json (only Volume differs from v5)")
