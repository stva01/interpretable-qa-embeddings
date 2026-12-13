# CUAD paper — literature verification (2026-12-13)

Phase 0, Task A. Each item verified 2026-12-13 against a primary source only
(publisher/proceedings page, ACL Anthology, or arXiv listing). Nothing below
rests on a secondary summary. Reference entries follow the paper's existing
style in `cuad-paper/build_paper.py` (numbered, `Surname, Initial., et al.`
or full author list, title in sentence case, venue italicised, year, arXiv ID
where applicable); numbering is left as `[N]` for insertion.

## Verified items (5/5 — none dropped)

### 1. CQG-MBQA — VERIFIED (ICLR 2025)

- **Authors:** Yiqun Sun, Qiang Huang, Yixuan Tang, Anthony K. H. Tung, Jun Yu
- **Title:** A General Framework for Producing Interpretable Semantic Text Embeddings
- **Venue/year:** ICLR 2025 (conference paper)
- **Primary source:** ICLR proceedings paper PDF and abstract page
  (proceedings.iclr.cc, hash fa5617c176e76fee83f3f9947fdf9f3f); OpenReview
  forum id 23uY3FpQxc (page itself bot-walled on fetch; proceedings PDF
  confirms title, authors, and "Published as a conference paper at ICLR 2025").
- **Relevance:** The closest methodological neighbour: contrastive generation
  of discriminative yes/no questions (CQG) whose answers form the embedding,
  with a trained multi-task binary QA model (MBQA) answering them cheaply
  instead of an LLM per dimension. It is symmetric (same generated bank for
  every text, queries included) and general-purpose; our bank is expert/
  guideline-derived, domain-fixed, and asymmetric between contract and query.

### 2. LISA — VERIFIED (Findings of EMNLP 2023)

- **Authors:** Ajay Patel, Delip Rao, Ansh Kothary, Kathleen McKeown, Chris Callison-Burch
- **Title:** Learning Interpretable Style Embeddings via Prompting LLMs
- **Venue/year:** Findings of the Association for Computational Linguistics:
  EMNLP 2023, pp. 15270–15290; arXiv:2305.12696
- **Primary source:** ACL Anthology 2023.findings-emnlp.1020 (author list,
  venue, pages, DOI 10.18653/v1/2023.findings-emnlp.1020). Note the arXiv v1
  listing shows only Patel, Rao & Callison-Burch — cite the published
  five-author version.
- **Relevance:** Prompting an LLM to produce interpretable attribute
  annotations (StyleGenome), then distilling them into a model (LISA) whose
  768 dimensions are named style attributes. It is the precedent for
  "LLM-labelled interpretable dimensions + distillation for cost", in style
  rather than semantics; dimensions are generated attributes, not expert
  categories, and there is no query/document asymmetry.

### 3. Hierarchical QA embeddings — VERIFIED (arXiv preprint, 2026)

- **Authors:** Kohei Oda, Po-Min Chuang, Kiyoaki Shirai, Natthawut Kertkeidkachorn
- **Title:** Interpretable Text Embeddings Based on Hierarchical Questions
- **Venue/year:** arXiv:2611.06402 [cs.CL], submitted 4 Nov 2026, v2 revised
  3 Dec 2026. **No peer-reviewed venue found — cite as preprint.**
- **Primary source:** arXiv abstract page (authors, dates, abstract).
- **Relevance:** Extends the CQG line (recursive clustering + contrastive
  prompting, after Sun et al. 2025) by organising generated yes/no questions
  into a granularity hierarchy, so interpretation can substitute shallower
  aligned questions for deeper ones. Shows the generated-bank literature is
  actively optimising interpretability-as-cognitive-load at thousands of
  dimensions — the opposite design point from a small, fixed, expert bank
  whose every dimension is individually auditable.

### 4. LEDGAR — VERIFIED (LREC 2020)

- **Authors:** Don Tuggener, Pius von Däniken, Thomas Peetz, Mark Cieliebak
- **Title:** LEDGAR: A Large-Scale Multi-label Corpus for Text Classification of Legal Provisions in Contracts
- **Venue/year:** Proceedings of the Twelfth Language Resources and
  Evaluation Conference (LREC 2020), pp. 1235–1241
- **Primary source:** ACL Anthology 2020.lrec-1.155.
- **Relevance:** The large-scale legal clause-classification neighbour:
  ~100k provisions from 60k+ SEC-filed contracts with 12k+ semi-automatically
  extracted labels. It frames the supervised alternative — provision-level
  multi-label classification at scale with noisy extracted labels — against
  our contract-level presence detection over 41 expert categories with
  verbatim evidence; task, granularity, and label provenance all differ, so
  numbers are not directly comparable.

### 5. ContractEval (legal, CUAD-based) — VERIFIED (NLLP 2025 + arXiv)

- **Authors:** Shuang Liu, Zelong Li, Ruoyun Ma, Haiyan Zhao, Mengnan Du
- **Title:** ContractEval: Benchmarking LLMs for Clause-Level Legal Risk Identification in Commercial Contracts
- **Venue/year:** Proceedings of the Natural Legal Language Processing
  Workshop 2025 (NLLP, EMNLP-colocated), p. 291 (single-page workshop
  entry); full version arXiv:2508.03080 [cs.AI], submitted 5 Aug 2025.
  This is the CUAD-based legal benchmark, **not** the code-generation
  ContractEval.
