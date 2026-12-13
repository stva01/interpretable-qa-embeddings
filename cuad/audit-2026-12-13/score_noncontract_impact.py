#!/usr/bin/env python3
"""Zero model calls. Non-contract exclusion impact + verbatim-quote audit.
GT: cuad-v5/CUAD_v1.json, GT YES iff not is_impossible and >=1 non-empty span.
Binary-32 = 41 minus 9 value/metadata cats (worker_brief_510.md list).
"""
import json, pathlib, re, unicodedata
ROOT = pathlib.Path.home()/"workspace/goals/niche-q2-q3-paper-hunt/files"
OUT = ROOT/"cuad-audit-2026-12-13"
VALUE9 = ["Document Name","Parties","Agreement Date","Effective Date","Expiration Date",
          "Renewal Term","Notice Period To Terminate Renewal","Governing Law","Warranty Duration"]
# source list: cuad-v3/score_v3.json contracts_only_89.excluded_non_contract
NONCONTRACT = {7:"Amendment and Termination of JV Agreement (amendment)",
13:"SAMPLE Non-Disclosure and Non-Competition Agreement (sample/template form)",
58:"Second Amendment to Services Agreement (amendment)",
59:"Amendment No. 1 to Global Maintenance Agreement (amendment)",
60:"Pelican Delivers Development Agreement 1 (SOW excerpt)",
64:"Endorsement Agreement Addendum I (addendum)",
66:"Joint Filing Statement / Schedule 13G (SEC filing, not a contract)",
87:"Pelican Delivers Development Agreement 2 (SOW excerpt)",
88:"Amendment to Distributor Agreement (tail fragment)",
89:"First Amendment to Distributor Agreement (amendment)",
90:"Amendment No. 2 to Manufacturing and Supply Agreement (amendment)"}

cuad = json.load(open(ROOT/"cuad-v5/CUAD_v1.json"))["data"]
gt, ctx, titles = {}, {}, {}
cats41 = None
for i, doc in enumerate(cuad):
    titles[i] = doc["title"]
    para = doc["paragraphs"][0]
    ctx[i] = para["context"]
    g = {}
    for qa in para["qas"]:
        cat = qa["id"].rsplit("__", 1)[-1]
        g[cat] = (not qa["is_impossible"]) and any(a["text"].strip() for a in qa["answers"])
    gt[i] = g
    if cats41 is None: cats41 = list(g.keys())
binary32 = [c for c in cats41 if c not in VALUE9]
assert len(cats41) == 41 and len(binary32) == 32, (len(cats41), len(binary32))

def load_answers(pattern_dir, fmt, idxs):
    ans = {}
    for i in idxs:
        p = ROOT/pattern_dir/fmt.format(i=i)
        if not p.exists(): continue
        d = json.load(open(p))
        ans[i] = {a["category"]: (str(a["answer"]).lower() == "yes", a.get("evidence","") or "")
                  for a in d["answers"]}
    return ans

def metrics(ans, idxs, cats):
    tp=fp=fn=tn=0; per={}
    for c in cats: per[c]=[0,0,0,0]
    for i in idxs:
        if i not in ans: continue
        for c in cats:
            pred = ans[i].get(c,(False,""))[0]; gold = gt[i][c]
            k = 0 if (pred and gold) else 1 if pred else 2 if gold else 3
            per[c][k]+=1
    for c in cats:
        tp+=per[c][0]; fp+=per[c][1]; fn+=per[c][2]; tn+=per[c][3]
    P = tp/(tp+fp) if tp+fp else 0; R = tp/(tp+fn) if tp+fn else 0
    F1 = 2*P*R/(P+R) if P+R else 0
    macro_vals=[]
    for c in cats:
        a,b,d_,_=per[c]
        if a+b+d_>0:
            p=a/(a+b) if a+b else 0; r=a/(a+d_) if a+d_ else 0
            macro_vals.append(2*p*r/(p+r) if p+r else 0)
    return {"n_contracts":len([i for i in idxs if i in ans]),"tp":tp,"fp":fp,"fn":fn,"tn":tn,
            "precision":round(P,4),"recall":round(R,4),"f1_micro":round(F1,4),
            "accuracy":round((tp+tn)/(tp+fp+fn+tn),4) if tp+fp+fn+tn else None,
            "macro_f1":round(sum(macro_vals)/len(macro_vals),4) if macro_vals else None}

