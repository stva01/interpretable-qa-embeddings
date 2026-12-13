# CUAD audit — model-call items 10, 11, 12: prep plan (2026-12-13)

**Status: prep only. No LLM answering/judging calls were run for this plan.**
Scripts were dry-run tested (prompts/counts only). Every run below needs a
pinned model decision first (protocol.md §8 pinning record: provider, exact
model id/version, prompt hash, decoding, date, cost). Temperature 0
everywhere in the prepared scripts. Nothing is tuned on test; the old-10
and quote items are exploratory/diagnostic, never pooled with the frozen
80-query Phase 2 confirmatory test.

Files prepared in this folder (`cuad-audit-2026-12-13/`):

| File | Item | Purpose |
|---|---|---|
| `queries_old10.json`, `config_old10.json`, `audit_d_make_old10.py` | 10 | old-10 queries in retrieval-v2 format + isolated-output config |
| `audit_d_rerun_contracts.py` | 11 | pinned-model re-answer of test-270, exact original chunks |
| `quote-audit-sample.json`, `audit_d_quote_sample.py` | 12 | stratified 100-YES sample, blinded judge fields |
| `audit_d_judge_quotes.py` | 12 | judge runner + hand-check CSV export + scorer |

Paths in `config_old10.json` are relative to `cuad-retrieval-v2/` and assume
`cuad-audit-2026-12-13/` and `cuad-retrieval-v2/` are siblings (true here);
adjust if the PC layout differs.

---

## Item 10 — Symmetric-bank control + model-answered query bank on the old 10 queries

### What already exists / verification

`cuad-retrieval-v2/code/answer_queries.py` already implements exactly this:
condition **B** = asymmetric query bank (derived from v5.1 detail with the
frozen template in the script, or a pinned `query_bank.json` if configured),
condition **C** = symmetric control (32 passage-side v5.1 questions verbatim
applied to the query text), one batched call per query per condition,
resumable, provenance-logged. `score.py` computes A (hand-set intended
bits) / B / C rankings over the 410 v5.1 passage vectors (rarity-weighted
coverage primary) plus query-encoding P/R/F1 vs intended bits and paired
bootstrap. **No new answering/scoring code was needed.** What was missing
was (a) the old-10 queries in that format and (b) output isolation so
scoring them cannot overwrite the frozen-80 `outputs/scores.json`.

Prepared: `queries_old10.json` (OLDQ1–OLDQ10; text + hand-assigned `fires`
copied from `cuad-v4/score_v4.json` `retrieval.queries`; intended bits over
the frozen 32-dim order; all two-clause, `split: "test"` so `score.py`
treats them as its primary set) and `config_old10.json` (identical to
`code/config.json` except `paths.queries_json` →
`../cuad-audit-2026-12-13/queries_old10.json` and `paths.output_dir` →
`../cuad-audit-2026-12-13/outputs_old10`). Verified here with
`answer_queries.py --config …/config_old10.json --dry-run --limit 1`
(prompts render for B and C; no model called, nothing written).

### Exact PC commands

```bash
cd cuad-retrieval-v2/code
# pin the model first (protocol §8); B-bank wording decision below
export CUAD_OLLAMA_MODEL=<pinned-model>          # or CUAD_LLM_* for API
python3 answer_queries.py --config ../../cuad-audit-2026-12-13/config_old10.json --dry-run --limit 1
python3 answer_queries.py --config ../../cuad-audit-2026-12-13/config_old10.json
python3 score.py          --config ../../cuad-audit-2026-12-13/config_old10.json
# API variant: add --backend openai and set CUAD_LLM_BASE_URL/API_KEY/MODEL
```

Scale: **20 calls** (10 queries × B/C). Prompt size measured from the
dry-run prompts: B ≈ 132k chars, C ≈ 100k chars total → ≈ 58k input tokens
at 4 chars/token; output ≤ ~200 tokens/call (32 yes/no). Cost is negligible
under any pricing tier (formula in item 11); Ollama estimate a few minutes
total. Outputs land in `cuad-audit-2026-12-13/outputs_old10/`
(`query_answers/{B,C}/OLDQ*.json`, `scores.json`, `scores.md`).

### Decisions to pin before running

