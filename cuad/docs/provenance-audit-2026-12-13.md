# CUAD paper — answering-model provenance audit (2026-12-13)

Phase 0, Task A. Scope: what is *actually recorded* in the goal files about the
answering runs behind the paper (`cuad-paper/build_paper.py`), principally the
510 run (`cuad-510/`) and the v5/v5.1 held-out runs (`cuad-v5/`), with earlier
runs (pilot/alpha/v3/stability/v4/factorial) and the paraphrase/evidence
experiments (`cuad-experiments/`) checked where they bear on provenance.
Sources searched: worker brief, score-file `meta` blocks, run summaries,
question files, chunk logs/manifests, and full-text grep of all `*.md`/`*.py`
under `files/cuad-*/` for model names, checkpoint, temperature/decoding,
cost/latency. No model calls were run for this audit; nothing was pushed.

## Bottom line

**The exact answering model and checkpoint were NOT recorded in any run
artifact.** No file names a model family, model ID, provider version, or
checkpoint pin for the answering calls; no decoding settings (temperature,
top-p, seed, max tokens) are recorded anywhere; per-call cost/latency/token
usage was not logged. What *is* well recorded is the protocol around the
model: question-bank files (hashable, below), chunking, OR-aggregation,
verbatim-evidence rule and its programmatic check, run dates (to the day),
split discipline, and every detected protocol deviation and its redo. The
paper must not invent a pin; it should state the gap plainly (paragraph
below) and treat the numbers as measurements of *this protocol as run on
those dates*, with the recorded run-to-run variance as the honest error bar.

One indirect clue exists and must be handled carefully: an early planning
note (`cuad-asymmetric-question-banks-2026-11-15.md`, lines 151–154)
estimates token counts and mentions "4B Muse tokens available" — i.e. the
runs were executed inside the Muse agent environment, in parallel
"worker" fan-outs (see brief below). That is evidence about the *harness*,
not a recorded model identity or checkpoint for any specific run, and it
should not be upgraded into a model claim in the paper. If the authors can
confirm the model from outside these artifacts (e.g. account/session
records), that confirmation — with its source — is what belongs in the
paper; the artifacts alone do not support naming one.

## Known vs NOT recorded

