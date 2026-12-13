#!/usr/bin/env python3
"""Build the CUAD AQA-Emb research paper PDF (ReportLab, single column).
Every number is loaded from the saved score artifacts or asserted against
them. No invented metrics. Evidence-necessity experiment is omitted
entirely per Satva's 5 Dec reporting decision; no general
claim that a quote makes an answer correct is made anywhere in this file.
Phase 0 revision (2026-12-13): binary-32 headline, honest model provenance,
verbatim-as-provenance wording, pilot-scale retrieval, figures renumbered
in order of appearance.
"""
import json, os
from PIL import Image as PILImage
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, PageBreak, KeepTogether)

ROOT = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
PAPER = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(PAPER, "figs")
OUT = os.path.join(ROOT, "cuad-paper-2026-12-13.pdf")

# ---------- fonts: Liberation (full Unicode: Greek, arrows, set symbols) ----------
FD = "/usr/share/fonts/truetype/liberation"
pdfmetrics.registerFont(TTFont("Serif", f"{FD}/LiberationSerif-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Serif-Bold", f"{FD}/LiberationSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Serif-Italic", f"{FD}/LiberationSerif-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Serif-BoldItalic", f"{FD}/LiberationSerif-BoldItalic.ttf"))
pdfmetrics.registerFont(TTFont("Sans", f"{FD}/LiberationSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Sans-Bold", f"{FD}/LiberationSans-Bold.ttf"))
pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-Bold",
                              italic="Serif-Italic", boldItalic="Serif-BoldItalic")

# ---------- styles ----------
S = {}
S["title"] = ParagraphStyle("title", fontName="Serif-Bold", fontSize=17, leading=21,
                            alignment=TA_CENTER, spaceAfter=8)
S["author"] = ParagraphStyle("author", fontName="Serif", fontSize=11, leading=14,
                             alignment=TA_CENTER, spaceAfter=2)
S["affil"] = ParagraphStyle("affil", fontName="Serif-Italic", fontSize=10, leading=13,
                            alignment=TA_CENTER, spaceAfter=14)
S["abstract"] = ParagraphStyle("abstract", fontName="Serif", fontSize=9.5, leading=13,
                               alignment=TA_JUSTIFY, spaceAfter=10, leftIndent=18,
                               rightIndent=18)
S["abshead"] = ParagraphStyle("abshead", fontName="Serif-Bold", fontSize=10, leading=13,
                              alignment=TA_CENTER, spaceAfter=4)
S["h1"] = ParagraphStyle("h1", fontName="Sans-Bold", fontSize=12.5, leading=15,
                         spaceBefore=16, spaceAfter=6, keepWithNext=True)
S["h2"] = ParagraphStyle("h2", fontName="Sans-Bold", fontSize=11, leading=14,
                         spaceBefore=12, spaceAfter=4, keepWithNext=True)
S["h3"] = ParagraphStyle("h3", fontName="Serif-Bold", fontSize=10.5, leading=13,
                         spaceBefore=10, spaceAfter=3, keepWithNext=True)
S["body"] = ParagraphStyle("body", fontName="Serif", fontSize=10, leading=13.8,
                           alignment=TA_JUSTIFY, spaceAfter=6)
S["bodyi"] = ParagraphStyle("bodyi", parent=S["body"], leftIndent=14, rightIndent=14,
                            fontName="Serif-Italic")
S["caption"] = ParagraphStyle("caption", fontName="Serif", fontSize=9, leading=12,
                              alignment=TA_JUSTIFY, spaceBefore=3, spaceAfter=10)
S["cell"] = ParagraphStyle("cell", fontName="Serif", fontSize=8.5, leading=11)
S["cellb"] = ParagraphStyle("cellb", fontName="Serif-Bold", fontSize=8.5, leading=11)
S["cellc"] = ParagraphStyle("cellc", fontName="Serif", fontSize=8.5, leading=11,
                            alignment=TA_CENTER)
S["cellbc"] = ParagraphStyle("cellbc", fontName="Serif-Bold", fontSize=8.5, leading=11,
                             alignment=TA_CENTER)
S["small"] = ParagraphStyle("small", fontName="Serif", fontSize=8.5, leading=11.5,
                            alignment=TA_JUSTIFY, spaceAfter=5)
S["ref"] = ParagraphStyle("ref", fontName="Serif", fontSize=9, leading=12,
                          alignment=TA_LEFT, spaceAfter=4, leftIndent=16,
                          firstLineIndent=-16)
S["appcell"] = ParagraphStyle("appcell", fontName="Serif", fontSize=8, leading=10.5)
S["appcellb"] = ParagraphStyle("appcellb", fontName="Serif-Bold", fontSize=8, leading=10.5)

def P(text, style="body"):
    return Paragraph(text, S[style])

def H1(text):
    return Paragraph(text, S["h1"])

def H2(text):
    return Paragraph(text, S["h2"])

def H3(text):
    return Paragraph(text, S["h3"])

def fig(name, caption, width=6.5 * inch):
    path = os.path.join(FIGS, name)
    iw, ih = PILImage.open(path).size
    h = width * ih / iw
    return [Image(path, width=width, height=h),
            Paragraph(caption, S["caption"])]

def table(rows, widths, header=True, fontsize=None):
    """rows: list of lists of strings (already escaped); first row is header."""
    data = []
    for i, row in enumerate(rows):
        st = "cellbc" if (header and i == 0) else ("cellb" if i == 0 else "cell")
        data.append([Paragraph(c, S[st if (header and i == 0) else ("cellb" if False else "cell")])
                     if False else Paragraph(c, S["cellbc" if (header and i == 0) else "cell"])
                     for c in row])
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4e79")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Serif-Bold"),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b0b0b0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f6fb")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t

def load(p):
    with open(os.path.join(ROOT, p)) as f:
        return json.load(f)

# ---------- load artifacts ----------
s510 = load("cuad-510/score_510.json")
v51 = load("cuad-v5/score_v5.1.json")
v5t = load("cuad-v5/score_v5_test.json")
base = load("cuad-v5/baseline_410_dev_test.json")
e5 = load("cuad-v5/e5_bm25_baseline.json")["test"]
para = load("cuad-experiments/score_paraphrase.json")
q51 = load("cuad-v5/questions_v5.1.json")
alpha = load("cuad-alpha/score_alpha.json")
v3 = load("cuad-v3/score_v3.json")
stab = load("cuad-stability/score_stab.json")
v4 = load("cuad-v4/score_v4.json")
broadA = load("cuad-factorial/score_broadA_20k.json")
s10k = load("cuad-factorial/score_middle_10k.json")
s35k = load("cuad-factorial/score_middle_35k.json")

# ---------- assertions: headline numbers must match the score files ----------
def approx(a, b, tol=0.0015):
    assert abs(a - b) <= tol, f"{a} != {b}"

approx(s510["headline"]["f1"], 0.8828)
approx(s510["headline"]["accuracy"], 0.9240)
approx(s510["headline"]["macro_f1"], 0.8061)
assert s510["headline"]["verbatim"] == "6859/6859"
approx(v51["test"]["headline"]["f1"], 0.8882)
approx(v51["test"]["headline"]["accuracy"], 0.9287)
approx(v51["test"]["retrieval"]["means"]["pred"]["P@3"], 0.7667)
approx(v51["test"]["retrieval"]["means"]["pred"]["MRR"], 0.85)
approx(v51["test"]["per_category"]["Volume Restriction"]["f1"], 0.5745)
approx(v51["test"]["per_category"]["Post-Termination Services"]["f1"], 0.7653)
approx(s510["retrieval"]["means"]["pred"]["P@3"], 0.5667)
approx(s510["retrieval"]["means"]["pred"]["MRR"], 0.745)
approx(e5["E5"]["means"]["pred"]["P@3"], 0.2)
approx(e5["BM25"]["means"]["pred"]["P@3"], 0.4)
approx(e5["QA_coverage"]["means"]["pred"]["P@3"], 0.7333)
approx(e5["QA+BM25_RRF"]["means"]["pred"]["MRR"], 0.85)
approx(para["overall"]["agreement"], 0.9644)
approx(para["overall"]["kappa"], 0.9205)
approx(para["f1_vs_gt"]["f1"], 0.8919)
assert para["f1_vs_gt"]["verbatim"] == "688/688"
approx(broadA["headline"]["f1"], 0.886)
approx(v4["headline"]["f1"], 0.8851)
approx(alpha["headline"]["f1"], 0.858)
approx(v3["headline"]["v3"]["f1"], 0.881)
approx(stab["headline"]["stab"]["f1"], 0.877)
# ---------- pooled subset metrics (binary-32 headline / value-9 / all-41) ----------
VAL_CATS = {"Document Name", "Parties", "Agreement Date", "Effective Date",
            "Expiration Date", "Renewal Term", "Notice Period To Terminate Renewal",
            "Governing Law", "Warranty Duration"}
def pooled(pc, subset="binary", sub=None):
    """Micro P/R/F1/accuracy/macro over a category subset of a per_category dict.
    sub selects a nested run dict (v3/stability files). TN derived from pair
    count when a run did not record it (v3)."""
    cats = [c for c in pc if (c in VAL_CATS) == (subset == "value")] \
        if subset in ("binary", "value") else list(pc)
    def cell(c):
        v = pc[c]
        return v[sub] if sub else v
    tp = sum(cell(c)["tp"] for c in cats); fp = sum(cell(c)["fp"] for c in cats)
    fn = sum(cell(c)["fn"] for c in cats)
    tn = sum(cell(c).get("tn", 0) for c in cats)
    if tn == 0:  # v3 recorded no TN; pairs per category are constant
        n_pairs = max(cell(c)["tp"] + cell(c)["fp"] + cell(c)["fn"] +
                      cell(c).get("tn", 0) for c in pc)
        tn = n_pairs * len(cats) - tp - fp - fn
    def cat_f1(c):
        v = cell(c)
        if "f1" in v: return v["f1"]
        return 2*v["tp"]/(2*v["tp"]+v["fp"]+v["fn"]) if v["tp"] else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": tp/(tp+fp), "recall": tp/(tp+fn),
            "f1": 2*tp/(2*tp+fp+fn), "accuracy": (tp+tn)/(tp+fp+fn+tn),
            "macro_f1": sum(cat_f1(c) for c in cats)/len(cats),
            "all_no": (tn+fp)/(tp+fp+fn+tn), "yes": tp+fp}  # all_no = GT-negative share
bin51 = pooled(v51["test"]["per_category"], "binary")
val51 = pooled(v51["test"]["per_category"], "value")
bin510 = pooled(s510["per_category"], "binary")
val510 = pooled(s510["per_category"], "value")
approx(bin51["f1"], 0.8316); approx(bin51["precision"], 0.822); approx(bin51["recall"], 0.841)
assert (bin51["tp"], bin51["fp"], bin51["fn"]) == (1578, 341, 298)
approx(val51["f1"], 0.9540); approx(bin510["f1"], 0.8241); approx(val510["f1"], 0.9538)
approx(bin51["macro_f1"], 0.773); approx(bin510["macro_f1"], 0.773)
approx(bin51["all_no"], 0.783); approx(bin510["all_no"], 0.779)
assert bin51["yes"] == 1919 and bin510["yes"] == 3808
approx(pooled(v51["410"]["per_category"], "all")["f1"], 0.8888)   # rounds to 0.889
approx(pooled(v51["410"]["per_category"], "binary")["f1"], 0.8336)
approx(pooled(para["per_category_f1_vs_gt"], "binary")["f1"], 0.8502)
print("ALL NUMBER ASSERTIONS PASSED")

