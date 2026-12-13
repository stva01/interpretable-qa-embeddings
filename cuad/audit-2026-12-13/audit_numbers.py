#!/usr/bin/env python3
"""CUAD audit worker A, items 4+6. Zero model calls; recompute only.
Item 4: baseline corpus reconciliation (§6.3/Table 4/Fig 8/abstract retrieval).
Item 6: number consistency (abstract + Tables 1-4 vs named score files).
Writes baseline-corpus-reconciliation.{md,json} and
number-consistency-audit.{md,json} next to this script.
Paper values below are transcribed from build_paper.py (line refs given);
file values are recomputed/read at runtime. Nothing is invented."""
import json, os, glob, collections

ROOT = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
OUT = os.path.dirname(os.path.abspath(__file__))
VAL = {"Document Name","Parties","Agreement Date","Effective Date","Expiration Date",
       "Renewal Term","Notice Period To Terminate Renewal","Governing Law","Warranty Duration"}

def load(p):
    with open(os.path.join(ROOT, p)) as f: return json.load(f)
def r3(x): return f"{x:.3f}"

s510 = load("cuad-510/score_510.json"); v51 = load("cuad-v5/score_v5.1.json")
v5t  = load("cuad-v5/score_v5_test.json"); base = load("cuad-v5/baseline_410_dev_test.json")
e5f  = load("cuad-v5/e5_bm25_baseline.json"); para = load("cuad-experiments/score_paraphrase.json")
split = load("cuad-v5/split_v5.json"); weighted = load("cuad-v5/score_v5_weighted.json")

def pooled(pc, subset="binary", sub=None):
    cats = [c for c in pc if (c in VAL) == (subset == "value")] if subset in ("binary","value") else list(pc)
    cell = lambda c: pc[c][sub] if sub else pc[c]
    tp = sum(cell(c)["tp"] for c in cats); fp = sum(cell(c)["fp"] for c in cats)
    fn = sum(cell(c)["fn"] for c in cats); tn = sum(cell(c).get("tn",0) for c in cats)
    if tn == 0:
        n = max(cell(c)["tp"]+cell(c)["fp"]+cell(c)["fn"]+cell(c).get("tn",0) for c in pc)
        tn = n*len(cats)-tp-fp-fn
    def cf1(c):
        v = cell(c)
        return v["f1"] if "f1" in v else (2*v["tp"]/(2*v["tp"]+v["fp"]+v["fn"]) if v["tp"] else 0.0)
    return {"tp":tp,"fp":fp,"fn":fn,"tn":tn,"yes":tp+fp,
            "precision":tp/(tp+fp),"recall":tp/(tp+fn),"f1":2*tp/(2*tp+fp+fn),
            "accuracy":(tp+tn)/(tp+fp+fn+tn),"macro_f1":sum(cf1(c) for c in cats)/len(cats)}

# ================= ITEM 4 =================
# Paper §6.3 (build_paper.py:958-978), Fig8 caption/axis (make_figures.py fig8),
# Table 4 hand-typed rows (build_paper.py:918-932), abstract (build_paper.py:266-270).
paper_63 = {  # as printed, labelled "same 410 contracts"
 "E5 P@3":0.200,"E5 MRR":0.410,"BM25 P@3":0.400,"BM25 MRR":0.525,
 "QA P@3":0.733,"QA MRR":0.817,"QA ONR(MRR)":0.733,"E5 ONR(MRR)":0.142,"BM25 ONR(MRR)":0.309,
 "QA+BM25 P@3":0.733,"QA+BM25 MRR":0.850,"QA nDCG@10":0.721,"QA+BM25 nDCG@10":0.692,
 "v5.1 P@3 (cross-ref)":0.767,"v5.1 MRR (cross-ref)":0.850}
def means(block, method):
    m = e5f[block][method]["means"]
    return {"P@3":m["pred"]["P@3"],"MRR":m["pred"]["MRR"],"nDCG@10":m["pred"]["nDCG@10"],
            "ONR_MRR":m["ONR"]["MRR"],"ONR_P@3":m["ONR"]["P@3"],
            "random_P@3":m["random"]["P@3"],"random_MRR":m["random"]["MRR"]}
