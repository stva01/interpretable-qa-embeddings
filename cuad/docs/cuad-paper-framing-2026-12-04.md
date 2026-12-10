# CUAD QA-Embeddings — paper framing plan (2026-12-04)

**Status: PREP ONLY. No PDF yet.** The 510 run (broad A wording + 20k chunks, full fresh answer of all 510 contracts) is in progress. Every number in this plan is either a verified measurement from the 100-contract runs or explicitly marked `[510]` — a placeholder to be replaced when the 510 lands. Nothing here is invented.

**Register note (Satva, 4 Dec):** the paper itself is written in a dense, jargon-rich NeurIPS-style register — formal technical vocabulary, A\* framing, lots of charts and metrics. The chat explanations stay in plain words. The density is in the prose, never in the numbers: every number still comes only from real measurements.

**Sources read for this plan:**
- Benara et al., NeurIPS 2024, "Crafting Interpretable Embeddings by Asking LLMs Questions", arXiv:2405.16714 — full text read via ar5iv (all sections + appendix).
- Friend's paper: Shah et al., "The Confessions of a Protein Language Model: Steering, Activations, and What Predicted Confidence Cannot Certify", NeurIPS 2026 Workshop on AI for Drug Discovery (AI4DD), bioRxiv 10.64898/2026.11.10.765136. Abstract read via search (bioRxiv full text was rate-limited, 429 — not retried). Code/data: github.com/paninishah/plm-steering-audit — README read in full.
- Our results verified against the files on disk (see §7 for the source of every number).

---

## 1. What Benara does — structure, metrics, figures, limitations

### 1.1 Section-by-section structure

| Benara section | What it does |
|---|---|
| Abstract | One paragraph: problem (opaque LLM embeddings) → method (QA-Emb: each feature = answer to a yes/no question) → main result (+26% over interpretable baseline, 29 questions beat 985 features) → distillation + broader applications. The headline number (+26%) and the compactness number (29 vs 985) are both in the abstract. |
| §1 Introduction | Three moves: (1) embeddings are central but black-box; opaqueness is harmful in science, medicine, regulation. (2) Introduce QA-Emb: "training reduces to selecting questions rather than learning weights"; only black-box LLM access needed. (3) Ground in one domain (fMRI) deliberately — "grounding in a neuroscience context allows us to avoid common pitfalls in evaluating interpretation methods" that test interpretability in general. Ends with a roadmap of the paper. |
| §2 Methods | Formal definition first (binary embedding $v_Q(x) \in \{0,1\}^d$, ridge objective Eq. 1), then the heuristic for learning the question set (GPT-4 generation, 6 prompts, gradient-boosting-style sequential generation), then post-hoc pruning (Elastic Net), then a "Limitations" subsection *inside* Methods (cost: $d$ LLM calls; faithfulness: needs strong LLMs) — each limitation paired immediately with its mitigation (distillation in §5.1; faithfulness analysis in §5.2). Ends with hyperparameter settings + compute (64 MI210 GPUs, ~4 days to reproduce). |
| §3 Related work | Three blocks: text embeddings (dense, sparse, LLM-based); interpreting representations (intrinsic vs post-hoc); natural-language representations in fMRI. Positions QA-Emb as the first intrinsically interpretable embedding built from LLM answers. |
| §4 Main results: fMRI | §4.1 setup (dataset, regression modelling, question generation, baselines Eng1000/BERT/LLaMA). §4.2 predictive performance (Fig. 2, Table 1-style numbers in text). §4.3 interpreting the fitted representation (Fig. 3 flatmaps — the "does the model recover known selectivity?" check, plus one question with no prior literature = "potentially new insights"). |
| §5 Evaluating the limitations | Own section, not an afterthought. §5.1 distillation (RoBERTa, 674 heads, 88.5% agreement, Table 1: 0.111 vs 0.114 — "does not significantly degrade performance"). §5.2 QA faithfulness on 54 external binary datasets (Fig. 4, per-dataset points + 95% CI), including an honest failure analysis (math-research question at chance because negatives contain numbers too). |
| §6 Secondary results | §6.1 retrieval on MS MARCO (Table 2: QA-Emb MRR 0.45 vs BM-25 0.77, combined 0.80 — they report losing to BM-25 plainly, then the combination win). §6.2 zero-shot clustering adaptation (Table 3: original vs adapted, 0.095 → 0.191). Framed as "broader applications", honestly weaker than the main result. |
| §7 Discussion | Generalisation claim (social science, medicine, economics, RAG), future work (directly optimising the question set; LLM self-improvement), Broader Impacts (dual-use + sustainability caveats). |
| Appendix | A1 the 29 selected questions with importance weights (Table A1 — the whole model on one page); A2 extended results (per-subject flatmaps, Table A2 question-count × model grid, Table A3 baseline hyperparameter grid); A3 all prompts verbatim; A4 retrieval optimisation details; A5 the 54 QA-eval datasets table. |