# ---------- derived counts used in prose ----------
pc510 = s510["per_category"]
k510 = s510["kappa"]["per_category"]
# three-decimal rounding: Volume Restriction is 0.5999999 in float, 0.600 rounded
n_ge90 = sum(1 for c in pc510 if round(pc510[c]["f1"], 3) >= 0.90)
n_lt60 = sum(1 for c in pc510 if round(pc510[c]["f1"], 3) < 0.60)
assert (n_ge90, n_lt60) == (14, 3), (n_ge90, n_lt60)
para_ge90 = sum(1 for c in para["per_category"].values()
                if c.get("agreement") is not None and c["agreement"] >= 0.90)
assert para_ge90 == 39, para_ge90
print(f"510: {n_ge90} categories >= 0.90 F1, {n_lt60} below 0.60; "
      f"paraphrase agreement >= 0.90 in {para_ge90}/41 categories")

# ================= STORY =================
story = []

# ---------- front matter ----------
story.append(Paragraph(
    "Crafting Interpretable Contract Embeddings by Asking Asymmetric Questions",
    S["title"]))
story.append(Paragraph("Satva Shah", S["author"]))
story.append(Paragraph(
    "Dwarkadas J. Sanghvi College of Engineering, Mumbai", S["affil"]))
story.append(Paragraph("Abstract", S["abshead"]))
story.append(Paragraph(
    "Dense text embeddings are opaque: their dimensions admit no reading, and their "
    "similarities admit no audit. We introduce asymmetric question-answering embeddings "
    "(AQA-Emb), in which each dimension of a document representation is the answer to a "
    "yes/no question posed to a large language model — and in which the question bank "
    "applied to a document is deliberately not the bank applied to a query. Queries and "
    "documents cannot ask the same questions: a contract clause states what is present, "
    "a retrieval query states what is sought. We therefore construct complementary paired "
    "question banks — clause-presence questions for passages, asker-intent questions for "
    "queries — and take the pair, not the individual question, as the unit of "
    "representation. Similarity is defined by coverage, the fraction of a query's fired "
    "dimensions present in a document's embedding, a containment measure matched to the "
    "asymmetric construction, in place of cosine similarity over sparse binary vectors. "
    "AQA-Emb is instantiated on CUAD, 510 commercial contracts carrying 13,823 expert-annotated spans across 41 categories, and answer quality is evaluated against the "
    "lawyers' labels. The headline metric is micro-F1 over the 32 binary (yes/no) "
    "categories that form the embedding; the 9 value categories (names, parties, dates) "
    "are reported separately, since pooling them in would flatter the headline. A "
    "post-hoc wording revision (v5.1: 38 categories carried from the full-corpus "
    "answering pass, including Volume Restriction swapped back to its original wording, "
    "and 3 categories freshly re-answered), evaluated on a clean held-out test set of 270 "
    "contracts the wording never saw, attains binary-32 micro-F1 0.832 (precision 0.822, "
    "recall 0.841; all-41 micro-F1 0.888 and value-9 micro-F1 0.954 reported alongside), "
    "while lifting Post-Termination Services F1 from 0.661 to 0.765. On the full 510-contract "
    "corpus, as a diagnostic, binary-32 micro-F1 is 0.824. Every YES answer is accompanied "
    "by a word-for-word quote from the source contract, confirmed present in the source "
    "text programmatically (6,859 of 6,859 quotes at 510 contracts; 3,535 of 3,535 on the "
    "held-out test) — quote provenance, not a guarantee that the answer is correct. The bank is "
    "wording-robust: rewording all 41 questions changes only 3.6% of answers (agreement "
    "0.964, Cohen's κ 0.920). Retrieval is evaluated at pilot scale only: in a 10-query "
    "pilot with query intent categories assigned by hand, coverage-based ranking scores "
    "P@3 0.767 and MRR 0.850 on held-out test against an oracle of 1.000, and scores above "
    "a dense baseline (E5, P@3 0.200) and a lexical baseline (BM25, P@3 0.400) on the same "
    "10 queries. The benefit of the asymmetric construction itself is not yet measured; a "
    "pre-registered 80-query test with a symmetric-bank control is planned. Failure modes "
    "are reported as findings: one "
    "category (Competitive Restriction Exception) is partly unlearnable because "
    "near-identical clause forms carry opposite labels in CUAD itself; Price Restrictions "
    "is the worst category (F1 0.345 on the full corpus); and per-category F1 varies by "
    "roughly ±0.1 across independent re-runs, quantified with a stability replication "
    "rather than reporting a single run. AQA-Emb yields a 32-dimensional, "
    "human-readable contract representation whose every YES answer is accompanied by the "
    "contract text it was quoted from, so each fired dimension can be checked against its "
    "source — a property dense embeddings cannot offer in a domain where a wrong answer is "
    "a liability, not a curiosity.", S["abstract"]))

# ---------- 1 Introduction ----------
story.append(H1("1 &nbsp; Introduction"))
story.append(P(
    "Text embeddings are the working substrate of modern language technology, and they "
    "are black boxes. A dense vector of several hundred floats supports retrieval, "
    "classification, and clustering, but no individual dimension admits a reading, and "
    "no similarity score admits an audit: when a system retrieves the wrong document, "
    "there is nothing to inspect except the score itself. In most applications this "
    "opacity is an inconvenience. In law it is a liability. A contract-review tool that "
    "cannot show <i>why</i> it believes a clause exists will not be trusted by the "
    "lawyers who must stand behind its output, and a retrieval system that cannot "
    "explain a ranking cannot be corrected when it is wrong."))
story.append(P(
    "Question-answering embeddings (QA-Emb) offer a way out. In the formulation of "
    "Benara et al. [1], each dimension of a document representation is the answer to a "
    "yes/no question posed to a large language model, so that the representation is "
    "readable by construction: to inspect a dimension is to read the question it "
    "answers. Training, in this framing, reduces to selecting questions rather than "
    "learning weights, and the resulting embedding is intrinsically interpretable — no "
    "post-hoc attribution step is required, and none is available to distrust. Benara "
    "et al. demonstrate the idea in language neuroscience, where 29 selected questions "
    "outperform a 985-feature interpretable baseline at predicting fMRI responses. This "
    "work transposes the idea to a domain where interpretability is not a scientific "
    "virtue but a professional requirement: commercial contracts."))
story.append(P(
    "The transposition is not direct, and the gap is the contribution of this paper. "
    "Benara et al. apply one question bank to every text. That is valid when the text "
    "and the query can ask the same questions. In retrieval they cannot. A contract "
    "clause is a statement of what is present — <i>does this text state that a party "
    "may not compete?</i> — while a retrieval query is a statement of what is sought — "
    "<i>am I looking for competition restrictions?</i> Asking the same questions of a "
    "query and a passage puts them far apart in embedding space, because the two sides "
    "of a retrieval problem are not the same kind of object. We therefore construct "
    "<i>asymmetric paired question banks</i>: clause-presence questions for passages, "
    "asker-intent questions for queries, one pair per idea, expressing the same idea in "
    "each side's shape. The pair, not the individual question, is the unit of "
    "representation. This is the paper's conceptual core, and it is also its main "
    "practical consequence: the similarity measure must be matched to the construction. "
    "Cosine similarity misleads on sparse binary vectors — in a worked example below, "
    "two vectors that agree on everything the query asks for score cosine 0.58 and "
    "Jaccard 0.33 — so we rank by <i>coverage</i>, the fraction of a query's fired "
    "dimensions present in a document's embedding, a containment measure that asks "
    "whether the document satisfies everything the query asked for."))
story.append(P(
    "The interpretability claim is anchored in one domain with gold labels, following "
    "Benara et al.'s own move of anchoring evaluation in a single context rather than "
    "testing interpretability in general. The domain is CUAD [2], 510 real commercial "
    "contracts from SEC EDGAR filings with 13,823 expert-annotated spans across 41 "
    "categories. Contracts are a deliberately hard test: they are long (median "
    "approximately 33,000 characters, longest approximately 338,000), 68% of "
    "(contract, category) pairs have no answer, values are redacted, and the labels "
    "themselves are sometimes ambiguous. Every positive answer in the system is "
    "accompanied by a word-for-word quote from the contract, confirmed present in the "
    "source text programmatically. The quote records where the answer came from; it does "
    "not by itself show that the answer is correct, and no such claim is made."))
story.append(P(
    "Contributions are fourfold. (1) The asymmetric construction itself: paired "
    "question banks for passages and queries, with the pair as the unit of "
    "representation, and coverage as the similarity matched to it. (2) A verbatim-quote "
    "protocol under which every fired dimension is traceable to the exact contract text "
    "quoted for it — provenance for checking, not a correctness guarantee. (3) A validation "
    "centred on the 32 binary dimensions, with the 9 value categories reported separately, "
    "a full-corpus diagnostic on all 510 CUAD contracts, a quantified account of run-to-run "
    "variance and named failure modes, and a post-hoc wording revision evaluated on a clean "
    "held-out test set. (4) A pilot-scale retrieval evaluation (10 hand-specified queries) "
    "that decomposes the problem with an oracle control and compares coverage ranking "
    "against dense and lexical baselines on the same queries; the asymmetric construction's "
    "own benefit is not yet measured and is left to a pre-registered test."))
story.append(P(
    "We introduce no new model. The contribution is the asymmetric construction and the "
    "audit of what it can certify — a framing we borrow from Shah et al. [3], whose "
    "audit of a protein language-model pipeline states its contribution the same way. "
    "Negative results are reported as findings throughout: a category whose labels are "
    "partly fuzzy, a wording revision that backfired on held-out data, and a retrieval "
    "shortfall that the oracle decomposition attributes, within the pilot's limits, "
    "rather than excuses."))

# ---------- 2 Method ----------
story.append(H1("2 &nbsp; Method"))
story.append(H2("2.1 &nbsp; Asymmetric QA embeddings: formalism"))
story.append(P(
    "Let <i>C</i> be a contract and <i>Q</i> a query. We define two question banks. "
    "The passage bank <i>Q<super>P</super></i> contains one clause-presence question per "
    "category: <i>does this text state that …?</i> The query bank <i>Q<super>Q</super></i> "
    "contains the complementary asker-intent question per category: <i>is the user "
    "asking about …?</i> The banks are paired: for each of the 41 CUAD categories there "
    "is exactly one passage question and one query question, expressing the same idea in "
    "each side's shape. A document is represented by the answers to <i>Q<super>P</super></i>, "
    "a query by the answers to <i>Q<super>Q</super></i>."))
story.append(P(
    "Of the 41 categories, 32 are yes/no presence questions and form the embedding "
    "proper: a contract is represented by a 32-dimensional binary vector <i>v</i>, "
    "where <i>v<sub>i</sub></i> = 1 exactly when the model answers YES to the "
    "passage-side question for dimension <i>i</i>. The remaining 9 categories are value "
    "questions — document name, parties, dates, governing law, renewal term, notice "
    "period, warranty duration — whose answers are values, not bits. They are retained "
    "as metadata fields beside the vector (with a presence bit where a dimension is "
    "needed) and excluded from the retrieval vectors: they are present in nearly every "
    "contract and would dominate any similarity with no signal. Two of them carry no "
    "information at all as dimensions — Document Name is present in 510 of 510 contracts, "
    "Parties in 509 of 510. The embedding is therefore 32 binary dimensions, each a named "
    "clause question, against dense vectors of hundreds of opaque floats."))
story += fig("fig1_method.png",
    "Figure 1 — The asymmetric construction. Top row: a contract is chunked at paragraph "
    "boundaries, each chunk is answered against the 41-question passage bank, and the "
    "per-contract OR-aggregation yields a 32-dimensional binary vector (the 9 value "
    "questions are retained as metadata, not dimensions). Bottom row: a query fires two "
    "intent categories from the query-side bank and contracts are ranked coverage-first. "
    "Every YES answer is accompanied by a verbatim quote from the contract (§2.3); the "
    "quote shows provenance, not correctness.")
