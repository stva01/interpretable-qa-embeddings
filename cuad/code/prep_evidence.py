#!/usr/bin/env python3
"""Prep for experiment (b) evidence necessity (flip rate).
- Samples YES answers from the v5.1 answers on the 410, stratified across the
  32 Y/N categories (value categories excluded: their evidence IS the value,
  not a clause the model judges). Key categories (PT, Price, MinCommit,
  Volume, CRE) up to 12 each; the other 27 Y/N categories up to 6 each.
- For each sampled item, removes ALL occurrences of its evidence span from
  the contract's chunk files (normalised match, raw-offset removal) and
  writes masked chunk copies + a manifest. Workers re-ask the one question
  on the masked chunks, never seeing the evidence or the original answer.
"""
import json
import os
import random
import re
import sys

sys.path.insert(0, "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-510")
import score_510 as s510

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
EXP = os.path.join(BASE, "cuad-experiments")
V5 = os.path.join(BASE, "cuad-v5")
CHUNKS = os.path.join(BASE, "cuad-510/chunks_510")
MASKED = os.path.join(EXP, "masked_chunks")
os.makedirs(MASKED, exist_ok=True)

VALUE_CATS = set(s510.VALUE_CATS)
KEY_CATS = ["Post-Termination Services", "Price Restrictions",
            "Minimum Commitment", "Volume Restriction",
            "Competitive Restriction Exception"]
KEY_CAP, OTHER_CAP = 12, 6
SEED = 20261204

norm = s510.norm


def norm_with_map(raw):
    """Normalise like s510.norm, returning (normalised, raw_index_per_norm_char)."""
    out_chars, out_map = [], []
    i, n = 0, len(raw)
    while i < n:
        ch = raw[i]
        if ch in "\u201c\u201d":
            out_chars.append('"')
            out_map.append(i)
            i += 1
        elif ch in "\u2018\u2019":
            out_chars.append("'")
            out_map.append(i)
            i += 1
        elif ch.isspace():
            # collapse a whitespace run to one space, mapped to the run's first char
            out_chars.append(" ")
            out_map.append(i)
            while i < n and raw[i].isspace():
                i += 1
        else:
            out_chars.append(ch)
            out_map.append(i)
            i += 1
    s = "".join(out_chars).strip()
    # strip() may have removed a leading/trailing space; drop its map entry
    stripped_left = 0
    while stripped_left < len(out_chars) and out_chars[stripped_left] == " ":
        stripped_left += 1
    stripped_right = 0
    while stripped_right < len(out_chars) - stripped_left and \
            out_chars[len(out_chars) - 1 - stripped_right] == " ":
        stripped_right += 1
    if stripped_left or stripped_right:
        out_map = out_map[stripped_left: len(out_map) - stripped_right if stripped_right else None]
    return s, out_map


def mask_quote_in_text(raw, quote_norm):
    """Remove ALL occurrences of quote_norm (normalised) from raw text.
    Returns (masked_raw, n_removed)."""
    text, amap = norm_with_map(raw)
    out = raw
    removed = 0
    # work from the end so earlier offsets stay valid
    spans = []
    start = 0
    while True:
        j = text.find(quote_norm, start)
        if j < 0:
            break
        raw_start = amap[j]
        raw_end = amap[j + len(quote_norm) - 1] + 1
        spans.append((raw_start, raw_end))
        start = j + len(quote_norm)
    for rs, re_ in sorted(spans, reverse=True):
        out = out[:rs] + out[re_:]
        removed += 1
    return out, removed


# --- collect YES answers on the 410 (Y/N categories only) ---
split = json.load(open(os.path.join(V5, "split_v5.json")))
manifest = json.load(open(os.path.join(BASE, "cuad-510/chunks_510_manifest.json")))
questions = json.load(open(os.path.join(V5, "questions_v5.1.json")))["questions"]
cats = [q["category"] for q in questions]
yn_cats = [c for c in cats if c not in VALUE_CATS]
assert len(yn_cats) == 32, len(yn_cats)

ans = {}
for i in split["dev"]:
    ans[i] = json.load(open(os.path.join(V5, f"answers_v5.1_dev_{i}.json")))
