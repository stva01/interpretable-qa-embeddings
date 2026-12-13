#!/usr/bin/env python3
"""Audit item 12 (prep only -- DO NOT run the judging pass here):
quote-support judging for quote-audit-sample.json.

Modes:
  --dry-run           print one judge prompt; call no model (default-safe)
  --export-hand-csv   write hand_check_50.csv (judge_visible fields of the
                      50 flagged items + blank verdict columns) for Satva
  --backend ollama|openai   judge all 100 items, one call per item,
                      resumable per item -> outputs_quote_judge/<id>.json
                      (model via CUAD_OLLAMA_MODEL / CUAD_LLM_MODEL env;
                      keys via env only; temperature 0)
  --score             merge verdicts (model outputs and/or a filled
                      hand_check_50.csv via --hand-csv) with the hidden
                      TP/FP fields and print support rates: raw sample,
                      reweighted to the natural TP/FP population share,
                      by TP/FP, and model-vs-hand agreement on overlap.

Blinding: the judge prompt contains ONLY category, category definition
and quote. GT label / TP-FP / contract identity are never sent.
Rubric (also in model-call-items-plan.md):
  supports        quote on its own establishes the category as defined
  partially       quote is relevant/adjacent but missing an element the
                  definition requires, or ambiguous without more context
  does_not_support quote does not establish the category (wrong clause,
                  negation, scope-only, different direction, ...)
  quote_absent    quote empty or not a verbatim contract quote
"""
import argparse
import csv
import datetime
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.path.join(HERE, "quote-audit-sample.json")
OUT_DIR = os.path.join(HERE, "outputs_quote_judge")
VERDICTS = ["supports", "partially", "does_not_support", "quote_absent"]

SYSTEM = ("You audit whether a quoted contract clause supports a clause "
          "category. Judge the quote on its own, against the category "
          "definition given. Do not assume anything about the rest of the "
          "contract. Reply with only the requested JSON.")


def build_prompt(item):
    v = item["judge_visible"]
    return f"""Category: {v['category']}
Category definition: {v['category_definition']}

Quote offered as evidence that this category is present:
\"\"\"{v['quote']}\"\"\"

Verdicts:
- "supports": the quote on its own establishes the category as defined.
- "partially": the quote is relevant or adjacent but an element the
  definition requires is missing, or it is ambiguous without more context.
- "does_not_support": the quote does not establish the category (wrong
  clause type, negation/absence, scope-only wording, wrong direction,
  a different category, etc.).
- "quote_absent": the quote is empty or is not a contract quote at all.

Reply with ONLY a JSON object:
{{"verdict": "supports"|"partially"|"does_not_support"|"quote_absent",
  "rationale": "<one sentence>"}}"""


def post_json(url, payload, headers, timeout=300):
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
            "options": {"temperature": 0.0, "num_predict": 300},
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": user}]}, {})
        return resp["message"]["content"], resp.get("model"), time.time() - t0
    base = os.environ.get("CUAD_LLM_BASE_URL",
                          "https://api.openai.com/v1").rstrip("/")
    key = os.environ.get("CUAD_LLM_API_KEY")
    if not key:
        raise SystemExit("env CUAD_LLM_API_KEY not set")
    resp = post_json(f"{base}/chat/completions", {
        "model": model, "temperature": 0.0, "max_tokens": 300,
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": user}]},
        {"Authorization": f"Bearer {key}"})
    return (resp["choices"][0]["message"]["content"], resp.get("model"),
            time.time() - t0)


def parse_verdict(text):
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError("no JSON object in reply")
    obj = json.loads(m.group(0))
    verdict = str(obj.get("verdict", "")).strip().lower()
    if verdict not in VERDICTS:
        raise ValueError(f"bad verdict {verdict!r}")
    return verdict, str(obj.get("rationale", ""))


def load_sample():
    return json.load(open(SAMPLE))


def export_hand_csv(sample, path):
    rows = [it for it in sample["items"]
            if it["hidden_from_judge"]["hand_check_50"]]
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sample_id", "category", "category_definition", "quote",
                    "verdict (supports/partially/does_not_support/quote_absent)",
                    "rationale"])
        for it in rows:
            v = it["judge_visible"]
            w.writerow([it["sample_id"], v["category"],
                        v["category_definition"], v["quote"], "", ""])
    print(f"wrote {path} ({len(rows)} hand-check items)")