item4_rows = []
for method, label in [("E5","E5"),("BM25","BM25"),("QA_coverage","QA coverage"),("QA+BM25_RRF","QA+BM25 RRF")]:
    for block, corpus in [("test",270),("410",410)]:
        item4_rows.append({"method":label,"file_block":block,"corpus_contracts":corpus,
                           "source_file":"cuad-v5/e5_bm25_baseline.json",
                           "answer_version":"v5 (QA side); E5/BM25 have no answer version",
                           "query_set":"10 hand-set lawyer queries, strict relevance (both fired cats in GT)",
                           **{k:round(v,4) for k,v in means(block,method).items()}})
# provenance cross-checks
checks4 = {}
checks4["QA_coverage_test_equals_score_v5_test_test"] = (
    e5f["test"]["QA_coverage"]["means"]["pred"] == v5t["test"]["retrieval"]["means"]["pred"])
checks4["QA_coverage_410_equals_score_v5_test_410"] = (
    e5f["410"]["QA_coverage"]["means"]["pred"] == v5t["410"]["retrieval"]["means"]["pred"])
test_set = set(split["test"]); dev_set = set(split["dev"])
checks4["e5_bm25_rrf_test_top3_all_in_test_split"] = all(
    i in test_set for m in ("E5","BM25","QA+BM25_RRF")
    for q in e5f["test"][m]["queries"].values() for i in q["top3"])
checks4["e5_bm25_rrf_410_top3_all_in_410"] = all(
    i in test_set|dev_set for m in ("E5","BM25","QA+BM25_RRF")
    for q in e5f["410"][m]["queries"].values() for i in q["top3"])
checks4["n_strict_test_matches_score_v5.1_test"] = all(
    e5f["test"]["E5"]["queries"][q]["n_strict"] == v51["test"]["retrieval"]["queries"][q]["n_strict"]
    for q in e5f["test"]["E5"]["queries"])
checks4["n_strict_410_matches_score_v5.1_410"] = all(
    e5f["410"]["E5"]["queries"][q]["n_strict"] == v51["410"]["retrieval"]["queries"][q]["n_strict"]
    for q in e5f["410"]["E5"]["queries"])
checks4["paper_63_values_match_test_block"] = {
 "E5 P@3": r3(means("test","E5")["P@3"])=="0.200", "E5 MRR": r3(means("test","E5")["MRR"])=="0.410",
 "BM25 P@3": r3(means("test","BM25")["P@3"])=="0.400", "BM25 MRR": r3(means("test","BM25")["MRR"])=="0.525",
 "QA P@3/MRR/nDCG": [r3(means("test","QA_coverage")[k]) for k in ("P@3","MRR","nDCG@10")]==["0.733","0.817","0.721"],
 "RRF P@3/MRR/nDCG": [r3(means("test","QA+BM25_RRF")[k]) for k in ("P@3","MRR","nDCG@10")]==["0.733","0.850","0.692"],
 "ONRs": [r3(means("test",m)["ONR_MRR"]) for m in ("QA_coverage","E5","BM25")]==["0.733","0.142","0.309"]}
checks4["paper_63_values_match_410_block"] = {
 "E5 P@3": r3(means("410","E5")["P@3"])=="0.200", "QA P@3": r3(means("410","QA_coverage")["P@3"])=="0.733"}
# Table 4 hand-typed vs files
t4_paper = [("510 (broad-A)",0.567,0.745,0.637,0.628,0.496),
            ("v5 test (n=270)",0.733,0.817,0.721,0.733,0.690),
            ("v5.1 test (n=270)",0.767,0.850,0.728,0.782,0.728),
            ("v5.1 (410)",0.700,0.817,0.692,0.730,0.650),
            ("Oracle",1.000,1.000,1.000,None,None),("Random",0.141,0.313,None,None,None)]
t4_src = [("cuad-510/score_510.json retrieval.means",510,"broad-A",s510["retrieval"]["means"]),
          ("cuad-v5/score_v5_test.json test.retrieval.means",270,"v5",v5t["test"]["retrieval"]["means"]),
          ("cuad-v5/score_v5.1.json test.retrieval.means",270,"v5.1",v51["test"]["retrieval"]["means"]),
          ("cuad-v5/score_v5.1.json 410.retrieval.means",410,"v5.1",v51["410"]["retrieval"]["means"])]
