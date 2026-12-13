# CUAD retrieval-v2 — Phase 2/3 code package (runbook)

Implements the frozen `../protocol.md` (2026-12-13) exactly: 410-contract
corpus (dev140+test270, first 100 excluded), 80 queries (20 dev / 60 test),
conditions A/B/C, rarity-weighted coverage primary, graded qrels, strict
metrics, stratified paired bootstrap. **Primary confirmatory test = B vs C
nDCG@10 on the 60 test queries.** Dev queries are for pipeline debugging
only — never pool them into the primary result, and do not tune anything on
test queries (protocol §10).

Dimension order and intended bits are read from `../queries.json`
(`dimension_order`, `intended_bits`) and cross-checked against
`../../cuad-v5/questions_v5.1.json`. Nothing about order is hardcoded.

All runtimes below are **estimates** for an i7-1355U / 16 GB / Iris Xe laptop
(no discrete GPU), unless marked measured. RAM figures are estimates too.

## 0. Layout expected

```
cuad-retrieval-v2/
  protocol.md  queries.json  qrels-validation.json   (Phase 1, frozen)
  code/            <- this package; run everything from here
  outputs/         <- created by the scripts (see §7)
../cuad-v5/        CUAD_v1.json, split_v5.json, questions_v5.1.json,
                   answers_v5.1_{dev,test}_*.json, e5-base-v2{,-int8}.onnx
```

Paths live in `config.json` (relative to `cuad-retrieval-v2/`). Edit there if
your PC layout differs. **No secrets in config** — API keys only via env vars.

## 1. Setup (once)

```bash
cd cuad-retrieval-v2/code
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
bash smoke/run_smoke.sh        # mock backend, no model calls; ~10 s
```

`requirements.txt` is CPU-only: numpy, scikit-learn (<1.8, liblinear),
onnxruntime, tokenizers, huggingface-hub. Heavy optional deps (torch +
transformers, ~200 MB+ CPU wheel) are **not** needed except for exporting the
cross-encoder ONNX and the optional long-context embedder — see §5/§6.
Lighter alternative used throughout: pre-exported ONNX + `tokenizers`.

Fill the protocol §8 pinning record (model id/version, prompt hash, decoding,
dates, cost) **before** answering test queries. The answering script logs
model, date, prompt SHA-256, decoding, latency and token counts per query.

## 2. Query answering — conditions B and C (160 calls)

One batched call per query per condition (80 × 32 questions). Backend is
explicit in `config.json` (`answering.backend`, default `ollama`) or
`--backend`; it is never auto-chosen.

```bash
# Option 1: local Ollama
ollama pull <model>                      # your pinned model
export CUAD_OLLAMA_MODEL=<model>         # OLLAMA_HOST if not localhost:11434
python3 answer_queries.py --dry-run --limit 2     # inspect prompts first
python3 answer_queries.py                          # B and C, resumable

# Option 2: OpenAI-compatible API
export CUAD_LLM_BASE_URL=https://api.openai.com/v1   # or any compatible endpoint
export CUAD_LLM_API_KEY=...                          # env only, never config
export CUAD_LLM_MODEL=<exact-model-id>
python3 answer_queries.py --backend openai --dry-run --limit 2
python3 answer_queries.py --backend openai
```

- B questions: if `paths.query_bank_json` is set, that bank is used verbatim
  (`{category: question}`); otherwise questions are derived from the v5.1
  bank detail with the frozen template in `answer_queries.py` and a warning
  is printed. **Decide/pin the B bank on dev queries only, then freeze it.**
- C questions: v5.1 passage-side detail verbatim, applied to the query text.
- Output: `outputs/query_answers/{B,C}/<qid>.json` (bits, model, date,
  prompt hash, decoding, latency, tokens, raw reply, `parse_ok`).
- **Resume:** completed per-query files are skipped; kill and rerun freely.
  `--force` redoes. Retries cover transport errors only; an unparseable
  reply becomes all-zero bits, is counted (`parse_ok: false`), and is never
  re-asked with a changed prompt (protocol §4).
- Runtime estimate: API — 160 calls, roughly 5–20 min depending on provider.
  Ollama 7–8B Q4 on this CPU — estimate 20–60 s/query, so ~1–2.5 h total.
  RAM estimate: model size + ~1 GB.

## 3. Baselines — BM25 and E5 max-similarity

```bash
python3 baselines.py --methods bm25
python3 baselines.py --methods e5            # fp32 ONNX from cuad-v5/
python3 baselines.py --methods e5 --int8     # int8 variant (separate cache)
```

- BM25: k1=1.5, b=0.75, `[a-z0-9]+` tokens (protocol §8.1).
  Estimate <1 min, <1 GB RAM (measured ~2 s index+3 queries on a 1.5-core VM).
