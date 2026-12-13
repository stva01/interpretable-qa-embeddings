# CUAD audit Item 9 — provenance recovery (2026-12-13, zero model calls)

Goal: recover answering model identity/version/dates/decoding from logs,
agent/session records, configs, score meta, and worker briefs across the
goal files, repo staging, and memory notes. Builds on
`cuad-paper/provenance-audit-2026-12-13.md` (Phase 0) — this pass searched
additionally: all score-file `meta` blocks (pilot→v5.1, factorial,
experiments), chunk logs/manifests, worker briefs, `*.md`/`*.py` grep for
model names (Claude/Anthropic/GPT-*/Sonnet/Opus/Haiku/Gemini/Llama),
temperature/top-p/checkpoint/decoding, memory daily notes Nov 15–Dec 5,
people/group pages, and repo-staging docs/summaries. No credentials or
secrets were encountered in the searched artifacts; nothing to redact.

## Bottom line

**Partial recovery only. The harness and dates are evidenced; the model is
not.** The defensible statement is:

> Answering was performed 2026-11-16 to 2026-12-04 by independent answering
> calls (parallel agent "workers" with a fixed written brief) inside the
> Muse agent environment, using Satva's Muse token allocation. The exact
> model, checkpoint/version, and decoding settings were not recorded in any
> run artifact and cannot be reconstructed from them.

**Do not write "a Claude model".** No artifact mentions Claude/Anthropic in
connection with answering (grep hits: none). "Muse" in these records is the
agent product/harness Satva was using ("4B Muse tokens", below), not
evidence of an Anthropic model; conflating Muse with Claude would be an
invented pin. Equally, current product documentation describing Muse's
present model family is not a run record for Nov/Dec 2026 calls and must
not be retro-fitted as the answering checkpoint (inference, not evidence —
and per-call routing/version on those dates is unrecorded).

## Evidence chain

### Harness: Muse agent environment, parallel workers — evidenced

- 2026-11-15 planning: "Satva mentioned 4B Muse tokens available"
  (`cuad-asymmetric-question-banks-2026-11-15.md:153`);
  `memory/2026-11-15.md:144-146` quote "i have 4B muse tokens", Satva
  raised "giving the entire CUAD embedding generation to Muse";
  `memory/2026-11-16.md:15` same, pilot-first agreed. 2026-12-05 pause
  because "my Muse tokens are over" (`memory/2026-12-05.md:102-109`) —
  the same allocation funded the work through the paper PDF.
- Pilot: answers produced "by parallel agents" (`cuad-pilot/README.md:5`).
- Alpha: authorised overnight run, contracts 10–99 answered fresh
  (`memory/2026-11-26.md:53-63`). v3: "two workers did not follow the
  ~20k-char chunking rule" (ibid:162). Stability: "all 10 workers' chunk
  logs verified" (`memory/2026-12-03.md:102`).
- 510: `cuad-510/worker_brief_510.md` — "You are one worker in a 51-worker
  fan-out", 10 contracts/worker, exact question file pinned, chunk-log
  output specified. This is the only full worker brief preserved.
- v5: dev "7 workers × 20 contracts", test "9 workers × 30 contracts"
  (v5 summary Steps 3–4); coordinator agent + status checks and a cancelled
  rerun agent in `memory/2026-12-04.md` (v5 running ~61 min at check;
  Volume rerun agent "stopped/closed before producing results").
  CUAD side-chat id recorded 2026-12-04 (`db787d8d-…`, memory/2026-12-04.md:31);
  message IDs for the 16:31–16:35 UTC Volume discussion on people/group
  pages. **Per-worker session/agent IDs: not recorded anywhere.**
- Answer files contain only `{contract_index, title, answers[{category,
  answer, evidence}]}` — no model, timestamp, token, or session field.
  Chunk logs contain only chunk-file lists. Score metas record run,
  contracts, questions file, chunking, GT rule, scorer validation — never
  model/decoding (checked every `score*.json` meta, pilot→v5.1).

### Dates of answering passes — evidenced to the day, mostly to the hour