| Item | Status | Evidence |
|---|---|---|
| Model identity (family/name) | **NOT recorded** | Grep of all `cuad-*/` `*.md`/`*.py` finds no model name attached to answering. Paper says only "a single large language model, held fixed across all runs" (`build_paper.py` §2.3) and "a single answering model, whose checkpoint was not version-pinned" (§5.3). "Held fixed" is asserted in the paper, not evidenced by a per-run model field. |
| Checkpoint / version pin | **NOT recorded — do not invent** | No pin in any score `meta`, brief, or summary. §5.3 of the paper already concedes this. |
| Harness / execution shape | Known (partially) | `cuad-510/worker_brief_510.md`: "one worker in a 51-worker fan-out", 10 contracts per worker, chunk logs per range. v5: dev "7 workers × 20 contracts", test "9 workers × 30 contracts" (`cuad-v5/v5_summary_2026-12-04.md` Steps 3–4). Planning note mentions Muse tokens (above). Per-call session/agent IDs: not recorded. |
| Run dates | Known to the day (file dates + summary dates) | Pilot score 2026-11-16; alpha/v2 2026-11-25; v3 2026-11-26; stability + v4 2026-12-03; factorial/broad-A, 510, v5 dev+test, v5.1, paraphrase/evidence experiments all 2026-12-04 (score/summary mtimes and dated summaries `510_summary_2026-12-04.md`, `v5_summary_2026-12-04.md`, `experiments_summary_2026-12-04.md`). Time-of-day / timezone per call: not recorded. Note the 510 and v5 runs happening the same day is itself provenance-relevant (same-day harness state), but no finer timestamping exists. |
| Prompt / question files | Known, hashable | See hash table below. The 510 brief pins the exact file ("EXACT — do not paraphrase, do not use any other version": `cuad-factorial/questions_broadA_20k.json`, byte-identical to `cuad-510/questions_510.json`). Each question file carries `global_instruction` + `chunking_rule` + 41 category details. **Caveat:** the full prompt as actually presented to the model (system prompt, brief text, tool framing, ordering of chunk vs questions in context) is only partially preserved — the 510 worker brief survives; equivalent briefs for v5/paraphrase/evidence are described in summaries but no brief files were found for them. |
| Chunking rule | Known | Deterministic pre-split, ~20,000-char chunks at paragraph boundaries, before any answering; 1,631 chunk files + `chunks_510_manifest.json` (title/chars/n_chunks/chunk_chars/files per contract) for the 510; contracts 0–99 byte-identical to the stability run's chunks (`cuad-510/score_510.json` meta). v5 reused the same chunks (dev 450, test 861). Chunk logs checked against manifest (510/510 pass). The splitting *code* (`split_510.py`) is referenced in the 510 summary file list. |
| OR-aggregation | Known | Per contract: YES iff any chunk says YES; evidence from the YES chunk (brief rule 2; `chunking_rule` in every question file; §2.3). For v5, only the 4 rewritten categories were freshly answered; 37 categories were carried from the 510 answers, merge asserted byte-identical (`merge_v5.py`, v5 summary Step 3). v5.1 additionally swapped the Volume dimension back from the 510 answers with zero new calls (`cuad-v5/swap_volume_v51.py`; `score_v5.1.json` meta). So v5.1 test vectors are a documented composite of two answering passes (510 broad-A for 38 categories incl. Volume; v5 fresh for PT/Price/MinCommit) — the paper should say this wherever v5.1 is the headline. |
| Verbatim verification | Known | Global instruction: YES requires a word-for-word quote, else NO (question files). Programmatic check: quote must be found in contract text after whitespace/curly-quote normalisation (`verbatim_def` in score metas). 510: 6,859/6,859 after a central fix of 9 non-verbatim quotes across 6 contracts (OCR/zero-width/soft-hyphen artifacts re-quoted exactly; 510 summary caveat 6). v5.1 test: 3,535/3,535. This verifies quote *existence* (provenance), not that the quote supports the answer or that the answer depended on it. |
| Decoding / temperature / seed | **NOT recorded** | No occurrence in any artifact. Answers were produced by agent workers reading files and writing JSON, not by a scripted API call with recorded parameters — so there may be no temperature knob that was ever set; either way, nothing is on record. |
| Cost / latency / token logging | **NOT logged** (only rough planning estimates) | `cuad-v4/metrics_extra_2026-12-04.md`: "not logged per contract. Only rough totals exist: ~7.4M input tokens base, ~11M with chunking, a few dollars, 30–60 min rough estimate for a 100-contract run." Paper §8/App. already states no cost figures are presented. These estimates are pre-run planning numbers, not measurements — do not cite them as results. |
| Protocol deviations / redos | Known, unusually well logged | 510: 5 keyword-scan deviations redone with full reads, redo answers overwrite first pass (contracts 0/1/8/9, c141, c443, 170–179, multi-chunk 400–409; 510 summary caveat 5; redo chunk logs retained). v5 dev: worker 3 keyword-scanned 20 contracts (224–290); scan files preserved in `cuad-v5/scan_versions_worker3/` with README; redo changed 6/80 answers; merge used redo only. Experiments: evidence 116/222 items redone (15 changed), paraphrase batch 1 redone (20/410 changed) — full log in `cuad-experiments/experiments_summary_2026-12-04.md`. Residual risk: deviations were caught by self-report/diagnostics; undetected deviations cannot be ruled out, and the paper's Appendix E wording should keep that scope. |
| Ground-truth / scoring rule | Known | GT YES iff not `is_impossible` and ≥1 non-empty answer span; category from QA-id suffix (score metas). Scorers validated by exact reproduction of the previous run's score file before use (510 scorer vs `score_v4.json`; v5 scorer vs `score_510.json`). |
| Split discipline (v5) | Known | Contracts 100–509, seed 20261204, dev 140 / test 270 stratified by length; 0–99 contaminated (wording tuned on them) and excluded from v5 headlines (`split_v5.json`, v5 summary Step 0). One dev pass, one test pass, no re-tuning after dev. |
| Redaction handling | Known, with a recorded inconsistency | YES where clause mechanism stated but value redacted; NO where date blank; applied inconsistently at margins (c172 Governing Law flipped to NO on redo because jurisdiction redacted) — 510 summary caveat 7; paper §5.3 already discloses. |
| E5/BM25 baselines (contrast) | Known and pinned | `intfloat/e5-base-v2`, ONNX opset 14, ≤512-token windows, passage:/query: prefixes, local CPU; BM25 k1=1.5, b=0.75 (`cuad-v5/e5_bm25_*.py`, paper §6.3). The baselines are *better* pinned than the answering model — worth fixing the asymmetry in reporting, not hiding it. |