- **Primary sources:** ACL Anthology 2025.nllp-1.19 (authors, venue, DOI
  10.18653/v1/2025.nllp-1.19) and the arXiv abstract page (abstract; the
  "built on CUAD test data / 102 contracts / 41 categories" detail is in the
  arXiv full text).
- **Relevance:** Benchmarks 19 proprietary/open LLMs on clause-level legal
  risk identification over the CUAD test set (span extraction scored by
  correctness/effectiveness), establishing how hard raw LLM clause-finding
  is even for frontier models. Our task is presence detection with verbatim
  quotes over the full corpus, not span extraction on the official test
  split — cite for difficulty/context, never as a head-to-head number.
  Flag for the rewrite: because the ACL version is one page, cite arXiv for
  any methodological detail.

## Reference entries (paper's existing style, ready to paste)

```
[N] Sun, Y., Huang, Q., Tang, Y., Tung, A. K. H., and Yu, J. A General
Framework for Producing Interpretable Semantic Text Embeddings.
International Conference on Learning Representations (ICLR), 2025.

[N] Patel, A., Rao, D., Kothary, A., McKeown, K., and Callison-Burch, C.
Learning Interpretable Style Embeddings via Prompting LLMs. Findings of
the Association for Computational Linguistics: EMNLP 2023, 2023.
arXiv:2305.12696.

[N] Oda, K., Chuang, P.-M., Shirai, K., and Kertkeidkachorn, N.
Interpretable Text Embeddings Based on Hierarchical Questions. 2026.
arXiv:2611.06402.

[N] Tuggener, D., von Däniken, P., Peetz, T., and Cieliebak, M. LEDGAR: A
Large-Scale Multi-label Corpus for Text Classification of Legal Provisions
in Contracts. Proceedings of the Twelfth Language Resources and Evaluation
Conference (LREC), 2020.

[N] Liu, S., Li, Z., Ma, R., Zhao, H., and Du, M. ContractEval:
Benchmarking LLMs for Clause-Level Legal Risk Identification in Commercial
Contracts. Proceedings of the Natural Legal Language Processing Workshop
(NLLP), 2025. arXiv:2508.03080.
```

(In `build_paper.py` these become `"[N] &nbsp; ..."` strings with the venue
wrapped in `<i>...</i>`, matching refs [1]–[8].)

## Draft positioning paragraphs (related work)

> **Generated banks, symmetric banks, and cost.** The question-answering
> embedding programme has developed along a generate-and-distil axis. Sun
> et al. [N] (CQG-MBQA) generate discriminative yes/no questions
> contrastively over a corpus and train a multi-task model to answer them,
> replacing per-dimension LLM calls with a cheap student; Oda et al. [N]
> organise such generated questions hierarchically to trade granularity
> against the cognitive load of interpretation; and Patel et al. [N]
> (LISA) show the same pattern outside semantics, prompting an LLM for
> interpretable style attributes and distilling them into a fixed
> attribute embedding. In all three, one bank serves every text: a query
> and a document are embedded by answering the *same* questions. That
> symmetry is natural when both sides are the same kind of object, and it
> is exactly what contract retrieval is not — a contract *states* clauses,
> a query *seeks* them, and a question phrased for one side ("does this
> contract cap liability?") is malformed for the other. Our construction
> therefore pairs two banks over shared dimensions — passage-side questions
> asked of contracts, query-side questions asked of queries — and ranks by
> coverage of the sought dimensions rather than by symmetric similarity.
> The second difference is provenance of the dimensions: generated banks
> optimise discriminativeness and must then argue their questions are
> meaningful, whereas our 41 dimensions are the CUAD expert categories,
> revised error-first against lawyer labels, so each dimension's meaning
> is fixed by the annotation guideline before any model answers it. The
> cost asymmetry runs the other way and we state it plainly: CQG-MBQA and
> LISA pay the LLM once, at training time, and embed thereafter with a
> student; we currently pay a full-bank answering pass per contract, and
> distillation of the answering step — straightforward in principle, since
> the bank is small and fixed — is future work, not a result.
>
> **Legal clause classification neighbours.** On the legal side, LEDGAR
> [N] is the scale reference: provision-level multi-label classification
> over tens of thousands of SEC contracts with semi-automatically
> extracted labels, where the challenge is label noise at extreme label
> counts. CUAD [2] inverts the trade-off — few categories, expert labels,
> span annotations — and ContractEval [N] benchmarks current LLMs directly
> on its test split, finding clause-level risk identification hard even
> for frontier proprietary models. Our measurement sits between these
> points and should not be read as competing with either number: we
> detect clause *presence* at contract level over the full corpus with a
> verbatim-quote requirement, an easier output contract than span
> extraction and a different denominator than the official test split.
> What the neighbours jointly establish is the setting our claim needs —
> clause categories are expert-meaningful, LLM answering over them is
> imperfect in measurable ways, and an interpretable representation that
> exposes *which* categories fired, with the cited text attached, is
> answering a question the classification benchmarks do not ask.

## Flags / dropped

- Dropped: none. All five verified from primary sources.
- Oda et al. is a Nov 2026 arXiv preprint (v2 Dec 2026), not peer-reviewed;
  cite as such and re-check for a venue before submission.
- ContractEval's ACL Anthology entry is a single workshop page (p. 291);
  methodological claims should cite arXiv:2508.03080.
- LISA author list differs between arXiv v1 (3 authors) and the published
  Findings version (5 authors); the published list is used above.
- CQG-MBQA OpenReview page was bot-walled on fetch; verification rests on
  the ICLR proceedings PDF/abstract page, which is the publisher record.
