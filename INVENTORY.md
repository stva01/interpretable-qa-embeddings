# Repo inventory — stva01/interpretable-qa-embeddings

## The method (read this first)

`inventory.json` (in this same directory) is the source of truth for what each file in this repo does. If you are an AI agent working in this repo, read `inventory.json` before touching any file: it tells you, for every file, what it is, what it does, and whether it is a canonical source, a canonical result, or a reference document. This markdown file is the human-readable version of the same information; if the two ever disagree, the JSON wins.

Coverage: **2926 files, 19,039,660 bytes**, in **42 groups** and **124 individually listed files**. Every file in the repo belongs to exactly one group (by directory). The individually listed files are a lookup index for the distinctive ones; each entry names its group, so nothing is double-counted. The bulk answer files (2,500+) and chunk logs are covered by their group entry only — they are not listed one by one.

Status values:

- `keep` — canonical source or canonical result. Do not delete; do not regenerate silently.
- `generated` — regenerable from source (the entry notes the generator). Safe to rebuild; keep the source.
- `reference` — documentation, summaries, logs. Read it; do not treat it as data.

No file in this repo has status `waste`. The waste list lives only in the waste policy below (patterns that must never be committed).

## Repo layout

```
.
├── README.md                  # project story, headline results, exclusions
├── cuad/                      # all CUAD work (a second dataset folder will sit alongside this)
│   ├── README.md              # dataset, method, results, run history
│   ├── data/                  # dataset download script + notes
│   ├── questions/             # all question-bank versions
│   ├── code/                  # scorers, splitters, builders, baselines
│   ├── paper/                 # paper build source (PDF + figures are built, not stored)
│   ├── docs/                  # framing plan, bank design, run notes, draft page
│   └── results/               # scores, summaries, manifests, chunk logs, answers by run
└── docs/
    └── qa-embeddings-literature-review/   # systematic review of the QA-Emb field
```

## Groups