def score(sample, hand_csv=None):
    verdicts = {}   # sample_id -> (verdict, source)
    if os.path.isdir(OUT_DIR):
        for fn in sorted(os.listdir(OUT_DIR)):
            if fn.endswith(".json"):
                rec = json.load(open(os.path.join(OUT_DIR, fn)))
                verdicts[rec["sample_id"]] = (rec["verdict"], "model")
    hand = {}
    if hand_csv and os.path.exists(hand_csv):
        with open(hand_csv, newline="") as f:
            for row in csv.DictReader(f):
                col = [c for c in row if c.startswith("verdict")][0]
                v = (row[col] or "").strip().lower()
                if v in VERDICTS:
                    hand[row["sample_id"]] = v
    if not verdicts and not hand:
        print("no verdicts found (run --backend ... or fill hand CSV first)")
        return
    by_id = {it["sample_id"]: it for it in sample["items"]}
    pop = sample["population"]
    w_tp = pop["n_tp"] / pop["n_yes_binary32"]
    w_fp = pop["n_fp"] / pop["n_yes_binary32"]

    def rates(pairs):
        # pairs: (verdict, tp_fp)
        out = {}
        for verdict in VERDICTS:
            out[verdict] = sum(1 for v, _ in pairs if v == verdict)
        return out

    for label, src in (("model", verdicts),
                       ("hand", {k: (v, "hand") for k, v in hand.items()})):
        if not src:
            continue
        pairs = [(v, by_id[sid]["hidden_from_judge"]["tp_fp"])
                 for sid, (v, _) in src.items() if sid in by_id]
        print(f"\n{label}: n={len(pairs)} verdict counts {rates(pairs)}")
        for stratum in ("TP", "FP"):
            sub = [p for p in pairs if p[1] == stratum]
            if sub:
                sup = sum(1 for v, _ in sub if v == "supports") / len(sub)
                print(f"  {stratum}: n={len(sub)} supports-rate={sup:.3f} "
                      f"counts={rates(sub)}")
        # reweighted supports rate (only meaningful if both strata present)
        tp = [p for p in pairs if p[1] == "TP"]
        fp = [p for p in pairs if p[1] == "FP"]
        if tp and fp:
            r_tp = sum(1 for v, _ in tp if v == "supports") / len(tp)
            r_fp = sum(1 for v, _ in fp if v == "supports") / len(fp)
            print(f"  reweighted to natural TP/FP share "
                  f"({w_tp:.3f}/{w_fp:.3f}): supports-rate="
                  f"{w_tp * r_tp + w_fp * r_fp:.3f}")
    overlap = [sid for sid in hand if sid in verdicts]
    if overlap:
        agree = sum(1 for sid in overlap
                    if hand[sid] == verdicts[sid][0])
        print(f"\nmodel-vs-hand agreement: {agree}/{len(overlap)} "
              f"= {agree / len(overlap):.3f} (exact verdict match)")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--backend", choices=["ollama", "openai"], default=None)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--export-hand-csv", action="store_true")
    ap.add_argument("--hand-csv", default=os.path.join(HERE, "hand_check_50.csv"))
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    sample = load_sample()

    if args.export_hand_csv:
        export_hand_csv(sample, args.hand_csv)
    if args.score:
        score(sample, args.hand_csv)
        return
    items = sample["items"][:args.limit] if args.limit else sample["items"]
    if args.dry_run or not args.backend:
        print(f"sample items={len(sample['items'])}; judge calls needed="
              f"{len(items)} (one per item)")
        print("\n--- example judge prompt (first item) ---\n")
        print(build_prompt(items[0]))
        if not args.backend:
            print("\nno --backend given: nothing judged (prep mode)")
        return
    model = (os.environ.get("CUAD_OLLAMA_MODEL") if args.backend == "ollama"
             else os.environ.get("CUAD_LLM_MODEL"))
    if not model:
        raise SystemExit("pinned model env var not set "
                         "(CUAD_OLLAMA_MODEL or CUAD_LLM_MODEL)")
    os.makedirs(OUT_DIR, exist_ok=True)
    done = skipped = 0
    for it in items:
        out_path = os.path.join(OUT_DIR, f"{it['sample_id']}.json")
        if os.path.exists(out_path) and not args.force:
            skipped += 1
            continue
        prompt = build_prompt(it)
        last_err = None
        for attempt in range(3):  # transport retries only
            try:
                text, model_reported, latency = complete(
                    args.backend, model, prompt)
                break
            except Exception as e:
                last_err = e
                time.sleep(2 ** attempt)
        else:
            raise SystemExit(f"{it['sample_id']} failed after retries: {last_err}")
        try:
            verdict, rationale = parse_verdict(text)
            parse_ok = True
        except Exception as e:
            verdict, rationale, parse_ok = "does_not_support", f"UNPARSEABLE: {e}", False
            print(f"  {it['sample_id']} UNPARSEABLE ({e}); recorded as "
                  "does_not_support with parse_ok=false -- review manually",
                  flush=True)
        rec = {"sample_id": it["sample_id"], "verdict": verdict,
               "rationale": rationale, "parse_ok": parse_ok,
               "backend": args.backend, "model": model,
               "model_reported": model_reported,
               "date_utc": datetime.datetime.now(
                   datetime.timezone.utc).isoformat(),
               "prompt_sha256": hashlib.sha256(
                   (SYSTEM + prompt).encode()).hexdigest(),
               "latency_s": latency, "raw_reply": text}
        tmp = out_path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(rec, f, indent=1)
        os.replace(tmp, out_path)
        done += 1
        print(f"  {it['sample_id']}: {verdict} ({latency:.1f}s)", flush=True)
    print(f"finished: {done} judged, {skipped} skipped -> {OUT_DIR}")
    print("score with: python3 audit_d_judge_quotes.py --score")


if __name__ == "__main__":
    main()
