#!/usr/bin/env python3
"""Verify answers_510_*.json: 41 answers in questions-file order, YES evidence
verbatim (whitespace-normalized) in the contract's chunk text."""
import json, re, sys, glob, os

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
Q = json.load(open(f"{BASE}/cuad-factorial/questions_broadA_20k.json"))
ORDER = [q["category"] for q in Q["questions"]]
MAN = json.load(open(f"{BASE}/cuad-510/chunks_510_manifest.json"))
CHUNKDIR = f"{BASE}/cuad-510/chunks_510"

def norm(s):
    s = s.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
    return re.sub(r"\s+", " ", s).strip()

def check(idx):
    errs = []
    path = f"{BASE}/cuad-510/answers_510_{idx}.json"
    if not os.path.exists(path):
        return [f"missing file {path}"]
    a = json.load(open(path))
    if a.get("contract_index") != idx:
        errs.append("contract_index mismatch")
    if a.get("title") != MAN[str(idx)]["title"]:
        errs.append("title mismatch")
    ans = a.get("answers", [])
    if len(ans) != 41:
        errs.append(f"only {len(ans)} answers")
    cats = [x["category"] for x in ans]
    if cats != ORDER:
        errs.append("category order mismatch")
    text = ""
    for f in MAN[str(idx)]["files"]:
        text += open(f"{CHUNKDIR}/{f}").read() + "\n"
    ntext = norm(text)
    for x in ans:
        if x["answer"] not in ("yes", "no"):
            errs.append(f"{x['category']}: bad answer {x['answer']!r}")
        if x["answer"] == "yes":
            if not x["evidence"]:
                errs.append(f"{x['category']}: YES with empty evidence")
            elif norm(x["evidence"]) not in ntext:
                errs.append(f"{x['category']}: evidence NOT verbatim: {x['evidence'][:120]!r}")
        else:
            if x["evidence"]:
                errs.append(f"{x['category']}: NO with non-empty evidence")
    return errs

if __name__ == "__main__":
    idxs = [int(x) for x in sys.argv[1:]] or sorted(
        int(os.path.basename(p)[len("answers_510_"):-5])
        for p in glob.glob(f"{BASE}/cuad-510/answers_510_*.json"))
    bad = 0
    for i in idxs:
        e = check(i)
        if e:
            bad += 1
            print(f"c{i}: FAIL")
            for x in e:
                print("   -", x)
        else:
            print(f"c{i}: OK")
    sys.exit(1 if bad else 0)