| Group | Files | Bytes | What it is |
|---|---|---|---|
| `.` | 2 | 6,576 | Repo entry point: top-level README (project story, headline results, structure, reproduce steps, exclusions) and .gitignore. |
| `cuad` | 1 | 6,403 | CUAD dataset folder: its README is the dataset/method/results/run-history guide for all CUAD work; a second dataset folder will sit alongside this one. |
| `cuad/audit-2026-12-13` | 26 | 688,944 | 2026-12-13 audit run: baseline-corpus reconciliation, timeline/provenance audits, number consistency, broad-A/ranking/bootstrap/baseline/classifier scores, model-call prep (old-10 control, pinned rerun, quote-support sample) and scripts. |
| `cuad/code` | 35 | 288,296 | All runnable code: scorers, chunk splitters, question builders, merge/validate scripts, E5/BM25 baseline and export scripts, experiment prep/scoring. |
| `cuad/data` | 2 | 2,666 | Dataset access: download script (fetches CUAD_v1.json from HuggingFace) + notes on both dataset options (download vs 3-part split). |
| `cuad/docs` | 11 | 524,611 | Design and planning documents: framing plan, question-bank design, retrieval test design, v4 prep/census, evidence-limitation draft, draft pilot page, 2026-12-13 provenance/literature/paper audits and next plan. |
| `cuad/paper` | 3 | 113,685 | Paper build source: the script that builds the 30-page PDF (2026-12-13 revision; binary-32 headline) and the script that renders its 10 figures (the PDF and PNGs themselves are not in the repo). |
| `cuad/questions` | 13 | 202,657 | Every question-bank version used, pilot v1 through final v5.1, plus the paraphrase rewording and its original-to-paraphrase map. |
| `cuad/results/answers/510` | 510 | 3,174,590 | 510 answer files, one per contract (contracts 0-509), from the full fresh 510 run on broad-A wording + 20k chunks (the pre-specified main result). |
| `cuad/results/answers/alpha` | 100 | 633,139 | 100 answer files (contracts 0-99) from the alpha run (v2 questions); worst categories identified here. |
| `cuad/results/answers/evidence` | 242 | 484,999 | 222 per-item evidence-necessity results + worker batch manifests (trust experiment: do YES answers depend on their quoted evidence? flip rate 54.1%). |
| `cuad/results/answers/evidence/exposed_versions_evidence_redo2` | 5 | 3,349 | 5 preserved redo2 answer files whose workers had seen the original chunks. Superseded by the clean redos; kept as audit trail, not scored. |
| `cuad/results/answers/evidence/scan_versions_evidence_batch1` | 3 | 763 | 3 preserved keyword-scan versions from evidence batch 1. Superseded by full-read redos; kept as audit trail, not scored. |
| `cuad/results/answers/evidence/scan_versions_evidence_batch2` | 24 | 20,379 | 24 preserved keyword-scan versions from evidence batch 2. Superseded by full-read redos; kept as audit trail, not scored. |
| `cuad/results/answers/evidence/scan_versions_evidence_batch3` | 24 | 20,945 | 24 preserved keyword-scan versions from evidence batch 3. Superseded by full-read redos; kept as audit trail, not scored. |
| `cuad/results/answers/evidence/scan_versions_evidence_batch5` | 24 | 13,530 | 24 preserved keyword-scan versions from evidence batch 5. Superseded by full-read redos; kept as audit trail, not scored. |
| `cuad/results/answers/evidence/scan_versions_evidence_batch6` | 24 | 20,998 | 24 preserved keyword-scan versions from evidence batch 6. Superseded by full-read redos; kept as audit trail, not scored. |
| `cuad/results/answers/evidence/scan_versions_evidence_batch7` | 5 | 945 | 5 preserved keyword-scan versions from evidence batch 7. Superseded by full-read redos; kept as audit trail, not scored. |
| `cuad/results/answers/evidence/scan_versions_evidence_batch9` | 24 | 19,199 | 24 preserved keyword-scan versions from evidence batch 9. Superseded by full-read redos; kept as audit trail, not scored. |
| `cuad/results/answers/factorial` | 31 | 867,804 | 31 answer files from the factorial/chunk-size tests: 1 combined broad-A 20k file (contracts 0-99) + 15 middle-10k + 15 middle-35k (the 15 longest contracts). |
| `cuad/results/answers/paraphrase` | 52 | 302,655 | 50 paraphrase answer files (one per sampled contract, re-answered with reworded questions) + the sample and batch manifests. |
| `cuad/results/answers/paraphrase/scan_versions_paraphrase_batch1` | 12 | 66,263 | 12 preserved keyword-scan versions from paraphrase batch 1. Superseded by full-read redos; kept as audit trail, not scored. |
| `cuad/results/answers/pilot` | 21 | 110,992 | 21 files: the 10-contract pilot answers under v1 questions (answers_0-9) and v2 questions (answers_v2_0-9), plus a README. |
| `cuad/results/answers/stability` | 100 | 596,467 | 100 answer files (contracts 0-99) from the stability re-run (v3 questions, genuinely enforced chunking; established ~+/-0.1 per-category run-to-run variance). |
| `cuad/results/answers/v3` | 100 | 639,670 | 100 answer files (contracts 0-99) from the v3 run (9 definitions rewritten from alpha's errors). |
| `cuad/results/answers/v4` | 100 | 616,830 | 100 answer files (contracts 0-99) from the v4 run (CRE + Post-Termination wording tightened; CRE false alarms 17 -> 3). |
| `cuad/results/answers/v5` | 820 | 2,853,773 | 820 files: the v5 dev pass (140 raw 4-answer files + 140 merged 41-answer files) and test pass (270 raw + 270 merged) on contracts 100-509. |
| `cuad/results/answers/v5.1` | 410 | 2,583,917 | 410 merged answer files (140 dev + 270 test) for v5.1: v5 answers with the Volume dimension swapped back to broad-A wording (zero new calls). |
| `cuad/results/answers/v5/scan_versions_worker3` | 21 | 15,435 | 21 preserved keyword-scan versions from v5 dev worker 3. Superseded by full-read redos; kept as audit trail, not scored. |
| `cuad/results/logs` | 3 | 3,504 | 3 run logs from the E5/BM25 baseline attempts (transformers, ONNX, torch). |
| `cuad/results/manifests` | 5 | 186,133 | Chunk manifests (which chunks each contract was split into) for the 510, stability, 10k and 35k splits, plus the v5 dev/test split. |
| `cuad/results/manifests/chunk_logs/510` | 56 | 43,019 | 56 chunk logs proving which chunks were read for each 510-run contract (method-integrity evidence). |
| `cuad/results/manifests/chunk_logs/experiments` | 21 | 120,128 | 21 chunk logs for the trust experiments (paraphrase + evidence-necessity). |
| `cuad/results/manifests/chunk_logs/stability` | 10 | 15,610 | 10 chunk logs for the stability run. |
| `cuad/results/manifests/chunk_logs/v4` | 10 | 27,061 | 10 chunk logs for the v4 run. |
| `cuad/results/manifests/chunk_logs/v5` | 17 | 88,552 | 17 chunk logs for the v5 dev/test passes. |
| `cuad/results/scores` | 27 | 2,905,097 | 27 score files: every run's headline, per-category, kappa, retrieval and verbatim numbers (the numbers the paper and READMEs cite). |
| `cuad/results/summaries` | 14 | 199,377 | 14 run summaries, fix logs, triage and design notes: the written record of what was tried, what worked, and what failed. |
| `cuad/retrieval-v2` | 6 | 428,524 | Frozen Phase 1 retrieval pre-registration: protocol, 80 agent-drafted queries (20 dev / 60 test), graded qrels validation on the 410 corpus, validator scripts. |
| `cuad/retrieval-v2/code` | 8 | 89,929 | Phase 2/3 experiment code for Satva's PC (CPU): query answering B/C, scoring, BM25/E5-max-sim/reranker baselines, supervised TF-IDF baseline, config + runbook. |
| `cuad/retrieval-v2/code/smoke` | 3 | 6,387 | Smoke-test fixture (synthetic 3-query set, smoke config, runner); outputs excluded. |
| `docs/qa-embeddings-literature-review` | 1 | 45,859 | Systematic review of the QA-embeddings field (20 papers): the background reading for this project. |

## Waste policy

This repo contains NO waste or temp files. Every committed file is a canonical source, a canonical result, or a reference document, and every one is listed in this inventory (by group, and the distinctive ones individually). Anything matching an excluded pattern below is temp/waste (or a local-only artifact) and must NOT be committed.

Excluded patterns (do NOT commit these; they are temp/waste or local-only):

- `chunks_510/ , chunks/ , chunks_10k/ , chunks_35k/ , masked_chunks/` — Contract chunk files (regenerable intermediate text). Regenerate: Run the split scripts in cuad/code/ (split_510.py for ~20k chunks; build_35k_chunks.py for 35k). Masked chunks are rebuilt from the evidence-result files + the original chunks. The chunk manifests are kept in cuad/results/manifests/.
- `CUAD_v1.json` — The dataset file itself (40 MB). Regenerate: Run cuad/data/download.py (fetches it from HuggingFace, theatticusproject/cuad).
- `*.onnx` — E5 model exports (e5-base-v2 416 MB, int8 105 MB); binary and too large. Regenerate: Download intfloat/e5-base-v2 from HuggingFace, then run cuad/code/export_e5_onnx.py (and bench_e5_int8.py for int8).
- `*.npz , *.npy` — E5 embedding vectors (e5_doc_vecs.npz, e5_query_vecs.npy); binary, derived data. Regenerate: Run the e5_bm25_*.py baseline scripts in cuad/code/.
- `*.pdf` — The paper PDF (binary build artifact); the literature-review PDF likewise. Regenerate: Run cuad/paper/build_paper.py (figures first: make_figures.py).
- `*.png` — Paper figures (binary build artifacts). Regenerate: Run cuad/paper/make_figures.py.
- `__pycache__/ , *.pyc` — Python bytecode; regenerated on import. Regenerate: Re-created automatically when any .py file is imported or run.
- `*.muse-github-snapshot-sync.json , *.muse-github-snapshot-sync.json.tmp-*` — Connector sync records; they reveal local paths and sync state and must never be committed. Regenerate: Not applicable — these are local-only and are never part of the repo.

**Rule for agents:** If an agent finds a file in a working copy matching an excluded pattern, it is temp/waste and must not be committed. If a file is in the repo and NOT in this inventory, treat it as unreviewed: check whether it matches an excluded pattern (waste, do not commit) or is genuinely new work (add it to inventory.json when committing).

## Individually listed files

Distinctive files (READMEs, config, question banks, code, scores, summaries, manifests, paper build scripts, logs, docs, lit-review). Each entry in `inventory.json` gives its path, kind, purpose, status, group and size. Bulk answer files and chunk logs are covered by their group entry above, not listed here.