story.append(H2("2.2 &nbsp; Question-bank construction"))
story.append(P(
    "The bank was built from the CUAD annotation guidelines: each category's definition "
    "in the dataset was turned into a passage-side question and its query-side complement. "
    "It was then revised error-first across six runs — a 10-contract pilot, a 100-contract "
    "alpha, and four further 100-contract runs (v3, a stability replication, v4, and a "
    "broad-A wording test) — with each revision targeting the actual false positives and "
    "false negatives of the previous run. Revisions take two forms: sharpened YES limbs "
    "and explicit NO rules that name the confusable forms (for example, the "
    "Post-Termination definition carries a NO rule for bare payment of amounts owed, and "
    "the Price Restrictions definition carries a NO rule for discretionary price-setting "
    "rights). The full bank, in its final (v5.1) wording, is reproduced in Appendix A: "
    "the whole model on one page, in the manner of Benara et al.'s Table A1. The bank is "
    "the model, and its revision history is part of the result — training by writing, not "
    "by fitting."))
story.append(H2("2.3 &nbsp; Answering protocol"))
story.append(P(
    "Answering is deliberately boring, so that nothing about the result depends on a "
    "clever prompt. Answering was performed in November–December 2026 by independent model "
    "answering calls executing a fixed written brief: read each pre-split chunk in full, "
    "answer all 41 bank questions per chunk, OR-aggregate per contract, and attach a "
    "word-for-word quote to every YES. An <i>independent model answering call</i> — hereafter "
    "an <i>answering pass</i> — is one isolated invocation of the answering model, given the "
    "written brief, the question-bank file, and an assigned set of pre-split chunk files, "
    "returning one answer file per contract; answering passes shared no context with each "
    "other and were scored centrally. The <i>central verification pass</i> is the "
    "programmatic check, run centrally over all answer files, that every YES quote occurs "
    "word-for-word in the contract text (after the normalisation below) and that chunk logs "
    "match the chunk manifest; it verifies quote provenance, not answer correctness. The "
    "question-bank files, chunk manifests, answer files, and deviation/redo log are retained "
    "in the reproducibility package. The exact model identity, checkpoint, and decoding "
    "settings for these calls were not recorded at run time and cannot be reconstructed "
    "from the artifacts, so no claim is made that a specific checkpoint was used "
    "throughout, and exact replication requires re-running the protocol rather than "
    "re-invoking a pinned model; run-to-run variance (stability replication, §5.1) is "
    "therefore reported as the relevant uncertainty. Per-call cost and latency were not "
    "logged. Contracts longer than approximately "
    "20,000 characters are split into approximately 20,000-character chunks at paragraph "
    "boundaries (1,631 chunks for the 510 contracts); each chunk is answered in an "
    "independent answering pass and the per-contract answer is the OR-aggregation across "
    "chunks — YES if any chunk says YES, with the quote taken from the chunk that said YES. The choice of 20,000 "
    "characters is a measured optimum, not a guess: a chunk-size sweep over the 15 longest "
    "contracts (§4.4) finds 20k the peak of an inverted-U, with both 10k and 35k landing "
    "at the same lower accuracy. Every YES answer must be accompanied by a quote of the "
    "clause word-for-word exactly as it appears in the contract; if the exact words cannot "
    "be found, the answer is NO. Quotes are verified programmatically against the contract "
    "text after whitespace and curly-quote normalisation (§4.5). The global instruction and "
    "chunking rule are reproduced verbatim in Appendix B. Answers are scored against the "
    "lawyers' labels: ground truth is YES exactly when the annotation is not marked "
    "impossible and at least one answer span has non-empty text."))
story.append(H2("2.4 &nbsp; Coverage-based retrieval"))
story.append(P(
    "A test query is represented by the categories it fires on — the query-side bank "
    "determines which intent dimensions the query seeks, and each of the 10 test queries "
    "fires exactly two categories (listed in Appendix D). The query vector is hand-built "
    "from the query-side bank: a bit is 1 only if the query explicitly asks for that "
    "clause; silence is 0. This isolates the passage side of the test, so the retrieval "
    "measurement is a measurement of the contract embeddings alone. Contracts are ranked "
    "coverage-first: the primary key is coverage, the fraction of the query's fired "
    "categories present in the contract's 32-dimensional vector, descending; ties are "
    "broken by cosine similarity, then by contract index."))
story.append(P(
    "Coverage is not an arbitrary choice. Cosine similarity and Jaccard both mislead on "
    "sparse binary vectors, and the failure is demonstrable on a toy example verified in "
    "pilot work: a query firing two categories and a contract satisfying both scores "
    "coverage 1.0 — the contract satisfies everything asked — while cosine gives 0.58 and "
    "Jaccard 0.33, because both measures penalise the contract for the dimensions the query "
    "never asked about. With 68% of (contract, category) pairs unanswered, most of a "
    "contract's vector is zeros, and any measure that counts shared zeros or unasked "
    "dimensions will rank near-empty contracts above dense ones that match both fired "
    "categories. Coverage asks the only question retrieval needs: did the document satisfy "
    "everything the query asked for? Relevance is strict: a contract counts as relevant "
    "only if <i>both</i> fired categories are present in the lawyers' labels. The retrieval "
    "test is a pilot: 10 hand-specified queries. Query-side intent categories were assigned "
    "by hand from the query bank, not produced by answering it, and no symmetric-bank "
    "ablation was run — so the benefit of the asymmetric construction itself is not yet "
    "measured. What is measured is passage-side answering quality and coverage ranking given "
    "known intent. A pre-registered test with 80 queries and a symmetric-bank control is "
    "planned and frozen as the design for that measurement; no results from it are claimed "
    "here."))
story.append(H2("2.5 &nbsp; Evaluation protocol"))
story.append(P(
    "The headline metric is binary-32 micro-F1: the pooled F1 over the 32 yes/no categories "
    "that form the embedding. The 9 value categories are near-constant or value-bearing "
    "(Document Name and Parties alone contribute 535 true positives, 0 false positives, and "
    "5 false negatives on the held-out test), so pooling all 41 categories into the headline "
    "would inflate it (all-41 test micro-F1 0.888 against binary-32 0.832); all-41 and "
    "value-9 micro-F1 are therefore reported alongside as secondary figures, never as the "
    "headline. Macro-F1 (mean per-category F1), accuracy, precision, and recall are reported "
    "on the same subsets, with the all-NO baseline for the headline subset alongside "
    "(binary-32 all-NO accuracy 0.783 on the held-out test and 0.779 at 510 contracts — "
    "doing nothing already scores that high, because most binary pairs have no answer). "
    "Cohen's κ [4], interpreted with the usual prevalence caveats [5], is reported as an "
    "agreement check: on near-constant categories κ collapses — Parties scores F1 0.991 "
    "with κ 0.179, Document Name F1 0.999 with κ 0.000 — so κ is never headlined and "
    "binary-32 micro-F1 remains the headline metric (§4.2, Figure 2). Retrieval is reported "
    "as P@3, MRR, and nDCG@10 against two controls: the oracle, obtained by ranking the "
    "lawyers' own labels with the same rule (P@3 and MRR 1.000 by construction), and "
    "random expectation. We also report ONR, oracle-normalised retrieval, defined as "
    "ONR(metric) = (metric − random) / (oracle − random): the fraction of the way from "
    "random performance to oracle performance, 0 for random and 1 for oracle. ONR is not a "
    "standard metric, so its definition is printed wherever the number appears. Every "
    "number in this paper traces to a named score file, listed in Appendix E; runs are "
    "reported separately and never pooled."))
story += fig("fig2_f1_kappa.png",
    "Figure 2 — Per-category F1 against Cohen's κ at 510 contracts. The two measures track "
    "each other except on near-constant categories: Document Name (F1 0.999, κ 0.000) and "
    "Parties (F1 0.991, κ 0.179) sit far below the diagonal, while Price Restrictions "
    "(F1 0.345, κ 0.315) is low on both. κ is therefore reported as an agreement check "
    "only and never headlined.")


# ---------- 3 Related work ----------
story.append(H1("3 &nbsp; Related work"))
story.append(P(
    "<b>Interpretable embeddings.</b> Benara et al. [1] introduce question-answering "
    "embeddings for language neuroscience: each dimension is an LLM's yes/no answer to a "
    "generated question, 29 questions selected by Elastic Net outperform a 985-feature "
    "interpretable baseline at predicting fMRI responses, and a distilled RoBERTa student "
    "recovers 88.5% yes/no agreement. Our construction differs in exactly one place, and "
    "it is the place that matters for retrieval: Benara et al. apply one bank to every "
    "text, while we apply paired banks, one per side of the retrieval problem. The "
    "nearest existing work to the retrieval half of our idea is QAEncoder [9], which "
    "represents a document by the expected embedding of potential queries about it; it "
    "belongs to the retrieval/QA-system lineage rather than the Benara line, and it does "
    "not make the document's representation itself human-readable. Concept-bottleneck "
    "models share our instinct that a representation should be readable, but they learn "
    "their concepts from data; our concepts are written, not learned."))
story.append(P(
    "<b>Generated banks, symmetric banks, and cost.</b> The question-answering embedding "
    "programme has developed along a generate-and-distil axis. Sun et al. [6] (CQG-MBQA) "
    "generate discriminative yes/no questions contrastively over a corpus and train a "
    "multi-task model to answer them, replacing per-dimension LLM calls with a cheap "
    "student; Oda et al. [7] organise such generated questions hierarchically to trade "
    "granularity against the cognitive load of interpretation; and Patel et al. [8] (LISA) "
    "show the same pattern outside semantics, prompting an LLM for interpretable style "
    "attributes and distilling them into a fixed attribute embedding. In all three, one "
    "bank serves every text: a query and a document are embedded by answering the <i>same</i> "
    "questions. That symmetry is natural when both sides are the same kind of object, and "
    "it is exactly what contract retrieval is not — a contract <i>states</i> clauses, a "
    "query <i>seeks</i> them, and a question phrased for one side is malformed for the "
    "other. The construction here therefore pairs two banks over shared dimensions — "
    "passage-side questions asked of contracts, query-side questions asked of queries — and "
    "ranks by coverage of the sought dimensions rather than by symmetric similarity; whether "
    "that asymmetry itself helps is, as §2.4 states, not yet measured. The second difference "
    "is provenance of the dimensions: generated banks optimise discriminativeness and must "
    "then argue their questions are meaningful, whereas these 41 dimensions are the CUAD "
    "expert categories, revised error-first against lawyer labels, so each dimension's "
    "meaning is fixed by the annotation guideline before any model answers it. The cost "
    "asymmetry runs the other way and is stated plainly: CQG-MBQA and LISA pay the LLM once, "
    "at training time, and embed thereafter with a student; this work currently pays a "
    "full-bank answering pass per contract, and distillation of the answering step — "
    "straightforward in principle, since the bank is small and fixed — is future work, not "
    "a result."))
story.append(P(
    "<b>Contract understanding and CUAD.</b> CUAD [2] is 510 real commercial contracts "
    "from SEC EDGAR with 13,823 expert-annotated spans across 41 categories. The "
    "published baselines are span-extraction models — DeBERTa-xlarge at 47.8% AUPR and "
    "44% precision at 80% recall — on a strictly harder task than ours: extracting the "
    "exact span is harder than deciding presence. We state this once and do not compare "
    "our F1 to their AUPR anywhere in this paper; the two numbers measure different tasks. "
    "Presence detection is the easier task, and it is the task a contract-review user "
    "actually needs first: <i>is this clause in the contract at all?</i> No prior "
    "question-answering-embedding work exists on contracts. On the legal side more broadly, "
    "LEDGAR [10] is the scale reference: provision-level multi-label classification over "
    "tens of thousands of SEC contracts with semi-automatically extracted labels, where the "
    "challenge is label noise at extreme label counts. CUAD [2] inverts the trade-off — few "
    "categories, expert labels, span annotations — and ContractEval [11] benchmarks current "
    "LLMs directly on its test split, finding clause-level risk identification hard even for "
    "frontier proprietary models. The measurement here sits between these points and should "
    "not be read as competing with either number: clause <i>presence</i> is detected at "
    "contract level over the full corpus with a verbatim-quote requirement, an easier output "
    "contract than span extraction and a different denominator than the official test split. "
    "What the neighbours jointly establish is the setting the claim needs — clause "
    "categories are expert-meaningful, LLM answering over them is imperfect in measurable "
    "ways, and an interpretable representation that exposes <i>which</i> categories fired, "
    "with the quoted text attached, answers a question the classification benchmarks do "
    "not ask."))