RUNS = {
 "alpha_v2_first100": ("cuad-alpha","answers_alpha_{i}.json",range(100)),
 "v3_first100": ("cuad-v3","answers_v3_{i}.json",range(100)),
 "stability_first100": ("cuad-stability","answers_stab_{i}.json",range(100)),
 "v4_first100": ("cuad-v4","answers_v4_{i}.json",range(100)),
 "510_first100_subset": ("cuad-510","answers_510_{i}.json",range(100)),
 "510_full": ("cuad-510","answers_510_{i}.json",range(510)),
}
result = {"noncontract_11":{str(k):{"label_in_score_v3":v,"cuad_title":titles[k]} for k,v in NONCONTRACT.items()},
          "value9_excluded_from_binary32":VALUE9,"binary32_categories":binary32,"runs":{}}
for name,(d,fmt,idxs) in RUNS.items():
    idxs=list(idxs); ans=load_answers(d,fmt,idxs)
    excl=[i for i in idxs if i not in NONCONTRACT]
    entry={}
    for label,cats in [("all41",cats41),("binary32",binary32)]:
        full=metrics(ans,idxs,cats); ex=metrics(ans,excl,cats)
        entry[label]={"including_11":full,"excluding_11":ex,
                      "delta_f1_excl_minus_incl":round(ex["f1_micro"]-full["f1_micro"],4),
                      "delta_macro_f1":round(ex["macro_f1"]-full["macro_f1"],4)}
    result["runs"][name]=entry
    print(name, {k:(v["including_11"]["f1_micro"],v["excluding_11"]["f1_micro"],v["delta_f1_excl_minus_incl"]) for k,v in entry.items()})

# --- verbatim audit (memorization probe): YES evidence found in own contract? ---
def norm(s):
    s=unicodedata.normalize("NFKC",s)
    for a,b in [("\u201c",'"'),("\u201d",'"'),("\u2018","'"),("\u2019","'"),("\u00ad",""),("\u200b","")]:
        s=s.replace(a,b)
    return re.sub(r"\s+"," ",s).strip().lower()
norm_ctx={i:norm(ctx[i]) for i in range(510)}
def verbatim_audit(ans,label):
    yes=ok=0; bad=[]
    for i in sorted(ans):
        for c,(pred,ev) in ans[i].items():
            if pred:
                yes+=1
                if ev.strip() and norm(ev) in norm_ctx[i]: ok+=1
                else: bad.append({"contract":i,"category":c,"evidence":ev[:300]})
    print(label,f"YES={yes} verbatim={ok} ({ok/yes:.4f}) bad={len(bad)}")
    return {"yes":yes,"verbatim":ok,"rate":round(ok/yes,4) if yes else None,"nonverbatim_examples":bad[:25],"n_nonverbatim":len(bad)}
verb={}
for name,(d,fmt,idxs) in list(RUNS.items())[:4]+[("510_full",RUNS["510_full"])]:
    verb[name]=verbatim_audit(load_answers(d,fmt,list(idxs)),name)
# v5.1 dev+test (410)
ans51={}
for split in ["dev","test"]:
    for p in sorted((ROOT/"cuad-v5").glob(f"answers_v5.1_{split}_*.json")):
        d=json.load(open(p)); i=d["contract_index"]
        ans51[i]={a["category"]:(str(a["answer"]).lower()=="yes",a.get("evidence","") or "") for a in d["answers"]}
verb["v5.1_410"]=verbatim_audit(ans51,"v5.1_410")
result["verbatim_audit"]=verb
json.dump(result,open(OUT/"score_noncontract_impact.json","w"),indent=1)
print("wrote",OUT/"score_noncontract_impact.json")