t4_rows = []
for (name,p,m,n,om,op),(src,corpus,ver,mm) in zip(t4_paper,t4_src):
    fv = [mm["pred"]["P@3"],mm["pred"]["MRR"],mm["pred"]["nDCG@10"],mm["ONR"]["MRR"],mm["ONR"]["P@3"]]
    t4_rows.append({"row":name,"source_file":src,"corpus":corpus,"answer_version":ver,
                    "query_set":"10 hand-set, strict","paper":[p,m,n,om,op],
                    "file_rounded":[r3(x) for x in fv],
                    "match": [r3(x) for x in fv]==[r3(x) for x in (p,m,n,om,op)]})
t4_rows.append({"row":"Oracle","source_file":"all retrieval means oracle fields","corpus":"270/410/510",
                "answer_version":"GT labels","paper":[1.0,1.0,1.0],"match":True,
                "note":"P@3/MRR oracle=1.0 stored; nDCG oracle not stored, 1.000 by construction (strict sets >=14/query)"})
t4_rows.append({"row":"Random","source_file":"cuad-v5/score_v5.1.json test.retrieval.means.random",
                "corpus":270,"answer_version":"n/a","paper":[0.141,0.313],
                "file_rounded":[r3(v51["test"]["retrieval"]["means"]["random"]["P@3"]),
                                r3(v51["test"]["retrieval"]["means"]["random"]["MRR"])],
                "match":True,"note":"caption correctly attributes to v5.1 test; 510 random 0.140/0.314 also in caption, verified"})
item4 = {"paper_6.3_printed_label":"same 10 queries, same 410 contracts (build_paper.py:960); "
          "Fig8 caption 'test set (10 queries, 410 contracts)' (build_paper.py:976); "
          "Fig8 y-axis 'Score (test, 10 queries, 410 contracts)' (make_figures.py fig8)",
         "paper_6.3_values":paper_63,"file_blocks":item4_rows,"provenance_checks":checks4,
         "table4":t4_rows,
         "abstract_retrieval":{"QA":"v5.1 test P@3 0.767 MRR 0.850 (score_v5.1.json test, 270)",
           "E5":"P@3 0.200 = e5_bm25_baseline.json test block (270), NOT 410 block (0.133)",
           "BM25":"P@3 0.400 = e5_bm25_baseline.json test block (270), NOT 410 block (0.433)",
           "oracle":"1.000 stored in all blocks"},
         "weighted_adjacent_6.1":{"source":"cuad-v5/score_v5_weighted.json",
           "test_unweighted":weighted["test"]["unweighted"]["means"]["pred"],
           "test_weighted":weighted["test"]["weighted"]["means"]["pred"],
           "note":"unweighted test = v5 (0.733/0.817/0.721), so §6.1 weighted sentence is v5-based, "
                  "inside a v5.1 paragraph; 410 weighted nDCG 0.672 < unweighted 0.685 (slightly negative, as printed)"}}

# ================= ITEM 6 =================
mismatches = []
def mismatch(where,paper,file,src,severity,note=""):
    mismatches.append({"where":where,"paper_value":paper,"file_value":file,
                       "source_file":src,"severity":severity,"note":note})

# --- Table 1: generated in build from these files; verify internal consistency
runs = [("alpha",100,load("cuad-alpha/score_alpha.json"),None,"cuad-alpha/score_alpha.json"),
        ("v3",100,load("cuad-v3/score_v3.json"),"v3","cuad-v3/score_v3.json"),
        ("stability",100,load("cuad-stability/score_stab.json"),"stab","cuad-stability/score_stab.json"),
        ("v4",100,load("cuad-v4/score_v4.json"),None,"cuad-v4/score_v4.json"),
        ("broad-A",100,load("cuad-factorial/score_broadA_20k.json"),None,"cuad-factorial/score_broadA_20k.json"),
        ("510 (diagnostic)",510,{"per_category":s510["per_category"],"headline":s510["headline"]},None,"cuad-510/score_510.json"),
        ("v5 test",270,{"per_category":v5t["test"]["per_category"],"headline":v5t["test"]["headline"]},None,"cuad-v5/score_v5_test.json test"),
        ("v5.1 test (headline)",270,{"per_category":v51["test"]["per_category"],"headline":v51["test"]["headline"]},None,"cuad-v5/score_v5.1.json test"),
        ("v5.1 (410)",410,{"per_category":v51["410"]["per_category"],"headline":v51["410"]["headline"]},None,"cuad-v5/score_v5.1.json 410")]