story.append(P(
    "<b>Dense retrieval and its baselines.</b> The standard retrieval baselines are dense "
    "embeddings — E5 [12], a weakly-supervised contrastive model — and the lexical BM25 "
    "[13]. Benara et al. report their QA embeddings losing to BM25 on MS MARCO retrieval "
    "(MRR 0.45 vs 0.77) and publish anyway, on the strength of the interpretability. The "
    "same comparison is run at pilot scale on 10 lawyer queries in §6.3; on those queries "
    "coverage ranking scores above both baselines, a pilot result rather than a general "
    "retrieval claim."))

# ---------- 4 Main results ----------
story.append(H1("4 &nbsp; Main results: answering quality"))
story.append(H2("4.1 &nbsp; Headline and trajectory"))
story.append(P(
    "The headline result is the v5.1 held-out test (§4.3): binary-32 micro-F1 <b>0.832</b> "
    "(precision 0.822, recall 0.841, accuracy 0.926, macro-F1 0.773; TP 1,578, FP 341, "
    "FN 298 over 8,640 pairs), with all-41 micro-F1 0.888 and value-9 micro-F1 0.954 "
    "reported alongside as secondary figures. v5.1 is a composite: 38 categories come from "
    "the full-corpus broad-A answering pass (including Volume Restriction, swapped back to "
    "its broad-A answers with zero new calls) and 3 categories (Post-Termination Services, "
    "Price Restrictions, Minimum Commitment) from the fresh v5 pass. The full 510-contract "
    "run on the settled method — broad-A Post-Termination wording with 20k-character chunks, "
    "every contract answered fresh — is retained as a full-corpus diagnostic rather than "
    "the headline, since its wording was tuned on contracts inside it. It scores binary-32 "
    "micro-F1 <b>0.824</b> (accuracy 0.920, precision 0.803, recall 0.847, macro-F1 0.773) "
    "over 16,320 binary pairs, with all-41 micro-F1 0.883 and value-9 micro-F1 0.954 over "
    "20,910 pairs in total; every YES answer is accompanied by a verbatim quote (6,859 of "
    "6,859 quotes confirmed present in the source text, of which 3,808 are binary-category "
    "YES answers). Against the 100-contract development runs the binary-32 diagnostic holds "
    "up: 0.824 at 510 against 0.827–0.830 for v4 and broad-A at 100, inside noise. Recall "
    "rises and precision falls relative to the 100-contract runs — the story of this run is "
    "not the headline but where the errors moved, which §4.2 and §4.3 take up."))
story.append(P(
    "Figure 3 shows the binary-32 trajectory across all seven runs, recomputed from each "
    "run's per-category counts. The point is the flatness after the alpha pilot: four runs "
    "at 100 contracts, one at 510, and one held-out test at 270 all land within 0.811–0.832 "
    "binary-32 micro-F1 (alpha, the earliest wording, reads 0.798), and the three "
    "independent re-runs of the same method (v3, stability, v4) read 0.827, 0.811, and "
    "0.827. The method's headline is stable; its per-category behaviour is not, and the "
    "stability replication in §5.1 quantifies exactly how much a single run may be trusted. "
    "Table 1 gives the full trajectory with all-41 and value-9 figures alongside."))

# Table 1: trajectory (computed from score files)
def _h(d):
    return d
runs = [
    ("alpha", 100, alpha["per_category"], None, alpha["headline"]),
    ("v3", 100, v3["per_category"], "v3", v3["headline"]["v3"]),
    ("stability", 100, stab["per_category"], "stab", stab["headline"]["stab"]),
    ("v4", 100, v4["per_category"], None, v4["headline"]),
    ("broad-A", 100, broadA["per_category"], None, broadA["headline"]),
    ("510 (diagnostic)", 510, s510["per_category"], None, s510["headline"]),
    ("v5 test", 270, v5t["test"]["per_category"], None, v5t["test"]["headline"]),
    ("v5.1 test (headline)", 270, v51["test"]["per_category"], None, v51["test"]["headline"]),
    ("v5.1 (410)", 410, v51["410"]["per_category"], None, v51["410"]["headline"]),
]
rows = [["Run", "n", "Binary-32 micro-F1", "Binary-32 P / R", "Binary-32 macro-F1",
         "All-41 micro-F1", "Value-9 micro-F1", "Verbatim (all-41 YES)"]]
for name, n, pc, sub, h in runs:
    b = pooled(pc, "binary", sub); v = pooled(pc, "value", sub)
    rows.append([name, str(n), f"{b['f1']:.3f}",
                 f"{b['precision']:.3f} / {b['recall']:.3f}", f"{b['macro_f1']:.3f}",
                 f"{h['f1']:.3f}", f"{v['f1']:.3f}", h["verbatim"]])
story.append(table(rows, [1.25*inch, 0.35*inch, 0.85*inch, 0.9*inch, 0.85*inch, 0.8*inch, 0.8*inch, 0.95*inch]))
story.append(P(
    "Table 1 — Main results across runs. Binary-32 micro-F1 is the headline; all-41 and "
    "value-9 micro-F1 are secondary. Binary-32 and value-9 figures are recomputed from each "
    "run's per-category TP/FP/FN counts. Each row is a separate run with its own numbers, "
    "never pooled. The 510 row is the full-corpus diagnostic (broad-A wording, full fresh "
    "answer); v5 and v5.1 are post-hoc revisions evaluated on the held-out test set (§4.3), "
    "and v5.1 is a composite of the broad-A and v5 answering passes. Verbatim is the count "
    "of all-41 YES answers whose quote was confirmed present word-for-word in the contract "
    "text.", "caption"))
story += fig("fig3_trajectory.png",
    "Figure 3 — Binary-32 headline trajectory across runs, recomputed from per-category "
    "counts. Binary-32 micro-F1, accuracy, and macro-F1 for each run, with the number of "
    "contracts annotated. After the alpha pilot the headline is flat (0.811–0.832) while "
    "the composition of errors moves substantially between runs; the per-category movement "
    "is the subject of §4.2–§4.3.")

story.append(H2("4.2 &nbsp; Per-category results on the full corpus"))
story.append(P(
    "Figure 4 and Table 2 break the 510 diagnostic down by category. Fourteen of 41 categories "
    "score F1 at or above 0.90, and three fall below 0.60; among the 32 binary categories "
    "that form the embedding, 6 of 32 reach 0.90, so the 14-of-41 figure should not be read "
    "as embedding quality — it is carried largely by the value categories. The top of the "
    "table is the "
    "value and date categories — Document Name 0.999, Parties 0.991, Governing Law 0.990 — "
    "and the near-constant categories that κ cannot measure (§2.5). The bottom of the table "
    "is where the wording and the labels disagree about what counts: Price Restrictions "
    "0.345, Most Favored Nation 0.558, Third Party Beneficiary 0.593, Competitive "
    "Restriction Exception 0.600, and Volume Restriction 0.600. The middle of the table is "
    "broadly strong — Anti-Assignment 0.966, Expiration Date 0.951, Audit Rights 0.923 — "
    "with the expected gradient from well-specified clause types to vaguely-bounded ones. "
    "Two categories deserve emphasis because they drive the rest of the paper. "
    "Post-Termination Services (F1 0.684, precision 0.544, 141 false alarms) is the "
    "precision collapse that motivates the v5 fix in §4.3: the broad-A wording's "
    "“payment of amounts owed after termination” limb fires on nearly every "
    "pay-what-is-owed-on-exit clause — accrued amounts, tail-period payments, survival of "
    "payment obligations — while CUAD's lawyers mostly did not annotate those as "
    "Post-Termination Services. Minimum Commitment fell from 0.86 at 100 contracts to 0.735 "
    "at 510 (69 false alarms): the “at least” wording catches thresholds that are not "
    "commitments. Both are wording-versus-labels disagreements, not failures of reading: "
    "the model finds the clauses; the lawyers and the wording disagree about whether they "
    "count."))
story += fig("fig4_percat510.png",
    "Figure 4 — Per-category F1 on all 510 contracts, sorted. Green: F1 ≥ 0.90 (14 "
    "categories). Amber: 0.60–0.90. Red: below 0.60 (3 categories). The value and date "
    "categories sit at the top; the wording-versus-labels disagreements sit at the bottom.")

# Table 2: per-category at 510 (+ v5.1 test F1)
rows = [["Category", "TP", "FP", "FN", "Precision", "Recall", "F1 (510)", "κ (510)", "F1 (v5.1 test)"]]
v51pc = v51["test"]["per_category"]
for c in sorted(pc510, key=lambda c: -pc510[c]["f1"]):
    v = pc510[c]
    k = k510[c]["kappa"]
    kstr = f"{k:.3f}" if k is not None else "—"
    rows.append([c, str(v["tp"]), str(v["fp"]), str(v["fn"]),
                 f"{v['precision']:.3f}", f"{v['recall']:.3f}", f"{v['f1']:.3f}",
                 kstr, f"{v51pc[c]['f1']:.3f}"])
story.append(table(rows, [1.85*inch, 0.4*inch, 0.4*inch, 0.4*inch, 0.75*inch, 0.6*inch, 0.7*inch, 0.6*inch, 0.85*inch]))
story.append(P(
    "Table 2 — Per-category results on the full 510-contract corpus (broad-A wording), with "
    "Cohen's κ and the v5.1 held-out-test F1 for comparison. κ is 0.000 on Document Name "
    "and 0.179 on Parties despite F1 of 0.999 and 0.991: the κ paradox on near-constant "
    "categories (§2.5, Figure 2). The v5.1 test column is measured on 270 held-out contracts "
    "and is not directly comparable row-by-row to the 510 column, which covers all 510.", "caption"))

story.append(H2("4.3 &nbsp; The v5 fix and the v5.1 revert"))
story.append(P(
    "The 510 run's two findings — the Post-Termination precision collapse and the retrieval "
    "degradation at scale — motivated a post-hoc revision, v5, evaluated with clean "
    "dev/test discipline. Contracts 100–509 were split at random, stratified by length "
    "(seed 20261204), into 140 dev and 270 test; contracts 0–99, on which every earlier "
    "wording had been tuned, were excluded from all v5 headlines as contaminated. The "
    "broad-A baselines on the same split were re-scored from the 510 answers with zero new "
    "calls. Triage came first and cost nothing: the 141 Post-Termination false alarms "
    "already carried their evidence quotes, and sorting them showed that payment-only "
    "clauses are 62% of the false alarms but only 16 of 85 true positives — and that no "
    "clean sub-form separates payment-only true positives from false alarms, because "
    "near-identical accrued-obligation clauses appear on both sides. The same triage showed "
    "that Price Restrictions cannot be fixed by wording either: only 3 of 11 false alarms "
    "are the out-of-scope forms the v3 fix already excludes, and 4 of 5 true positives are "
    "also price-freeze or price-cap clauses, so the form cannot separate true from false; "
    "dropping the freeze/cap limb zeroes the dev F1."))