1. **B-bank wording.** `paths.query_bank_json` is null, so B questions are
   derived by the template in `answer_queries.py` ("Is the user asking for
   contracts that have this feature? Feature (X): <v5.1 detail>") and a
   warning is printed. Either accept/pin that template as the B bank, or
   write a hand-authored `query_bank.json` and point the config at it.
   **Use the same B bank here as in frozen Phase 2**, or the old-10 result
   says nothing about the Phase-2 B condition. Bank development may use the
   20 dev queries of the frozen 80 (protocol §4) — not these 10, and not
   test queries.
2. **Same model + decoding for B and C** (protocol §4); ideally the same
   pinned model as Phase 2 and item 11, so passage/query model mismatch
   (item 11) is at least held constant.

### Agreement-with-hand-assignments metric (definition)

For each condition X ∈ {B, C}, compare the model-answered 32-bit query
vector against the hand-assigned intended bits (`fires`), over the
10 × 32 = 320 cells:

- **Micro P/R/F1**: TP = cells where model=1 and hand=1; FP = model=1,
  hand=0; FN = model=0, hand=1 (20 hand-positive cells: 10 queries × 2).
  This is `score.py`'s `query_encoding` output (`cm.prf`).
- **Macro-F1 per query** and **exact-match rate** (queries whose 32-bit
  vector equals the hand vector exactly) — also in `query_encoding`.
- Report B and C side by side, plus the per-query table (which intended
  bits were missed, which extra bits fired). With n=10 queries these are
  descriptive only — no bootstrap significance claims (score.py will emit
  CIs; do not quote them as confirmatory).
- Retrieval side: A vs B vs C nDCG@10 / strict P@3 / MRR over the 410
  corpus from `scores.md`, for continuity with the v5.1 old-10 reporting
  (hand-set A is the historical headline; B/C show what model-answered
  query encoding does to it).

### Exploratory vs frozen

The old 10 queries and their hand assignments were used throughout
v4/v5/v5.1 development and reporting — they are **not** a held-out test.
Item 10 is a continuity/diagnostic check ("does the historical headline
survive model-answered query encoding, and does asymmetry B beat symmetric
C on the queries we have been quoting?"). The confirmatory asymmetry test
remains the frozen 80-query Phase 2 (60 test queries, protocol §1/§10).
Never pool old-10 numbers into Phase-2 aggregates; label them exploratory
wherever reported. A B≤C result here does not trigger protocol §10 (that
rule binds the frozen test), but it would be a warning sign worth knowing
before Phase 2 spend.

---

## Item 11 — Re-run test-270 with one pinned model

### Prepared script

`audit_d_rerun_contracts.py` (this folder; stdlib only). Dry-run verified
here; **not run against any model**. Design:

- Reuses the **exact original chunk files**
  (`cuad-510/chunks_510/c<idx>_chunk<k>.txt` via
  `chunks_510_manifest.json`) for all 270 test contracts, so chunking is
  held constant and the only changed variable vs v5.1 is the answering
  model. (Fallback re-chunking at ~20k chars paragraph boundaries yields
  864 chunks, +3 drift — only used if chunk files are missing.)
- Per chunk: one call, all **41** v5.1 questions
  (`cuad-v5/questions_v5.1.json` bank + global verbatim-quote instruction),
  JSON `{n: {answer, evidence}}` reply. OR-aggregate across chunks (YES if
  any chunk YES; evidence from first YES chunk) — same rule as v5.1.
- Backends: `ollama` (sets `num_ctx=16384` — chunk ≈5k tokens + bank
  ≈2.7k tokens + output exceeds Ollama's 4096 default, which would
  silently truncate) or OpenAI-compatible API. Temperature 0,
  `max_tokens=4000`. Transport retries only; unparseable chunk = all-NO
  for that chunk, counted, never re-asked with a changed prompt.
- Resumable per contract, atomic writes:
  `outputs_rerun/answers_rerun_test_<idx>.json` (same shape as v5.1
  answers, so `score_v5.py`'s subset scorer can score it directly) and
  `outputs_rerun/raw/<idx>.json` (raw replies, prompt SHA-256, model,
  date, token counts, latency, parse_ok per chunk).

### Call count and token estimate (measured from dry-run)

- **861 chunk-calls** over 270 contracts (mean 3.19/contract, max 18),
  matching the logged v5.1 test chunk count exactly.
- Total prompt size **25.10M chars** (14.22M contract chars + 861 ×
  ~12.6k chars of bank/instructions) → **≈6.28M input tokens** at
  4 chars/token (range 5.58M–7.17M at 4.5–3.5 chars/token; legal text
  tokenises denser than prose, so treat 6.3M as central, ±15%).
- Output estimate: 41 answers with evidence quotes per chunk,
  ~400–900 tokens/call → **≈0.35M–0.78M output tokens** (estimate; the
  raw records will give exact counts after the run).
- Note the bank overhead is ~43% of input tokens. Batching fewer
  questions per call would multiply it; whole-contract single calls would
  need a ≥128k-context model for the longest contracts (338k chars) and
  would change the chunking variable — not recommended for a replication.

### API cost estimate (labelled estimate — verify prices before running)

Formula: `cost ≈ 6.28M × P_in + 0.55M × P_out` (P = price per token;
output midpoint 0.55M). Illustrative tiers, **assumed 2026-12-13 for
planning only, not quoted provider prices**:

| Assumed tier (per 1M tokens in/out) | Estimated cost |
|---|---|
| $0.15 / $0.60 (small-model tier) | ≈ $1.27 |
| $1.00 / $5.00 (mid tier) | ≈ $9.03 |
| $3.00 / $15.00 (frontier tier) | ≈ $27.09 |

Add ~15% contingency for tokeniser density and retries. Sequential API
wall-clock estimate: 861 calls × 20–60 s ≈ **5–14 h** (script is
sequential/resumable; run overnight or split by `--limit` batches —
resume skips completed contracts).

### Ollama time estimate (Satva PC: i7-1355U, 16 GB, no GPU)

Estimate, assumptions stated: 7–8B Q4 model, prompt processing
~100–200 tok/s, generation ~8–15 tok/s on this CPU. Per call ≈7.3k input
+ ~0.6k output tokens → ~75–150 s/call → **861 calls ≈ 18–36 h** total.
A 3–4B Q4 model might run ~2–3× faster (≈6–15 h) but is a different,
likely weaker answerer — that changes what the replication means.
**Do not commit to the full run blind: pilot first** (`--limit 5`, ~16
calls), measure s/call from the raw records, extrapolate, then decide.
RAM: model size + KV cache at 16k context ≈ 6–9 GB for 8B Q4 — fits
16 GB if nothing heavy runs alongside. The run is resumable, so it can
be stopped/restarted freely; keep the laptop plugged in and awake.

### Exact PC commands

```bash
cd cuad-audit-2026-12-13
python3 audit_d_rerun_contracts.py --dry-run        # counts, no calls
# API:
export CUAD_LLM_BASE_URL=<endpoint> CUAD_LLM_API_KEY=<key> CUAD_LLM_MODEL=<exact-model-id>
python3 audit_d_rerun_contracts.py --backend openai --limit 5   # pilot
python3 audit_d_rerun_contracts.py --backend openai             # full, resumable
# Ollama:
ollama pull <pinned-model>
export CUAD_OLLAMA_MODEL=<pinned-model>
python3 audit_d_rerun_contracts.py --backend ollama --limit 5
python3 audit_d_rerun_contracts.py --backend ollama
```

Scoring afterwards: point `score_v5.py`'s `load_answers_for` /
`score_subset` at `outputs_rerun/` with prefix `answers_rerun_test`
(small driver snippet; binary-32 subset as in item 8), and diff per-cell
against v5.1 answers (agreement rate, per-category flips).

### What it resolves / does not resolve

Resolves:
- **Provenance/replication**: v5.1 answers were produced by agent workers
  reading chunks (no single pinned model/version/decoding on record, and
  the Volume dimension was swapped in from the earlier 510 run). A pinned
  re-run gives one named model, temperature, prompt hash and raw replies
  for every cell — the paper can state exactly what produced the numbers.
- **Answering variance / model sensitivity**: per-cell agreement with
  v5.1 and the F1 delta quantify how much of the 0.832 headline is
  bank+method vs the particular answerer. If a pinned mid-tier model
  lands within ~±0.02 F1, the headline is robust; a large drop localises
  the claim to strong answerers and must be reported as such.

Does not resolve:
- **Bank developed with prior exposure**: question wording was shaped on
  contracts 0–99 and dev-140 (disclosed). Re-answering test-270 with a
  new model does not un-contaminate the bank; test-270 remains
  "held-out contracts, exposed bank". Only fresh contracts (or the frozen
  query-side protocol) address that.
- **Passage/query model mismatch**: if the pinned re-run model differs
  from the model that answers queries in Phase 2 (conditions B/C), the
  asymmetry comparison mixes two answerers. Pin the **same** model for
  item 11 and Phase 2 B/C if at all possible; if not, disclose both.
- **Volume provenance**: the script answers Volume with the
  `questions_v5.1.json` (broad-A) wording like every other category,
  whereas v5.1's Volume answers were swapped from the 510 run. A Volume
  delta vs v5.1 therefore mixes model change with answer-source change;
  report Volume separately.
- GT label noise, quote support (item 12), and retrieval quality are
  untouched by this item.

---

## Item 12 — Quote-support audit sample

### Sample (prepared, not judged)

`quote-audit-sample.json` via `audit_d_quote_sample.py`, **seed 20261213**.
Population: all v5.1 YES answers on test-270 in the **binary-32**
categories — **1,919 cells (1,578 TP + 341 FP; natural FP share 17.8%)**.
(The 9 value categories are excluded: "quote supports the value" is a
different audit.) Sample **n=100: 70 TP + 30 FP** — FP deliberately
oversampled so the FP support rate is estimable. Stratification: TP/FP ×
category, per-category allocation ∝ √(category YES count) within stratum
(rare categories represented, common ones not dominant),
largest-remainder, seeded draw within category, shuffled presentation
order. **All 32 categories represented.** Each item separates
`judge_visible` (category, category definition from the v5.1 bank, quote)
from `hidden_from_judge` (contract index, title, GT label, TP/FP,
verbatim-in-contract flag, `hand_check_50` flag). Mechanical check already
done: all 100 sampled quotes are non-empty and verbatim in their contract
(normalised substring) — so `quote_absent` should be ~never assigned; if a
judge assigns it, that flags judge error. That check is **not** a support
judgment.

**Hand-check subset**: 50 items flagged `hand_check_50` (seeded draw,
35 TP + 15 FP, preserving the sample's TP/FP ratio). Export with
`python3 audit_d_judge_quotes.py --export-hand-csv` → `hand_check_50.csv`
(judge-visible fields + blank verdict/rationale columns). Satva fills
verdicts blind; do not open `quote-audit-sample.json`'s hidden fields
while judging.

### Rubric (judge the quote on its own, against the definition)

- **supports** — quote alone establishes the category as defined.
- **partially** — relevant/adjacent, but an element the definition
  requires is missing, or ambiguous without more context.
- **does_not_support** — wrong clause type, negation/absence, scope-only
  wording, wrong direction (e.g. licensor vs licensee affiliate), or a
  different category.
- **quote_absent** — quote empty or not a contract quote at all.

Key interpretive point: TP/FP is vs CUAD GT, support is vs the quote.
A TP can have an unsupported quote (clause exists elsewhere; quoted text
doesn't show it) and an FP can have a supporting quote (GT missed it, or
definition/GT boundary differs). The audit measures the **evidence
quality** claim ("every YES carries a clause that shows it"), which
verbatim-rate alone does not establish.

### Judging runner (prepared, not run)

`audit_d_judge_quotes.py`: one call per item (100 calls), blinded prompt
(category + definition + quote + rubric only), temperature 0, resumable
per item to `outputs_quote_judge/<sample_id>.json` with provenance;
unparseable → recorded `does_not_support` with `parse_ok: false` for
manual review (count these; never silently re-ask). `--score` merges
model verdicts and/or the filled hand CSV with hidden fields and reports:
verdict counts, supports-rate by TP/FP, **reweighted supports-rate** at
the natural population share (0.822 TP / 0.178 FP — the headline number,
since FP was oversampled), and model-vs-hand exact agreement on the
50-item overlap.

```bash
cd cuad-audit-2026-12-13
python3 audit_d_judge_quotes.py --dry-run                 # prompt preview
python3 audit_d_judge_quotes.py --export-hand-csv         # Satva's 50
export CUAD_LLM_MODEL=<exact-model-id> CUAD_LLM_API_KEY=<key>   # or CUAD_OLLAMA_MODEL
python3 audit_d_judge_quotes.py --backend openai          # 100 judge calls
python3 audit_d_judge_quotes.py --score                   # after judging/hand-fill
```

Scale: prompt total ≈150k chars ≈ **38k input tokens** for all 100;
output ~60 tokens/item. Cost negligible (cents at mid-tier assumptions);
Ollama estimate ~15–40 min for a 7–8B Q4 model, API a few minutes.
Prefer a judge model **different from / stronger than** the answering
model if possible, and pin it; Satva's blind 50 is the ground-truth check
on the judge (report agreement; if agreement is low, hand-judge all 100
and demote model verdicts to a sensitivity).

### Reporting guidance

Report supports / partially / does-not-support rates (i) reweighted
overall, (ii) split TP vs FP, (iii) hand-50 vs model-100 with agreement.
n=100 gives ±~8–10 pp uncertainty on the overall rate (worse per stratum:
FP n=30); treat as a diagnostic with CIs, not a precise population
estimate. Do not tune the bank on these 100 and re-quote the same sample
as validation.

---

## Recommended order

1. **Item 10** (20 calls, minutes) — cheap signal on B vs C before Phase 2.
2. **Item 12 hand-50** (no calls, ~30–45 min of Satva time) + model judge
   (100 calls) — evidence-quality number for the paper.
3. **Item 11 pilot** (`--limit 5`) → extrapolate cost/time → full run only
   with the Phase-2-pinned model, ideally the same model for all three
   items and Phase 2 B/C.