for i in split["test"]:
    ans[i] = json.load(open(os.path.join(V5, f"answers_v5.1_test_{i}.json")))

by_cat = {c: [] for c in yn_cats}
for i, a in ans.items():
    for e in a["answers"]:
        if e["category"] in by_cat and e["answer"] == "yes" and e["evidence"].strip():
            by_cat[e["category"]].append(
                {"contract": i, "category": e["category"], "evidence": e["evidence"]})


def bucket(chars):
    if chars < 20000:
        return "<20k"
    if chars < 50000:
        return "20-50k"
    if chars < 100000:
        return "50-100k"
    return ">100k"


rng = random.Random(SEED)
sample = []
for c in yn_cats:
    pool = by_cat[c]
    cap = KEY_CAP if c in KEY_CATS else OTHER_CAP
    if len(pool) <= cap:
        picked = pool
    else:
        # stratified by length bucket, proportional, then random within bucket
        by_b = {"<20k": [], "20-50k": [], "50-100k": [], ">100k": []}
        for item in pool:
            by_b[bucket(manifest[str(item["contract"])]["chars"])].append(item)
        picked = []
        # largest-remainder apportionment
        shares = {b: len(by_b[b]) / len(pool) * cap for b in by_b}
        take = {b: int(shares[b]) for b in by_b}
        rem = cap - sum(take.values())
        order = sorted(by_b, key=lambda b: shares[b] - take[b], reverse=True)
        for b in order[:rem]:
            if take[b] < len(by_b[b]):
                take[b] += 1
        for b in by_b:
            if take[b]:
                picked.extend(rng.sample(by_b[b], min(take[b], len(by_b[b]))))
    for item in picked:
        item = dict(item)
        item["item_id"] = f"ev_{len(sample):03d}"
        sample.append(item)

print(f"sampled {len(sample)} YES answers")
for c in KEY_CATS + [x for x in yn_cats if x not in KEY_CATS]:
    n = sum(1 for s in sample if s["category"] == c)
    print(f"  {c:38s} {n}")

# --- build masked chunks ---
items_out = []
dropped = []
for item in sample:
    i = item["contract"]
    quote_norm = norm(item["evidence"])
    files = manifest[str(i)]["files"]
    masked_files = {}   # chunk filename -> masked path (relative to EXP)
    read_list = []      # full ordered list of chunk files to read (masked substituted)
    total_removed = 0
    found_any = False
    for fname in files:
        raw = open(os.path.join(CHUNKS, fname), encoding="utf-8", errors="replace").read()
        masked, removed = mask_quote_in_text(raw, quote_norm)
        if removed:
            found_any = True
            total_removed += removed
            mname = fname.replace(".txt", f"_mask_{item['item_id']}.txt")
            with open(os.path.join(MASKED, mname), "w", encoding="utf-8") as f:
                f.write(masked)
            # verify the quote is really gone from the masked chunk
            assert quote_norm not in norm(masked), f"mask failed {item['item_id']} {fname}"
            masked_files[fname] = f"masked_chunks/{mname}"
            read_list.append(f"masked_chunks/{mname}")
        else:
            read_list.append(f"chunks_510/{fname}")
    if not found_any:
        dropped.append(item)
        continue
    item_out = dict(item)
    item_out["n_occurrences_masked"] = total_removed
    item_out["masked_chunks"] = masked_files
    item_out["read_files"] = read_list
    item_out["n_chunks"] = len(files)
    items_out.append(item_out)

print(f"masked {len(items_out)} items, dropped {len(dropped)} (evidence not found in chunks)")
for d in dropped:
    print("  DROPPED:", d["item_id"], d["contract"], d["category"],
          repr(d["evidence"][:80]))

json.dump(items_out, open(os.path.join(EXP, "evidence_sample.json"), "w"), indent=1)
print("wrote evidence_sample.json")
print("distinct contracts in sample:",
      len(set(s["contract"] for s in items_out)))
print("bucket spread of sampled items:",
      {b: sum(1 for s in items_out
              if bucket(manifest[str(s['contract'])]['chars']) == b)
       for b in ["<20k", "20-50k", "50-100k", ">100k"]})
