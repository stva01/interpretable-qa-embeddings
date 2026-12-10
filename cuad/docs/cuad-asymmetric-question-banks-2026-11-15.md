# CUAD asymmetric question banks — ready for the pilot (pilot parked)

Prepared 2026-11-15 evening (IST), after Satva picked CUAD as the QA-Emb domain
and approved a 10-contract pilot in principle — then said "dont do it rn".
**Nothing here runs the pilot. This file is the bank + the pilot protocol, ready
for when he says go.** The side chat (JEV Laya) holds the live thread.

## What this is

- Domain: CUAD — Contract Understanding Atticus Dataset v1, 510 commercial
  contracts from SEC EDGAR filings, 13,101 labelled clauses, 41 categories,
  CC BY 4.0, HuggingFace `theatticusproject/cuad`.
  Sources: https://huggingface.co/datasets/theatticusproject/cuad
  and https://arxiv.org/abs/2103.06268
- Idea (Satva's, worked out 2026-11-15): asymmetric interpretable QA embeddings.
  Same underlying idea, asked in two shapes — a contract-side question
  ("does this text state a cause?") paired with a query-side question
  ("is the user asking about a cause?"). Asking the same questions of a query
  and a passage puts them far apart in embedding space; complementary paired
  banks are the fix. The pairing is the research crux, not the search algorithm
  (cosine / Jaccard / Hamming / FAISS all work unchanged once the vectors exist).
- Design rule from the 2026-11-15 session: the unit is a *pair*, one question
  per side, expressing the same idea in each side's shape.

## The 41 pairs

Type: `Y/N` = presence question, one embedding dimension.
`VAL` = value question (date / name / duration / jurisdiction) — keep the value
as a metadata field alongside the embedding; binarise to presence ("does the
contract state an expiry date?") only if a dimension is needed.
`Yes` = number of contracts where CUAD marks the clause present, out of 510,
from the Atticus category table (via gabormelli.com/RKB/CUAD_Clause_Label,
which reproduces atticusprojectai.org/atticus-labels).

### A. Facts and values — 9 VAL categories (metadata, not core dimensions)

| # | CUAD category | Contract-side question | Query-side question | Note |
|---|---|---|---|---|
| 1 | Document Name | What is the name of this contract? | Am I asking for the name of this contract? | Present in 510/510 — zero information as a dimension; metadata only |
| 2 | Parties | Who are the parties to this contract? | Am I asking who signed this contract? | Present in 509/510 — metadata only |
| 3 | Agreement Date | What is the date of this contract? | Am I asking when this contract was signed? | Group 1 (dates overlap) |
| 4 | Effective Date | On what date does this contract take effect? | Am I asking when this contract takes effect? | Group 1; may derive from Agreement Date |
| 5 | Expiration Date | On what date does the initial term expire? | Am I asking when this contract ends? | Group 1 |
| 6 | Renewal Term | What is the renewal term after the initial term? | Am I asking how long renewals last? | Group 1 |
| 7 | Notice to Terminate Renewal | What notice is required to stop the contract auto-renewing? | Am I asking how much notice stops a renewal? | Group 1; also listed as "Notice Period to Terminate Renewal" |
| 8 | Governing Law | Which state/country's law governs this contract? | Am I asking which law applies? | Value = jurisdiction name |
| 9 | Warranty Duration | How long is the warranty against defects/errors? | Am I asking how long the warranty lasts? | Value = months/years |

### B. Money and risk — 8 Y/N

| # | CUAD category | Contract-side question | Query-side question | Yes/510 |
|---|---|---|---|---|
| 10 | Cap on Liability | Does the contract cap liability for breach? | Am I looking for a limit on money owed? | 275 |
| 11 | Uncapped Liability | Is a party's liability uncapped for breach? | Am I looking for unlimited liability? | 111 |
| 12 | Liquidated Damages | Does the contract award liquidated damages / a termination fee? | Am I looking for a fixed penalty for breach? | 61 |
| 13 | Insurance | Must a party maintain insurance for the counterparty's benefit? | Am I asking about insurance obligations? | 167 |
| 14 | Revenue/Profit Sharing | Must a party share revenue or profit with the counterparty? | Am I asking about revenue/profit sharing? | 52 |
| 15 | Minimum Commitment | Must a party buy a minimum amount/units per period? | Am I asking about a minimum purchase commitment? | 126 |
| 16 | Price Restrictions | Is there a restriction on raising or reducing prices? | Am I asking about price changes? | 44 |
| 17 | Volume Restriction | Is there a fee increase / consent requirement if use exceeds a threshold? | Am I asking about usage limits? | 58 |

### C. Freedom and restrictions — 8 Y/N

| # | CUAD category | Contract-side question | Query-side question | Yes/510 |
|---|---|---|---|---|
| 18 | Non-Compete | Is a party restricted from competing / operating in a geography or sector? | Am I looking for competition restrictions? | 119 |
| 19 | Exclusivity | Is there an exclusive-dealing commitment with the counterparty? | Am I looking for exclusivity? | 180 |
| 20 | No-Solicit of Customers | Is a party restricted from soliciting the counterparty's customers/partners? | Am I looking for customer non-solicitation? | 34 |
| 21 | No-Solicit of Employees | Is a party restricted from soliciting/hiring the counterparty's employees/contractors? | Am I looking for employee non-solicitation? | 59 |
| 22 | Non-Disparagement | Must a party not disparage the counterparty? | Am I looking for a non-disparagement clause? | 38 |
| 23 | Competitive Restriction Exception | Are there exceptions/carveouts to the non-compete, exclusivity or no-solicit clauses? | Am I looking for exceptions to competition restrictions? | 76 |
| 24 | Anti-Assignment | Is consent/notice required to assign the contract to a third party? | Am I asking about transferring this contract? | 51 |
| 25 | Non-Transferable License | Does the contract limit transferring the licence to a third party? | Am I asking whether the licence can be transferred? | 59 |

### D. Licences and IP — 9 Y/N

| # | CUAD category | Contract-side question | Query-side question | Yes/510 |
|---|---|---|---|---|
| 26 | License Grant | Does the contract grant a licence to the counterparty? | Am I asking about licensing rights? | 257 |
| 27 | Affiliate IP License — Licensor | Does the licence cover IP of the licensor's affiliates? | Am I asking whether affiliates' IP is licensed? | 22 |
| 28 | Affiliate IP License — Licensee | Does the licence extend to the licensee's affiliates? | Am I asking whether the licensee's affiliates are covered? | 33 |
| 29 | Irrevocable or Perpetual License | Is the licence grant irrevocable or perpetual? | Am I asking whether the licence lasts forever / can't be revoked? | 93 |
| 30 | Unlimited / All-You-Can-Eat License | Is there an enterprise / unlimited-usage licence? | Am I asking about unlimited usage? | 19 |
| 31 | Joint IP Ownership | Is there joint/shared ownership of IP between the parties? | Am I asking about shared IP ownership? | 20 |
| 32 | IP Ownership Assignment | Does IP created by one party become the counterparty's property? | Am I asking who owns created IP? | 190 |
| 33 | Source Code Escrow | Must source code be deposited in escrow with a third party? | Am I asking about source code held by a third party? | 13 |
| 34 | Covenant not to Sue | Is a party restricted from contesting the counterparty's IP ownership / bringing unrelated claims? | Am I asking about a promise not to sue over IP? | 100 |

### E. Ending, changing and oversight — 7 Y/N

| # | CUAD category | Contract-side question | Query-side question | Yes/510 |
|---|---|---|---|---|
| 35 | Termination for Convenience | Can a party terminate without cause, on notice? | Am I looking for a way to end this contract early? | 183 |
| 36 | Post-Termination Services | Is a party subject to obligations after termination/expiry? | Am I asking what survives after the contract ends? | 182 |
| 37 | Change of Control | Can a party terminate / is consent or notice required on a change of control? | Am I asking what happens if a party is bought or merged? | 121 |
| 38 | Right of First Refusal / Offer / Negotiation | Does a party get first refusal / offer / negotiation on a purchase, licence or sale? | Am I asking about first-refusal rights? | 85 |
| 39 | Third Party Beneficiary | Is a non-contracting party a beneficiary who can enforce rights? | Am I asking whether someone outside the contract can enforce it? | 33 |
| 40 | Most Favored Nation | If a third party gets better terms, is the buyer entitled to them? | Am I asking about best-terms protection? | 28 |
| 41 | Audit Rights | Can a party audit the counterparty's books, records or locations? | Am I asking about audit rights? | 214 |

## Working bank (what actually goes into the embedding)

- Core dimensions: the 32 Y/N categories above. The 9 VAL categories stay as
  metadata fields beside the vector (plus a presence bit if needed).
- Drop as dimensions: Document Name and Parties (always present).
- Rare dimensions (almost always "no", weak features — group or drop, decide
  at pilot): Source Code Escrow (13/510), Unlimited License (19/510),
  Joint IP Ownership (20/510), Affiliate Licensor (22/510),
  Most Favored Nation (28/510), Third Party Beneficiary (33/510).
- Mutually exclusive pairs to handle explicitly, not as independent bits:
  Cap on Liability vs Uncapped Liability; Unlimited License vs limited grants.
  Overlapping groups (CUAD Groups 1–3): dates overlap each other; License
  Grant overlaps Non-Transferable / Affiliate licences; Non-Compete /
  Exclusivity / No-Solicit share the Competitive Restriction Exception.
- Sparsity: 68% of (contract, category) pairs have no answer (side-chat check
  of the real file, 2026-11-15). A real CUAD embedding is mostly zeros —
  expect low Jaccard even for good matches; coverage (did the contract satisfy
  everything the query asked for?) is the metric that matters most, per the
  toy demo in the side chat.

## Corrections to the side-chat numbers (checked 2026-11-15)

- Price Restrictions: **44 yes / 466 no**, not 15/510 as stated in the side
  chat. Source: Atticus category table.
- Unlimited License: **19 yes / 491 no**, not 17/510.
- Source Code Escrow: 13 yes / 497 no — confirmed as stated.
- Category split: the 41 break down as **32 Yes/No + 9 value**, per the
  category list itself. The HF overview text says "33 Yes/No, 8 value" —
  that contradicts its own list; check the master CSV at pilot time and
  treat Warranty Duration's answer format as the one to confirm.
- CUAD size: 510 contracts, 13,101 labelled clauses (HF says "more than
  13,000 labels"; the Atticus table sums to 13,101). Median contract
  ~33,000 characters; largest ~338,000 (side-chat file check).

## Pilot protocol (agreed in the side chat, NOT run)

1. Pilot on **10 contracts first** — do not scale to 510 blind.
2. One call per contract, all 41 questions in a single prompt; every "yes"
   must come with the **quoted clause as evidence**.
3. Chunk contracts over ~200k characters; split into passages, answer per
   passage, clause present if any passage says yes.
4. Score against CUAD ground truth **per category**: precision, recall, F1 —
   plus overall macro-F1. The published span-extraction baseline is DeBERTa
   at 44% precision at 80% recall (CUAD paper); a modern zero-shot LLM is
   ~64 F1 on that harder span task. Presence-only (yes/no) should score
   higher; no QA-embedding number on CUAD exists yet — that is the experiment.
5. Only if the pilot is good: scale in batches, then baselines, distillation,
   retrieval test (coverage / cosine / Jaccard on paired banks), per-category
   accuracy table.
6. Cost/time estimate from the side chat (estimate, not verified here):
   full 510-contract run ≈ 7.4M input tokens, 510 calls, ~30–60 min on a
   budget API, a few dollars. One call per question would be ~20,910 calls /
   ~275M tokens — never do it that way. Satva mentioned 4B Muse tokens
   available; tokens are not the constraint, verification time is.

## Before committing to the lane — two verified checks (2026-11-15)

- **QAEncoder is the nearest existing work to Direction A** (Wang et al.,
  arXiv:2409.20434v3, Jul 2025; code github.com/IAAR-Shanghai/QAEncoder):
  training-free, represents a document by the expected embedding of potential
  queries about it. It is RAG/QA-system lineage, not Benara-line QA-Emb —
  the CUAD asymmetric paper must differentiate from it explicitly. Its
  "ACL 2025" venue was NOT confirmed (arXiv + an ICLR 2025 under-review
  version found); do not cite a venue yet.
- **ICETDT is NOT a first edition** (correction to the side chat): ICETDT-2025
  is confirmed real at SVKM's Usha Pravin Gandhi College, Vile Parle, Mumbai,
  hybrid, 15 Feb 2025; a 2026 edition is referenced. GPT's 2027 date
  (16 Jan 2027) was NOT independently verified, and no Scopus/CORE listing
  evidence was found. Treat as beginner-level only; verify 2027 dates/fees
  with organisers before paying anything.
- Lane status: Direction A as GPT framed it was never confirmed by Satva in
  his own words (the ChatGPT share ends with GPT asking him to pick A/B/C/D,
  unanswered). What he HAS now done is pick CUAD + the asymmetric paired-bank
  design in the side chat — that is the live direction, and it still needs a
  mentor/team check so the solo paper does not collide with the team's Jev
  crisis paper.