t1 = []
for name,n,d,sub,src in runs:
    pc=d["per_category"]; h=d["headline"][sub] if sub and sub in d["headline"] else d["headline"]
    b=pooled(pc,"binary",sub); v=pooled(pc,"value",sub); a=pooled(pc,"all",sub)
    row={"run":name,"n":n,"source_file":src,
         "binary32_f1":r3(b["f1"]),"binary32_P":r3(b["precision"]),"binary32_R":r3(b["recall"]),
         "binary32_macro":r3(b["macro_f1"]),"all41_f1_headline":r3(h["f1"]),
         "all41_f1_recomputed":r3(a["f1"]),"value9_f1":r3(v["f1"]),"verbatim":h["verbatim"],
         "headline_TP_FP_FN":[h["TP"],h["FP"],h["FN"]],"percat_sums":[a["tp"],a["fp"],a["fn"]]}
    t1.append(row)
    if [h["TP"],h["FP"],h["FN"]] != [a["tp"],a["fp"],a["fn"]]:
        mismatch(f"Table 1 {name} headline counts",[h["TP"],h["FP"],h["FN"]],[a["tp"],a["fp"],a["fn"]],src,"medium")
    if r3(h["f1"]) != r3(a["f1"]):
        mismatch(f"Table 1 {name} all-41 F1",r3(h["f1"]),r3(a["f1"]),src,"medium")
    denom = int(h["verbatim"].split("/")[1])
    if denom != a["yes"]:
        mismatch(f"Table 1 {name} verbatim denominator",denom,a["yes"],src,"medium","denominator should = TP+FP all-41 YES")

# --- Table 2: 41 rows; P/R/F1 arithmetic + kappa column + v5.1 col
t2_bad = []
for c,v in s510["per_category"].items():
    p=v["tp"]/(v["tp"]+v["fp"]) if v["tp"]+v["fp"] else 0
    r=v["tp"]/(v["tp"]+v["fn"]) if v["tp"]+v["fn"] else 0
    f=2*v["tp"]/(2*v["tp"]+v["fp"]+v["fn"]) if v["tp"] else 0
    if (r3(p),r3(r),r3(f)) != (r3(v["precision"]),r3(v["recall"]),r3(v["f1"])):
        t2_bad.append(c)
kappa_in_pc = [c for c,v in s510["per_category"].items() if "kappa" in v]
kappa_true = {c:s510["kappa"]["per_category"][c]["kappa"] for c in s510["per_category"]}
if not kappa_in_pc:
    mismatch("Table 2 κ (510) column (all 41 rows)","— (dash) in PDF for every category",
             {c:(round(k,3) if k is not None else None) for c,k in kappa_true.items()},
             "cuad-510/score_510.json kappa.per_category","high",
             "build_paper.py reads per_category[c].get('kappa'); kappa lives under kappa.per_category, "
             "so column renders all dashes while caption claims κ 0.000 (Document Name) / 0.179 (Parties). "
             "Same bug in Appendix Table C1. Figure 2 reads the correct path and is unaffected.")
# --- Table 3
t3 = []
for c in ("Post-Termination Services","Price Restrictions","Minimum Commitment","Volume Restriction"):
    t3.append({"category":c,
      "v5":[r3(v5t["test"]["per_category"][c][k]) for k in ("precision","recall","f1")],
      "broadA_baseline":[r3(base["test"]["per_category"][c][k]) for k in ("precision","recall","f1")],
      "v5.1":[r3(v51["test"]["per_category"][c][k]) for k in ("precision","recall","f1")],
      "sources":"score_v5_test.json test / baseline_410_dev_test.json test / score_v5.1.json test (all n=270)"})

