# Evidence-necessity — draft limitation paragraph for the CUAD paper (2026-12-05)

**Status: DRAFT for Satva's approval. Not yet in the PDF or the live page.**
Prepared 2026-12-05 morning, after the trust experiments completed 2026-12-04 17:16 UTC.
Decision it unlocks: how the evidence-necessity result is reported, then the paper PDF build.

## The numbers (verified, from the experiment files)

- Evidence necessity: 222 sampled YES answers; deleting the quoted evidence span flipped
  120 to NO — flip rate **54.1%** (120/222, 102 still YES).
  Source: `files/cuad-experiments/evidence_necessity.json`
  (`overall: n 222, flips 120, still_yes 102, flip_rate 0.5405`).
- Per-category flip rates (n=6 per category unless noted):
  Third Party Beneficiary 6/6 (1.000); Competitive Restriction Exception 10/12 (0.833);
  Price Restrictions 8/12 (0.667); Post-Termination 0.500; Volume Restriction 0.583;
  Minimum Commitment 0.417; Source Code Escrow 0/6 (0.000); Revenue/Profit Sharing 1/6 (0.167).
- Paraphrase stability (for contrast, goes in fully): 96.4% agreement, Cohen's κ 0.920,
  F1 vs ground truth 0.892 (vs 0.888 baseline), verbatim 688/688, on 50 contracts.
  Source: `files/cuad-experiments/score_paraphrase.json`.

## Draft paragraph — dense paper register, for §5.2 (narrowed limitation)

> Verbatim grounding is necessary but not sufficient evidence that an answer depends on
> its cited span. We test this causally with an evidence-necessity experiment: for 222
> sampled YES answers, we delete the quoted evidence span from the source chunk and
> re-ask the same question. Only 120 answers (54.1%) flip to NO. Grounding is therefore
> clause-dependent, not general: answers track their evidence where the clause language
> is distinctive — Third Party Beneficiary 6/6, Competitive Restriction Exception 10/12 —
> and fail to do so where it is generic — Source Code Escrow 0/6, Revenue/Profit Sharing
> 1/6, Minimum Commitment 0.417. We accordingly claim verbatim traceability (every YES
> carries a span that exists in the contract, verified at 100%) but not evidence
> dependence in general; the 54.1% figure is reported as a limitation, and the
> per-category flip rates are given in Fig. 10 / Table 7.

## Plain-English version (for the chat, not the paper)

Every YES answer quotes a real sentence from the contract — that part is solid. But when
we deleted that sentence and re-asked, only about half the answers changed their mind.
So the quotes are real, but the model isn't always actually using them — it depends on
the category. Distinctive clauses (like Third Party Beneficiary) genuinely rest on their
evidence; generic ones (like Source Code Escrow) don't. The paper should say exactly
that, in one paragraph, instead of claiming the evidence proves the answers in general.

## What this wording changes elsewhere in the paper

- Abstract (§3 sketch in `cuad-paper-framing-2026-12-04.md`): keep "every fired dimension
  traceable to the text that justifies it" as traceability, but do NOT add a claim that
  answers depend on their evidence. No abstract sentence may imply a general
  evidence-dependence claim.
- §5.2 gains the paragraph above + Fig. 10 (per-category flip-rate bars) + Table 7
  (flip rate by category with sample sizes, n=222 total).
- Paraphrase stability is reported in full, unchanged (96.4% agreement, κ 0.920).

## The three choices

- **A — Approve this narrowed wording.** PDF build starts with the paragraph as written.
- **B — Omit the evidence experiment from the paper entirely.** Risk, already flagged
  2026-12-04: a reviewer is likely to ask whether answers depend on their evidence; if
  the check was run and hidden, that reads worse than a stated limitation.
- **C — Edit the wording.** Say what to change; the numbers above stay fixed.
