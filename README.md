# Interpretable Contract Embeddings by Asking Asymmetric Questions

Question-answering embeddings (QA-Emb) applied to contracts. Each embedding
dimension is an LLM's yes/no answer to a natural-language question about a
clause — so the embedding is human-readable. The question bank is
**asymmetric**: the bank used for contracts (clause presence) and the bank
used for searches (asker intent) are different but paired, and the pair is
the unit. Similarity is coverage: does the contract contain everything the
search asks for.

Dataset: CUAD (510 real commercial contracts, 41 clause categories).
Method, results and run history: see `cuad/README.md`.

## Headline results

All numbers are measured and traceable to files in `cuad/results/scores/`.
No number here is invented.

| Run | n | F1 | Accuracy | Macro-F1 | Verbatim |
|---|---|---|---|---|---|
| 510 (broad-A wording, full fresh answer) | 510 | 0.883 | 0.924 | 0.806 | 100% (6,859/6,859) |
| v5.1 test, held-out (final method) | 270 | 0.888 | 0.929 | 0.806 | 100% (3,535/3,535) |
| v5.1, dev+test | 410 | 0.889 | 0.928 | 0.811 | 100% (5,456/5,456) |

- **Post-Termination fix (v5):** F1 0.661 → 0.765 on held-out test;
  false alarms 76 → 29; precision 0.522 → 0.721.
- **Retrieval, v5.1 test:** P@3 0.767, MRR 0.850, nDCG@10 0.728
  (broad-A baseline on the same test: 0.700 / 0.733 / 0.672).
- **Retrieval vs baselines (test):** E5 P@3 0.200 / MRR 0.410;
  BM25 0.400 / 0.525; QA-coverage 0.733 / 0.817; QA+BM25 0.733 / 0.850.
  The interpretable embedding beats both black-box baselines.
- **Paraphrase stability:** agreement 0.964, Cohen's κ 0.920,
  F1 vs ground truth 0.892 — rewording the 41 questions costs no accuracy.
- **Evidence necessity** (in this repo, omitted from the paper PDF by the
  author's reporting decision): flip rate 54.1% (120/222). Answers track
  their quoted evidence about half the time; grounding is strongest for
  distinctive-clause categories and weakest for generic-language ones
  (Source Code Escrow 0/6 flipped).
- **Worst categories:** Price Restrictions (test F1 0.276) and Competitive
  Restriction Exception (0.600 at 510) — both partly label-convention
  mismatches in CUAD, not fixable by rewording.

## Structure

```
.
├── README.md
├── cuad/                  # all CUAD work (a second dataset folder will sit alongside this)
│   ├── README.md          # dataset, method, results, run history
│   ├── data/              # dataset download script + notes (dataset itself not in repo)
│   ├── questions/         # all question-bank versions
│   ├── code/              # scoring / splitting / validation / baseline scripts
│   ├── paper/             # paper build source (build_paper.py, make_figures.py)
│   ├── docs/              # framing plan, question-bank design, run notes, draft page
│   └── results/           # scores, summaries, manifests, chunk logs, answers by run
└── docs/
    └── qa-embeddings-literature-review/   # systematic review of the QA-Emb field
```

## How to reproduce

1. Get the dataset: `python3 cuad/data/download.py` (downloads
   `CUAD_v1.json` from HuggingFace, ~40 MB, CC BY 4.0). A 3-part split
   is also available — see `cuad/data/README.md`.
2. Chunk contracts at ~20k characters: `cuad/code/split_510.py`
   (20k was the peak of the 10k/20k/35k sweep; manifests are in
   `cuad/results/manifests/`).
3. Answering: LLM workers read every chunk in full (no keyword
   scanning) and answer the 41 questions in
   `cuad/questions/questions_v5.1.json` (final method). The repo contains
   the answers, not a one-click re-answer script — see `cuad/README.md`
   for the protocol.
4. Score: `cuad/code/score_510.py`, `score_v5.py`, `score_v5.1.py`,
   `score_experiments.py`. Scorers are validated by reproducing earlier
   score files exactly.
5. Paper: `cd cuad/paper && python3 make_figures.py && python3
   build_paper.py` — see `cuad/paper/README.md` for the path caveat
   (the scripts currently hardcode the original workspace paths).

## Dataset

CUAD (Hendrycks et al., NeurIPS 2021 Datasets & Benchmarks; The Atticus
Project): 510 real commercial contracts from SEC EDGAR, 41 clause
categories, 13,000+ expert annotations, CC BY 4.0. Source: HuggingFace
`theatticusproject/cuad`. The dataset file itself is NOT in this repo
(40 MB — see `cuad/data/README.md`).

## Paper

The paper PDF (27 pages, "Crafting Interpretable Contract Embeddings by
Asking Asymmetric Questions") is built from `cuad/paper/` — the PDF
itself is not in the repo (binary). See `cuad/paper/README.md`.
Reporting note: the paper PDF omits the evidence-necessity experiment
by the author's decision; the experiment and its results are in this
repo (`cuad/results/scores/evidence_necessity.json`,
`cuad/results/summaries/experiments_summary_2026-12-04.md`).

## Branches

Two branches are planned: `satva` (main) and `satva-ai` (used by the AI
agent). This staging is the initial content for both, kept at par.

## What is NOT in this repo (exclusions)

- **Contract chunk files** (`chunks_510/`, `chunks/`, `chunks_10k/`,
  `chunks_35k/`, `masked_chunks/`): regenerable from the dataset with
  the split scripts in `cuad/code/`; the chunk manifests are kept in
  `cuad/results/manifests/`.
- **The dataset file `CUAD_v1.json`** (40 MB): download it with
  `cuad/data/download.py`.
- **Binary files:** `*.onnx`, `*.npz`, `*.npy` (E5 model exports and
  embedding vectors — re-export with `cuad/code/export_e5_onnx.py` and
  the `e5_bm25_*.py` scripts), `*.pdf` (the paper PDF — rebuild from
  `cuad/paper/`; the literature-review PDF is likewise not included),
  `*.png` (paper figures — regenerate with `cuad/paper/make_figures.py`).
- **`__pycache__/` and `*.pyc`.**
- **`ecoacoustics-feasibility-2026-10-17.md`:** a different (non-CUAD)
  research direction, not part of this repo.

## Honest limits (from the measurements)

- Contracts 0–99 are contaminated (the wording was tuned on them) and
  are excluded from every v5/v5.1 headline; the clean held-out numbers
  are on 410 contracts (140 dev / 270 test).
- Per-category F1 varies ~±0.1 run-to-run; small-count categories (e.g.
  Price Restrictions, 8 ground-truth positives in test) should not be
  over-claimed.
- Per-contract cost and latency were never logged, so the paper
  presents no cost figures.
- Everything is measured on one dataset (CUAD); another domain needs
  its own question bank and has not been tested.