### 1.2 How Benara presents metrics and figures

- **Relative improvements as headline numbers, absolute numbers alongside:** "+26% vs Eng1000", "+5% vs BERT", "−7% vs best LLaMA" — always with the absolute (0.116 avg test correlation) in the same sentence. Never a relative without its absolute.
- **Multi-panel figures:** Fig. 2 has panels A–D (headline comparison; scaling curve vs #questions; per-voxel map; difference map vs BERT). Fig. 4 is a per-dataset scatter with 95% CIs — every point is a dataset, nothing aggregated away.
- **Compactness as a result, not a footnote:** "outperforming the final Eng1000 performance with only 29 questions" — the feature-count comparison (29 vs 985) is treated as a first-class result.
- **Tables with error bars:** every table reports SEM; Table 2 footnotes the size caveat (†binary dimensions overrepresent size).
- **Failure analysis with a named example:** the worst D3 dataset is named and explained (math research vs chemistry negatives), not buried in an average.
- **Limitations are quantified, then mitigated in the same paper:** cost → distillation with a table; faithfulness → 54-dataset evaluation with a figure. A limitation without a measurement is not in the paper.

### 1.3 Framing moves to borrow from Benara

1. **"Training reduces to selecting questions, not learning weights."** Our version: the embedding is trained by writing the question bank, not by fitting weights — the bank is the model.
2. **Ground the interpretability claim in one domain with gold labels.** Benara grounds in fMRI to avoid vague interpretability claims; we ground in contracts with lawyer annotations. Same move, different domain.
3. **Compactness as a headline:** 29 questions vs 985 features. Ours: 32 binary dimensions, each a named clause question, vs dense vectors of hundreds of opaque floats.
4. **A limitations section that measures, then mitigates.** Our §5 should do exactly this (see outline).
5. **Honest secondary results.** Benara reports losing to BM-25 (0.45 vs 0.77) in §6 and still publishes at NeurIPS. Our retrieval numbers get the same treatment — and experiment (b) in §6 is how we earn the BM-25 comparison honestly.
6. **The whole model on one appendix page.** Table A1 lists all 29 questions with importance. Our Appendix A lists all 41 paired questions — the entire model, inspectable in one place.
7. **Per-unit breakdowns everywhere.** Per-voxel maps, per-dataset points, per-subject tables. Ours: per-category F1, per-query retrieval, per-contract accuracy, per-length buckets. Nothing important lives only in an average.

---

## 2. The friend's paper — what it is and what makes it look publication-ready

**Identification.** "The Confessions of a Protein Language Model: Steering, Activations, and What Predicted Confidence Cannot Certify" — Panini Shah, Raj Panchali, Pearl Mody, Mahek Sanghvi, Meera Narvekar, Ruhina Karani. NeurIPS 2026 Workshop on AI for Drug Discovery (AI4DD), poster 11 Dec 2026, Sydney. bioRxiv 10.64898/2026.11.10.765136. Code/data: github.com/paninishah/plm-steering-audit (MIT).

**What it does.** An audit, not a method: "We introduce no new method. The contribution is the audit." It tests whether the pieces of a protein generate-and-screen pipeline (repetition steering; ESMFold confidence as a readout; an activation readout) actually track what they claim to track. Headline findings (from the abstract): steering preserves confidence at its operating point but a fitted cliff follows at α₅₀ = 1.240×; direction matters at moderate matched-norm push but not at saturation; unsteered activations predict the confidence gate (ROC-AUC 0.786 ± 0.004); on composition- and length-matched design–scramble pairs, no balanced-accuracy interval excludes chance for experimental stability — i.e. predicting the gate does not establish foldability. Closing line: "We should test what a readout measures before using it to select."

**What makes the framing excellent — borrow these:**

1. **The audit as the contribution, stated in one sentence in the README.** "We introduce no new method. The contribution is the audit." That sentence does enormous work: it pre-empts the "where's the novelty?" objection by naming the novelty (the audit itself) and it makes the negative results the point rather than a disappointment. Our analogue: "We introduce no new model. The contribution is the asymmetric construction and the audit of what it can certify." Our negative results (CRE fuzziness, retrieval below oracle, 10k/35k losing) become findings, not embarrassments.
2. **A single diagnostic, applied uniformly.** "Remove the thing the method is supposed to depend on, and see whether anything changes." One clean idea, reused across all three arms. Our analogue: the oracle decomposition — "replace the predicted embedding with the lawyers' own labels and see what changes" — which is how we prove every retrieval miss is an answering error. Same shape of argument, same rhetorical force.
3. **A matched unit of comparison, defined before any result.** Matched relative push α_rel = ‖v_inject‖ / ‖h‖: a fixed injected norm means a different push in every model, so comparisons that span models must rescale to a common unit. Our analogue: coverage as the matched similarity for asymmetric embeddings, and ONR (oracle-normalised retrieval) as the matched retrieval summary — both defined explicitly before use, with the definition printed wherever the number appears.
4. **Controls are not interchangeable — reported separately, never pooled.** Three unsteered control arms (52.0%, 62.0%, 64.0%) are reported separately; every condition is compared only with its own run's control. Our analogue: alpha/v3/stability/v4/broadA are reported as separate runs with their own numbers, never pooled into one "best" number; the stability re-run exists precisely to say how much a single run may be trusted.
5. **Every number traces to an executed artifact.** "Numbers in the paper trace to the output cells of the notebooks listed below." Notebooks are executed with output cells intact; figure renderers are self-contained scripts over saved artifacts. Our analogue: every number in our paper traces to a named score file (`score_v4.json`, `score_broadA_20k.json`, `score_510.json` [510]); the appendix lists the file for every table.
6. **Honest nulls, stated as results.** "No balanced-accuracy interval excludes chance" is a headline finding, not a buried caveat. Our analogue: "CRE cannot be separated from its near-identical negatives by any phrasing rule" and "35k chunks do not beat 20k" — stated as findings.
7. **Superseded work retained for provenance.** Bad runs are redone and the superseded notebooks kept, with the reason stated (dictionary trained on too few sequences; dose confound). Our analogue: alpha/v3/stability are retained as the trajectory, with the method deviations noted (e.g. two v3 workers deviating from the per-chunk rule).
8. **Hardware and cost stated with ratios as the transferable quantity.** Single Tesla T4; absolute timings hardware-specific, ratios transferable. Our analogue: report the answering cost in tokens/calls (experiment (d)) and state the hardware-dependence the same way.

**What to avoid borrowing:** the repo's figure-numbering drift (filenames deliberately don't match paper figure numbers — they flag it themselves, but it is still a paper-trail smell; keep our figure files named to match the paper). Also the duplicate notebook number 50 (two unrelated experiments sharing a number) — a naming accident they had to explain; our files are already uniquely named per run, keep it that way.

