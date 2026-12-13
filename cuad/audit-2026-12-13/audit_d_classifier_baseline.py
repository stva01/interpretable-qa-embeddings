#!/usr/bin/env python3
"""Audit item 8: supervised classifier baseline, dev-140 ONLY -> test-270.

(a) TF-IDF (word 1-2 + char_wb 3-5, 60k+60k, min_df=2, sublinear) OvR
    logistic regression (C=1.0, liblinear) -- hyperparams copied from
    cuad-retrieval-v2/code/config.json "supervised" so this is comparable
    to the Phase-3 supervised.py run, EXCEPT training set: supervised.py
    (a) trains first100+dev140; here train is dev-140 only, as specified.
(b) Logistic regression (C=1.0, liblinear) on existing dense E5 doc vectors
    (cuad-v5/e5_doc_vecs.npz, keyed by contract index as string, 768-d;
    mean of <=512-token window embeddings, L2-normed -- see
    cuad-v5/e5_bm25_baseline.py). Features standardised with train-fold
    mean/std inside CV, full-dev stats for the test fit.

Thresholds: per-category, chosen ONLY from 5-fold out-of-fold predictions
inside dev-140 (StratifiedKFold shuffle, seed 20261213, stratified on
label-count bucket clipped 0..5 -- multi-label approximation, same scheme
as supervised.py). Grid 0.05..0.95 step 0.05, maximise per-category F1,
ties -> lowest threshold. Test-270 is touched once, for evaluation only.
A fixed 0.5 threshold is also reported (pre-specified, not tuned).

GT: present iff not is_impossible and >=1 non-empty answer text.
Binary-32 = 41 minus the 9 value categories.

Requires scikit-learn. On this VM it was installed into a throwaway venv:
  python3 -m venv /tmp/cuad-venv
  /tmp/cuad-venv/bin/pip install "scikit-learn>=1.4" "numpy>=1.26" scipy
Run:  /tmp/cuad-venv/bin/python audit_d_classifier_baseline.py
Writes score_classifier_baseline_dev270.json next to this script.
No LLM calls. Nothing tuned on test.
"""
import json
import os
import sys
import time
import warnings

import numpy as np

warnings.filterwarnings("ignore")  # sklearn deprecation notices (C/liblinear)

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.dirname(HERE)
V5 = os.path.join(FILES, "cuad-v5")
OUT = os.path.join(HERE, "score_classifier_baseline_dev270.json")
SEED = 20261213
VALUE_CATS = ["Document Name", "Parties", "Agreement Date", "Effective Date",
              "Expiration Date", "Governing Law",
              "Notice Period To Terminate Renewal", "Renewal Term",
              "Warranty Duration"]


def load_all():
    data = json.load(open(os.path.join(V5, "CUAD_v1.json")))["data"]
    split = json.load(open(os.path.join(V5, "split_v5.json")))
    bank = json.load(open(os.path.join(V5, "questions_v5.1.json")))["questions"]
    cats41 = [q["category"] for q in bank]
    cats = [c for c in cats41 if c not in VALUE_CATS]
    assert len(cats) == 32, cats
    return data, split["dev"], split["test"], cats


def gt_matrix(data, indices, cats):
    Y = np.zeros((len(indices), len(cats)), dtype=int)
    for r, i in enumerate(indices):
        present = set()
        for qa in data[i]["paragraphs"][0]["qas"]:
            if qa.get("is_impossible"):
                continue
            if any((a.get("text") or "").strip() for a in qa.get("answers", [])):
                present.add(qa["id"].split("__")[1])
        for j, c in enumerate(cats):
            Y[r, j] = 1 if c in present else 0
    return Y