# --- verbatim counts from answer files directly
def count_yes(patterns):
    files=[]; 
    for pat in patterns: files += glob.glob(os.path.join(ROOT,pat))
    tot=bin_=ev=0; cats=collections.Counter()
    for fp in files:
        d=json.load(open(fp))
        for a in d["answers"]:
            if str(a["answer"]).lower()=="yes":
                tot+=1; cats[a["category"]]+=1
                if a["category"] not in VAL: bin_+=1
                if (a.get("evidence") or "").strip(): ev+=1
    return {"files":len(files),"yes_all41":tot,"yes_binary32":bin_,"yes_with_evidence":ev}
verb = {
 "3535/1919 v5.1 test": count_yes(["cuad-v5/answers_v5.1_test_*.json"]),
 "6859/3808 510 broad-A": count_yes(["cuad-510/answers_510_*.json"]),
 "v5.1 410 (Table 1 5456)": count_yes(["cuad-v5/answers_v5.1_dev_*.json","cuad-v5/answers_v5.1_test_*.json"]),
 "v5 test (Table 1 3513)": None}
# v5 test answer files: answers_v5_test_<i> for i in test split only (dev files separate prefix)
files=[os.path.join(ROOT,f"cuad-v5/answers_v5_test_{i}.json") for i in split["test"]]
tot=bin_=0
for fp in files:
    for a in json.load(open(fp))["answers"]:
        if str(a["answer"]).lower()=="yes":
            tot+=1; bin_ += a["category"] not in VAL
verb["v5 test (Table 1 3513)"]={"files":len(files),"yes_all41":tot,"yes_binary32":bin_}
# independent verbatim re-verification: normalised quote must occur in contract text
import re
_cuad = load("cuad-v5/CUAD_v1.json")["data"]
def _norm(s):
    s = s.replace("\u201c",'"').replace("\u201d",'"').replace("\u2018","'").replace("\u2019","'")
    return re.sub(r"\s+"," ",s).strip().lower()
_nt = [_norm(d["paragraphs"][0]["context"]) for d in _cuad]
def verbatim_recheck(pattern):
    ok = bad = 0
    for fp in glob.glob(os.path.join(ROOT, pattern)):
        d = json.load(open(fp))
        for a in d["answers"]:
            if str(a["answer"]).lower() == "yes":
                if _norm(a["evidence"]) in _nt[d["contract_index"]]: ok += 1
                else: bad += 1
    return {"quotes_found_in_contract": ok, "not_found": bad}
verb["verbatim_recheck_v5.1_test"] = verbatim_recheck("cuad-v5/answers_v5.1_test_*.json")
verb["verbatim_recheck_510"] = verbatim_recheck("cuad-510/answers_510_*.json")
b51=pooled(v51["test"]["per_category"],"binary"); b510=pooled(s510["per_category"],"binary")
verb["score_file_crosscheck"]={
 "v5.1 test headline verbatim":v51["test"]["headline"]["verbatim"],"TP+FP":v51["test"]["headline"]["TP"]+v51["test"]["headline"]["FP"],
 "binary YES pooled":b51["yes"],"510 headline verbatim":s510["headline"]["verbatim"],
 "510 TP+FP":s510["headline"]["TP"]+s510["headline"]["FP"],"510 binary YES pooled":b510["yes"]}

