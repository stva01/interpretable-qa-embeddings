#!/usr/bin/env python3
"""Validate v5 dev/test raw answer files + chunk logs (central, independent).

Checks per contract:
  - raw file exists, contract_index/title match the manifest
  - exactly 4 answers in questions-file order (Price, Minimum, Volume, PT)
  - answer lowercase yes/no; evidence present iff yes
  - every YES quote is a verbatim substring of the contract's chunk text
    (whitespace/curly-quote normalised) — same rule as the scorer
  - chunk log covers exactly the manifest files for that contract
    (accepts the 510-style dict log or a list of {contract_index, chunks_read}
    entries)

Usage:
  python3 validate_dev.py dev    # validate all dev raw files present so far
  python3 validate_dev.py test   # validate all test raw files present so far
  python3 validate_dev.py dev --expect 140   # fail unless all 140 present
"""
import json
import os
import re
import sys

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
V5 = os.path.join(BASE, "cuad-v5")


def norm(s):
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2018", "'").replace("\u2019", "'")
    return re.sub(r"\s+", " ", s).strip()


def load_log(path):
    log = json.load(open(path))
    if isinstance(log, dict) and "contracts" in log and isinstance(log["contracts"], list):
        log = log["contracts"]
    if isinstance(log, dict):
        out = {}
        for k, v in log.items():
            if isinstance(v, dict):
                # {contract: {title, files}} form
                out[int(k)] = v.get("files") or v.get("chunks_read") or v.get("chunks")
            else:
                out[int(k)] = v
        return out
    out = {}
    for e in log:
        if isinstance(e, dict):
            idx = e.get("contract_index", e.get("contract"))
            files = e.get("chunks_read") or e.get("files") or e.get("chunks") or e.get("chunk_files")
            out[int(idx)] = files
    return out


def main():
    split_name = sys.argv[1]
    assert split_name in ("dev", "test")
    expect = None
    if "--expect" in sys.argv:
        expect = int(sys.argv[sys.argv.index("--expect") + 1])
    man = json.load(open(BASE + "/cuad-510/chunks_510_manifest.json"))
    q = json.load(open(os.path.join(V5, "questions_v5.json")))
    cats = [c["category"] for c in q["questions"]]
    want = [c for c in cats if c in (
        "Post-Termination Services", "Price Restrictions",
        "Minimum Commitment", "Volume Restriction")]
    split = json.load(open(os.path.join(V5, "split_v5.json")))
    idxs = split[split_name]
    # chunk text per contract (for the verbatim check)
    chunk_text = {}
    for i in idxs:
        parts = []
        for f in man[str(i)]["files"]:
            parts.append(open(os.path.join(BASE, "cuad-510/chunks_510", f)).read())
        chunk_text[i] = norm(" ".join(parts))
    problems, checked, n_yes, verb_bad = [], 0, 0, []
    for i in idxs:
        p = os.path.join(V5, f"answers_v5_{split_name}_raw_{i}.json")
        if not os.path.exists(p):
            problems.append(f"{i}: MISSING raw file")
            continue
        a = json.load(open(p))
        if a["contract_index"] != i:
            problems.append(f"{i}: contract_index {a['contract_index']}")
        # Titles compared NFC-normalised: the same title can be stored
        # precomposed (É U+00C9) or decomposed (E + U+0301) in different files.
        import unicodedata
        if unicodedata.normalize("NFC", a["title"]) != unicodedata.normalize(
                "NFC", man[str(i)]["title"]):
            problems.append(f"{i}: title mismatch")
        got = [x["category"] for x in a["answers"]]
        if got != want:
            problems.append(f"{i}: category order {got}")
        for x in a["answers"]:
            if x["answer"] not in ("yes", "no"):
                problems.append(f"{i} {x['category']}: bad answer {x['answer']!r}")
            elif x["answer"] == "yes":
                n_yes += 1
                ev = norm(x.get("evidence", ""))
                if not ev:
                    problems.append(f"{i} {x['category']}: YES without evidence")
                elif ev not in chunk_text[i]:
                    verb_bad.append((i, x["category"]))
                    problems.append(f"{i} {x['category']}: YES quote NOT verbatim")
            else:
                if x.get("evidence", "") != "":
                    problems.append(f"{i} {x['category']}: NO with evidence")
        checked += 1
    # chunk logs: validate every log file present
    logs_checked = 0
    for fname in sorted(os.listdir(V5)):
        if fname.startswith(f"chunk_log_v5_{split_name}_") and fname.endswith(".json"):
            log = load_log(os.path.join(V5, fname))
            for i, files in log.items():
                if sorted(files) != sorted(man[str(i)]["files"]):
                    problems.append(f"{i}: chunk log {fname} != manifest")
            logs_checked += len(log)
    print(f"{split_name}: {checked}/{len(idxs)} raw files present, "
          f"{n_yes} YES answers, {len(verb_bad)} non-verbatim YES, "
          f"{logs_checked} chunk-log entries validated")
    if expect is not None and checked != expect:
        problems.append(f"expected {expect} raw files, found {checked}")
    if problems:
        print(f"{len(problems)} PROBLEMS:")
        for p in problems[:30]:
            print("  -", p)
        sys.exit(1)
    print("VALIDATION PASSED")


if __name__ == "__main__":
    main()