---

## 3. Proposed title + abstract sketch (dense NeurIPS register)

**Proposed title:** *Crafting Interpretable Contract Embeddings by Asking Asymmetric Questions*

Alternates (same register, different emphasis):
- *Asymmetric Question-Answering Embeddings: Interpretable Representations for Contract Understanding and Retrieval*
- *Interpretable Embeddings for Contracts via Paired Question Banks and Coverage-Based Retrieval*
- *Asking Contracts Questions: Verbatim-Grounded Asymmetric QA Embeddings on CUAD*

**Abstract sketch (dense register; `[510]` = replace when the 510 lands):**

> Dense text embeddings are opaque: their dimensions admit no reading, and their similarities admit no audit. We introduce asymmetric question-answering embeddings (AQA-Emb), in which each dimension of a document representation is the answer to a yes/no question posed to a large language model — and in which the question bank applied to a document is deliberately not the bank applied to a query. Queries and documents cannot ask the same questions: a contract clause is a statement of what is present, a retrieval query a statement of what is sought. We therefore construct complementary paired question banks — clause-presence questions for passages, asker-intent questions for queries — and take the pair, not the individual question, as the unit of representation. Similarity is defined by coverage: the fraction of a query's fired dimensions present in a document's embedding, a containment measure matched to the asymmetric construction, in place of cosine similarity over sparse binary vectors. We instantiate AQA-Emb on CUAD, 510 commercial contracts with 13,000+ expert clause annotations across 41 categories, and evaluate answer quality against the lawyers' labels. On the full corpus, the answering model attains micro-F1 [510] (macro-F1 [510]) with 100% of positive answers supported by a verbatim evidence span from the source contract [510], rendering every fired dimension traceable to the text that justifies it. In a 10-query retrieval test, coverage-based ranking attains P@3 [510] and MRR [510], against an oracle of 1.000/1.000 obtained by ranking the lawyers' own labels — so that every retrieval miss is provably an answering error, not a ranking error, and the retrieval problem is reduced to the answering problem. We report the failure modes as findings: one category (Competitive Restriction Exception) is partly unlearnable because near-identical clause forms carry opposite labels in CUAD itself; a recall-oriented rewording of the Post-Termination Services definition trades precision for recall along a measured frontier; and per-category F1 varies by ~±0.1 across independent re-runs, which we quantify with a stability replication rather than reporting a single run. AQA-Emb yields a 32-dimensional, human-readable contract representation whose every claim is auditable — a property dense embeddings cannot offer in a domain where a wrong answer is a liability, not a curiosity.