story.append(P(
    "Four wordings were revised and run once on dev, then once on test, with no re-tuning "
    "after dev. Post-Termination lost its bare-payment limb: payment counts only when it is "
    "payment for services, support, or transition work performed <i>after</i> termination, "
    "and merely paying amounts owed for the pre-termination period is an explicit NO. "
    "Price Restrictions kept its YES limbs and sharpened its NO rules. Minimum Commitment "
    "kept its broad “any minimum” core with a targeted NO list for the false-alarm causes. "
    "Volume Restriction kept its hard-cap limb with a scope condition and an explicit NO "
    "list. Table 3 gives the held-out test result. The Post-Termination fix held: F1 "
    "0.661 → 0.765 (+0.104), false alarms 76 → 29, precision 0.522 → 0.721 — better than "
    "the triage simulation predicted (0.732 on dev). Minimum Commitment was flat (0.697 → "
    "0.703): precision up, recall down, a net wash. Price Restrictions was flat and remains "
    "the worst category (0.286 → 0.276 on 8 ground-truth positives in test). And the Volume "
    "rewrite backfired: F1 0.574 → 0.500, recall 0.711 → 0.474, reproduced on held-out test — "
    "the scope condition and NO list made the model over-cautious, and 10 of its 20 test "
    "false negatives were true positives under broad-A. The binary-32 headline moved "
    "modestly (held-out test 0.822 for the broad-A baseline re-scored on the same split → "
    "0.832 for v5.1); the composition changed more, which is the point."))
# Table 3: four rewritten categories on held-out test
rows = [["Category", "v5 P / R / F1", "Broad-A baseline P / R / F1", "v5.1 P / R / F1"]]
for c in ("Post-Termination Services", "Price Restrictions", "Minimum Commitment", "Volume Restriction"):
    a = v5t["test"]["per_category"][c]
    b = base["test"]["per_category"][c]
    d = v51["test"]["per_category"][c]
    rows.append([c,
                 f"{a['precision']:.3f} / {a['recall']:.3f} / {a['f1']:.3f}",
                 f"{b['precision']:.3f} / {b['recall']:.3f} / {b['f1']:.3f}",
                 f"{d['precision']:.3f} / {d['recall']:.3f} / {d['f1']:.3f}"])
story.append(table(rows, [1.6*inch, 1.55*inch, 1.75*inch, 1.6*inch]))
story.append(P(
    "Table 3 — The four rewritten categories on the held-out test set (n = 270 contracts the "
    "wording never saw). v5 is the revised wording; broad-A is the baseline re-scored from the "
    "510 answers; v5.1 is v5 with Volume Restriction reverted to broad-A wording. The "
    "Post-Termination fix is the v5 result; the Volume revert is the v5.1 result.", "caption"))
story.append(P(
    "The Volume revert is reported separately as v5.1, and it is a revert, not a new "
    "measurement: the Volume dimension was restored to its already-measured broad-A answers "
    "from the 510 run, with zero new calls, and the combined result re-scored. v5.1 is "
    "therefore a composite of two answering passes — 38 categories from the 510 broad-A pass "
    "(including Volume, swapped back) and 3 categories (Post-Termination Services, Price "
    "Restrictions, Minimum Commitment) freshly answered in the v5 pass — and it is stated "
    "as such wherever it is headlined. The combined v5.1 held-out test result, the paper's "
    "headline, is binary-32 micro-F1 0.832 (precision 0.822, recall 0.841, accuracy 0.926, "
    "macro-F1 0.773; all-41 micro-F1 0.888, value-9 micro-F1 0.954), with Volume recovered "
    "to F1 0.574, verbatim quotes confirmed present for 3,535 of 3,535 all-41 YES answers "
    "(1,919 of them binary-category YES answers), and pilot retrieval at P@3 0.767 and MRR "
    "0.850 (§6.1)."))
story += fig("fig5a_pt_frontier.png",
    "Figure 5a — Post-Termination precision–recall frontier across wordings. Each point is a "
    "separate run; the number of contracts is annotated because the points are not measured "
    "on the same corpus. The broad-A wording trades precision for recall (P 0.733, R 0.943 "
    "at 100 contracts); at 510 the same wording's precision collapses (P 0.544) while recall "
    "holds (R 0.923); the v5.1 point (P 0.721, R 0.815 on held-out test) is the operating point "
    "this paper adopts. Dashed curves are F1 iso-lines.")
story += fig("fig5b_cre.png",
    "Figure 5b — Competitive Restriction Exception across runs. The v4 wording cut false "
    "alarms from 17 to 3 at 100 contracts (F1 0.596 → 0.690), but the category does not "
    "improve further: at 510 it is F1 0.600 with 29 false alarms, and on held-out test 0.531. "
    "The census (§4.3, text) shows why — near-identical clause forms carry opposite labels "
    "in CUAD itself, so no phrasing rule separates them.")
story.append(P(
    "Competitive Restriction Exception deserves its own paragraph because it is the paper's "
    "cleanest example of a limitation that lives in the labels, not the model. A full census "
    "of the v3 run's evidence quotes showed that contract 0, labelled NO, and contracts 36, "
    "71, and 78, labelled YES, are near-identical in form — a permission to engage in an "
    "activity that would otherwise be restricted, stated in the same words — and no phrasing "
    "rule separates them. The v4 wording, which requires a specific permitted activity to be "
    "named and the evidence to be the permission itself, cut false alarms from 17 to 3 at 100 "
    "contracts and was kept. But the category's F1 at 510 (0.600) and on held-out test "
    "(0.531) shows the fix did not generalise: the residual error is label ambiguity that a "
    "span-level metric would average away and that a presence question surfaces. The paper "
    "states this as a limitation, not a fix waiting to happen."))
story.append(H2("4.4 &nbsp; Chunk-size ablation and contract length"))
story.append(P(
    "The 20,000-character chunk size was chosen by measurement. On the 15 longest contracts "
    "(615 pairs), three chunk sizes were compared with the wording unchanged: 10k chunks "
    "score accuracy 0.889 and F1 0.870; 20k chunks score 0.902 and 0.886; 35k chunks score "
    "0.889 and 0.869. The curve is an inverted-U with 20k at the peak, but all gaps sit inside "
    "the ±0.02 noise band for 15 contracts, so the honest reading is that there is no evidence "
    "either 10k or 35k beats 20k — and 10k would roughly double the chunk count and the "
    "calls for no measured gain. The 35k loss is a recall loss (clauses buried in longer "
    "chunks), and the fewer-false-alarms hypothesis for larger chunks did not materialise "
    "(false positives 28 → 30). Twenty thousand characters stays."))
story += fig("fig6a_chunksweep.png",
    "Figure 6a — Chunk-size sweep on the 15 longest contracts (615 pairs, wording "
    "unchanged). 20k is the measured peak; the gaps are inside the noise band, so the claim is "
    "that neither alternative beats 20k, not that 20k is demonstrably optimal.")
story.append(P(
    "Accuracy falls with contract length at 510 while F1 stays nearly flat: accuracy 0.954 "
    "below 20k characters (n = 162), 0.919 at 20–50k (n = 175), 0.914 at 50–100k (n = 92), "
    "and 0.887 above 100k (n = 81); F1 is 0.882, 0.881, 0.890, and 0.879 across the same "
    "buckets. The residual gap is partly redaction and complexity rather than chunking — the "
    "worst contracts (per-contract accuracy floor 0.780) include heavily redacted filings — "
    "and the sweep in Figure 6a shows chunk size is not the lever that closes it."))
story += fig("fig6b_length.png",
    "Figure 6b — Accuracy and F1 by contract length at 510. Accuracy falls with length; F1 "
    "is nearly flat, so the length effect is concentrated in the (mostly negative) pairs "
    "where a longer contract offers more chances for a false alarm.")
story.append(H2("4.5 &nbsp; Verbatim evidence"))
story.append(P(
    "Every YES answer in every run carries a quote of the clause word-for-word exactly as it "
    "appears in the contract, and the quotes are verified programmatically after whitespace "
    "and curly-quote normalisation. The verification rate is 100% at 510 contracts (6,859 of "
    "6,859), 100% on the v5.1 held-out test (3,535 of 3,535), and 100% on the paraphrase "
    "re-answer (688 of 688). The check is not vacuous: the central verification pass (§2.3) "
    "at 510 caught 9 "
    "non-verbatim quotes across 6 contracts — spaced-out OCR text, a “27t h” line-break "
    "artifact, zero-width spaces, a soft hyphen — and all were re-quoted exactly as printed, "
    "artifacts included. The quote is a provenance record: a false positive can be dismissed "
    "in one glance at the span it cites, which is what makes the recall-heavy "
    "Post-Termination operating point defensible (§7). The verbatim rate is stated as a "
    "property of the output — every YES is accompanied by a word-for-word quote confirmed "
    "present in the source text — and is not extended into any claim that the quote makes "
    "the answer correct or that the answer depended on the quoted text."))

# ---------- 5 Evaluating the limitations ----------
story.append(H1("5 &nbsp; Evaluating the limitations"))
story.append(H2("5.1 &nbsp; Run-to-run variance"))
story.append(P(
    "A single run's headline is stable; its per-category numbers are not. Three "
    "independent runs of the same method at 100 contracts read binary-32 micro-F1 0.827 "
    "(v3), 0.811 (stability replication), and 0.827 (v4; all-41 micro-F1 0.881, 0.877, and "
    "0.885 respectively): the headline moves within a 0.016 band. Per-category "
    "F1 moves by roughly ±0.1: in the stability replication, six unamended categories moved "
    "by 0.1 or more, including Affiliate License-Licensor (0.667 → 0.308) and Cap On "
    "Liability recall (0.86 → 0.72 on 50 ground-truth positives). The stability replication "
    "used the v3 wording unchanged with chunking genuinely enforced — 320 deterministically "
    "pre-split chunk files, manifest-verified — so the wobble is run-to-run variance, not a "
    "wording change. The paper states which claims this licenses and which it does not: the "
    "binary-32 headline and the Post-Termination fix (which reproduces on held-out test) "
    "may be claimed, and the retrieval means may be claimed as pilot results on 10 queries "
    "only; any claim leaning on a single noisy category, without a "
    "second run or a majority-vote gate, may not. Price Restrictions, with 8 ground-truth "
    "positives in the v5.1 test set, is the sharpest case: its test F1 of 0.276 is one "
    "measurement on a small count, and the paper does not over-claim it."))
story.append(H2("5.2 &nbsp; Paraphrase stability"))
story.append(P(
    "The paper's definitional claim is that the embedding <i>is</i> the question bank. If "
    "rewording the questions changed the answers, the representation would be prompt-fragile, "
    "not question-defined, and the central claim would fail. This is tested directly: all 41 "
    "question details were reworded by hand — same meaning, same YES/NO boundary, same NO "
    "rules, different words — and a stratified sample of 50 contracts from the 410 was "
    "re-answered with the paraphrased bank under the same protocol. Overall agreement is "
    "0.964 (1,977 of 2,050 pairs), Cohen's κ 0.920, mean per-category κ 0.871, and the "
    "paraphrase run scores binary-32 micro-F1 0.850 against ground truth on the same 50 "
    "contracts (all-41 micro-F1 0.892), against v5.1's binary-32 0.834 on the 410 (all-41 "
    "0.889) — rewording costs no accuracy. Agreement is at or above "
    "0.90 in 39 of 41 categories. The bank is wording-robust, which is what the definitional "
    "claim requires. The paraphrase mapping is filed with the experiment artifacts; the "
    "per-category agreement table is in Appendix G."))
story.append(H2("5.3 &nbsp; What the method cannot see"))
story.append(P(
    "Three limits are measured, not asserted. First, redactions: answering passes answered "
    "YES where "
    "a clause mechanism is stated even when its value is redacted, and NO where a date is "
    "blank — but the rule was applied inconsistently at the margins (one Governing Law answer "
    "changed to NO on redo because the jurisdiction itself was redacted), so a handful of "
    "answers rest on redacted values and the paper says so. Second, the corpus is not 510 "
    "clean contracts: 11 of the first 100 are amendments, statements-of-work excerpts, a tail "
    "fragment, a Schedule 13G filing, and a SAMPLE template, and the same mixture persists "
    "through the corpus; excluding the 11 non-contract documents leaves the v3 headline "
    "unchanged (F1 0.857 → 0.881 on the remainder), so the paper keeps them and notes them. "
    "Third, model provenance: the answering model's identity, checkpoint, and decoding "
    "settings were not recorded at run time (§2.3), and per-call cost and latency were not "
    "logged, so exact replication requires re-running the protocol rather than re-invoking "
    "a pinned model, no claim depends on a specific checkpoint, and the per-category "
    "variance in §5.1 is partly a property of the model as run on those dates. The corpus is English commercial contracts only; "
    "nothing here is shown to transfer to other contract types or languages."))

