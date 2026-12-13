#!/usr/bin/env python3
"""Supervised baseline (Phase 3): TF-IDF word+char n-grams, one-vs-rest
logistic regression. Thresholds tuned INSIDE train only (out-of-fold CV
predictions on train, per-label F1-optimal threshold).

  (a) train first100 + dev140 -> test270 (apples-to-apples with v5.1)
  (b) official CUAD split 408 -> 102, mapped to contract indices by title,
      with an overlap audit vs first100/dev (the bank was shaped on those,
      so official-test numbers are a comparability check, not untouched).

Official split files: SQuAD-format JSONs ({"data": [...]}) placed at config
paths.official_train_json / official_test_json, or downloaded if
paths.official_download_urls.{train,test} are set in config. Mapping is by
exact title match against CUAD_v1.json; unmapped titles are reported.

Reports binary-32 and all-41 micro/macro P/R/F1 + per-category table.
--dry-run validates data/splits/labels without importing sklearn.
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as cm
import numpy as np


def labels_for(data, indices, cats):
    return cm.gt_matrix(data, indices, cats)


def official_indices(cfg, data):
    paths = {}
    for split in ("train", "test"):
        p = cm.resolve(cfg["paths"][f"official_{split}_json"])
        url = (cfg["paths"].get("official_download_urls") or {}).get(split)
        if not os.path.exists(p) and url:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            print(f"downloading official {split} from {url}")
            urllib.request.urlretrieve(url, p)
        if not os.path.exists(p):
            raise SystemExit(
                f"official {split} file not found: {p}\nPlace the official "
                "CUAD train/test SQuAD-format JSONs there (or set "
                "paths.official_download_urls in config.json). See README.")
        paths[split] = p
    title_to_idx = {d["title"]: i for i, d in enumerate(data)}
    out, unmapped = {}, {}
    for split, p in paths.items():
        with open(p) as f:
            entries = json.load(f)["data"]
        idxs, miss = [], []
        for e in entries:
            if e["title"] in title_to_idx:
                idxs.append(title_to_idx[e["title"]])
            else:
                miss.append(e["title"])
        out[split], unmapped[split] = sorted(set(idxs)), miss
        print(f"official {split}: {len(entries)} entries -> "
              f"{len(out[split])} mapped indices, {len(miss)} unmapped")
    return out, unmapped


def run_split(cfg, data, train_idx, test_idx, cats32, cats41, label):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold
    from sklearn.pipeline import FeatureUnion

    sc = cfg["supervised"]
    texts = {i: cm.contract_text(data, i) for i in set(train_idx + test_idx)}
    Xtr_text = [texts[i] for i in train_idx]
    Xte_text = [texts[i] for i in test_idx]

    def make_features():
        return FeatureUnion([
            ("word", TfidfVectorizer(
                ngram_range=tuple(sc["word_ngrams"]), min_df=sc["min_df"],
                max_features=sc["word_max_features"], sublinear_tf=True)),
            ("char", TfidfVectorizer(
                analyzer="char_wb", ngram_range=tuple(sc["char_ngrams"]),
                min_df=sc["min_df"], max_features=sc["char_max_features"],
                sublinear_tf=True)),
        ])

    results = {}
    for name, cats in (("binary32", cats32), ("all41", cats41)):
        Ytr = labels_for(data, train_idx, cats)
        Yte = labels_for(data, test_idx, cats)
        # out-of-fold probs on train -> per-label thresholds (train only)
        oof = np.zeros_like(Ytr, dtype=float)
        # stratify on label-count bucket (multi-label: approximate)
        buckets = np.clip(Ytr.sum(axis=1), 0, 5)
        skf = StratifiedKFold(sc["cv_folds"], shuffle=True,
                              random_state=sc["seed"])
        for tr, va in skf.split(Xtr_text, buckets):
            feats = make_features()
            Xtr = feats.fit_transform([Xtr_text[i] for i in tr])
            Xva = feats.transform([Xtr_text[i] for i in va])
            for j in range(len(cats)):
                y = Ytr[tr, j]
                if y.sum() == 0 or y.sum() == len(y):
                    oof[va, j] = float(y.mean())
                    continue
                clf = LogisticRegression(C=sc["C"], solver="liblinear",
                                         max_iter=1000)
                clf.fit(Xtr, y)
                oof[va, j] = clf.predict_proba(Xva)[:, 1]
        thresholds = []
        for j in range(len(cats)):
            best_t, best_f1 = 0.5, -1.0
            for t in np.arange(0.05, 0.96, 0.05):
                pred = (oof[:, j] >= t).astype(int)
                tp = int(((pred == 1) & (Ytr[:, j] == 1)).sum())
                fp = int(((pred == 1) & (Ytr[:, j] == 0)).sum())
                fn = int(((pred == 0) & (Ytr[:, j] == 1)).sum())
                f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0
                if f1 > best_f1:
                    best_t, best_f1 = float(t), f1
            thresholds.append(best_t)
        # final fit on all train, predict test
        feats = make_features()
        Xtr = feats.fit_transform(Xtr_text)
        Xte = feats.transform(Xte_text)
        probs = np.zeros_like(Yte, dtype=float)
        for j in range(len(cats)):
            y = Ytr[:, j]
            if y.sum() == 0 or y.sum() == len(y):
                probs[:, j] = float(y.mean())
                continue
            clf = LogisticRegression(C=sc["C"], solver="liblinear",
                                     max_iter=1000)
            clf.fit(Xtr, y)
            probs[:, j] = clf.predict_proba(Xte)[:, 1]
        pred = (probs >= np.array(thresholds)).astype(int)
        agg = cm.prf(pred, Yte)
        per_cat = {}
        for j, c in enumerate(cats):
            tp = int(((pred[:, j] == 1) & (Yte[:, j] == 1)).sum())
            fp = int(((pred[:, j] == 1) & (Yte[:, j] == 0)).sum())
            fn = int(((pred[:, j] == 0) & (Yte[:, j] == 1)).sum())
            p_ = tp / (tp + fp) if tp + fp else 0.0
            r_ = tp / (tp + fn) if tp + fn else 0.0
            per_cat[c] = {"P": p_, "R": r_,
                          "F1": 2 * p_ * r_ / (p_ + r_) if p_ + r_ else 0.0,
                          "support": int(Yte[:, j].sum()),
                          "threshold": thresholds[j]}
        results[name] = {"aggregate": agg, "per_category": per_cat}
        m = agg["micro"]
        print(f"[{label}] {name}: micro P {m['P']:.3f} R {m['R']:.3f} "
              f"F1 {m['F1']:.3f}, macro F1 {agg['macro_F1_per_dim']:.3f}")
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config")
    ap.add_argument("--which", default="both", choices=["a", "b", "both"])
    ap.add_argument("--dry-run", action="store_true",
                    help="validate splits/labels only; no sklearn, no training")
    args = ap.parse_args()

    cfg = cm.load_config(args.config)
    dims = cm.load_dims(cfg)
    cats41, _ = cm.load_bank(cfg)
    data, dev, test, corpus = cm.load_corpus(cfg)
    first100 = list(range(100))
    out = {"dims32": dims}

    if args.which in ("a", "both"):
        train_a, test_a = sorted(first100 + dev), sorted(test)
        print(f"(a) train {len(train_a)} (first100+dev140) -> test {len(test_a)}")
        assert not set(train_a) & set(test_a)
        if args.dry_run:
            Y = labels_for(data, train_a[:5], dims)
            print(f"  dry-run label matrix sample shape {Y.shape}, "
                  f"positives/row {Y.sum(axis=1).tolist()}")
            out["a"] = {"train_n": len(train_a), "test_n": len(test_a),
                        "dry_run": True}
        else:
            out["a"] = {"train_n": len(train_a), "test_n": len(test_a),
                        **run_split(cfg, data, train_a, test_a, dims, cats41, "a")}

    if args.which in ("b", "both"):
        try:
            official, unmapped = official_indices(cfg, data)
        except SystemExit as e:
            if args.which == "both" and not args.dry_run:
                cm.warn(str(e))
                out["b"] = {"error": str(e)}
                official = None
            else:
                raise
        if official:
            audit = {
                "official_train_n": len(official["train"]),
                "official_test_n": len(official["test"]),
                "unmapped": {k: len(v) for k, v in unmapped.items()},
                "test_overlap_first100": len(set(official["test"]) & set(first100)),
                "test_overlap_dev": len(set(official["test"]) & set(dev)),
                "test_overlap_test270": len(set(official["test"]) & set(test)),
                "train_overlap_first100": len(set(official["train"]) & set(first100)),
                "train_overlap_dev": len(set(official["train"]) & set(dev)),
            }
            print("(b) official split overlap audit:", json.dumps(audit))
            out["b"] = {"audit": audit}
            if not args.dry_run:
                out["b"].update(run_split(cfg, data, official["train"],
                                          official["test"], dims, cats41, "b"))
    p = os.path.join(cm.out_dir(cfg), "supervised_results.json")
    cm.write_json(p, out)
    print(f"wrote {p}")


if __name__ == "__main__":
    main()