---

## 4. Section-by-section outline (mapped to Benara)

| Benara | Our section | Contents |
|---|---|---|
| Abstract | Abstract | As sketched above. Headline number + compactness number + oracle decomposition, all in one paragraph. |
| §1 Introduction | §1 Introduction | (1) Dense embeddings are opaque; in law, opacity is a liability, not an inconvenience. (2) QA-Emb (Benara et al.) makes dimensions readable — but assumes one bank for text and query, which fails when the two sides cannot ask the same questions. (3) Our move: asymmetric paired banks; the pair is the unit. (4) Contracts as the grounding domain: gold lawyer labels, high stakes, verbatim evidence as the audit trail. Contributions list (4 items: the asymmetric construction; the coverage similarity matched to it; the verbatim-evidence protocol; the 510-contract validation with quantified variance and named failure modes). Roadmap. |
| §2 Methods | §2 Method | §2.1 Asymmetric QA embeddings: formalism — passage bank $Q^P$, query bank $Q^Q$, paired dimensions, binary vector $v \in \{0,1\}^{32}$; the 9 value categories binarised for the embedding, values retained as separate fields. §2.2 Question-bank construction: 41 pairs from the CUAD annotation guidelines, refined error-first across runs (v1→v4 revision history summarised; full bank in Appendix A). §2.3 Answering protocol: ~20k-char paragraph-boundary chunking, per-chunk answering, OR-aggregation, verbatim evidence requirement; the 20k choice justified by the chunk-size sweep (§4.4), not asserted. §2.4 Coverage-based retrieval: definition, why cosine misleads on sparse binary vectors (worked toy example: coverage 1.0 vs cosine 0.58, Jaccard 0.33). §2.5 Evaluation protocol: ground-truth rule, micro/macro-F1, verbatim verification, oracle and random controls, ONR definition. Compute/cost paragraph (tokens, calls; per-contract figures from experiment (d) when run). |
| §3 Related work | §3 Related work | Three blocks mirroring Benara: (a) QA-Emb and interpretable embeddings (Benara; concept bottlenecks; sparse/probing lines); (b) contract understanding and CUAD (Hendrycks et al.; span-extraction baselines — with the explicit note that presence detection is an easier task and AUPR is not comparable); (c) dense retrieval and its baselines (E5, BM25 — this block sets up experiment (b) as the missing comparison, stated as such). |
| §4 Main results | §4 Main results: answering quality on 510 contracts | §4.1 Headline + trajectory (Fig. 2: alpha→v3→stability→v4→broadA→510 [510 point]). §4.2 Per-category results (Fig. 3 + Table 2: all 41 categories; 14 ≥ 0.9, 4 < 0.6 at 100 contracts). §4.3 The two close-ups: PT precision–recall frontier across wordings (Fig. 5a); CRE census and label fuzziness (Fig. 5b). §4.4 Chunk-size ablation: the inverted-U sweep (Fig. 6a) + accuracy-by-length buckets (Fig. 6b). §4.5 Verbatim evidence: 100% rate, what the verification pass catches. |
| §5 Evaluating the limitations | §5 Evaluating the limitations | Mirrors Benara §5 exactly in spirit. §5.1 Run-to-run variance: the stability replication, per-category ±0.1, headline ±0.005; what it does and does not license claiming. §5.2 Faithfulness of the answers: verbatim rate as the faithfulness check; the CRE census as the case where the labels, not the model, are fuzzy; the broad-A PT trade-off as a controlled operating-point experiment. §5.3 What the method cannot see: redactions, non-contract documents in the corpus (amendments, SOW excerpts, Schedule 13G), single-model answering. Each limitation paired with its measurement — no unmeasured limitation is asserted. |
| §6 Secondary results | §6 Secondary results: retrieval | §6.1 Coverage-based retrieval on 10 lawyer queries (Fig. 4 + Table 3: P@3/MRR/nDCG@10 vs oracle/random; ONR ≈ 0.70). The oracle decomposition as the section's thesis: ranking solved, answering the bottleneck. §6.2 Per-query breakdown (Q10/Q9 worst, Q7/Q4/Q3 best) with the answering errors behind each miss named. §6.3 Baselines: E5/BM25 probe — experiment (b); until it runs, this subsection states the comparison as pending and reports only the oracle/random controls (Benara-style honesty: do not claim a BM-25 comparison we have not run). |
| §7 Discussion | §7 Discussion | What the results mean: (a) interpretability with an audit trail changes what a wrong answer costs — FPs are cheap (dismissible in one glance at the evidence span), FNs are silent, which justifies the recall-heavy PT operating point; (b) the asymmetric construction generalises to any setting where documents and queries cannot share questions (medicine, compliance, due diligence); (c) the question bank as an engineered artefact with a revision history — training by writing, not by fitting. Future work = the additional experiments (§6 of this plan), stated as designs. |
| Broader Impacts | §8 Limitations & broader impacts | Scope limits (CUAD only; English commercial contracts; single answering model; no paraphrase-stability measurement yet). Dual-use note (a tool that reads contracts can also be used to draft around them); sustainability note (token cost per contract; experiment (d)). |
| References | References | Benara et al.; Hendrycks et al. (CUAD); CUAD dataset card; E5; BM-25; the friend's audit paper as the methodological model for the oracle-decomposition framing; Laya/Jev only if the decision-model context is cited (likely out of scope — keep the reference list tight). |
| Appendix | Appendix | A: the full 41-pair question bank (the whole model on one page, Benara Table A1 style). B: answering prompts verbatim. C: per-category table at 510 [510]. D: the 10 retrieval queries + full top-10 rankings + per-query nDCG. E: chunking protocol, manifests, scorer validation (reproduces v4 exactly). F: stability re-run detail + the factorial (broad A vs middle, 10k/20k/35k) as the ablation appendix. G: the four additional experiments (§6) — designs, or results if run before submission. |