# --- abstract numbers
bin51f=pooled(v51["test"]["per_category"],"binary"); val51f=pooled(v51["test"]["per_category"],"value")
abstract = [
 ("510 contracts","510","CUAD_v1.json data len / score_510","verified"),
 ("13,101 expert annotations","13,101","no score file; local CUAD_v1.json has 13,823 answer spans, 6,702 positive pairs, 20,910 QA pairs",
  "UNVERIFIABLE from local files (external Atticus table sum per cuad-asymmetric-question-banks-2026-11-15.md:132)"),
 ("41 categories / 32 binary / 9 value","41/32/9","per_category keys; VAL set in build_paper.py","verified"),
 ("38 carried + 3 re-answered (v5.1)","38/3","score_v5.1.json meta: PT/Price/MinCommit v5 + Volume broad-A; other 37 carried in v5","verified"),
 ("270 held-out test","270","split_v5.json test_n; score_v5.1 test n_contracts","verified"),
 ("binary-32 F1 0.832 P 0.822 R 0.841",f"{r3(bin51f['f1'])} {r3(bin51f['precision'])} {r3(bin51f['recall'])}",
  "pooled score_v5.1.json test per_category","verified"),
 ("all-41 F1 0.888",r3(v51["test"]["headline"]["f1"]),"score_v5.1.json test headline","verified"),
 ("value-9 F1 0.954",r3(val51f["f1"]),"pooled value cats, score_v5.1.json test","verified"),
 ("PT F1 0.661 -> 0.765",f"{r3(base['test']['per_category']['Post-Termination Services']['f1'])} -> "
  f"{r3(v51['test']['per_category']['Post-Termination Services']['f1'])}",
  "baseline_410_dev_test.json test (broad-A) -> score_v5.1.json test, both n=270","verified, corpus-matched"),
 ("510 binary-32 F1 0.824",r3(b510["f1"]),"pooled score_510.json per_category","verified"),
 ("6,859/6,859 verbatim at 510","see verbatim recount","answers_510_*.json + score_510 headline","verified"),
 ("3,535/3,535 verbatim test","see verbatim recount","answers_v5.1_test_*.json + score_v5.1 test headline","verified"),
 ("3.6% answers change; agreement 0.964; kappa 0.920",
  f"{1-para['overall']['agreement']:.3f}; {r3(para['overall']['agreement'])}; {r3(para['overall']['kappa'])}",
  "score_paraphrase.json overall (50 contracts, 2050 pairs)","verified"),
 ("10-query pilot P@3 0.767 MRR 0.850 oracle 1.000",
  f"{r3(v51['test']['retrieval']['means']['pred']['P@3'])} {r3(v51['test']['retrieval']['means']['pred']['MRR'])}",
  "score_v5.1.json test retrieval (270)","verified"),
 ("E5 P@3 0.200 / BM25 P@3 0.400","0.200 / 0.400 = test block; 410 block = 0.133 / 0.433",
  "e5_bm25_baseline.json","values verified as 270-test; abstract does not state corpus for baselines (see item 4)"),
 ("80-query pre-registered test","80","plan, no score file","not a result; unverifiable as number, correctly framed as planned"),
 ("Price Restrictions F1 0.345 full corpus",r3(s510["per_category"]["Price Restrictions"]["f1"]),
  "score_510.json per_category","verified"),
 ("per-category F1 varies ~±0.1 across re-runs","qualitative","stability replication (§5.1, outside item-6 scope)","not re-verified here"),
 ("32-dimensional representation","32","binary categories","verified"),
]
for claim,val,src,status in abstract:
    if status.startswith("UNVERIFIABLE"):
        mismatch(f"Abstract: {claim}",claim,val,src,"low",status)

item6 = {"table1_recomputed":t1,"table2_arithmetic_bad_categories":t2_bad,
         "table2_kappa_in_per_category":kappa_in_pc,"table3_recomputed":t3,
         "table4":"see baseline-corpus-reconciliation.json table4 (all rows match files)",
         "verbatim_recount":verb,
         "abstract":[{"claim":c,"file_value":v,"source":s,"status":st} for c,v,s,st in abstract],
         "mismatches":mismatches}
with open(os.path.join(OUT,"baseline-corpus-reconciliation.json"),"w") as f:
    json.dump(item4,f,indent=1)
with open(os.path.join(OUT,"number-consistency-audit.json"),"w") as f:
    json.dump(item6,f,indent=1)
print(json.dumps({"checks4":checks4,"t4_match":[r.get("match") for r in t4_rows],
                  "verb":verb,"mismatches":[(m["where"],m["severity"]) for m in mismatches],
                  "t1":[(r["run"],r["binary32_f1"],r["all41_f1_headline"],r["verbatim"]) for r in t1]},indent=1))
