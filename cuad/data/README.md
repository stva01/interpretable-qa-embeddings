# CUAD dataset — how to get it

The dataset file `CUAD_v1.json` (~40 MB, 510 contracts) is **not in this
repo**. Two options:

## Option A (default): download it

```bash
python3 cuad/data/download.py
```

This fetches `CUAD_v1.json` from HuggingFace
(`theatticusproject/cuad`, `CUAD_v1/CUAD_v1.json`), saves it here as
`cuad/data/CUAD_v1.json`, and verifies it (valid JSON, 510 contracts).
Dataset: CUAD (Hendrycks et al., NeurIPS 2021), CC BY 4.0, 510 real
commercial contracts from SEC EDGAR, 41 clause categories, 13,000+
expert annotations.

## Option B: 3-part split

The dataset was also split into 3 parts, each under 16 MiB, as valid
JSON files with disjoint contract subsets. The parts live outside this
repo (in the staging area, `dataset-split/`), not in the tree, because
each part is still a large file:

- `CUAD_v1_part1.json` — contracts 0–169 (170 contracts), 13,323,832 bytes
- `CUAD_v1_part2.json` — contracts 170–339 (170 contracts), 14,175,228 bytes
- `CUAD_v1_part3.json` — contracts 340–509 (170 contracts), 12,629,644 bytes

Each part has the same top-level structure as the original
(`{"version": ..., "data": [...]}`) with only its 170-contract slice in
`data`. To load the full dataset from the parts:

```python
import json
contracts = []
for part in ("CUAD_v1_part1.json", "CUAD_v1_part2.json", "CUAD_v1_part3.json"):
    with open(part) as f:
        contracts.extend(json.load(f)["data"])
assert len(contracts) == 510
```

(Part sizes above are the measured sizes from the split run; re-check
them if the split is ever re-run.)
