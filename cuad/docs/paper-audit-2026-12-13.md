# CUAD paper — source audit + number re-verification (Phase 0, Task C)

Date: 2026-12-13. Audit only: `build_paper.py` was **not** edited, nothing was pushed,
no model answering calls were run.

Files audited (all under `~/workspace/goals/niche-q2-q3-paper-hunt/files/`):

- `cuad-paper/build_paper.py` (1,161 lines), `cuad-paper/make_figures.py` (298 lines), `cuad-paper/figs/` (10 PNGs)
- `cuad-v5/score_v5.1.json`, `cuad-510/score_510.json`
- `cuad-paper-2026-12-05.pdf` (27 pages, letter; title/author metadata match the source)

Line numbers below are `build_paper.py` lines unless stated otherwise.
There is **no Conclusion section** in the current source: the closing sections are
§7 Discussion (L814) and §8 Limitations & broader impacts (L846), then References (L863).
"Conclusion" edit points below therefore mean §7/§8.

Headline decisions this audit serves (coordinator's, taken as given):
binary-32 becomes the headline F1; retrieval claims are downgraded to pilot scale;
the evidence-necessity experiment stays omitted (not proposed anywhere below).

---

## 1. Recomputed numbers — all four CONFIRMED

Method: summed `tp/fp/fn/tn` over `per_category` in each score file, micro-F1 = 2TP/(2TP+FP+FN).
Value-9 = Document Name, Parties, Agreement Date, Effective Date, Expiration Date,
Governing Law, Notice Period To Terminate Renewal, Renewal Term, Warranty Duration.
Binary-32 = the other 32 of the 41 categories. All 41 categories are present in both files;
pair totals check out exactly (270×41 = 11,070; 510×41 = 20,910; 270×32 = 8,640; 510×32 = 16,320).

| Quantity | TP | FP | FN | TN | Precision | Recall | F1 (exact) | F1 (3dp) | Claimed | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Binary-32, v5.1 test (270)** | 1,578 | 341 | 298 | 6,423 | 0.822 | 0.841 | 0.831621 | **0.832** | 0.832 | ✅ confirm |
| **All-41, v5.1 test (270)** | 3,134 | 401 | 388 | 7,147 | 0.887 | 0.890 | 0.888196 | **0.888** | 0.888 | ✅ confirm |
| **Binary-32, 510 run** | 3,057 | 751 | 554 | 11,958 | 0.803 | 0.847 | 0.824100 | **0.824** | 0.824 | ✅ confirm |
| **Value-9, v5.1 test (270)** | 1,556 | 60 | 90 | 724 | 0.963 | 0.945 | 0.954016 | **0.954** | 0.954 | ✅ confirm |

Supporting recomputations the coordinator will need for the rewrite:

| Quantity | TP | FP | FN | TN | P | R | F1 | Accuracy | Macro-F1 | All-NO acc. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All-41, 510 | 5,986 | 873 | 716 | 13,335 | 0.873 | 0.893 | 0.883 (0.882826) | 0.924 | 0.806 | 0.680 |
| Value-9, 510 | 2,929 | 122 | 162 | 1,377 | 0.960 | 0.948 | 0.954 (0.953761) | 0.938 | 0.924 | 0.327 |
| Binary-32, v5.1 test | — | — | — | — | 0.822 | 0.841 | 0.832 | 0.926 | 0.773 | 0.783 |
| Binary-32, 510 | — | — | — | — | 0.803 | 0.847 | 0.824 | 0.920 | 0.773 | 0.779 |
| All-41, v5.1 test | — | — | — | — | 0.887 | 0.890 | 0.888 | 0.929 | 0.806 | 0.682 |
| Value-9, v5.1 test | — | — | — | — | 0.963 | 0.945 | 0.954 | 0.938 | 0.923 | 0.323 |

Notes:

- The stored `headline` blocks agree with the per-category sums exactly
  (v5.1 test TP 3,134/FP 401/FN 388/TN 7,147, F1 0.888196; 510 TP 5,986/FP 873/FN 716/TN 13,335, F1 0.882826).
  The assertions at L142–L153 are consistent with the files.
- The all-41 headline is inflated by the value-9 exactly as suspected: value-9 is 67–68% positive
  (1,646/2,430 test pairs) at F1 0.954, while binary-32 is ~22% positive at F1 0.832/0.824.
  Document Name + Parties alone contribute 535 TP / 0 FP / 5 FN on test.
- Value-9 per-category (test): Document Name 269/0/1 (F1 0.998), Parties 266/0/4 (0.993),
  Agreement Date 221/5/30 (0.927), Effective Date 186/16/22 (0.907), Expiration Date 218/18/2 (0.956),
  Governing Law 233/0/4 (0.992), Notice Period 52/7/2 (0.920), Renewal Term 85/9/8 (0.909),
  Warranty Duration 26/5/17 (0.703 — the one weak value category; worth naming if value-9 is reported as a block).
- If binary-32 becomes the headline, the all-NO baseline quoted at L394 ("0.680 at 510") must change
  with it: binary-32 all-NO accuracy is 0.779 at 510 / 0.783 on test. Quoting 0.832 against a 0.680
  baseline would be a category error a reviewer will catch.
- Macro-F1 likewise splits: binary-32 macro ≈ 0.773 (both runs), value-9 macro ≈ 0.923–0.924,
  vs the current all-41 macro 0.806 quoted at L208, L455, L603.

---

## 2. Headline-F1 / retrieval-claim edit points (abstract, intro, results, §7/§8)

Every occurrence of 0.883/0.888 in prose, plus generated tables/figures, plus retrieval claims
in those sections. (Assertions L142/L146 and data loads are code, listed at the end.)

### Abstract (L192–226)

| Line | Quote | Edit |
|---|---|---|
| 207–208 | "On the full corpus the answering model attains micro-F1 0.883 (macro-F1 0.806)" | → binary-32 0.824 headline; all-41 0.883 / value-9 0.954 as secondary, or drop all-41 here |
| 211 | "holds micro-F1 0.888 while lifting Post-Termination Services F1 from 0.661 to 0.765" | → binary-32 0.832 on test (PT lift unchanged — PT is a binary category) |
| 212–214 | "restoring retrieval to P@3 0.767 and MRR 0.850, against an oracle of 1.000 … every retrieval miss is provably an answering error … retrieval problem is reduced to the answering problem" | pilot-scale downgrade (see §7 below); "provably/reduced" is the strongest retrieval sentence in the paper and sits in the abstract |
| 216–218 | "In a 10-query retrieval test, coverage-based ranking beats both a dense baseline (E5, P@3 0.200) and a lexical baseline (BM25, P@3 0.400)" | already says 10-query; add "pilot" framing + hand-built query vectors caveat, or soften "beats" |
| 223–225 | "AQA-Emb yields a 32-dimensional, human-readable contract representation whose every claim is traceable…" | consistent with binary-32 headline — actually strengthened by it; provenance wording per §6 |

### Introduction (L229–299)

No 0.883/0.888 numbers in the intro. Retrieval/contribution claims needing the downgrade:

| Line | Quote | Edit |
|---|---|---|
| 289–292 | "(4) A retrieval evaluation that decomposes the problem with an oracle control, showing that ranking is solved and answering is the bottleneck — and that the resulting interpretable retrieval beats both a dense and a lexical baseline." | "ranking is solved" + "beats both" → pilot-scale wording |
| 298–299 | "a retrieval shortfall that the oracle decomposition attributes rather than excuses" | keepable; check tone against downgrade |
| 283–289 | contributions (1)–(3) | if binary-32 is headline, contribution (3) "full-scale validation on all 510" should name the 32-dim headline + value-9 metadata split (already defined L314–325) |

### Results §4–§6

| Line | Quote | Edit |
|---|---|---|
| 391–395 (§2.5, listed here as it defines the headline) | "micro-F1 (the pooled F1 over all question–answer pairs, which is the headline) … all-NO baseline … (0.680 at 510 contracts…)" | redefine headline as pooled binary-32; all-NO 0.779 (510) / 0.783 (test); state all-41 + value-9 reported alongside |
| 455–457 | "It scores micro-F1 **0.883** (accuracy 0.924, precision 0.873, recall 0.893, macro-F1 0.806) over 20,910 question–answer pairs" | → binary-32 0.824 (P 0.803, R 0.847, acc 0.920, macro 0.773) over 16,320 pairs; all-41/value-9 in following sentence |
| 458 | "F1 0.883 at 510 against 0.885–0.886 at 100, inside noise" | trajectory comparison is all-41; either recompute binary-32 for the 100-runs (per-category data exists in every run's score file — verified present in alpha/v3/stability/v4/broad-A/v5-test files, though nesting varies) or label explicitly "all-41 trajectory" |
| 463–466 | "Figure 2 shows the trajectory … all land within 0.858–0.888 micro-F1 … read 0.881, 0.877, and 0.885" | same as above; range endpoints change if binary |
| 470–495 | Table 1 generated from `headline` (all-41) for 9 runs + caption "Main results across runs" | add binary-32 column (and ideally value-9) or retitle; caption must say which pooling |
| 496–500 | Figure 2 caption "Headline trajectory … The headline is flat (0.858–0.888)" | follows Table 1 decision; PNG itself plots all-41 micro-F1 (`make_figures.py` L39–45) |
| 504–507 | "Fourteen of 41 categories score F1 at or above 0.90 … top of the table is the value and date categories" | keepable, but under binary headline, add binary-only count so the 14/41 isn't read as embedding quality |
| 579–580 | "The headline barely moved (test F1 0.882 → 0.888, inside noise)" | all-41 v5→v5.1; binary-32 equivalent needs v5-test per-category (file exists: `cuad-v5/score_v5_test.json`) — recompute or label all-41 |
| 602–606 | "The combined v5.1 test result is micro-F1 0.888 (accuracy 0.929, precision 0.887, recall 0.890, macro-F1 0.806, verbatim 3,535 of 3,535) … v5.1 … is the method this paper reports as its headline." | → binary-32 0.832 (P 0.822, R 0.841, acc 0.926, macro 0.773); verbatim count 3,535 is all-41 YES count — binary-32 YES count is TP+FP = 1,919, value-9 = 1,616; state which |
| 686–688 (§5.1) | "the headline, the retrieval means, and the Post-Termination fix … may be claimed" | retrieval means claim-licence must shrink with pilot downgrade |
| 700–701 (§5.2) | "paraphrase run scores micro-F1 0.892 … against v5.1's 0.888 on the 410" | note: 0.888 here is v5.1 **410** all-41 (exact 0.888787 → rounds 0.889; paper prints 0.888 — check rounding/truncation), and paraphrase 0.892 is all-41 on 50 contracts; label pooling or recompute binary |
| 725–749 (§6.1) | retrieval means + "every retrieval miss is provably an answering error … retrieval problem is reduced to the answering problem" (L740–743) | pilot downgrade, §7 below |
| 792–806 (§6.3) | "our interpretable retrieval beats both baselines on lawyer queries … interpretability costs nothing on this task" (L803–806) | pilot downgrade; "costs nothing" is a general claim from 10 queries |
| 807–811 | Figure 8 caption "QA beats both baselines; the combination helps MRR only" | caption + baked PNG title (`make_figures.py` L269) both assert the win |
| 843–845 (§7) | "expand the retrieval test beyond 10 queries, which is the thinnest part of the evaluation" | already honest; becomes the natural home for the pilot-scale statement |

### §7 Discussion / §8 Limitations (no Conclusion exists)

No 0.883/0.888 in §7/§8. Retrieval-adjacent: L827–833 (asymmetric construction "generalises to any
setting…") and L852–853 ("the 510 headline is one measurement, not a settled value") — the latter
should name the new binary-32 headline (0.824) if kept. If a Conclusion is added in revision, it is a
new section, not an edit — flagging so the coordinator doesn't search for one.

### Code-side (not prose, but must move with the headline)

- L142/L146 assertions pin all-41 F1 (0.8828 / 0.8882): add binary-32 + value-9 assertions
  (0.8241 / 0.8316 / 0.9540) so the new headline is machine-checked like the old one.
- L484–488 Table 1 row generation; L530–538 Table 2 (per-category, fine as-is);
  `make_figures.py` L39–45 trajectory data (all-41) and L57 title.

**Count: 11 prose lines carry 0.883/0.888** (L207, 211, 455, 458, 465, 498, 580, 603, 701 + range
mentions), **2 generated artefacts** (Table 1, trajectory figure), **~9 retrieval-claim passages**
in abstract/intro/§6/§7 listed above and in §7.

---

## 3. Figure audit

### Order of appearance in the story vs current numbering

| # in story | Line | File | Current label | Section |
|---:|---:|---|---|---|
| 1 | 326 | `fig1_method.png` | Figure 1 | §2.1 Method |
| 2 | 407 | `fig7_f1_kappa.png` | **Figure 7** | §2.5 Evaluation protocol |
| 3 | 496 | `fig2_trajectory.png` | Figure 2 | §4.1 |
| 4 | 524 | `fig3_percat510.png` | Figure 3 | §4.2 |
| 5 | 607 | `fig5a_pt_frontier.png` | Figure 5a | §4.3 |
| 6 | 614 | `fig5b_cre.png` | Figure 5b | §4.3 |
| 7 | 643 | `fig6a_chunksweep.png` | Figure 6a | §4.4 |
| 8 | 654 | `fig6b_length.png` | Figure 6b | §4.4 |
| 9 | 771 | `fig4_retrieval.png` | **Figure 4** | §6.1 |
| 10 | 807 | `fig8_baselines.png` | Figure 8 | §6.3 |

10 figure objects, labels 1, 2, 3, 4, 5a, 5b, 6a, 6b, 7, 8. Two displacements:
**Figure 7 appears second** (before Figures 2–6, in the Method section, because §2.5 discusses κ),
and **Figure 4 appears ninth** (after 5a/5b/6a/6b, because retrieval moved to §6).
A reader meeting "Figure 7" on an early page, then "Figure 2", will assume a production error.

### Proposed renumbering map (in order of appearance, a/b pairs preserved)

| Old | New | File (rename suggested) |
|---|---|---|
| Figure 1 | **Figure 1** | `fig1_method.png` (unchanged) |
| Figure 7 | **Figure 2** | `fig7_f1_kappa.png` → `fig2_f1_kappa.png` |
| Figure 2 | **Figure 3** | `fig2_trajectory.png` → `fig3_trajectory.png` |
| Figure 3 | **Figure 4** | `fig3_percat510.png` → `fig4_percat510.png` |
| Figure 5a | **Figure 5a** | unchanged |
| Figure 5b | **Figure 5b** | unchanged |
| Figure 6a | **Figure 6a** | unchanged |
| Figure 6b | **Figure 6b** | unchanged |
| Figure 4 | **Figure 7** | `fig4_retrieval.png` → `fig7_retrieval.png` |
| Figure 8 | **Figure 8** | unchanged |

The map is unusually cheap: 5a/5b/6a/6b/8 keep their numbers. Cross-references to update in
`build_paper.py`: L398 "(§4.2, Figure 7)" → Figure 2; L463 "Figure 2 shows the trajectory" → Figure 3;
L504 "Figure 3 and Table 2" → Figure 4; L544 "(§2.5, Figure 7)" → Figure 2;
L748 "Figure 4 shows them" → Figure 7. Unchanged: L653 (Figure 6a), L1141 (Figure 8).
Captions to renumber: L408, L497, L525, L772. (Alternative considered: move the κ figure out of
§2.5 to §4.2 and keep numbers — rejected as the primary proposal because §2.5's κ caveat is where
the figure does its work, and renumbering is a 4-caption + 5-reference change. Coordinator's call.)

### Duplicated captions — yes, all 10 figures, baked into the PNGs

Every PNG carries a baked-in matplotlib title of the form "Figure N — …"
(`make_figures.py`: L57 fig2, L76 fig3, L106 fig4 suptitle, L145 fig5a, L180 fig5b, L201 fig6a,
L220 fig6b, L247 fig7, L269 fig8, L296 fig1), **and** `build_paper.py` prints a caption paragraph
underneath starting with the same "Figure N — …". Verified visually on Fig 1 and Fig 3:

- **Fig 1**: PNG title "Figure 1 — Asymmetric QA embeddings: method schematic"; caption below begins
  "Figure 1 — The asymmetric construction. Top row: …" and ends "Every YES answer carries a verbatim
  quote from the contract (§2.3)" — which also duplicates the red annotation baked into the image
  ("every YES carries a verbatim quote from the contract", `make_figures.py` L293). Triple statement
  of the same point on one figure.
- **Fig 3**: PNG title "Figure 3 — Per-category F1 on all 510 contracts (41 categories)"; caption
  "Figure 3 — Per-category F1 on all 510 contracts, sorted. Green: …". Near-verbatim lead duplication.
- Same pattern throughout, e.g. Fig 8 PNG title asserts the result ("…QA coverage beats dense (E5)
  and lexical (BM25) baselines", L269) and the caption repeats it (L811) — this one also needs the
  pilot downgrade in both places.

It is title-vs-caption duplication, not full-caption duplication: the baked text is a short title,
the caption is longer. Fix: strip the "Figure N — …" titles from the PNGs in `make_figures.py`
(keep axis labels; keep Fig 4's "(a)/(b)" subplot titles, drop its suptitle) and let the caption
paragraph be the sole numbered label. This also makes future renumbering a text-only change.
Until then, any renumbering must regenerate 4 PNGs (old 7, 2, 3, 4) or the baked numbers will
contradict the captions. Note `make_figures.py` L3 docstring: "Figure numbers match the paper" —
update with the map.

Tables, for completeness: Tables 1–4 appear in order (§4.1, §4.2, §4.3, §6.1); appendix tables
A1/C1/C2/D1/F1 are fine. No table renumbering needed.

---

## 4. "workers" / "worker" occurrences

**2 occurrences** in `build_paper.py`, 0 in `make_figures.py`. The term is never defined;
§2.3 (L348–365) describes the protocol without naming who/what answers ("A single large language
model, held fixed across all runs, answers…", L351).

| Line | Quote | Suggested replacement |
|---|---|---|
| 707 (§5.3) | "First, redactions: **workers** answered YES where a clause mechanism is stated even when its value is redacted…" | "the answering model answered YES…" |
| 1072 (App. E) | "The v5 dev pass had one equivalent deviation (a **worker** keyword-scanning 20 contracts), redone the same way" | "one answering pass keyword-scanning 20 contracts" |

Recommended defined term, introduced once in §2.3: **"answering pass"** — e.g. after L355:
"each chunk is answered in an independent answering pass" — then both occurrences above use it,
and Appendix E's deviation list (L1064–1074) reads consistently. Related undefined actors the
coordinator may want to sweep in the same pass: "the central verifier" (L1053), "the central check"
(L664), "redo/redone" (L710, L1065–1073) — none is wrong, but none is defined either, and together
with "workers" they hint at an orchestration layer the paper never describes. Either define the
protocol actors in §2.3/Appendix E or neutralise to "verification pass / re-answer".

---

## 5. "we" vs single-author byline

Byline is single-author: "Satva Shah" (L188), PDF author metadata likewise.
Counts in story text (L185+): **"we" ×20, "our" ×10, "us" ×0** — 30 first-person-plural tokens.
Authorial "I" appears only inside query-bank questions ("Am I asking…?", Appendix A) and one
intro example (L258), never as the author. By section: Abstract we×5; §1 we×5/our×3; §2 we×2/our×1;
§3 we×4/our×5; §4 we×2; §5 we×1; §6 we×1/our×1; §7/§8/appendices none (passive/"the paper" voice —
note the register shift: front half "we", back half "the paper states/reports", e.g. L630, L669–671
mixes both in one paragraph).

Assessment: authorial "we" is conventional in ML venues even for single authors and most instances
are rhetorical/definitional, where it is fine. The ones that imply a team doing labour, and would
clash if the venue or Satva wants strict single-author voice:

- L792 "so **we ran one**" (§6.3 baselines) — labour claim
- L695 "**We test this directly**" (§5.2 paraphrase) — labour claim
- L222 "which **we quantify** with a stability replication" (abstract)
- L380 "**our pilot work**" (§2.4); L283 "**Our contributions** are fourfold"; L249 "**Our work** transposes…"
- L205 "**We instantiate** AQA-Emb on CUAD…" (abstract); L218 "**We report** the failure modes…"

Fine as authorial plural (definitional/rhetorical, no team implied): L194 "We introduce…",
L199/L260 "We therefore construct…", L268 "so we rank by coverage", L272 "We ground the claim…",
L294 "We introduce no new model", L295 "a framing we borrow", L305 "We define two question banks",
L401 "We also report ONR", L424 "while we apply paired banks", L436 "We state this once and do not
compare our F1…", L445–446 "We run the same comparison… we do not lose it", L669–670 "We state the
verbatim rate… we do not extend it", L279 "in our system", L422/L425/L429–430 "Our construction /
our idea / our instinct / our concepts", L803 "our interpretable retrieval beats…".

Recommendation: pick one register. Cheapest consistent option: keep authorial "we" throughout
(standard for the field; fix §7/§8/appendix "the paper" voice only if it jars), **or** convert the
8 labour-claim instances to passive/"this paper" and keep definitional "we". A full "I" conversion
is 30 edits and reads unusually in ML prose; not recommended unless the venue requires it.

---

## 6. Verbatim / grounding language — provenance wording

Current state is better than most: §4.5 (L669–671) already fences the claim —
"We state the verbatim rate as a property of the output — every YES is backed by a word-for-word
quote — and we do not extend it into a broader claim about what the answers depend on."
The risk is that earlier, stronger phrasings (abstract/intro/contributions) outrun that fence.
Locations that could read as correctness/grounding claims, strongest first:

| Line | Quote | Risk / suggested provenance wording |
|---|---|---|
| 224–225 (abstract) | "whose **every claim is traceable to the text that justifies it**" | "justifies" = correctness. → "whose every YES answer is accompanied by the contract text it was quoted from" (provenance, not justification) |
| 285–287 (contributions) | "every fired dimension is **traceable to the exact contract text that justifies it**" | same fix: "traceable to the exact contract text quoted for it" |
| 279–281 (intro) | "Every positive answer … is **backed by** a word-for-word quote … **the embedding is its own audit trail**" | "backed by" + audit-trail metaphor implies warrant. → "is accompanied by … the quote shows where the answer came from, not that it is correct" (or keep "audit trail" once, defined as provenance) |
| 207–209 (abstract) | "with every positive answer **backed by** a word-for-word quote … (6,859 of 6,859 **verified**)" | "verified" verifies string occurrence, reads as answer verification. → "(6,859 of 6,859 quotes confirmed present word-for-word in the source text)" |
| 456–457 (§4.1) | "with every positive answer **backed by a verbatim quote** (6,859 of 6,859)" | same "accompanied by" fix; also update count scope if binary headline (binary YES = 3,808 at 510) |
| 667–669 (§4.5) | "**The quote is the audit trail**: a false positive can be dismissed in one glance at the span it cites" | defensible (it is about dismissal, i.e. provenance in use); keep, maybe "provenance record" |
| 816–825 (§7) | "interpretability with an **audit trail** … the answer arrives with the exact span it cites … **with verbatim evidence**, over-firing is correctable" | mostly fine; "evidence" is the loaded word — "with the quoted span attached" |
| 855–856 (§8) | "The **verbatim-evidence protocol** … makes the tool's claims **checkable**" | "checkable" is exactly the right, modest claim — keep as the model phrasing |
| 332 (Fig 1 caption) + baked annotation | "Every YES answer **carries** a verbatim quote" | fine as provenance; duplication issue only (§3) |
| 359–362 (§2.3) | "Every YES answer must be accompanied by a quote … if the exact words cannot be found, the answer is NO. Quotes are verified programmatically…" | this is the correct, precise statement — promote its wording ("accompanied by", verified = string match after normalisation) to abstract/intro |
| 295 | "the audit of **what it can certify**" | "certify" is strong; the sentence is about limits, so keepable, but check against downgrade tone |
| 272 | "We **ground** the interpretability claim in one domain…" | "ground" here means anchor evaluation, not evidence-grounding; harmless, but a skimming reviewer may conflate — "anchor" is free |

Per instructions, no addition of the evidence-necessity experiment is proposed; the fix is purely
lexical: **accompanied by / quoted from / confirmed present** (provenance) in place of
**backed by / justifies / verified / evidence** (warrant), with §4.5's existing fence (L669–671)
kept and ideally echoed in one abstract clause. Count: ~8 passages to touch, 2 of them
(abstract L224, contributions L286) carrying the "justifies it" wording.

---

## 7. Retrieval claims needing pilot-scale downgrade + asymmetry statement

Facts the downgrade rests on, all already in the source: 10 queries (L216, L725), each firing
exactly 2 categories (L369–370), **query vectors hand-built, not produced by answering the
query-side bank** (L370–373: "The query vector is hand-built from the query-side bank… This isolates
the passage side"), strict both-categories relevance (L387–388), no symmetric-bank ablation anywhere.
Consequence: **the asymmetry itself is not yet measured** — the paired query bank exists
(Appendix A, L892+) but no result in the paper is produced by running it; retrieval numbers measure
passage-side answering + coverage ranking given oracle-chosen intent categories.

Passages to downgrade (strongest first):

| Line | Quote | Downgrade |
|---|---|---|
| 212–214 (abstract) | "every retrieval miss is **provably** an answering error, not a ranking error, and **the retrieval problem is reduced to the answering problem**" | the oracle argument is sound *given hand-built query vectors and 10 queries*; say so: "in this 10-query pilot, with query intent specified by hand, …" |
| 290–292 (intro) | "**ranking is solved** and answering is the bottleneck … retrieval **beats both** a dense and a lexical baseline" | "ranking is solved" → "ranking was not the bottleneck in this pilot"; "beats both" → pilot-scoped |
| 740–743 (§6.1) | "The oracle decomposition is the section's thesis: … every retrieval miss is **provably** an answering error … **reduced to** the answering problem" | same scoping as abstract; keep decomposition, drop universality |
| 803–806 (§6.3) | "our interpretable retrieval **beats both baselines** on lawyer queries … **the interpretability costs nothing on this task**" | "on these 10 queries"; delete or scope "costs nothing" |
| 216–218 (abstract) | "coverage-based ranking **beats** both a dense baseline … and a lexical baseline" | add "pilot" + hand-built caveat in same sentence |
| 445–447 (§3) | "We run the same comparison on lawyer queries in §6.3, and unlike Benara et al. **we do not lose it**" | charming, but pre-claims the win before the pilot framing; scope it |
| 686–688 (§5.1) | "the headline, **the retrieval means**, and the Post-Termination fix … **may be claimed**" | retrieval means may be claimed *as pilot results* |
| 811 (Fig 8 caption) + `make_figures.py` L269 (baked title) | "QA **beats both baselines**" | both places |
| 827–833 (§7) | "the asymmetric construction **generalises to any setting** where documents and queries cannot share questions" | generalisation claim for an unmeasured mechanism; soften to "is designed for / should transfer to", pending measurement |
| 372–373 (§2.4) | "This isolates the passage side of the test, so the retrieval measurement is a measurement of the contract embeddings alone" | honest already — this sentence is the seed of the asymmetry statement; promote it |

**Plain statement to add** (suggested homes: end of §2.4 after L373, echoed in §6.1 opening and
§8 Scope; one sentence each, not three copies):

> "The retrieval test is a pilot: 10 hand-specified queries. Query-side intent categories were
> assigned by hand from the query bank, not produced by answering it, and no symmetric-bank
> ablation was run — so the benefit of the asymmetric construction itself is not yet measured.
> What is measured is passage-side answering quality and coverage ranking given known intent."

Also note §6 heading (L722) already says "Secondary results: retrieval" — good; consider
"Secondary results: a retrieval pilot" to make the downgrade structural, not just adjectival.
Retrieval numbers themselves verify against the score files (510 P@3 0.567/MRR 0.745;
v5.1 test 0.767/0.850; assertions L148–157 pass) — this is a claim-strength edit, not a numbers edit.
Per-query P@3 granularity warning for the rewrite: with 10 queries, one query flipping moves mean
P@3 by 0.033; Q1 already flipped v5→v5.1 (L786–789). Worth one clause in §6.1.

---

## 8. References: current state + where code link / LLM-use disclosure go

Current state (L862–888): **8 references**, hand-numbered `[1]`–`[8]`, hanging-indent style
(`S["ref"]`, L69–71), author–title–venue–year–arXiv format, roughly consistent. Citation usage:
[1] Benara (L242, L418), [2] CUAD (L274, L432), [3] Shah et al. (L295), [4] E5 (L443),
[5] BM25 (L444), [6] QAEncoder (L425) — note [6] is cited before [4]/[5] in reading order
(§3 para 1 vs para 3), so numbering is not citation-order; harmless but a copy-editor will flag it.
**[7] Cohen 1960 and [8] Landis & Koch 1977 are never cited in text** (κ is used at L395–398,
L408–412, L542–544 without a citation) — either cite them at first κ mention (§2.5, L395) or drop.
No DOIs/URLs except arXiv/bioRxiv IDs; [3] is a 2026 workshop/bioRxiv reference — check venue
details are final before submission. No dataset/code citation for CUAD beyond [2].

Missing apparatus (searched: no GitHub/code-availability, acknowledgements, funding, conflict,
ethics, or disclosure text anywhere in the source; the answering model is never named —
"a single large language model, held fixed across all runs", L351, checkpoint "not version-pinned",
L716–717):

- **Code/data link**: Appendix E already inventories every artifact by filename (L1075–1083) but
  gives no location. Put the repository URL (i) in a short "Code and data availability" paragraph
  immediately **before References** (after §8, L860) — the position most venues expect — and
  (ii) repeat it in Appendix E's Artifacts paragraph (L1076) where the filenames are listed.
  Do not bury it only in the appendix.
- **LLM-use disclosure**: two distinct things to disclose, keep them separate.
  (a) *Method*: the answering model is part of the method — name it (model + version/access dates)
  in §2.3 at L351, replacing "a single large language model"; §5.3's "checkpoint was not
  version-pinned" (L716) then becomes a stated limitation with a named subject.
  (b) *Writing/assistance disclosure*, if the venue requires one: a headed "LLM-use disclosure"
  (or venue-prescribed heading) immediately **after §8 / before References**, adjacent to the
  code-availability paragraph — not in the abstract, not only in an appendix. Wording is Satva's/
  coordinator's to settle; this audit only marks the slot. Note "workers" (§4 above) and the
  undefined protocol actors will read as undisclosed agent labour until §2.3 names the setup —
  the disclosure and the terminology fix should land together.

---

## Summary counts for the coordinator

- Numbers: **4/4 confirmed** — binary-32 test **0.832**, all-41 test **0.888**, binary-32 510 **0.824**,
  value-9 test **0.954** (TP/FP/FN in §1). No corrections needed.
- Headline edit points: 11 prose lines with 0.883/0.888 + Table 1 + trajectory figure + 2 assertions;
  all-NO baseline and macro-F1 must move with the headline (0.779/0.773 binary-32).
- Figures: 10 objects; renumber **7→2, 2→3, 3→4, 4→7** (1, 5a, 5b, 6a, 6b, 8 unchanged);
  5 cross-references + 4 captions; **all 10 PNGs have baked "Figure N —" titles duplicating caption
  leads** (`make_figures.py` titles) — strip titles, regenerate.
- "workers/worker": **2** (L707, L1072), term undefined; replace with defined "answering pass" (§2.3).
- "we/our": **20 + 10 = 30** tokens vs single-author byline; 8 labour-claim instances flagged,
  rest fine as authorial plural; back half shifts to "the paper" voice.
- Verbatim/grounding: ~8 passages; strongest are "text that justifies it" ×2 (L224, L286);
  §4.5 fence (L669–671) already correct — propagate its wording. Evidence-necessity stays omitted.
- Retrieval downgrade: ~10 passages; asymmetry **not yet measured** (hand-built query vectors,
  L370–373; no symmetric ablation) — plain statement drafted in §7.
- References: 8 entries, [7]/[8] uncited, [6] cited out of order; no code link, no LLM disclosure,
  answering model unnamed — slots marked in §8 (availability + disclosure before References;
  model named in §2.3).
