# CUAD pilot — v2 fix log (2026-11-25)

What changed after the v1 pilot, and why. v1 results: accuracy 0.917, F1 0.872,
Post-Termination over-fires (6 of 18 FPs), Expiration Date missed (6 of 16 FNs),
cosine weak on sparse vectors, long contracts weakest.

## 1. Question bank v2 (`questions_v2.json`) — 6 definitions amended

- **Post-Termination Services** — v1 detail listed "payment" among the
  post-termination obligations, so the model fired on any post-termination
  payment duty. v2 requires CONTINUING SERVICES OR SUPPORT (transition,
  wind-down, last-buy, transfer of IP) and says NO if the only duty is paying
  money owed, repaying an amount, or returning/destroying materials or copies.
- **Expiration Date** — v2: a term LENGTH ("ten years from the Effective Date",
  "a term of five (5) years") counts as an expiry. v1 only asked for a date,
  so term-length phrasing was missed (6 of 16 FNs).
- **Non-Transferable License** — v2 adds: this is about transferring the
  LICENCE itself; if the clause only restricts assigning the whole contract,
  answer NO here (that is Anti-Assignment).
- **Anti-Assignment** — v2 adds: this is about assigning the WHOLE CONTRACT;
  if the clause only restricts transferring a licence, answer NO here.
- **Affiliate License-Licensor** — v2 adds direction: the licence must come
  FROM the licensor's affiliates. The other direction is Licensee.
- **Affiliate License-Licensee** — v2 adds direction: the licence must go TO
  the licensee's affiliates. The other direction is Licensor.

Global rule added (applies to all 41): every YES needs a WORD-FOR-WORD quote
from the contract. No paraphrase, no shortening. If the exact words cannot be
found, answer NO.

## 2. Similarity — coverage-first ranking (tested on v1 embeddings)

Rank by (1) coverage = fraction of the query's fired categories present in the
contract, descending; (2) cosine on the 32 Y/N dims, descending; (3) contract
index ascending. Saved in `retrieval_results_v2.json`.

Result on v1 embeddings: predicted MRR 0.889 -> 0.917, oracle MRR 0.917 -> 1.0.
P@3 unchanged (0.778 predicted, 0.834 oracle) — because P@3 is already at its
ceiling at pilot scale: Q3, Q5, Q6 have only 2 strict-relevant contracts each,
so the maximum possible mean P@3 is 0.834. P@3 cannot discriminate at this
scale; MRR is the real metric. The Q5 ranking pathology is fixed: contract 7
(ranked 2nd on a single false-alarm Post-Termination bit under cosine) is out
of the top 3; contract 6 (matches both bits) is now 2nd. Q5's remaining error
is the answering false alarm on contract 3 — that is what the v2 question fix
targets, and the v2 re-pilot will show whether it works.

## 3. Chunking rule (for the re-pilot and the 510 run)

Contracts over ~20,000 chars: split into ~20,000-char chunks at paragraph
boundaries, answer all 41 questions per chunk, OR-aggregate (YES if any chunk
says YES; evidence from the chunk that said YES). Under 20k: one pass.
v1 already read long contracts in chunks with notes; v2 formalises it as
answer-per-chunk + OR, which is what the GitHub script will do.

## 4. What the v2 re-pilot measures

Same 10 contracts, same ground truth, v2 questions + v2 chunking + v2
similarity. Compare v1 vs v2 on: overall F1, Post-Termination precision,
Expiration Date recall, per-contract accuracy for the long contracts (8, 9),
and the 6-query retrieval test (MRR and P@3). If Post-Termination FPs and
Expiration Date FNs both drop and MRR holds or rises, the fixes work and the
510 run is unblocked.
