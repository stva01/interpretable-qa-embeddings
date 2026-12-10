# CUAD 510 run — worker brief (read fully, then do ONLY your assigned range)

You are one worker in a 51-worker fan-out. Your job: answer all 41 questions
for each contract in YOUR assigned range, using ONLY the pre-split chunk files.
Do not do any other contracts. Do not touch the live page, GitHub, or any
scoring/summary files.

## Inputs (read these)

- Questions (EXACT — do not paraphrase, do not use any other version):
  `~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-factorial/questions_broadA_20k.json`
  This is broad A Post-Termination wording + v4 CRE wording + v4 everything else.
  Use the `global_instruction` and `chunking_rule` in that file.
- Chunks: `~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-510/chunks_510/`
  Files are named `c<contract>_chunk<j>.txt` (e.g. `c123_chunk0.txt`).
- Manifest: `~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-510/chunks_510_manifest.json`
  For each contract index it lists `title`, `chars`, `n_chunks`, `chunk_chars`, `files`.
  The `files` list is the authoritative list of chunk files for that contract.

## Rules (non-negotiable)

1. **Read ONLY the chunk files listed in the manifest for your contracts.**
   Never re-split a contract, never read the full contract text from
   `/tmp/CUAD_v1.json` or anywhere else, never keyword-search the full text.
   Read every chunk file for a contract in full before answering it.
2. **Answer all 41 questions per chunk, then OR-aggregate per contract:**
   the contract-level answer is YES if ANY chunk says YES; the evidence is
   the quote from the chunk that said YES. For the 9 value categories
   (Document Name, Parties, Agreement Date, Effective Date, Expiration Date,
   Governing Law, Notice Period To Terminate Renewal, Renewal Term, Warranty
   Duration) the answer is still yes/no; the evidence is the value as it
   appears in the text.
3. **Verbatim evidence (global instruction):** for every YES, quote the clause
   WORD-FOR-WORD exactly as it appears in the chunk. Do not paraphrase,
   shorten, or reword. If you cannot find the exact words, answer NO.
   Before writing each file, check every YES quote is an exact substring of
   the chunk text it came from (ignoring only whitespace and curly-vs-straight
   quote differences). If a quote is not verbatim, re-quote it exactly or flip
   the answer to NO.
4. **Do not invent.** If a contract is an amendment, a template/SAMPLE, a
   filing, or an excerpt, answer from what the text actually says — same rules,
   no special handling.

## Output (one file per contract)

`~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-510/answers_510_<i>.json`

Exact shape (copy the v4 format):
```json
{
  "contract_index": 123,
  "title": "<exact title from the manifest>",
  "answers": [
    {"category": "Document Name", "answer": "yes", "evidence": "DISTRIBUTOR AGREEMENT"},
    {"category": "Parties", "answer": "yes", "evidence": "..."},
    {"category": "Notice Period To Terminate Renewal", "answer": "no", "evidence": ""},
    "... 41 answers total, in the questions-file order ..."
  ]
}
```
- 41 answers, in the exact category order of `questions_broadA_20k.json`.
- `answer` is lowercase `"yes"` or `"no"`.
- NO answers have `"evidence": ""`. YES answers always have non-empty evidence.

## Chunk log

Write `~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-510/chunk_log_<START>_<END>.json`
for your range, e.g. `chunk_log_0_9.json`:
```json
{"0": ["c0_chunk0.txt", "c0_chunk1.txt", "c0_chunk2.txt"], "1": [...], ...}
```
One entry per contract, listing exactly the chunk files you read.

## Report back

When done, report: your range, how many answer files you wrote, and any
contract where something was odd (unreadable chunk, empty contract, anything
you had to guess at). Do not score anything — scoring is done centrally.