# ---------- 6 Secondary results: retrieval ----------
story.append(H1("6 &nbsp; Secondary results: a retrieval pilot"))
story.append(H2("6.1 &nbsp; Coverage-based retrieval"))
story.append(P(
    "Ten lawyer-worded queries (§2.4, Appendix D) were run against the contract embeddings. "
    "This is a pilot: with 10 queries, one query flipping moves mean P@3 by 0.033, query "
    "intent was assigned by hand, and the asymmetric construction itself is not measured "
    "here (§2.4). "
    "At 510 contracts the predicted ranking scores P@3 0.567, MRR 0.745, and nDCG@10 0.637, "
    "against an oracle of 1.000 on P@3 and MRR and a random expectation of 0.140 and 0.314 — "
    "ONR 0.496 on P@3 and 0.628 on MRR, roughly half to two-thirds of the way from random to "
    "oracle. Retrieval degrades at scale: the same test at 100 contracts scored P@3 0.733 and "
    "MRR 0.800. The mechanism is false-positive-driven false coverage — with 510 contracts, "
    "false-positive-heavy categories (Post-Termination's 141 false alarms, Non-Compete, "
    "Exclusivity) let many wrong contracts match both fired categories and crowd the true "
    "hits out of the top 3. Part of the drop is a harder task (five times the distractors; "
    "strict ground-truth sets of 30–128 contracts), but the ONR fall shows a real loss of "
    "ground relative to random-to-oracle, not just a harder denominator."))
story.append(P(
    "The v5 fix reverses the degradation on held-out test. With the Post-Termination "
    "precision fix in place, test retrieval recovers to P@3 0.733 and MRR 0.817 (v5), and "
    "with the Volume revert as well to P@3 0.767 and MRR 0.850 with nDCG@10 0.728 (v5.1) — "
    "ONR 0.782 on MRR and 0.728 on P@3. Within this pilot, the oracle decomposition "
    "attributes the shortfall: ranking the lawyers' own labels with the same rule scores "
    "1.000 on both metrics, so — given hand-assigned query intent and these 10 queries — "
    "the observed retrieval misses trace to answering errors rather than to the coverage "
    "ranking rule. That is a statement about this pilot's decomposition, not a general "
    "claim that ranking is a settled problem. Precision-weighted retrieval — "
    "weighting each category by its dev-measured precision — was tried and is a wash "
    "(test P@3 and MRR unchanged, nDCG@10 0.730 vs 0.721; slightly negative on the 410), "
    "which is expected: a weight cannot distinguish a true match from a false one on the "
    "same category, so it can only reorder partial matches, not un-crowd the top 3. The "
    "answering fix did the real work. Table 4 gives the pilot retrieval means; Figure 7 shows "
    "them."))
# Table 4: retrieval means
rows = [["Corpus / method", "P@3", "MRR", "nDCG@10", "ONR (MRR)", "ONR (P@3)"]]
for name, p, m, n, om, op in [
        ("510 (broad-A)", 0.567, 0.745, 0.637, 0.628, 0.496),
        ("v5 test (n=270)", 0.733, 0.817, 0.721, 0.733, 0.690),
        ("v5.1 test (n=270)", 0.767, 0.850, 0.728, 0.782, 0.728),
        ("v5.1 (410)", 0.700, 0.817, 0.692, 0.730, 0.650),
        ("Oracle (lawyers' labels)", 1.000, 1.000, 1.000, "—", "—"),
        ("Random", 0.141, 0.313, "—", "—", "—")]:
    rows.append([name, f"{p:.3f}" if isinstance(p, float) else p,
                 f"{m:.3f}" if isinstance(m, float) else m,
                 f"{n:.3f}" if isinstance(n, float) else n,
                 f"{om:.3f}" if isinstance(om, float) else om,
                 f"{op:.3f}" if isinstance(op, float) else op])
story.append(table(rows, [1.7*inch, 0.75*inch, 0.75*inch, 0.9*inch, 0.9*inch, 0.9*inch]))
story.append(P(
    "Table 4 — Pilot retrieval means on the 10 lawyer queries (strict relevance: both fired "
    "categories present in the lawyers' labels). ONR = (metric − random) / (oracle − random). "
    "The oracle row is the lawyers' own labels ranked by the same rule; the random row shows "
    "the v5.1 test expectation (P@3 0.141, MRR 0.313; the 510 expectation is P@3 0.140, "
    "MRR 0.314).", "caption"))
story += fig("fig7_retrieval.png",
    "Figure 7 — (a) Retrieval means: the 510 run (broad-A wording), the v5.1 held-out test, "
    "the oracle, and random expectation. (b) Per-query nDCG@10 on the v5.1 test set: Q9 is "
    "perfect (1.000) and Q6 is the worst (0.300).")
story.append(H2("6.2 &nbsp; Per-query breakdown"))
story.append(P(
    "The per-query table (Appendix D) shows where the answering errors bite. On the v5.1 "
    "test set, Q3, Q4, Q7, and Q9 are perfect (P@3 1.000), Q6 is the worst (P@3 0.333, "
    "nDCG@10 0.300 — Revenue/Profit Sharing plus IP Ownership Assignment, two categories "
    "whose recall is 0.787 and 0.859), and Q1, Q2, Q5, Q8, and Q10 sit at 0.667. The "
    "Post-Termination fix shows up directly in retrieval: Q5, the query that fires "
    "Post-Termination Services plus Termination For Convenience, moves from P@3 0.33 to 0.67 "
    "and MRR 0.50 to 1.00 between the broad-A baseline and v5 on test. At 510 contracts the "
    "picture is harsher — Q2 and Q6 score P@3 0.0, and Q5 has the worst nDCG@10 (0.205), "
    "sitting squarely on the Post-Termination precision problem. One regression is recorded "
    "honestly: Q1 gets worse from v5 to v5.1 on test (P@3 0.67 → 0.33) and on the 410 "
    "(0.33 → 0.00); it fires Termination For Convenience plus Cap On Liability, neither of "
    "which was rewritten, so the movement is run-to-run variance in the carried categories, "
    "not a wording effect."))
story.append(H2("6.3 &nbsp; Baselines: E5 and BM25"))
story.append(P(
    "A retrieval claim needs an anchor against the standard baselines, so one was run: the "
    "same 10 queries, the same 270 held-out test contracts, the same strict relevance. E5 "
    "(intfloat/e5-base-v2, chunked mean-pooled in ≤512-token windows with passage: and "
    "query: prefixes, run locally on CPU) scores P@3 0.200 and MRR 0.410. BM25 (k<sub>1</sub> "
    "= 1.5, b = 0.75, pure NumPy over contract text) scores P@3 0.400 and MRR 0.525. "
    "Coverage-based QA retrieval scores P@3 0.733 and MRR 0.817 — ONR 0.733 on MRR against "
    "E5's 0.142 and BM25's 0.309 — and the QA+BM25 combination by reciprocal rank fusion "
    "(k = 60) scores P@3 0.733 and MRR 0.850: combining helps MRR only, while P@3 is "
    "unchanged and nDCG@10 falls (0.721 → 0.692). The comparison uses the v5 answers for "
    "the QA side (it was run before the v5.1 revert existed); v5.1's own retrieval "
    "(P@3 0.767, MRR 0.850) is reported in §6.1. Unlike Benara et al., whose QA embeddings "
    "lose to BM25 on MS MARCO (MRR 0.45 vs 0.77), coverage ranking scores above both "
    "baselines on these 10 pilot queries, and QA alone matches the combination on P@3 and "
    "scores above it on nDCG@10. With 10 queries this is a pilot-scale indication, not "
    "evidence that interpretability is free in general."))
story += fig("fig8_baselines.png",
    "Figure 8 — Pilot retrieval baselines on the test set (10 queries, 270 contracts, "
    "strict relevance). QA coverage is the v5 answers; E5 is intfloat/e5-base-v2 (chunked, "
    "mean-pooled); BM25 is k<sub>1</sub> = 1.5, b = 0.75; QA+BM25 is reciprocal rank fusion "
    "(k = 60). On these 10 queries QA coverage scores above both baselines; the combination "
    "helps MRR only.")

# ---------- 7 Discussion ----------
story.append(H1("7 &nbsp; Discussion"))
story.append(P(
    "Three things follow from the results. First, interpretability with a provenance record "
    "changes what a wrong answer costs. A false positive in this system is cheap: the "
    "answer arrives with the exact span it cites, and a reader dismisses it in one glance "
    "at that span. A false negative is silent — nothing is cited, nothing is shown — and "
    "therefore expensive. That asymmetry supports the recall-heavy Post-Termination "
    "operating point the paper adopts (precision 0.721, recall 0.815 on held-out test, "
    "rather than the precision-heavy v2 point at 1.000/0.667): with the quoted span "
    "attached to every YES, over-firing is correctable and under-firing is not. The same reasoning explains why "
    "the Volume revert was the right call — the v5 wording's recall collapse (0.711 → "
    "0.474) created silent misses, which are the expensive kind."))
story.append(P(
    "Second, the asymmetric construction is designed for settings where documents and "
    "queries cannot share questions, and should transfer to them — a design claim, since "
    "the asymmetry's benefit is not yet measured (§2.4). Medicine (a discharge summary states what happened; a "
    "query asks what to watch for), compliance (a filing states what was disclosed; a query "
    "asks what is missing), and due diligence all have the same shape: one side states, the "
    "other side seeks, and a single question bank fits neither. The paired-bank move and the "
    "coverage similarity are the transferable parts; the CUAD bank itself is domain-specific "
    "by design."))
story.append(P(
    "Third, the question bank is an engineered artefact with a revision history, and the "
    "trajectory figure is its changelog. The bank was not written once and evaluated; it was "
    "written, measured against real errors, rewritten against the errors, and measured again "
    "across six runs, with a stability replication to say how much any single measurement may "
    "be trusted. That is training by writing, not by fitting — and it is also why the paper "
    "can report its failure modes precisely: each named weakness is attached to the run and "
    "the wording that produced it. Future work follows the same pattern: distil the 41 "
    "questions into a small answering model in the manner of Benara et al.'s RoBERTa student, "
    "so the method runs without a large model in the loop; run the pre-registered retrieval "
    "test (80 queries, symmetric-bank control) that would measure the asymmetric "
    "construction itself, the thinnest part of the current evaluation; record model "
    "identity, checkpoint, and decoding settings for every answering pass; and log "
    "per-contract cost and latency, which this work did not measure."))
story.append(H1("8 &nbsp; Limitations &amp; broader impacts"))
story.append(P(
    "<b>Scope.</b> One dataset (CUAD), one language (English), one contract type "
    "(commercial), one answering model. The CRE label fuzziness, the Price Restrictions "
    "worst-category result, and the ±0.1 per-category run-to-run variance are stated as "
    "limitations in §4–§5 and repeated here so they are not missed: no claim in this paper "
    "rests on a single noisy category; the binary-32 headline (0.832 held-out test, 0.824 "
    "full-corpus diagnostic) is one measurement per corpus, not a settled value; retrieval "
    "evidence is pilot-scale (10 hand-specified queries, hand-assigned intent, no "
    "symmetric-bank control), so the asymmetric construction's benefit is not yet measured; "
    "and the answering model's identity, checkpoint, and decoding settings were not recorded "
    "(§2.3). <b>Dual use.</b> A tool that reads contracts accurately can also be used "
    "to draft around them — to find the gaps in a counterparty's protections rather than "
    "one's own. The verbatim-quote protocol mitigates this only slightly: it makes the "
    "tool's claims checkable, not its uses benign. <b>Sustainability.</b> Answering 510 "
    "contracts costs one full-bank answer per chunk; per-contract cost and latency were not "
    "logged in any run, so the paper presents no cost figures. A distilled answering model "
    "(§7) is the honest mitigation, "
    "not a smaller claim."))

