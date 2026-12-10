#!/usr/bin/env python3
"""Download the CUAD dataset (CUAD_v1.json, ~40 MB, CC BY 4.0) from
HuggingFace into this directory (cuad/data/CUAD_v1.json).

Source: https://huggingface.co/datasets/theatticusproject/cuad
(Hendrycks et al., NeurIPS 2021; The Atticus Project.)
The dataset file is intentionally NOT committed to the repo (40 MB).
"""
import json
import os
import urllib.request

URL = ("https://huggingface.co/datasets/theatticusproject/cuad/"
       "resolve/main/CUAD_v1/CUAD_v1.json")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "CUAD_v1.json")


def main():
    print(f"Downloading {URL} ...")
    urllib.request.urlretrieve(URL, OUT)
    size = os.path.getsize(OUT)
    print(f"Saved {OUT} ({size} bytes)")
    with open(OUT) as f:
        data = json.load(f)
    contracts = data["data"] if isinstance(data, dict) else data
    print(f"Contracts: {len(contracts)}")
    assert len(contracts) == 510, \
        f"expected 510 contracts, got {len(contracts)}"
    print("OK: 510 contracts, valid JSON.")


if __name__ == "__main__":
    main()