---

## 5. The clever framing — advantages to lead with, weaknesses as findings

### 5.1 Advantages (lead with these, in this order)

1. **Asymmetry is the contribution, not a tweak.** Benara's QA-Emb uses one bank for everything. That is only valid when the text and the query can ask the same questions. In retrieval they cannot: a clause states what is present, a query states what is sought. The paired bank — and the claim that the pair is the unit of representation — is the paper's conceptual core. Lead the abstract and §1 with it.
2. **Interpretability with teeth: verbatim evidence.** Every dimension is a named clause question *and* every YES is backed by a quoted span from the contract, verified programmatically (100% verbatim at 100 contracts). The embedding is its own explanation; there is no post-hoc attribution step to distrust. In law this is the difference between a demo and a usable tool.
3. **The similarity is matched to the representation.** Coverage (containment) is not an arbitrary choice: cosine and Jaccard mislead on sparse binary vectors (worked example: coverage 1.0, cosine 0.58, Jaccard 0.33). The paper derives the metric from the geometry of the embedding — the same "matched unit" move as the friend's α_rel.
4. **The oracle decomposition.** Ranking the lawyers' own labels gives P@3/MRR 1.000/1.000, so *every* retrieval miss is provably an answering error. The paper can cleanly separate two problems and show one is solved. This is the single most defensible sentence in the paper — and it converts the retrieval shortfall (0.733 vs 1.000) from a weakness into a diagnostic.
5. **Error-driven iteration as method.** The bank was not written once; it was revised against real errors across five runs (alpha→v3→stability→v4→broadA), with targeted NO rules and a full census of the CRE evidence quotes. Present the trajectory figure as the revision history of an engineered artefact — the question bank is the model, and its changelog is a result.
6. **Full-scale validation.** 510 contracts, full fresh answer, not a pilot subset. The 100-contract runs become the development history; the 510 is the measurement.

### 5.2 Weaknesses, framed honestly as findings

| Weakness | Honest framing (a finding, not a buried caveat) |
|---|---|
| CRE F1 0.69; near-identical forms carry opposite labels (c0 GT-NO vs c36/c71/c78 GT-YES) | "The method surfaces label ambiguity that span-level AUPR would average away." The census proves no phrasing rule separates them — the limitation is in CUAD's labels, discovered by the method. Limitations sentence, with the census as evidence. |
| Broad-A PT: precision 0.794→0.733, recall 0.771→0.943 | A measured operating-point choice on a precision–recall frontier (Fig. 5a), not a regression. Justification: with verbatim evidence, a false positive is cheap (dismissed in one glance at the span) while a false negative is silent — so for the retrieval use-case the recall-heavy point is the right one. Report both points; pick one with reasons. |
| Per-category F1 varies ~±0.1 run-to-run | Quantified by the stability replication, not hidden: headline ±0.005, per-category ±0.1. The paper states which claims this licenses (headline, retrieval means) and which it does not (any claim leaning on a single noisy category without a second run or majority-vote gate). Borrow the friend's move: runs reported separately, never pooled. |
| Retrieval P@3 0.733 / MRR 0.800 vs oracle 1.000 | The oracle decomposition: ranking is solved, answering is the bottleneck. The shortfall is attributed, not excused — and it motivates experiment (a) (paraphrase stability) and (c) (evidence necessity) as the follow-ups that attack the bottleneck directly. |
| Accuracy falls with contract length (0.955 <20k → 0.902 >100k at v4) | The chunk-size sweep shows 20k is a measured optimum (inverted-U, Fig. 6a), not a guess — and both directions away from it land at the same lower accuracy. The residual gap is partly redaction/complexity (e.g. heavily redacted c86), not chunking. |
| No E5/BM25 comparison yet | Stated as pending in §6.3 (experiment (b)), not claimed. Benara published while losing to BM-25; we will not claim a comparison we have not run. |

