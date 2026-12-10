import json, os, re, unicodedata
BASE = os.path.expanduser("~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-v4")
CH = os.path.expanduser("~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-stability/chunks")
man = json.load(open(os.path.expanduser("~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-stability/chunks_manifest.json")))
cats = [q["category"] for q in json.load(open(os.path.join(BASE, "questions_v4.json")))["questions"]]

def norm(s):
    s = s.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
    s = s.replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s)

problems = []
for n in range(70, 80):
    p = os.path.join(BASE, f"answers_v4_{n}.json")
    if not os.path.exists(p):
        problems.append(f"c{n}: missing file"); continue
    d = json.load(open(p))
    if d["contract_index"] != n: problems.append(f"c{n}: bad index")
    if d["title"] != man[str(n)]["title"]: problems.append(f"c{n}: title mismatch {d['title']!r} vs {man[str(n)]['title']!r}")
    if len(d["answers"]) != 41: problems.append(f"c{n}: {len(d['answers'])} answers")
    if [a["category"] for a in d["answers"]] != cats: problems.append(f"c{n}: category order mismatch")
    text = ""
    for fn in man[str(n)]["files"]:
        text += open(os.path.join(CH, fn), encoding="utf-8", errors="replace").read() + "\n"
    ntext = norm(text)
    yes = 0
    for a in d["answers"]:
        if a["answer"] == "yes":
            yes += 1
            if not a["evidence"]: problems.append(f"c{n} {a['category']}: YES no evidence")
            elif norm(a["evidence"]) not in ntext:
                problems.append(f"c{n} {a['category']}: NON-VERBATIM: {a['evidence'][:120]!r}")
        elif a["answer"] == "no":
            if a["evidence"]: problems.append(f"c{n} {a['category']}: NO with evidence")
        else:
            problems.append(f"c{n} {a['category']}: bad answer {a['answer']!r}")
    print(f"c{n}: {man[str(n)]['n_chunks']} chunks, YES={yes}")
print("PROBLEMS:" if problems else "ALL CHECKS PASSED")
for p in problems: print(" -", p)