### Question-file hashes (SHA-256, computed 2026-12-13)

| File | SHA-256 |
|---|---|
| `cuad-510/questions_510.json` (= `cuad-factorial/questions_broadA_20k.json`, byte-identical) | `27fea66556ba55ca25bdb948bb91954136e9b2724ff56bfa1f50b1fb3baf3aba` |
| `cuad-v5/questions_v5.json` | `d5eb46dbee11dcc1316672bc1d347904bd103089bc8fc326e75cbdcc6bcf633a` |
| `cuad-v5/questions_v5.1.json` (note: internal `version` field still reads `v5`) | `59286aec6ec52584b512cd1537a2bf73800afeaa758ced738b56896b67d2bbcb` |
| `cuad-v4/questions_v4.json` | `e3e7dd079dd39d85d5a8c0ab505757693b4cc3f449620c0ede5b5a492c070d16` |
| `cuad-experiments/questions_paraphrased.json` | `4aebed5c4dcb6bf85b39309cbc2fc67698e15894550a9605df9342e16974b5a7` |

Hashes pin the files as they exist now; they cannot prove the files were
unchanged between run and audit (no hash was recorded at run time), though
the brief/score-meta cross-references and byte-identity checks in the merge
scripts make silent drift unlikely for the 510/v5 chain.

## Ready-to-paste honest provenance paragraph (paper)

> Answering was performed in November–December 2026 by independent model
> answering calls (defined below) executing a fixed written brief: read each
> pre-split ~20,000-character chunk in full, answer all 41 bank questions per
> chunk, OR-aggregate per contract, and attach a word-for-word quote to every
> YES. The question-bank files, chunk manifests, answer files, and deviation/
> redo log are retained and hashed in the reproducibility package; quotes
> were verified programmatically against the contract text. The exact model
> checkpoint and decoding settings for these calls were not recorded at run
> time and cannot be reconstructed from the artifacts, so exact replication
> requires re-running the protocol rather than re-invoking a pinned model;
> we therefore report run-to-run variance (stability replication, §5.1) as
> the relevant uncertainty and make no claim that depends on a specific
> checkpoint. Per-call cost and latency were not logged.

(If the authors can externally confirm the model family, insert it in the
first sentence with its source, e.g. "using <model>, as confirmed from
<record>; the checkpoint was not pinned" — do not insert it from memory
alone.)

## Replacement term for "workers"

Define once, in §2.3, and use throughout (including Appendix E):

> **Independent model answering call** — one isolated invocation of the
> answering model, given the written brief, the question-bank file, and an
> assigned set of pre-split chunk files, returning one answer file per
> contract; calls shared no context with each other and were scored
> centrally.

Short form after definition: "answering call" (e.g. "five answering calls
deviated from the full-read protocol and were redone"). This replaces
"worker(s)" everywhere in the paper; internal artifact filenames
(`worker_brief_510.md`, `scan_versions_worker3/`) keep their names and are
glossed once if cited.

## Recommended Phase 0 edits flowing from this audit

1. §2.3: replace "held fixed across all runs" (unverifiable from artifacts)
   with the provenance paragraph above; add the defined term.
2. Wherever v5.1 is headlined, state the composite provenance (38 categories
   from the 510 broad-A pass, 3 from the v5 fresh pass, Volume swapped back,
   zero new calls for the swap).
3. Keep §5.3's checkpoint concession; extend it to decoding settings and
   cost/latency in one place rather than scattering.
4. Future runs (Phase 2 query-side): record model ID, date, prompt hash, and
   decoding settings per call at run time — the gap above is the reason.