| Pass | Date (UTC) | Evidence |
|---|---|---|
| Pilot v1 (10) | 2026-11-16, scored 06:57Z | score mtime; memory/2026-11-25 pilot entry |
| v2 re-pilot (10) | 2026-11-25 evening (~18:30Z questions) | mtimes; memory/2026-11-26 |
| Alpha v2 (100; 0–9 reused, 10–99 fresh) | overnight 25→26 Nov, scored 2026-11-25T19:09Z (00:39 IST 26th); meta date 2026-11-26 | score meta + mtime; memory alpha entry |
| v3 (100 fresh) | 2026-11-26, scored 13:19Z | mtime; memory v3 entry |
| Stability (100) + v4 (100) | 2026-12-03, scored 16:46Z / 17:21Z | mtimes; memory/2026-12-03 |
| Factorial broad-A/middle (100/15) | 2026-12-04 morning, broad-A scored 06:22Z | mtime; memory factorial entry |
| 510 (all fresh, 51 workers) | 2026-12-04, brief 13:44Z, started 19:11 IST, scored 14:11Z | brief/score mtimes; memory 510 entries |
| v5 dev (140) / test (270), 4 cats fresh | 2026-12-04, scored 14:50Z / 15:06Z | mtimes; v5 summary |
| v5.1 swap | 2026-12-04 16:34–16:35Z, zero new calls | timeline-audit.md |
| Paraphrase (50) + evidence-necessity (222) | 2026-12-04 evening, summary 17:15Z | mtime; experiments summary; memory |

Mtime caveat as in timeline-audit.md: corroboration only; each date above
is also in a dated summary/memory note.

### Model identity / version / decoding — not recorded (negative result)

- Grep of goal-file + repo-staging `*.md`/`*.py` for
  Claude/Anthropic/GPT-*/Sonnet/Opus/Haiku/Gemini/Llama/temperature/top-p/
  checkpoint: **no hit attaches a model or decoding setting to answering.**
  The only GPT hits are (a) Benara et al.'s GPT-4 question generation in
  the framing plan's literature summary, and (b) a ChatGPT share discussed
  2026-11-15 for project direction — neither is the answering model.
  Temperature hits are the *future* Phase-2 retrieval-v2 code/protocol
  (blank pinning template, `cuad-retrieval-v2/protocol.md:236-258`),
  written 2026-12-13 precisely because Phase 1 lacked this record.
- No API config, .env-style record, or scripted answering call exists in
  the artifacts: answering was agent workers reading chunk files and
  writing JSON, so there may never have been a temperature/seed knob set
  by the authors. Either way: nothing on record.
- Cost/latency/tokens per call: not logged (only pre-run estimates ~7.4M
  input tokens base / ~11M chunked, `cuad-v4/metrics_extra_2026-12-04.md`
  via Phase-0 audit). "Held fixed across all runs" (paper draft §2.3) is
  an assertion without per-run evidence; same-harness/same-allocation over
  2026-11-16→12-04 is evidenced, same-checkpoint is not.

## Evidence vs inference, plainly

- **Evidence:** Muse-environment agent workers; written briefs/protocol;
  dates above; question files hashable (Phase-0 audit hash table);
  deviation/redo log; verbatim checking.
- **Inference (label if used):** that all workers ran the same underlying
  model/checkpoint (plausible for one product allocation over 18 days,
  unproven); any specific model name/version from current product docs.
- **Unknown:** model family/name as recorded fact, checkpoint, decoding,
  per-call cost/latency/tokens, per-worker session IDs, full system prompt
  as presented (only the 510 brief + question-file global instruction
  survive; v5/experiment briefs described, not preserved).

## Recommended paper wording (no invented pin)

"Answering was performed between 16 November and 4 December 2026 by
independent answering calls within the Muse agent environment, each given
a fixed written brief, the question-bank file, and an assigned set of
pre-split chunk files. The exact model checkpoint and decoding settings
were not recorded at run time and cannot be reconstructed from the retained
artifacts; we therefore report run-to-run variance as the relevant
uncertainty and make no claim that depends on a specific checkpoint.
Per-call cost and latency were not logged."