- E5: `intfloat/e5-base-v2` ONNX, ≤512-token windows, **128-token overlap**,
  `passage:`/`query:` prefixes, contract score = **max chunk cosine**
  (protocol §8.2). Chunk vectors checkpointed per contract to
  `outputs/e5_chunks/<idx>.npz` (int8: `e5_chunks_int8/`) — resumable; a
  killed run continues where it stopped. Tokenizer (`tokenizer.json`) is
  fetched from Hugging Face on first run (needs internet once).
  Estimate: ~13–14k chunks over 410 contracts; fp32 ~25–60 min, int8
  ~15–40 min on this CPU; RAM ~1–2 GB. (Prior mean-pooled run: ~7
  contracts/min on a 1.5-core VM; your laptop has far more cores.)
- Rankings accumulate in `outputs/baseline_rankings.json`
  (`{method: {qid: [contract_index, ...]}}`); methods can run in any order,
  one at a time, without clobbering each other.

### 3a. Optional larger dense baseline — E5-large (off by default)

Added 2026-12-13 (audit item 7); **not downloaded or run in the audit**.
Config: `baselines.e5_large` in `config.json` (default
`intfloat/e5-large-v2`, `enabled: false`). It reuses the exact E5 pipeline
above — ≤512-token windows, 128-token overlap, `passage:`/`query:` prefixes,
contract score = max chunk cosine — so model size is the only change vs
e5-base. Chunk vectors checkpoint to `outputs/e5_large_chunks/` (int8:
`e5_large_chunks_int8/`), rankings save as `e5_large_maxsim` in
`baseline_rankings.json`, and `score.py` picks them up like any baseline.
Pin the model choice before evaluating on test queries; do not swap after
seeing test results. (`BAAI/bge-large-en-v1.5` is listed in config only as an
alternative name: BGE uses different query/passage prefixing, so it is **not**
a drop-in `model_name` swap — that would need a code change and its own pin.)

One-time ONNX export (needs torch+transformers, throwaway venv is fine, as
in §5):

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install transformers
python3 - <<'EOF'
from transformers import AutoModel, AutoTokenizer
import torch, os
name = "intfloat/e5-large-v2"
os.makedirs("../models", exist_ok=True)
tok = AutoTokenizer.from_pretrained(name)
model = AutoModel.from_pretrained(name).eval()
enc = tok(["query: hello"], return_tensors="pt")
torch.onnx.export(model, (enc["input_ids"], enc["attention_mask"]),
    "../models/e5-large-v2.onnx",
    input_names=["input_ids", "attention_mask"],
    output_names=["last_hidden_state"],
    dynamic_axes={"input_ids": {0: "b", 1: "s"},
                  "attention_mask": {0: "b", 1: "s"},
                  "last_hidden_state": {0: "b", 1: "s"}},
    opset_version=14, dynamo=False)
EOF
python3 baselines.py --methods e5large --e5-large          # fp32
python3 baselines.py --methods e5large --e5-large --int8   # if int8 exported
```

Estimates (labelled estimates, i7-1355U / 16 GB, no discrete GPU; e5-large
is ~3x the parameters of e5-base, 1024-dim vs 768-dim, same ~13–14k chunks):
download + fp32 ONNX ~1.3 GB on disk; RAM ~3–5 GB fp32 at batch 8
(int8 ~1.5–3 GB); runtime ~1.5–3 h fp32, ~45–120 min int8. Resumable per
contract, so an interrupted run continues where it stopped. If infeasible,
record why and drop it rather than substituting another model post hoc.

## 4. Scoring — A/B/C + baselines

```bash
python3 score.py
```

Writes `outputs/scores.json` + `outputs/scores.md`: aggregate means with
stratified-bootstrap 95% CIs (10,000 resamples, seed 20261213) for the
**60 test queries (primary)**, plus dev / all / per-stratum tables;
query-encoding P/R/F1 (micro, macro-per-query, exact-match) for B and C;
paired bootstrap B-vs-C (primary, uncorrected), B-vs-A, B-vs-each-baseline
(Holm-corrected within the baseline family), encoding macro-F1 B−C; and a
per-query nDCG@10 table. Metrics per protocol §6: nDCG@10 gain 2^grade−1;
Recall@10/20, P@5, MRR, strict P@3 all strict-relevant based. Tie-break:
SHA-256 of `20261213|<qid>|<contract_index>` (protocol §5). IDF weights are
recomputed from v5.1 predicted prevalence and were verified to match the
frozen `qrels-validation.json` weights exactly. Estimate <1 min.

Run scoring after §2+§3 for the headline table; rerun after §5/§6 to add
those methods (it picks up whatever is in `baseline_rankings.json`).

## 5. Cross-encoder reranker (top-50) — needs a one-time ONNX export

Protocol §8.4: reranks the **E5 top-50**; scores query vs each contract's
**top-3 E5 chunks**, contract score = max chunk score. Default model in
config: `cross-encoder/ms-marco-MiniLM-L-6-v2` (pin your choice before test
evaluation). Export once (this is the one step needing torch+transformers;
do it in a throwaway venv if you don't want them in the main one):

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install transformers
python3 - <<'EOF'
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch, os
name = "cross-encoder/ms-marco-MiniLM-L-6-v2"
os.makedirs("../models/ms-marco-MiniLM-L-6-v2", exist_ok=True)
tok = AutoTokenizer.from_pretrained(name)
tok.save_pretrained("../models/ms-marco-MiniLM-L-6-v2")
model = AutoModelForSequenceClassification.from_pretrained(name).eval()
enc = tok(["query"], ["passage"], return_tensors="pt")
torch.onnx.export(model, (enc["input_ids"], enc["attention_mask"]),
    "../models/ms-marco-MiniLM-L-6-v2.onnx",
    input_names=["input_ids", "attention_mask"], output_names=["logits"],
    dynamic_axes={"input_ids": {0: "b", 1: "s"}, "attention_mask": {0: "b", 1: "s"},
                  "logits": {0: "b"}}, opset_version=14, dynamo=False)
EOF
python3 baselines.py --methods rerank     # resumable per query
```

