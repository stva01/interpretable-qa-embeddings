#!/usr/bin/env python3
"""Step 0 of the v5 fix plan: split contracts 100-509 into dev/test.

Rules (from the task):
- Contracts 0-99 are CONTAMINATED (wording tuned on them) and are excluded.
- Split 100-509 (410 contracts) randomly, stratified by contract length,
  into ~140 dev / ~270 test.
- The exact lists are recorded in split_v5.json BEFORE any tuning.
- Seed is fixed for reproducibility.
"""
import json
import random

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
MANIFEST = BASE + "/cuad-510/chunks_510_manifest.json"
OUT = BASE + "/cuad-v5/split_v5.json"
SEED = 20261204
DEV_TARGET = 140

BUCKETS = ["<20k", "20-50k", "50-100k", ">100k"]


def bucket(chars):
    if chars < 20000:
        return "<20k"
    if chars < 50000:
        return "20-50k"
    if chars < 100000:
        return "50-100k"
    return ">100k"


def main():
    man = json.load(open(MANIFEST))
    by_bucket = {b: [] for b in BUCKETS}
    for i in range(100, 510):
        by_bucket[bucket(man[str(i)]["chars"])].append(i)

    # Largest-remainder apportionment of the dev target across buckets.
    frac = DEV_TARGET / 410
    floors = {}
    remainders = {}
    for b in BUCKETS:
        exact = len(by_bucket[b]) * frac
        floors[b] = int(exact)
        remainders[b] = exact - int(exact)
    dev_n = dict(floors)
    remaining = DEV_TARGET - sum(floors.values())
    for b in sorted(BUCKETS, key=lambda b: -remainders[b])[:remaining]:
        dev_n[b] += 1

    rng = random.Random(SEED)
    dev, test = [], []
    bucket_counts = {}
    for b in BUCKETS:
        idxs = sorted(by_bucket[b])
        rng.shuffle(idxs)
        d = sorted(idxs[: dev_n[b]])
        t = sorted(idxs[dev_n[b]:])
        dev.extend(d)
        test.extend(t)
        bucket_counts[b] = {
            "n": len(idxs),
            "dev": len(d),
            "test": len(t),
            "dev_chunks": sum(man[str(i)]["n_chunks"] for i in d),
            "test_chunks": sum(man[str(i)]["n_chunks"] for i in t),
        }
    dev = sorted(dev)
    test = sorted(test)
    assert len(dev) == DEV_TARGET, len(dev)
    assert len(test) == 410 - DEV_TARGET, len(test)
    assert not (set(dev) & set(test))
    assert set(dev) | set(test) == set(range(100, 510))

    split = {
        "seed": SEED,
        "method": "Random split of contracts 100-509, stratified by length "
                  "bucket (<20k / 20-50k / 50-100k / >100k), largest-remainder "
                  "apportionment of the 140 dev target. Contracts 0-99 excluded "
                  "as contaminated (wording tuned on them). Split recorded "
                  "before any tuning.",
        "dev_n": len(dev),
        "test_n": len(test),
        "dev": dev,
        "test": test,
        "buckets": bucket_counts,
        "dev_chunks_total": sum(man[str(i)]["n_chunks"] for i in dev),
        "test_chunks_total": sum(man[str(i)]["n_chunks"] for i in test),
    }
    with open(OUT, "w") as f:
        json.dump(split, f, indent=1)
    print(f"dev {len(dev)} test {len(test)}")
    for b in BUCKETS:
        print(f"  {b}: n={bucket_counts[b]['n']} dev={bucket_counts[b]['dev']} "
              f"test={bucket_counts[b]['test']} dev_chunks={bucket_counts[b]['dev_chunks']} "
              f"test_chunks={bucket_counts[b]['test_chunks']}")
    print(f"dev chunks total {split['dev_chunks_total']}, "
          f"test chunks total {split['test_chunks_total']}")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