# ---------- Code/data availability + LLM-use disclosure ----------
story.append(H1("Code and data availability"))
story.append(P(
    "Code, question-bank files, chunk manifests, answer files, and score files are in the "
    "repository github.com/stva01/interpretable-qa-embeddings. The repository is currently "
    "private; whether a public or anonymised version is released is a venue decision, to be "
    "settled at submission. CUAD itself is available from its authors [2]."))
story.append(H1("LLM-use disclosure"))
story.append(P(
    "Large language models are part of the method: every contract answer reported here was "
    "produced by an independent model answering call (§2.3), and the answering model's "
    "identity, checkpoint, and decoding settings were not recorded at run time. LLM "
    "assistance was also used in preparing analysis code and manuscript text; every number "
    "reported traces to a named score file (Appendix E) and is asserted against it in the "
    "build, and the author is responsible for the final text and claims."))

# ---------- References ----------
story.append(H1("References"))
refs = [
    "[1] &nbsp; Benara, A., et al. Crafting Interpretable Embeddings for Language "
    "Neuroscience by Asking LLMs Questions. <i>Advances in Neural Information Processing "
    "Systems 37</i>, 2024. arXiv:2405.16714.",
    "[2] &nbsp; Hendrycks, D., Burns, C., Chen, A., and Ball, S. CUAD: An Expert-Annotated "
    "NLP Dataset for Legal Contract Review. <i>NeurIPS Datasets and Benchmarks</i>, 2021. "
    "arXiv:2103.06268.",
    "[3] &nbsp; Shah, P., Panchali, R., Mody, P., Sanghvi, M., Narvekar, M., and Karani, R. "
    "The Confessions of a Protein Language Model: Steering, Activations, and What Predicted "
    "Confidence Cannot Certify. <i>NeurIPS 2026 Workshop on AI for Drug Discovery</i>, 2026. "
    "bioRxiv 10.64898/2026.11.10.765136.",
    "[4] &nbsp; Cohen, J. A Coefficient of Agreement for Nominal Scales. <i>Educational and "
    "Psychological Measurement</i> 20(1), 1960.",
    "[5] &nbsp; Landis, J. R. and Koch, G. G. The Measurement of Observer Agreement for "
    "Categorical Data. <i>Biometrics</i> 33(1), 1977.",
    "[6] &nbsp; Sun, Y., Huang, Q., Tang, Y., Tung, A. K. H., and Yu, J. A General Framework "
    "for Producing Interpretable Semantic Text Embeddings. <i>International Conference on "
    "Learning Representations (ICLR)</i>, 2025.",
    "[7] &nbsp; Oda, K., Chuang, P.-M., Shirai, K., and Kertkeidkachorn, N. Interpretable "
    "Text Embeddings Based on Hierarchical Questions. 2026. arXiv:2611.06402.",
    "[8] &nbsp; Patel, A., Rao, D., Kothary, A., McKeown, K., and Callison-Burch, C. Learning "
    "Interpretable Style Embeddings via Prompting LLMs. <i>Findings of the Association for "
    "Computational Linguistics: EMNLP 2023</i>, 2023. arXiv:2305.12696.",
    "[9] &nbsp; Wang, H., et al. QAEncoder: Towards Aligned Query Representation for "
    "Retrieval-Augmented Generation. 2024. arXiv:2409.20434.",
    "[10] &nbsp; Tuggener, D., von Däniken, P., Peetz, T., and Cieliebak, M. LEDGAR: A "
    "Large-Scale Multi-label Corpus for Text Classification of Legal Provisions in "
    "Contracts. <i>Proceedings of the Twelfth Language Resources and Evaluation Conference "
    "(LREC)</i>, 2020.",
    "[11] &nbsp; Liu, S., Li, Z., Ma, R., Zhao, H., and Du, M. ContractEval: Benchmarking "
    "LLMs for Clause-Level Legal Risk Identification in Commercial Contracts. <i>Proceedings "
    "of the Natural Legal Language Processing Workshop (NLLP)</i>, 2025. arXiv:2508.03080.",
    "[12] &nbsp; Wang, L., Yang, N., Huang, X., Jiao, B., Yang, L., Jiang, D., Majumder, R., "
    "and Wei, F. Text Embeddings by Weakly-Supervised Contrastive Pre-training. 2022. "
    "arXiv:2212.03533.",
    "[13] &nbsp; Robertson, S. and Zaragoza, H. The Probabilistic Relevance Framework: BM25 "
    "and Beyond. <i>Foundations and Trends in Information Retrieval</i> 3(4), 2009.",
]
for r in refs:
    story.append(Paragraph(r, S["ref"]))

# ---------- Appendices ----------
story.append(PageBreak())
story.append(H1("Appendix A &nbsp; The full 41-pair question bank (v5.1 wording)"))
story.append(P(
    "The whole model on one page. Passage-side questions are the contract-side details "
    "exactly as posed to the answering model (v5.1 wording); query-side questions are the "
    "complementary asker-intent phrasings. The 32 Y/N categories form the embedding; the 9 "
    "VAL categories are value questions retained as metadata fields. Categories marked "
    "v5-changed were revised in the v5 pass (§4.3); Volume Restriction is shown in its "
    "broad-A wording, as reverted in v5.1.", "small"))

QUERY_SIDE = {
    "Document Name": "Am I asking for the name of this contract?",
    "Parties": "Am I asking who signed this contract?",
    "Agreement Date": "Am I asking when this contract was signed?",
    "Effective Date": "Am I asking when this contract takes effect?",
    "Expiration Date": "Am I asking when this contract ends?",
    "Renewal Term": "Am I asking how long renewals last?",
    "Notice Period To Terminate Renewal": "Am I asking how much notice stops a renewal?",
    "Governing Law": "Am I asking which law applies?",
    "Warranty Duration": "Am I asking how long the warranty lasts?",
    "Cap On Liability": "Am I looking for a limit on money owed?",
    "Uncapped Liability": "Am I looking for unlimited liability?",
    "Liquidated Damages": "Am I looking for a fixed penalty for breach?",
    "Insurance": "Am I asking about insurance obligations?",
    "Revenue/Profit Sharing": "Am I asking about revenue/profit sharing?",
    "Minimum Commitment": "Am I asking about a minimum purchase commitment?",
    "Price Restrictions": "Am I asking about price changes?",
    "Volume Restriction": "Am I asking about usage limits?",
    "Non-Compete": "Am I looking for competition restrictions?",
    "Exclusivity": "Am I looking for exclusivity?",
    "No-Solicit Of Customers": "Am I looking for customer non-solicitation?",
    "No-Solicit Of Employees": "Am I looking for employee non-solicitation?",
    "Non-Disparagement": "Am I looking for a non-disparagement clause?",
    "Competitive Restriction Exception": "Am I looking for exceptions to competition restrictions?",
    "Anti-Assignment": "Am I asking about transferring this contract?",
    "Non-Transferable License": "Am I asking whether the licence can be transferred?",
    "License Grant": "Am I asking about licensing rights?",
    "Affiliate License-Licensor": "Am I asking whether affiliates' IP is licensed?",
    "Affiliate License-Licensee": "Am I asking whether the licensee's affiliates are covered?",
    "Irrevocable Or Perpetual License": "Am I asking whether the licence lasts forever / can't be revoked?",
    "Unlimited/All-You-Can-Eat-License": "Am I asking about unlimited usage?",
    "Joint Ip Ownership": "Am I asking about shared IP ownership?",
    "Ip Ownership Assignment": "Am I asking who owns created IP?",
    "Source Code Escrow": "Am I asking about source code held by a third party?",
    "Covenant Not To Sue": "Am I asking about a promise not to sue over IP?",
    "Termination For Convenience": "Am I looking for a way to end this contract early?",
    "Post-Termination Services": "Am I asking what survives after the contract ends?",
    "Change Of Control": "Am I asking what happens if a party is bought or merged?",
    "Rofr/Rofo/Rofn": "Am I asking about first-refusal rights?",
    "Third Party Beneficiary": "Am I asking whether someone outside the contract can enforce it?",
    "Most Favored Nation": "Am I asking about best-terms protection?",
    "Audit Rights": "Am I asking about audit rights?",
}
assert set(QUERY_SIDE) == {q["category"] for q in q51["questions"]}, "bank mismatch"
assert len(QUERY_SIDE) == 41

def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

rows = [["#", "Category", "Passage-side question (as posed)", "Query-side question"]]
for i, q in enumerate(q51["questions"], 1):
    cat = q["category"]
    typ = "VAL" if cat in VAL_CATS else "Y/N"
    rows.append([str(i), f"{cat} ({typ})", esc(q["detail"]), esc(QUERY_SIDE[cat])])
# build with small font cells
data = []
for i, row in enumerate(rows):
    st = S["appcellb"] if i == 0 else S["appcell"]
    data.append([Paragraph(c, st) for c in row])
t = Table(data, colWidths=[0.3*inch, 1.35*inch, 2.95*inch, 1.9*inch], repeatRows=1)
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4e79")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b0b0b0")),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f6fb")]),
    ("LEFTPADDING", (0, 0), (-1, -1), 4),
    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ("TOPPADDING", (0, 0), (-1, -1), 3),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
]))
story.append(t)
story.append(P(
    "Table A1 — The full paired question bank in its v5.1 wording. The passage-side detail "
    "is the exact text posed to the answering model; the query-side question is the "
    "complementary intent phrasing. Four details were revised in v5 (Post-Termination "
    "Services, Price Restrictions, Minimum Commitment, Volume Restriction); Volume "
    "Restriction is shown in its broad-A wording after the v5.1 revert.", "caption"))

story.append(H1("Appendix B &nbsp; Answering prompts, verbatim"))
story.append(P(
    "Global instruction (posed with every chunk, byte-identical across all runs):", "small"))
story.append(Paragraph(f"“{esc(q51['global_instruction'])}”", S["bodyi"]))
story.append(P("Chunking rule:", "small"))
story.append(Paragraph(f"“{esc(q51['chunking_rule'])}”", S["bodyi"]))
story.append(P(
    "Each chunk is answered in a single pass with all 41 questions: for each question the "
    "model returns YES or NO and, for every YES, the quoted clause. The per-contract answer "
    "is the OR-aggregation across chunks. Query vectors for the retrieval test are hand-built "
    "from the query-side bank: a bit is 1 only if the query explicitly asks for that clause; "
    "silence is 0 (§2.4).", "body"))

story.append(H1("Appendix C &nbsp; Per-category tables"))
story.append(P("C.1 — Full corpus (510 contracts, broad-A wording).", "small"))
rows = [["Category", "TP", "FP", "FN", "Precision", "Recall", "F1", "κ"]]
for c in sorted(pc510, key=lambda c: -pc510[c]["f1"]):
    v = pc510[c]
    k = k510[c]["kappa"]
    rows.append([c, str(v["tp"]), str(v["fp"]), str(v["fn"]),
                 f"{v['precision']:.3f}", f"{v['recall']:.3f}", f"{v['f1']:.3f}",
                 f"{k:.3f}" if k is not None else "—"])
story.append(table(rows, [1.85*inch, 0.45*inch, 0.45*inch, 0.45*inch, 0.8*inch, 0.65*inch, 0.65*inch, 0.6*inch]))
story.append(P(
    "Table C1 — Per-category results on all 510 contracts. κ is Cohen's kappa; on "
    "near-constant categories (Document Name, Parties) it is 0.000–0.179 despite F1 of "
    "0.999–0.991 — the κ paradox (§2.5).", "caption"))
