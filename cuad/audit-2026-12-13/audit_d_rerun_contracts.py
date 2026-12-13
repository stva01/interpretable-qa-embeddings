#!/usr/bin/env python3
"""Audit item 11 (prep only -- DO NOT run the answering pass without a
pinned model decision): re-answer test-270 contracts with ONE pinned model,
41 v5.1 questions per ~20k-char chunk, OR-aggregate across chunks.

This script was written and dry-run tested only; no model was called.
Backends mirror cuad-retrieval-v2/code/answer_queries.py (explicit, never
auto-chosen): ollama (CUAD_OLLAMA_MODEL, OLLAMA_HOST) or openai-compatible
(CUAD_LLM_BASE_URL / CUAD_LLM_API_KEY / CUAD_LLM_MODEL). Keys via env only.

Chunking: reuses the EXACT original chunk files
(cuad-510/chunks_510/c<idx>_chunk<k>.txt, manifest
cuad-510/chunks_510_manifest.json) when present -- 861 chunks over
test-270, matching chunk_log_v5_test_*.json -- so the only changed
variable vs v5.1 is the answering model. Fallback (chunk files missing):
replicate the v5.1 rule (~20,000-char chunks at paragraph boundaries;
that fallback yields 864 chunks, +3 drift). All 41 questions per chunk;
YES if any chunk says YES, evidence from the first YES chunk.
--dry-run prints chunk count and prompt-size totals before spending.

Output (resumable, atomic writes):
  outputs_rerun/answers_rerun_test_<idx>.json   same shape as v5.1 answers
  outputs_rerun/raw/<idx>.json                  per-chunk raw replies +
                                                provenance (model, date,
                                                prompt sha256, tokens,
                                                latency, parse_ok)
Completed contracts are skipped; --force redoes. Unparseable chunk reply
= all-NO for that chunk, counted in raw record, never re-asked with a
changed prompt (transport retries only).

Examples (PC):
  python3 audit_d_rerun_contracts.py --dry-run
  CUAD_OLLAMA_MODEL=<pinned-model> python3 audit_d_rerun_contracts.py \
      --backend ollama --limit 5        # timing pilot first
  CUAD_LLM_MODEL=<exact-model-id> CUAD_LLM_API_KEY=... \
      python3 audit_d_rerun_contracts.py --backend openai
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.dirname(HERE)
V5 = os.path.join(FILES, "cuad-v5")
OUT_DIR = os.path.join(HERE, "outputs_rerun")
CHUNK_CHARS = 20000
TEMPERATURE = 0.0
MAX_TOKENS = 4000
NUM_CTX = 16384  # chunk ~5k tok + bank ~2.7k tok + output; Ollama default
                 # 4096 would silently truncate -- do not lower this.


def chunk_text(text, limit=CHUNK_CHARS):
    if len(text) <= limit:
        return [text]
    paras = re.split(r"(\n\s*\n)", text)
    chunks, cur = [], ""
    for piece in paras:
        if len(cur) + len(piece) <= limit:
            cur += piece
            continue
        if cur:
            chunks.append(cur)
            cur = ""
        while len(piece) > limit:      # single huge paragraph: hard split
            chunks.append(piece[:limit])
            piece = piece[limit:]
        cur = piece
    if cur:
        chunks.append(cur)
    return chunks


def build_prompt(bank, chunk, idx, k, n):
    lines = [bank["global_instruction"], "",
             f"Contract chunk {k + 1} of {n} (contract index {idx}). "
             "Answer every question about THIS chunk only. If the clause "
             "is not in this chunk, answer no.", "",
             "Questions:"]
    for j, q in enumerate(bank["questions"], 1):
        lines.append(f"{j}. {q['category']}: {q['detail']}")
    lines += ["", "Contract chunk:", chunk, "",
              'Reply with ONLY a JSON object mapping each number (as a '
              'string) to {"answer": "yes"|"no", "evidence": "<verbatim '
              'quote or empty>"}, covering all '
              f"{len(bank['questions'])} numbers. No other text."]
    return "\n".join(lines)


SYSTEM = ("You answer clause-presence questions about a contract chunk. "
          "Answer YES only when the chunk itself contains the clause, and "
          "quote it word-for-word. Reply with only the requested JSON.")


def post_json(url, payload, headers, timeout=600):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def complete(backend, model, user):
    t0 = time.time()
    if backend == "ollama":
        host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
        resp = post_json(f"{host}/api/chat", {
            "model": model, "stream": False,
            "options": {"temperature": TEMPERATURE,
                        "num_predict": MAX_TOKENS, "num_ctx": NUM_CTX},
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": user}]}, {})
        return {"text": resp["message"]["content"],
                "prompt_tokens": resp.get("prompt_eval_count"),
                "completion_tokens": resp.get("eval_count"),
                "model_reported": resp.get("model"),
                "latency_s": time.time() - t0}
    base = os.environ.get("CUAD_LLM_BASE_URL",
                          "https://api.openai.com/v1").rstrip("/")
    key = os.environ.get("CUAD_LLM_API_KEY")
    if not key:
        raise SystemExit("env CUAD_LLM_API_KEY not set")
    resp = post_json(f"{base}/chat/completions", {
        "model": model, "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": user}]},
        {"Authorization": f"Bearer {key}"})
    usage = resp.get("usage") or {}
    return {"text": resp["choices"][0]["message"]["content"],
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
            "model_reported": resp.get("model"),
            "latency_s": time.time() - t0}


def parse_chunk(text, cats):
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError("no JSON object in reply")
    obj = json.loads(m.group(0))
    out = []
    for j, c in enumerate(cats, 1):
        v = obj.get(str(j), obj.get(j))
        if v is None:
            raise ValueError(f"missing key {j}")
        if isinstance(v, dict):
            ans = str(v.get("answer", "")).strip().lower()
            ev = str(v.get("evidence", "") or "")
        else:
            ans, ev = str(v).strip().lower(), ""
        out.append({"category": c,
                    "answer": "yes" if ans in ("yes", "y", "true", "1") else "no",
                    "evidence": ev if ans in ("yes", "y", "true", "1") else ""})
    return out


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1)
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--backend", choices=["ollama", "openai"], default=None)
    ap.add_argument("--dry-run", action="store_true",
                    help="print chunk/call/token estimates; call no model")
    ap.add_argument("--limit", type=int, default=None,
                    help="first N test contracts (timing pilot)")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    data = json.load(open(os.path.join(V5, "CUAD_v1.json")))["data"]
    split = json.load(open(os.path.join(V5, "split_v5.json")))
    bank = json.load(open(os.path.join(V5, "questions_v5.1.json")))
    cats = [q["category"] for q in bank["questions"]]
    test = split["test"][:args.limit] if args.limit else split["test"]

    manifest_path = os.path.join(FILES, "cuad-510",
                                 "chunks_510_manifest.json")
    chunk_dir = os.path.join(FILES, "cuad-510", "chunks_510")
    manifest = (json.load(open(manifest_path))
                if os.path.exists(manifest_path) else {})
    plan = []
    total_prompt_chars = 0
    n_exact = 0
    for idx in test:
        entry = manifest.get(str(idx))
        if entry and all(os.path.exists(os.path.join(chunk_dir, fn))
                         for fn in entry["files"]):
            chunks = [open(os.path.join(chunk_dir, fn)).read()
                      for fn in entry["files"]]
            n_exact += 1
        else:
            chunks = chunk_text(data[idx]["paragraphs"][0]["context"])
        prompts = [build_prompt(bank, ch, idx, k, len(chunks))
                   for k, ch in enumerate(chunks)]
        total_prompt_chars += sum(len(p) + len(SYSTEM) for p in prompts)
        plan.append((idx, chunks, prompts))
    n_calls = sum(len(p[1]) for p in plan)
    print(f"contracts={len(test)} chunk-calls={n_calls} "
          f"(mean {n_calls / len(test):.2f}/contract); "
          f"exact original chunk files for {n_exact}/{len(test)} contracts")
    print(f"total prompt chars={total_prompt_chars:,} "
          f"~{total_prompt_chars / 4:,.0f} input tokens at 4 chars/token "
          f"(range {total_prompt_chars / 4.5:,.0f}-{total_prompt_chars / 3.5:,.0f} "
          "at 4.5-3.5 chars/token)")
    if args.dry_run:
        print("dry-run: no model called, nothing written")
        return
    if not args.backend:
        raise SystemExit("set --backend ollama|openai explicitly (never auto-chosen)")
    model = (os.environ.get("CUAD_OLLAMA_MODEL") if args.backend == "ollama"
             else os.environ.get("CUAD_LLM_MODEL"))
    if not model:
        raise SystemExit("pinned model env var not set "
                         "(CUAD_OLLAMA_MODEL or CUAD_LLM_MODEL)")

    done = skipped = 0
    for idx, chunks, prompts in plan:
        out_path = os.path.join(OUT_DIR, f"answers_rerun_test_{idx}.json")
        if os.path.exists(out_path) and not args.force:
            skipped += 1
            continue
        raw_chunks, per_chunk_answers = [], []
        for k, prompt in enumerate(prompts):
            last_err = None
            for attempt in range(3):  # transport retries only
                try:
                    r = complete(args.backend, model, prompt)
                    break
                except Exception as e:
                    last_err = e
                    print(f"  {idx} chunk{k} attempt {attempt + 1}: {e}",
                          flush=True)
                    time.sleep(2 ** attempt)
            else:
                raise SystemExit(f"{idx} chunk{k} failed after retries: {last_err}")
            try:
                answers_k = parse_chunk(r["text"], cats)
                parse_ok = True
            except Exception as e:
                print(f"  {idx} chunk{k} UNPARSEABLE ({e}); all-NO for chunk",
                      flush=True)
                answers_k = [{"category": c, "answer": "no", "evidence": ""}
                             for c in cats]
                parse_ok = False
            per_chunk_answers.append(answers_k)
            raw_chunks.append({
                "chunk": k, "chunk_chars": len(chunks[k]),
                "prompt_sha256": hashlib.sha256(
                    (SYSTEM + prompt).encode()).hexdigest(),
                "raw_reply": r["text"], "parse_ok": parse_ok,
                "prompt_tokens": r["prompt_tokens"],
                "completion_tokens": r["completion_tokens"],
                "latency_s": r["latency_s"],
                "model_reported": r["model_reported"]})
            print(f"  {idx} chunk{k + 1}/{len(chunks)} "
                  f"yes={sum(a['answer'] == 'yes' for a in answers_k)} "
                  f"({r['latency_s']:.1f}s)", flush=True)
        merged = []
        for j, c in enumerate(cats):
            yes = next((pc[j] for pc in per_chunk_answers
                        if pc[j]["answer"] == "yes"), None)
            merged.append(yes if yes else
                          {"category": c, "answer": "no", "evidence": ""})
        write_json(os.path.join(OUT_DIR, "raw", f"{idx}.json"), {
            "contract_index": idx, "title": data[idx]["title"],
            "backend": args.backend, "model": model,
            "date_utc": datetime.datetime.now(
                datetime.timezone.utc).isoformat(),
            "decoding": {"temperature": TEMPERATURE,
                         "max_tokens": MAX_TOKENS, "num_ctx": NUM_CTX},
            "bank": "cuad-v5/questions_v5.1.json (41 questions)",
            "chunks": raw_chunks})
        write_json(out_path, {"contract_index": idx,
                              "title": data[idx]["title"],
                              "answers": merged})
        done += 1
        print(f"{idx}: done ({done} done, {skipped} skipped)", flush=True)
    print(f"finished: {done} answered, {skipped} skipped -> {OUT_DIR}")


if __name__ == "__main__":
    main()