---

## 6. Additional experiments — prioritized, to run AFTER the 510 lands

These replace the old "future work" list. Each is a concrete design with a named chart; none has been run; none of its numbers may appear in the paper as results until it runs. Ranked by how much each strengthens the paper's claims. (The 510 is the main measurement and is running now — do not start any of these until it lands.)

### Rank 1 — (b) E5/BM25 retrieval probe: anchor the retrieval claim against the baselines every reviewer will ask about

**Why first.** The paper's retrieval claim (coverage-based QA retrieval at ~70% of oracle) currently has no anchor against the standard baselines. Benara's QA-Emb lost to BM-25 (MRR 0.45 vs 0.77) and reported it; a reviewer will ask the same of us. If our QA retrieval matches or beats BM-25 on lawyer queries, that is the strongest single addition to the paper. If it loses, we report it Benara-style and the paper still stands on answering quality + interpretability — but we must know which it is before submission.

**Design.** Same 10 queries, same 510 contracts. Baselines: (i) E5 — dense embeddings (e.g. intfloat/e5-base-v2) for contracts (chunked, mean-pooled) and queries, cosine ranking; (ii) BM-25 over contract text. Same strict relevance (both fired categories present in the lawyers' labels). Report P@3, MRR, nDCG@10 and ONR for all three methods (QA-coverage, E5, BM-25). Also report the combination (QA + BM-25), Benara Table 2 style — the honest test of whether interpretability adds anything on top of the lexical baseline.
**Cost.** Local compute only; no new LLM calls (E5 is a small local model; BM-25 is free).
**Charts it produces:** Fig. 8 — grouped bars per method (QA / E5 / BM-25 / QA+BM-25) on P@3, MRR, nDCG@10; Table 5 — per-query nDCG@10 for the three methods (same 10 rows as Table 3, three new columns); one sentence in §6.3 either way ("QA-coverage matches BM-25 while remaining interpretable" or "QA-coverage trails BM-25; the combination wins").

### Rank 2 — (a) Paraphrase stability: test whether the embedding is defined by the questions or by their phrasing

**Why second.** The paper's definitional claim is that the embedding *is* the question bank. If rewording the questions changes the answers, the representation is prompt-fragile, not question-defined — that would undercut the central claim. This is the direct analogue of Benara §5.2 (faithfulness on 54 external datasets), but for our own bank, and it is the experiment the stability section (§5.1) most needs as a companion: run-to-run variance tells us the answers wobble; paraphrase stability tells us *why* (wording sensitivity vs genuine ambiguity).

**Design.** Paraphrase all 41 question definitions once each — meaning-preserving, no scope change, reviewed by a human against the original (the paraphrase list itself goes in Appendix G). Re-answer a subset with the paraphrased bank: the 100 contracts (v4 answers as reference) or a stratified 50-contract subset if cost matters. Report per-question agreement rate and Cohen's κ between original and paraphrased answers, per-category κ, and overall κ. Test the hypothesis that weak categories (CRE, PT) wobble more than strong ones.
**Cost.** One re-answer pass over the subset (~1/5 of a 510 run).
**Charts it produces:** Fig. 9 — per-category paraphrase κ, sorted, with the per-category F1 overlaid (scatter or paired bars: do weak categories wobble more?); Table 6 — per-question agreement + κ (41 rows); one paragraph in §5.2. A high overall κ (≳0.8) lets the paper claim the bank is wording-robust; a low κ in CRE/PT specifically localises the fragility to the already-named problem categories, which strengthens rather than weakens the limitations section.

### Rank 3 — (c) Evidence-necessity flip rate: prove the YES answers are grounded in the quoted span, not in the model's prior

**Why third.** The verbatim rate (100%) proves the quote exists in the contract; it does not prove the answer *depends* on the quote. A model could answer YES from prior plausibility and then find a span to cite. The flip test is the causal version of the verbatim check — the direct analogue of the friend's diagnostic ("remove the thing the method is supposed to depend on, and see whether anything changes"). It is the experiment that turns "auditable" from a design property into a measured property.

**Design.** Sample YES answers (all YES answers on 50 contracts, stratified across categories, or a fixed sample per category). For each, delete (or negate) the evidence span in the chunk text and re-ask the same question. Flip rate = fraction that flip to NO. Report overall and per-category flip rates. A high flip rate means answers track the evidence (good); a low flip rate means the model answers from priors (bad — and the paper would have to say so, which is itself a publishable finding).
**Cost.** One targeted re-asking pass over the sampled YES answers; moderate.
**Charts it produces:** Fig. 10 — flip-rate bars per category (overall rate annotated); Table 7 — flip rate by category with sample sizes; one paragraph in §5.2 alongside the verbatim rate ("100% of YES answers carry a verbatim span, and [X]% flip to NO when that span is removed").

### Rank 4 — (d) Per-contract cost/latency: the logistics every reader asks for

**Why fourth.** It does not change any scientific conclusion, but every reviewer and reader asks what the method costs to run, and Benara reports compute precisely (64 MI210 GPUs, ~4 days) while the friend's paper reports T4 timings with ratios as the transferable quantity. Our paper currently has only rough totals (~7.4M tokens base, ~11M with chunking, a few dollars, 30–60 min per 100 contracts) — not citable numbers.

**Design.** Timed sample: 50 contracts stratified by length, with per-call token counts and wall-clock logged by the answering script. Report cost/contract and latency/contract vs contract length, and the projected totals for the 510. Piggyback the logging on experiment (a)'s re-answer pass if it runs first — do not pay for a separate run.
**Cost.** Essentially free — logging, plus the sample re-answer if piggybacking is not possible.
**Charts it produces:** Fig. 11 — cost and latency vs contract length (scatter with a fitted line); Table 8 — cost/latency by length bucket + projected 510 totals. One paragraph in §2.5 (compute) and one line in the abstract's method sentence if the number is striking.

---

## 7. Chart / metric inventory — every chart tied to a real number

`[510]` = placeholder: the number comes from the 510 run when it lands. All other numbers are verified measurements from the files listed.

| # | Chart / table | Numbers (verified) | Source file |
|---|---|---|---|
| Fig. 1 | Method diagram (schematic, no numbers): contract → ~20k chunks → paired banks → 32-dim vector + verbatim span; query → intent bank → coverage ranking | — | — |
| Fig. 2 | Headline trajectory: F1 + accuracy across alpha → v3 → stability → v4 → broadA → **[510]** | F1 0.858 / 0.881 / 0.877 / 0.885 / 0.886; acc 0.913 / 0.928 / 0.924 / 0.930 / 0.930 | `cuad-alpha/score_alpha.json`, `cuad-v3/score_v3.json`, `cuad-stability/score_stab.json`, `cuad-v4/score_v4.json`, `cuad-factorial/score_broadA_20k.json` |
| Fig. 3 | Per-category F1, all 41 categories, sorted (v4; replace with [510]) | 14 cats ≥ 0.9; 4 cats < 0.6; worst Affiliate License-Licensor 0.22, Price Restrictions 0.25; best Document Name 1.00, Source Code Escrow 1.00, Parties 0.99 | `cuad-v4/score_v4.json` + `cuad-v4/metrics_extra_2026-12-04.md` |
| Fig. 4 | Retrieval: grouped bars P@3/MRR for predicted vs oracle vs random (v4; replace with [510]) + per-query nDCG@10 | P@3 0.733 / MRR 0.800; oracle 1.000/1.000; random 0.127/0.291; mean nDCG@10 0.7263; Q7 0.962 best, Q10 0.384 worst | `cuad-v4/score_v4.json`, `metrics_extra_2026-12-04.md` §2 |
| Fig. 5a | PT precision–recall frontier across wordings (v2 0.33P → v4 → broadA) | v4 P 0.794 / R 0.771 / F1 0.783; broadA P 0.733 / R 0.943 / F1 0.825 | `cuad-v4/score_v4.json`, `cuad-factorial/score_broadA_20k.json` |
| Fig. 5b | CRE close-up: FPs 17 → 3 across runs; the census (near-identical forms, opposite labels) | v4 CRE TP 10 / FP 3 / FN 6, F1 0.690 | `cuad-v4/score_v4.json`, `cuad-v4-prep-2026-11-27.md`, `cuad-v4-census-2026-11-27.md` |
| Fig. 6a | Chunk-size sweep, inverted-U: 10k / 20k / 35k on the 15 longest | acc 0.889 / 0.902 / 0.889; F1 0.870 / 0.886 / 0.869 | `cuad-factorial/chunk-size-sweep-2026-12-04.md`, `score_middle_10k.json`, `score_middle_35k.json` |
| Fig. 6b | Accuracy by length bucket (v4; replace with [510]) | <20k 0.955 (n=28); 20–50k 0.933 (n=38); 50–100k 0.909 (n=19); >100k 0.902 (n=15) | `cuad-v4/score_v4.json` |
| Fig. 7 | F1 vs Cohen's κ per category (the κ paradox panel) | overall κ 0.8345; mean κ 0.684; Parties F1 0.990 / κ 0.000; Document Name κ undefined | `cuad-v4/metrics_extra_2026-12-04.md` §1 |
| Fig. 8 | [Experiment (b)] Retrieval baselines: QA / E5 / BM-25 / QA+BM-25 | NOT RUN — design only (§6 Rank 1) | — |
| Fig. 9 | [Experiment (a)] Paraphrase κ per category + F1 overlay | NOT RUN — design only (§6 Rank 2) | — |
| Fig. 10 | [Experiment (c)] Evidence-necessity flip rate per category | NOT RUN — design only (§6 Rank 3) | — |
| Fig. 11 | [Experiment (d)] Cost/latency vs contract length | NOT RUN — design only (§6 Rank 4) | — |
| Table 1 | Main results: headline + macro-F1 + verbatim + all-no baseline across runs; **[510]** row | v4: acc 0.930, P 0.890, R 0.880, F1 0.885, macro-F1 0.783, verbatim 1246/1246 = 100%, all-no 0.693; broadA: F1 0.886, verbatim 1257/1257 | `cuad-v4/score_v4.json`, `cuad-factorial/score_broadA_20k.json` |
| Table 2 | Per-category F1 + κ, all 41 rows (v4; replace with [510]) | Full table in `metrics_extra_2026-12-04.md` §1 | `cuad-v4/metrics_extra_2026-12-04.md` |
| Table 3 | Retrieval per query: P@3 / MRR / nDCG@10 + GT-relevant counts (v4; replace with [510]) | Mean nDCG@10 0.7263; ONR MRR 0.718, P@3 0.695 | `cuad-v4/score_v4.json`, `metrics_extra_2026-12-04.md` §§2–3 |
| Table 4 | Chunk-size sweep numbers (10k/20k/35k) | As Fig. 6a | `cuad-factorial/` score files |
| App. A | Full 41-pair question bank | — | `cuad-asymmetric-question-banks-2026-11-15.md`, `cuad-factorial/questions_broadA_20k.json` |
| App. B | Answering prompts verbatim | — | `cuad-v4/questions_v4.json` |

**Verbatim rates (for Table 1):** alpha 1228/1248 = 98.4%; v3 1212/1241 = 97.7%; stability 1221/1270 = 96.1%; v4 1246/1246 = 100%; broadA 1257/1257 = 100%.

---

## 8. What NOT to do

- **No invented metrics.** Every number in the PDF comes from a score file listed in §7 or from one of the §6 experiments after it runs. The four experiments are designs, not results — do not write them into the paper as if run.
- **Do not headline κ.** The κ paradox (Parties F1 0.990 / κ 0.000; Document Name κ undefined) means κ is an agreement check with a prevalence caveat, not a headline. F1 stays the headline.
- **Do not compare F1 to CUAD's published AUPR (DeBERTa-xlarge 47.8%).** Different task (span extraction vs presence detection). Say so once in §3 and never imply a comparison.
- **Do not pool runs.** Alpha/v3/stability/v4/broadA are separate runs with separate numbers; the trajectory figure shows them as separate points. No "best of" pooling.
- **Do not claim the E5/BM25 comparison, paraphrase stability, evidence-grounding beyond the verbatim rate, or per-contract cost until the corresponding §6 experiment runs.**
- **Do not overclaim the 510 until it lands.** The PDF build waits for `cuad-510/score_510.json`. The 100-contract numbers are the development history, not the headline.
- **ECE / reliability curves do not belong in this paper.** They are the Laya calibration track from the team paper; Laya is not used here and there is no confidence score to calibrate. Do not import them.
- **Venue realism.** The friend's paper is a NeurIPS workshop paper; Benara is NeurIPS main. Our realistic first target is a workshop or a Q2/Q3 journal — the dense register is about sounding like the field, not about claiming a venue we have not earned. Do not name a venue in the draft until Satva picks one.

---

## 9. Build checklist — when the 510 lands

1. Read `cuad-510/score_510.json`: headline, per-category table, length buckets, retrieval means, κ / nDCG@10 / ONR (recompute from `answers_510_*.json` if the scorer did not).
2. Swap every `[510]` in §7: Fig. 2 final point, Fig. 3, Fig. 4, Fig. 6b, Tables 1–3, abstract numbers.
3. Sanity-check the 510 against the 100-contract runs: headline within ~±0.01 of broadA (0.886) is expected; per-category moves >0.1 need a second look (noise vs real change); verbatim rate should stay ~100%.
4. Decide which §6 experiments to run before submission (recommendation: (b) first — it is the only one that can change a headline claim; (a) second).
5. Regenerate figures from the score files (scripted, Benara-style: figures rendered from saved artifacts, not hand-drawn numbers). Figure filenames must match paper figure numbers (avoid the friend's numbering drift).
6. Update the live draft page (satva.is-a.dev/fyp-research/cuad-draft1) with the 510 section first, then build the PDF.