def prf_counts(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0
    return p, r, f1


def summarise(pred, Y, cats, thresholds=None):
    per_cat, f1s = {}, []
    TP = FP = FN = TN = 0
    for j, c in enumerate(cats):
        tp = int(((pred[:, j] == 1) & (Y[:, j] == 1)).sum())
        fp = int(((pred[:, j] == 1) & (Y[:, j] == 0)).sum())
        fn = int(((pred[:, j] == 0) & (Y[:, j] == 1)).sum())
        tn = int(((pred[:, j] == 0) & (Y[:, j] == 0)).sum())
        TP += tp; FP += fp; FN += fn; TN += tn
        p, r, f1 = prf_counts(tp, fp, fn)
        f1s.append(f1)
        per_cat[c] = {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
                      "precision": p, "recall": r, "f1": f1,
                      "support": int(Y[:, j].sum())}
        if thresholds is not None:
            per_cat[c]["threshold"] = float(thresholds[j])
    p, r, f1 = prf_counts(TP, FP, FN)
    macro_p = float(np.mean([per_cat[c]["precision"] for c in cats]))
    macro_r = float(np.mean([per_cat[c]["recall"] for c in cats]))
    return {"micro": {"tp": TP, "fp": FP, "fn": FN, "tn": TN,
                      "precision": p, "recall": r, "f1": f1},
            "macro_precision": macro_p, "macro_recall": macro_r,
            "macro_f1": float(np.mean(f1s)),
            "per_category": per_cat}


def pick_thresholds(oof, Y):
    thresholds, oof_f1 = [], []
    for j in range(Y.shape[1]):
        best_t, best_f1 = 0.5, -1.0
        for t in np.arange(0.05, 0.96, 0.05):
            pred = (oof[:, j] >= t).astype(int)
            tp = int(((pred == 1) & (Y[:, j] == 1)).sum())
            fp = int(((pred == 1) & (Y[:, j] == 0)).sum())
            fn = int(((pred == 0) & (Y[:, j] == 1)).sum())
            _, _, f1 = prf_counts(tp, fp, fn)
            if f1 > best_f1:
                best_t, best_f1 = float(round(t, 2)), f1
        thresholds.append(best_t)
        oof_f1.append(best_f1)
    return thresholds, oof_f1


def fit_predict_ovr(Xtr, Ytr, Xev):
    """One logistic regression per category; returns prob matrix for Xev."""
    from sklearn.linear_model import LogisticRegression
    probs = np.zeros((Xev.shape[0], Ytr.shape[1]), dtype=float)
    for j in range(Ytr.shape[1]):
        y = Ytr[:, j]
        if y.sum() == 0 or y.sum() == len(y):
            probs[:, j] = float(y.mean())
            continue
        clf = LogisticRegression(C=1.0, solver="liblinear", max_iter=1000)
        clf.fit(Xtr, y)
        probs[:, j] = clf.predict_proba(Xev)[:, 1]
    return probs


def run_model(name, make_xy, Ydev, Ytest, cats, folds):
    """make_xy(train_pos, eval_pos, eval_is_test) -> (Xtr, Xev).
    Positions are row indices into dev (train) and dev-or-test (eval)."""
    t0 = time.time()
    oof = np.zeros_like(Ydev, dtype=float)
    for tr, va in folds:
        Xtr, Xva = make_xy(tr, va, False)
        oof[va] = fit_predict_ovr(Xtr, Ydev[tr], Xva)
    thresholds, oof_best_f1 = pick_thresholds(oof, Ydev)
    Xtr, Xte = make_xy(np.arange(len(Ydev)), np.arange(len(Ytest)), True)
    probs = fit_predict_ovr(Xtr, Ydev, Xte)
    pred = (probs >= np.array(thresholds)).astype(int)
    pred05 = (probs >= 0.5).astype(int)
    oof_pred = (oof >= np.array(thresholds)).astype(int)
    res = {
        "thresholds_dev_cv": {c: thresholds[j] for j, c in enumerate(cats)},
        "dev_oof_at_chosen_thresholds": summarise(oof_pred, Ydev, cats),
        "dev_oof_note": ("OOF probs are honest, but thresholds were selected "
                         "on these same OOF predictions, so dev numbers at "
                         "chosen thresholds are mildly optimistic."),
        "test270": summarise(pred, Ytest, cats, thresholds),
        "test270_fixed_threshold_0.5": summarise(pred05, Ytest, cats),
        "runtime_s": round(time.time() - t0, 1),
    }
    m = res["test270"]["micro"]
    print(f"[{name}] test270 micro P {m['precision']:.4f} R {m['recall']:.4f} "
          f"F1 {m['f1']:.4f} | macro F1 {res['test270']['macro_f1']:.4f} | "
          f"@0.5 micro F1 {res['test270_fixed_threshold_0.5']['micro']['f1']:.4f} "
          f"({res['runtime_s']}s)", flush=True)
    return res


def main():
    import sklearn
    from sklearn.model_selection import StratifiedKFold

    data, dev, test, cats = load_all()
    assert len(dev) == 140 and len(test) == 270
    assert not set(dev) & set(test)
    Ydev = gt_matrix(data, dev, cats)
    Ytest = gt_matrix(data, test, cats)
    texts_dev = [data[i]["paragraphs"][0]["context"] for i in dev]
    texts_test = [data[i]["paragraphs"][0]["context"] for i in test]

    buckets = np.clip(Ydev.sum(axis=1), 0, 5)
    skf = StratifiedKFold(5, shuffle=True, random_state=SEED)
    folds = list(skf.split(texts_dev, buckets))

    # ---- (a) TF-IDF word+char
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.pipeline import FeatureUnion

    def make_tfidf():
        return FeatureUnion([
            ("word", TfidfVectorizer(ngram_range=(1, 2), min_df=2,
                                     max_features=60000, sublinear_tf=True)),
            ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5),
                                     min_df=2, max_features=60000,
                                     sublinear_tf=True)),
        ])

    vocab_sizes = {}

    def tfidf_xy(tr, ev, ev_is_test):
        feats = make_tfidf()
        Xtr = feats.fit_transform([texts_dev[i] for i in tr])
        ev_texts = texts_test if ev_is_test else [texts_dev[i] for i in ev]
        Xev = feats.transform(ev_texts)
        if ev_is_test:
            vocab_sizes["word"] = len(feats.transformer_list[0][1].vocabulary_)
            vocab_sizes["char"] = len(feats.transformer_list[1][1].vocabulary_)
            vocab_sizes["total"] = int(Xtr.shape[1])
        return Xtr, Xev

    tfidf_res = run_model("tfidf", tfidf_xy, Ydev, Ytest, cats, folds)
    tfidf_res["features"] = {
        "word_ngrams": [1, 2], "char_wb_ngrams": [3, 5], "min_df": 2,
        "max_features_each": 60000, "sublinear_tf": True,
        "vocab_sizes_full_dev_fit": vocab_sizes,
        "vectorizer_fit_on": "train fold only inside CV; full dev for test fit",
    }

    # ---- (b) E5 dense doc vectors
    z = np.load(os.path.join(V5, "e5_doc_vecs.npz"))
    keys = set(z.files)
    missing = [i for i in dev + test if str(i) not in keys]
    e5_meta = {"file": "cuad-v5/e5_doc_vecs.npz",
               "n_keys": len(keys),
               "key_range": [min(int(k) for k in keys), max(int(k) for k in keys)],
               "dim": int(z[str(dev[0])].shape[0]),
               "missing_dev_or_test": missing,
               "construction": ("intfloat/e5-base-v2; contract split into "
                                "<=512-token windows ('passage: ' prefix), "
                                "window embeddings mean-pooled then averaged "
                                "into one doc vector, L2-normed "
                                "(cuad-v5/e5_bm25_baseline.py)"),
               "order": "keyed by contract index as string; no order ambiguity"}
    if missing:
        e5_res = {"error": f"missing vectors for {missing}", "meta": e5_meta}
        print("[e5] UNUSABLE:", e5_res["error"])
    else:
        Xdev_e5 = np.vstack([z[str(i)] for i in dev]).astype(float)
        Xtest_e5 = np.vstack([z[str(i)] for i in test]).astype(float)
        e5_meta["norm_dev_mean"] = float(np.linalg.norm(Xdev_e5, axis=1).mean())
        e5_meta["norm_test_mean"] = float(np.linalg.norm(Xtest_e5, axis=1).mean())
        e5_meta["finite"] = bool(np.isfinite(Xdev_e5).all()
                                 and np.isfinite(Xtest_e5).all())

        def e5_xy(tr, ev, ev_is_test):
            mu = Xdev_e5[tr].mean(axis=0)
            sd = Xdev_e5[tr].std(axis=0)
            sd[sd == 0] = 1.0
            Xev_raw = Xtest_e5 if ev_is_test else Xdev_e5[ev]
            return (Xdev_e5[tr] - mu) / sd, (Xev_raw - mu) / sd

        e5_res = run_model("e5", e5_xy, Ydev, Ytest, cats, folds)
        e5_res["meta"] = e5_meta
        e5_res["features"] = ("768-d E5 doc vector, standardised with "
                              "train-fold (CV) / full-dev (test) mean+std")

    # ---- v5.1 comparator (binary-32 subset of score_v5.1.json test)
    s = json.load(open(os.path.join(V5, "score_v5.1.json")))["test"]["per_category"]
    tp = sum(v["tp"] for k, v in s.items() if k not in VALUE_CATS)
    fp = sum(v["fp"] for k, v in s.items() if k not in VALUE_CATS)
    fn = sum(v["fn"] for k, v in s.items() if k not in VALUE_CATS)
    tn = sum(v["tn"] for k, v in s.items() if k not in VALUE_CATS)
    p, r, f1 = prf_counts(tp, fp, fn)
    v51 = {"source": "cuad-v5/score_v5.1.json test per_category, binary-32 subset",
           "micro": {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
                     "precision": p, "recall": r, "f1": f1},
           "macro_f1": float(np.mean([v["f1"] for k, v in s.items()
                                      if k not in VALUE_CATS])),
           "per_category_f1": {k: v["f1"] for k, v in s.items()
                               if k not in VALUE_CATS}}

    def gap(res):
        if "test270" not in res:
            return None
        return {"micro_f1_gap_vs_v51": res["test270"]["micro"]["f1"] - f1,
                "macro_f1_gap_vs_v51": res["test270"]["macro_f1"] - v51["macro_f1"]}

    out = {
        "item": "8 classifier baseline (dev140 only -> test270)",
        "date": "2026-12-13",
        "train": {"n": 140, "indices_source": "cuad-v5/split_v5.json dev",
                  "note": "first-100 contaminated contracts NOT used in training"},
        "test": {"n": 270, "indices_source": "cuad-v5/split_v5.json test"},
        "categories_binary32": cats,
        "gt_rule": "present iff not is_impossible and >=1 non-empty answer",
        "dev_support": {c: int(Ydev[:, j].sum()) for j, c in enumerate(cats)},
        "test_support": {c: int(Ytest[:, j].sum()) for j, c in enumerate(cats)},
        "threshold_scheme": ("5-fold StratifiedKFold (shuffle, seed 20261213, "
                             "stratified on label-count bucket clipped 0..5) "
                             "inside dev-140 only; per-category threshold "
                             "from out-of-fold probs, grid 0.05..0.95 step "
                             "0.05 maximising F1, ties -> lowest. Same folds "
                             "for both models. Nothing tuned on test."),
        "model": "OvR logistic regression, C=1.0, solver=liblinear, max_iter=1000, class_weight=None (config.json supervised hyperparams)",
        "sklearn_version": sklearn.__version__,
        "numpy_version": np.__version__,
        "tfidf_word_char": tfidf_res,
        "e5_dense": e5_res,
        "v51_comparator": v51,
        "interpretability_cost": {
            "tfidf": gap(tfidf_res), "e5": gap(e5_res),
            "reading": ("gap = classifier F1 minus v5.1 QA-embedding F1 on "
                        "the same test-270 binary-32 cells. Negative gap = "
                        "the interpretable method is ahead; positive = what "
                        "interpretability costs. Classifier is trained on "
                        "140 labelled contracts; v5.1 uses no labelled "
                        "training contracts (bank wording was shaped on "
                        "first-100/dev, disclosed)."),
        },
    }
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print(f"v5.1 comparator micro F1 {f1:.4f} macro {v51['macro_f1']:.4f}")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