Estimate: 80 × 50 × 3 = 12,000 pairs, MiniLM batched — ~10–30 min, ~1 GB RAM.
Scores checkpoint to `outputs/rerank_scores/<qid>.json`.

## 6. Optional, off by default

```bash
python3 baselines.py --methods longctx --long-context   # RAM WARNING
python3 baselines.py --methods llm --llm-scorer         # candidate pool only
```

- **Long-context embedder** (protocol §8.3): needs torch+transformers;
  estimate several GB RAM (4–8 GB+) and potentially hours on CPU for 410
  contracts. If infeasible, record why and drop it — don't swap models after
  seeing test results.
- **LLM relevance scorer** (protocol §8.5): pool = union of top-20 from
  B, C, BM25, E5 per query; order-blinded (shuffled, seed in config, no
  method labels); pool-restricted metrics, reported separately. Estimate:
  up to ~80 candidates/query worst case (typically fewer), i.e. thousands of
  calls — API ~1–3 h and real cost; Ollama much longer. Checkpointed per
  candidate in `outputs/llm_scores/`.

## 7. Supervised baseline (Phase 3)

```bash
python3 supervised.py --which a     # train first100+dev140 -> test270
python3 supervised.py --which b     # official 408 -> 102 (see below)
python3 supervised.py               # both
```

TF-IDF word (1–2) + char_wb (3–5) n-grams, one-vs-rest logistic regression;
per-label thresholds tuned on out-of-fold predictions **inside train only**.
Reports binary-32 and all-41 micro/macro P/R/F1 + per-category table to
`outputs/supervised_results.json`. Estimate: ~5–20 min per split on this
CPU, 2–4 GB RAM (measured: reduced-feature variant 2m06s on a 1.5-core VM).

Official split (b): place the official CUAD train/test SQuAD-format JSONs at
`official/CUAD_v1_train.json` / `official/CUAD_v1_test.json` (paths in
config; or set `paths.official_download_urls` to direct links and the script
downloads them). Contracts are mapped to CUAD_v1 indices by exact title;
unmapped titles and the overlap audit vs first-100/dev/test-270 are printed
and saved. Official-test numbers are a comparability check with overlap
disclosed, not an untouched test (bank was shaped on first-100/dev).

## 8. Outputs and what to send back / commit

```
outputs/
  query_answers/{B,C}/<qid>.json   raw answers + provenance (commit these)
  baseline_rankings.json           all baseline rankings (commit)
  scores.json  scores.md           headline tables (commit)
  supervised_results.json          Phase 3 results (commit)
  e5_chunks*/  rerank_scores/  llm_scores/   checkpoints (large; commit
                                   rerank/llm scores if small, skip e5_chunks)
code/smoke/outputs/                smoke artefacts — delete/exclude
```

Send back / commit: `outputs/scores.md` + `scores.json`,
`supervised_results.json`, `baseline_rankings.json`, the B/C answer folders,
the filled pinning record, and any deviations log. Do not commit API keys
(env vars only), `.venv/`, model ONNX files, or `smoke/outputs/`.

## Checkpoint / resume summary

| Step | Checkpoint | Resume behaviour |
|---|---|---|
| answer_queries | per query × condition JSON | skips completed; `--force` redoes |
| E5 | per contract `.npz` chunk vectors | skips embedded contracts |
| rerank | per query score JSON | skips scored queries |
| LLM scorer | per candidate, saved each call | skips scored candidates |
| BM25 / score / supervised | none (fast / single-shot) | rerun from scratch |

All JSON writes are atomic (tmp + rename), so killing a run mid-write never
leaves a half-written file that resume would mistake for complete.