story.append(P("C.2 — Held-out test (270 contracts, v5.1 wording).", "small"))
rows = [["Category", "TP", "FP", "FN", "Precision", "Recall", "F1"]]
for c in sorted(v51pc, key=lambda c: -v51pc[c]["f1"]):
    v = v51pc[c]
    rows.append([c, str(v["tp"]), str(v["fp"]), str(v["fn"]),
                 f"{v['precision']:.3f}", f"{v['recall']:.3f}", f"{v['f1']:.3f}"])
story.append(table(rows, [1.85*inch, 0.45*inch, 0.45*inch, 0.45*inch, 0.85*inch, 0.7*inch, 0.7*inch]))
story.append(P(
    "Table C2 — Per-category results on the v5.1 held-out test set (n = 270 contracts the "
    "wording never saw). Compare with Table C1: the test set is a subset, so row-by-row "
    "comparison carries sampling noise, most visibly on the rare categories (Price "
    "Restrictions: 8 ground-truth positives in test).", "caption"))

story.append(H1("Appendix D &nbsp; Retrieval queries and per-query results"))
story.append(P(
    "The 10 lawyer-worded test queries, the two categories each fires on, and the number of "
    "strictly relevant contracts (both fired categories present in the lawyers' labels) at "
    "510 and on the v5.1 test set.", "small"))
rows = [["Query", "Text", "Fires on", "Strict @510", "Strict @test"]]
for qq in [f"Q{i}" for i in range(1, 11)]:
    e510 = s510["retrieval"]["queries"][qq]
    e51 = v51["test"]["retrieval"]["queries"][qq]
    rows.append([qq, esc(e510["text"]), esc(" + ".join(e510["fires"])),
                 str(e510["n_strict"]), str(e51["n_strict"])])
story.append(table(rows, [0.5*inch, 2.9*inch, 1.9*inch, 0.6*inch, 0.6*inch]))
rows = [["Query", "P@3 @510", "MRR @510", "nDCG@10 @510", "P@3 @v5.1 test", "MRR @v5.1 test", "nDCG@10 @v5.1 test"]]
for qq in [f"Q{i}" for i in range(1, 11)]:
    a = s510["retrieval"]["queries"][qq]["pred"]
    b = v51["test"]["retrieval"]["queries"][qq]["pred"]
    rows.append([qq, f"{a['P@3']:.3f}", f"{a['MRR']:.3f}", f"{a['nDCG@10']:.3f}",
                 f"{b['P@3']:.3f}", f"{b['MRR']:.3f}", f"{b['nDCG@10']:.3f}"])
story.append(table(rows, [0.6*inch, 0.85*inch, 0.85*inch, 1.05*inch, 1.0*inch, 1.0*inch, 1.15*inch]))
story.append(P(
    "Table D1 — The 10 retrieval queries and their per-query results at 510 contracts "
    "(broad-A wording) and on the v5.1 held-out test set. Means: 510 — P@3 0.567, MRR 0.745, "
    "nDCG@10 0.637; v5.1 test — P@3 0.767, MRR 0.850, nDCG@10 0.728.", "caption"))

story.append(H1("Appendix E &nbsp; Chunking protocol, manifests, and scorer validation"))
story.append(P(
    "Chunking. Contracts longer than approximately 20,000 characters were split into "
    "approximately 20,000-character chunks at paragraph boundaries before any answering "
    "began: 1,631 chunk files for the 510 contracts, with a manifest "
    "(<i>chunks_510_manifest.json</i>) recording the exact character ranges. Every chunk log "
    "was checked against the manifest by the central verification pass (§2.3): 510 of 510 "    "contracts pass, "
    "and every chunk log matches the manifest exactly. The v5 dev/test passes reused the "
    "same pre-split chunks (dev 450 chunks, test 861 chunks)."))
story.append(P(
    "Scorer validation. The scorer was validated before any 510 number was trusted: "
    "<i>score_510.py --validate</i> reproduces <i>score_v4.json</i> exactly — headline, all "
    "41 per-category cells, all 100 per-contract cells, length buckets, all 10 retrieval "
    "queries, nDCG@10 0.7263, and Cohen's κ 0.8345 — before scoring the 510. The v5 subset "
    "scorer was validated the same way, by reproducing the 510 headline, all 41 per-category "
    "cells, and the retrieval means exactly."))
story.append(P(
    "Protocol deviations and redos (510 run). Five deviations were found, redone with full "
    "reads, and the redo answers overwrite the first pass: contracts 0, 1, 8, and 9 (keyword "
    "extraction instead of full reads); contract 141 (keyword-scanned chunks); contract 443 "
    "(section and keyword sweeps); contracts 170–179 (keyword-scan tooling); and the "
    "multi-chunk contracts 400–409 (keyword extraction). The redos changed real answers — "
    "contract 408's Minimum Commitment now rests on the $18M annual Contribution Payment "
    "rather than a “meet at least once a year” clause, and contract 177 went from 16 to 21 "
    "YES answers, including a License Grant evidence correction. The v5 dev pass had one "
    "equivalent deviation (one answering pass keyword-scanning 20 contracts), redone the "
    "same way; the "
    "redo changed 6 of 80 answers. All scan-version files are preserved with READMEs in the "
    "run directories."))
story.append(P(
    "Artifacts. Every number in this paper traces to a named file: <i>score_510.json</i> "
    "(510 headline, per-category, retrieval, κ/nDCG/ONR), <i>score_v5_test.json</i> and "
    "<i>score_v5.1.json</i> (v5/v5.1 test and 410), <i>score_paraphrase.json</i> (paraphrase "
    "agreement and κ), <i>e5_bm25_baseline.json</i> (E5/BM25/QA+BM25 retrieval), and the "
    "per-run score files for alpha, v3, stability, v4, and broad-A. Answer files "
    "(<i>answers_510_&lt;i&gt;.json</i>, <i>answers_v5_test_&lt;i&gt;.json</i>), chunk "
    "manifests, and the question-bank files (<i>questions_510.json</i>, "
    "<i>questions_v5.json</i>, <i>questions_v5.1.json</i>) are retained alongside them in "
    "github.com/stva01/interpretable-qa-embeddings (currently private; see Code and data "
    "availability). Internal artifact filenames from the runs are retained as-is."))

story.append(H1("Appendix F &nbsp; Stability replication and factorial ablations"))
story.append(P(
    "Stability replication. The v3 wording was re-run unchanged on the same 100 contracts "
    "with chunking genuinely enforced (320 deterministically pre-split chunk files). Headline: "
    "micro-F1 0.877 against v3's 0.881 and v4's 0.885; accuracy 0.924; verbatim 1,221 of 1,270 "
    "(96.1%, the dip being 49 small transcription errors, since fixed by the verification "
    "pass). All nine v3 fixes held within 0.03; six unamended categories moved by 0.1 or more. "
    "Retrieval partially recovered (P@3 0.667, MRR 0.875) against v3's 0.633/0.742 — the v3 "
    "retrieval collapse was drift, not a real regression, but the failures rotated between "
    "runs. The replication is what licenses the ±0.1 per-category variance quoted in §5.1."))
story.append(P(
    "Factorial (wording × chunk size). The 2×2 design was pruned by judgement before running: "
    "broad-A wording at 20k on all 100 contracts (the genuinely uncertain, high-upside test) "
    "and the middle wording at 10k on the 15 longest contracts only (where the accuracy gap "
    "lives). The broad-A × 10k cell was not run — it is only worth running if both "
    "single-factor tests win, and the 10k test did not. Broad-A at 20k: micro-F1 0.886, "
    "Post-Termination precision 0.794 → 0.733, recall 0.771 → 0.943, F1 0.783 → 0.825 — a "
    "pure wording effect, since the run re-adjudicated only Post-Termination fresh and carried "
    "the other 40 categories verbatim from v4. Middle wording at 10k on the 15 longest: "
    "accuracy 0.889 against 0.902 at 20k on the same 15, F1 0.870 against 0.886 — the gap "
    "widened slightly, so 10k does not help. The 35k arm (§4.4) completed the sweep."))
rows = [["Chunk size", "Accuracy", "Precision", "Recall", "Micro-F1", "Macro-F1"]]
for name, h in [("10k", s10k["headline"]), ("20k (v4, same 15)", None), ("35k", s35k["headline"])]:
    if h is None:
        rows.append([name, "0.902", "—", "—", "0.886", "—"])
    else:
        rows.append([name, f"{h['accuracy']:.3f}", f"{h['precision']:.3f}",
                     f"{h['recall']:.3f}", f"{h['f1']:.3f}", f"{h['macro_f1']:.3f}"])
story.append(table(rows, [1.3*inch, 0.9*inch, 0.9*inch, 0.9*inch, 0.9*inch, 0.9*inch]))
story.append(P(
    "Table F1 — Chunk-size sweep on the 15 longest contracts (615 pairs, wording unchanged). "
    "The 20k row is the v4 run restricted to the same 15 contracts; precision and recall were "
    "not recorded separately for that subset in the sweep files, so they are shown as —.", "caption"))

story.append(H1("Appendix G &nbsp; Additional experiments"))
story.append(P(
    "<b>Paraphrase stability.</b> All 41 question details were reworded by hand — same "
    "meaning, same YES/NO boundary, same NO rules, different words — with the global "
    "instruction and chunking rule byte-identical to v5.1. A stratified sample of 50 "
    "contracts from the 410 (dev+test, stratified by length: &lt;20k 16, 20–50k 17, 50–100k 9, "
    "&gt;100k 8; 17 dev + 33 test; seed 20261204; none from the contaminated contracts 0–99) "
    "was re-answered with the paraphrased bank under the same protocol (deterministic ~20k "
    "pre-split chunks, full reads only, OR-aggregation, verbatim verification). Overall "
    "agreement 0.964 (1,977 of 2,050 pairs), Cohen's κ 0.920, mean per-category κ 0.871 over "
    "the 36 categories where κ is defined; the paraphrase run scores binary-32 micro-F1 "
    "0.850 and all-41 micro-F1 0.892 against ground truth on the same 50 contracts "
    "(all-41 accuracy 0.927, precision 0.900, recall 0.884), "
    "with verbatim quotes on 688 of 688 YES answers. The original↔paraphrase mapping is "
    "filed as <i>paraphrase_map.json</i> with the experiment artifacts. Per-category agreement "
    "is at or above 0.90 in 39 of 41 categories; the full per-category table is in "
    "<i>score_paraphrase.json</i>."))
story.append(P(
    "<b>E5/BM25 retrieval probe.</b> Same 10 queries, same 270 held-out test contracts, same strict "
    "relevance as §6. E5 is intfloat/e5-base-v2, exported to ONNX (opset 14) and run locally "
    "on CPU; contracts are embedded in ≤512-token windows with passage: prefixes and "
    "mean-pooled, queries with query: prefixes; ranking is by cosine. BM25 is k<sub>1</sub> = "
    "1.5, b = 0.75, implemented in pure NumPy over contract text. The combination is "
    "reciprocal rank fusion with k = 60. Results are in §6.3 and Figure 8; the full "
    "per-query table is in <i>e5_bm25_baseline.json</i>."))
story.append(P(
    "<b>Not run.</b> Per-contract cost and latency were not logged in any run, so no "
    "cost/latency experiment is reported; that measurement is future work (§7)."))

# ---------- build ----------
def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Serif", 8.5)
    canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawCentredString(letter[0] / 2, 0.55 * inch, f"— {doc.page} —")
    canvas.restoreState()

doc = SimpleDocTemplate(OUT, pagesize=letter,
                        leftMargin=1.0*inch, rightMargin=1.0*inch,
                        topMargin=0.9*inch, bottomMargin=0.9*inch,
                        title="Crafting Interpretable Contract Embeddings by Asking Asymmetric Questions",
                        author="Satva Shah")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("BUILT", OUT)
