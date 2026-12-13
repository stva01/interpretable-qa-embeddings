#!/usr/bin/env python3
"""Query answering: conditions B (asymmetric query bank) and C (passage-side
questions asked of the query text). 80 queries x 32 questions, batched into
ONE model call per query per condition. Resumable per query: completed
outputs/query_answers/<COND>/<qid>.json files are skipped.

Backends (explicit in config.json answering.backend or --backend; never
auto-chosen):
  openai  OpenAI-compatible /chat/completions. Env: CUAD_LLM_BASE_URL,
          CUAD_LLM_API_KEY, CUAD_LLM_MODEL (names configurable).
  ollama  Local Ollama /api/chat. Env: OLLAMA_HOST, CUAD_OLLAMA_MODEL.
  mock    Deterministic hash bits. SMOKE TESTS ONLY; requires --allow-mock.

--dry-run prints the exact prompts and calls no model.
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as cm

SYSTEM_B = ("You classify what a user is looking for in a contract search. "
            "You will see one search request and a numbered list of contract "
            "features. For each feature, answer YES only if the request asks "
            "for contracts that have that feature (explicitly or by clear "
            "implication). Answer NO otherwise, including when the request "
            "merely mentions a topic without asking for that feature. "
            "Feature definitions are written for contracts and may mention "
            "quoting evidence; ignore that and judge the request's intent. "
            "Reply with ONLY a JSON object mapping each number (as a string) "
            "to \"yes\" or \"no\". No other text.")
SYSTEM_C = ("You answer questions about a text. For each numbered question, "
            "answer YES only if the text itself states or contains what the "
            "question asks about. Answer NO otherwise. Reply with ONLY a "
            "JSON object mapping each number (as a string) to \"yes\" or "
            "\"no\". No other text.")


def question_texts(cfg, dims, condition):
    """32 question strings aligned to dims.
    C: v5.1 passage-side detail verbatim.
    B: query_bank_json if configured ({category: question} or
       [{category, question}]), else derived from the bank detail with a
       fixed asymmetric template (frozen here; prompt hash is logged)."""
    _, detail = cm.load_bank(cfg)
    if condition == "C":
        return [detail[d] for d in dims]
    qb = cfg["paths"].get("query_bank_json")
    if qb and os.path.exists(cm.resolve(qb)):
        with open(cm.resolve(qb)) as f:
            raw = json.load(f)
        if isinstance(raw, list):
            raw = {r["category"]: r.get("question") or r.get("detail") for r in raw}
        missing = [d for d in dims if d not in raw]
        if missing:
            raise ValueError(f"query bank missing categories: {missing}")
        return [raw[d] for d in dims]
    cm.warn("no query_bank_json; deriving condition-B questions from the "
            "v5.1 bank detail with the frozen template in answer_queries.py. "
            "If protocol.md specifies exact B wording, put it in "
            "query_bank.json and set paths.query_bank_json.")
    return [f"Is the user asking for contracts that have this feature? "
            f"Feature ({d}): {detail[d]}" for d in dims]


def build_prompt(condition, query_text, questions):
    label = "Search request" if condition == "B" else "Text"
    lines = [f'{label}: "{query_text}"', "", "Questions:"]
    lines += [f"{j + 1}. {q}" for j, q in enumerate(questions)]
    lines += ["", 'Reply with ONLY a JSON object like {"1": "yes", "2": "no", ...} '
                   f"covering all {len(questions)} numbers."]
    return "\n".join(lines)


# ------------------------------------------------------------------ backends
class Backend:
    name = "base"
    model = "unknown"

    def complete(self, system, user, temperature, max_tokens, timeout):
        raise NotImplementedError


def _post_json(url, payload, headers, timeout):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


class OpenAICompat(Backend):
    name = "openai"

    def __init__(self, cfg):
        c = cfg["answering"]["openai_compat"]
        self.base = os.environ.get(c["base_url_env"], c["base_url_default"]).rstrip("/")
        self.key = os.environ.get(c["api_key_env"])
        self.model = os.environ.get(c["model_env"])
        if not self.key:
            raise SystemExit(f"env {c['api_key_env']} not set (API key)")
        if not self.model:
            raise SystemExit(f"env {c['model_env']} not set (model id)")

    def complete(self, system, user, temperature, max_tokens, timeout):
        t0 = time.time()
        resp = _post_json(
            f"{self.base}/chat/completions",
            {"model": self.model, "temperature": temperature,
             "max_tokens": max_tokens,
             "messages": [{"role": "system", "content": system},
                          {"role": "user", "content": user}]},
            {"Authorization": f"Bearer {self.key}"}, timeout)
        usage = resp.get("usage") or {}
        return {"text": resp["choices"][0]["message"]["content"],
                "latency_s": time.time() - t0,
                "prompt_tokens": usage.get("prompt_tokens"),
                "completion_tokens": usage.get("completion_tokens"),
                "model_reported": resp.get("model")}


class Ollama(Backend):
    name = "ollama"

    def __init__(self, cfg):
        c = cfg["answering"]["ollama"]
        self.host = os.environ.get(c["host_env"], c["host_default"]).rstrip("/")
        self.model = os.environ.get(c["model_env"]) or c.get("model_default")
        if not self.model:
            raise SystemExit(f"env {c['model_env']} not set and no "
                             "answering.ollama.model_default in config")

    def complete(self, system, user, temperature, max_tokens, timeout):
        t0 = time.time()
        resp = _post_json(
            f"{self.host}/api/chat",
            {"model": self.model, "stream": False,
             "options": {"temperature": temperature, "num_predict": max_tokens},
             "messages": [{"role": "system", "content": system},
                          {"role": "user", "content": user}]},
            {}, timeout)
        return {"text": resp["message"]["content"],
                "latency_s": time.time() - t0,
                "prompt_tokens": resp.get("prompt_eval_count"),
                "completion_tokens": resp.get("eval_count"),
                "model_reported": resp.get("model")}


class Mock(Backend):
    """Smoke only: bits = hash(query+question) parity. NOT a model."""
    name = "mock"
    model = "mock-hash-v1"

    def complete(self, system, user, temperature, max_tokens, timeout):
        nums = re.findall(r"(?m)^(\d+)\. ", user)
        out = {}
        for n in nums:
            h = hashlib.sha256((user + "|" + n).encode()).digest()
            out[n] = "yes" if h[0] % 4 == 0 else "no"
        return {"text": json.dumps(out), "latency_s": 0.0,
                "prompt_tokens": None, "completion_tokens": None,
                "model_reported": self.model}


def make_backend(cfg, name, allow_mock):
    if name == "openai":
        return OpenAICompat(cfg)
    if name == "ollama":
        return Ollama(cfg)
    if name == "mock":
        if not allow_mock:
            raise SystemExit("mock backend is smoke-only; pass --allow-mock")
        return Mock()
    raise SystemExit(f"unknown backend {name!r} (openai|ollama|mock). "
                     "Set answering.backend in config.json explicitly.")


def parse_bits(text, n):
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError(f"no JSON object in model reply: {text[:200]!r}")
    obj = json.loads(m.group(0))
    bits = []
    for j in range(1, n + 1):
        v = obj.get(str(j), obj.get(j))
        if v is None:
            raise ValueError(f"model reply missing key {j}")
        bits.append(1 if str(v).strip().lower() in ("yes", "y", "true", "1") else 0)
    return bits


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config")
    ap.add_argument("--queries", help="queries.json path (default from config)")
    ap.add_argument("--conditions", default=None, help="comma list, e.g. B,C")
    ap.add_argument("--backend", default=None,
                    help="openai|ollama|mock (default: config answering.backend)")
    ap.add_argument("--allow-mock", action="store_true")
    ap.add_argument("--dry-run", action="store_true",
                    help="print prompts, call no model, write nothing")
    ap.add_argument("--limit", type=int, default=None, help="first N queries")
    ap.add_argument("--force", action="store_true", help="redo completed queries")
    args = ap.parse_args()

    cfg = cm.load_config(args.config)
    dims = cm.load_dims(cfg, args.queries)
    queries = cm.load_queries(cfg, args.queries, dims)
    if args.limit:
        queries = queries[:args.limit]
    conditions = (args.conditions.split(",") if args.conditions
                  else cfg["answering"]["conditions"])
    backend_name = args.backend or cfg["answering"].get("backend")
    if not backend_name:
        raise SystemExit("no backend: set answering.backend in config.json "
                         "or pass --backend (never auto-chosen)")
    backend = None if args.dry_run else make_backend(cfg, backend_name,
                                                     args.allow_mock)
    temp = cfg["answering"]["temperature"]
    max_tok = cfg["answering"]["max_tokens"]

    for cond in conditions:
        questions = question_texts(cfg, dims, cond)
        system = SYSTEM_B if cond == "B" else SYSTEM_C
        outdir = cm.out_dir(cfg, "query_answers", cond)
        done = skipped = 0
        for q in queries:
            user = build_prompt(cond, q["text"], questions)
            if args.dry_run:
                print(f"\n===== condition {cond} query {q['id']} "
                      f"(prompt sha256 {cm.sha256_text(system + user)[:16]}…) =====")
                print("[system]\n" + system + "\n[user]\n" + user)
                continue
            out_path = os.path.join(outdir, f"{q['id']}.json")
            if os.path.exists(out_path) and not args.force:
                skipped += 1
                continue
            # Retries are for transport/API errors only. An unparseable
            # reply is bit 0 for all dims, counted, never re-asked with a
            # changed prompt (protocol §4).
            last_err = None
            for attempt in range(cfg["answering"]["retries"]):
                try:
                    r = backend.complete(system, user, temp, max_tok,
                                         cfg["answering"]["timeout_s"])
                    break
                except Exception as e:
                    last_err = e
                    print(f"  {cond} {q['id']} attempt {attempt + 1} "
                          f"transport error: {e}", flush=True)
                    time.sleep(2 ** attempt)
            else:
                raise SystemExit(f"{cond} {q['id']} failed after retries: {last_err}")
            try:
                bits = parse_bits(r["text"], len(dims))
                parse_ok = True
            except Exception as e:
                print(f"  {cond} {q['id']}: UNPARSEABLE reply ({e}); "
                      "bits=0 per protocol", flush=True)
                bits, parse_ok = [0] * len(dims), False
            cm.write_json(out_path, {
                "query_id": q["id"], "condition": cond, "dims": dims,
                "bits": bits,
                "categories_yes": [dims[j] for j, b in enumerate(bits) if b],
                "backend": backend.name, "model": backend.model,
                "model_reported": r["model_reported"],
                "date_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "prompt_sha256": cm.sha256_text(system + user),
                "system_prompt_sha256": cm.sha256_text(system),
                "decoding": {"temperature": temp, "max_tokens": max_tok},
                "latency_s": r["latency_s"],
                "prompt_tokens": r["prompt_tokens"],
                "completion_tokens": r["completion_tokens"],
                "raw_reply": r["text"], "parse_ok": parse_ok,
            })
            done += 1
            print(f"  {cond} {q['id']}: {sum(bits)} yes "
                  f"({r['latency_s']:.1f}s)", flush=True)
        if not args.dry_run:
            print(f"condition {cond}: {done} answered, {skipped} skipped "
                  f"(already done) -> {outdir}")


if __name__ == "__main__":
    main()
