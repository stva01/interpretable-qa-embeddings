#!/usr/bin/env python3
"""Build CUAD v4 answers for contracts 90-99 from the stability (v3) answers,
applying the two v4 wording deltas, then self-verify."""
import json, re, sys

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
STAB = f"{BASE}/cuad-stability"
V4 = f"{BASE}/cuad-v4"
CHUNKS = f"{STAB}/chunks"

with open(f"{V4}/questions_v4.json") as f:
    q = json.load(f)
ORDER = [x["category"] for x in q["questions"]]

with open(f"{STAB}/chunks_manifest.json") as f:
    manifest = json.load(f)

# --- v4 deltas vs stability ---
# c91 PTS: keep YES but re-ground evidence on 16(b) (post-termination grant of a
# perpetual licence to use/reproduce the deposited source Codes on termination
# for default / cessation of support) rather than the bare 17(c) licence-continues
# sentence, since v4 NO rule 2 excludes clauses that ONLY state a right survives.
C91_PTS_EVIDENCE = (
    "Garman hereby grants to Sparkling, a perpetual, fully paid, non-exclusive license "
    "entitling Sparkling to use and reproduce the Codes deposited with it pursuant to "
    "Section (a) to change, update, add to, or substitute the Codes, the Software or "
    "any part thereof, limited to Sparkling's needs for the use and improvement of the "
    "Software or Sparkling's operations, provided that Sparkling shall only be entitled "
    "to utilize such license if Sparkling terminates this Agreement pursuant to Section "
    "17(c) due to Garman's default, or if Garman ceases to support the Software as "
    "required pursuant to this Agreement."
)

# --- verbatim fixes: stability quotes that deviate from chunk text (OCR spacing
# artifacts / page-footers in the chunk files). Each replacement is copied exactly
# from the chunk text after whitespace normalisation. ---
FIXES = {
    (90, "Change Of Control"): (
        "(ii) a Change of Control Event with respect to Fleet occurs; (iii) Fleet cannot "
        "supply product at a Competitive Price; or (iv) the Ares Agreement is terminated."
    ),
    (96, "Parties"): (
        "To: Wells Fargo Bank, N.A., not individually, but solely as Master Servicer on "
        "behalf of Wells Fargo Mortgage Backed Securities 2006-6 Trust (\"Counterparty\") "
        "Attention: Swaps Administration From: UBS AG, London Branch (\"UBS AG\")"
    ),
    (98, "Agreement Date"): (
        "This Gas Transportation Agreement (this \"Agreement\") is hereby made and entered "
        "into on the 14t h day of April, 2015 (the \"Effective Date\")"
    ),
    (98, "Effective Date"): (
        "This Gas Transportation Agreement (this \"Agreement\") is hereby made and entered "
        "into on the 14t h day of April, 2015 (the \"Effective Date\")"
    ),
    (99, "Parties"): None,  # handled below (insert "Parties to this agreement")
    (99, "Notice Period To Terminate Renewal"): (
        "The Agreement rests, for all that, cancellable at any time by any of the parties "
        "before the expiry date of the Agreement or any of itsrenewals, upon three months "
        "prior written notice."
    ),
    (99, "Termination For Convenience"): (
        "The Agreement rests, for all that, cancellable at any time by any of the parties "
        "before the expiry date of the Agreement or any of itsrenewals, upon three months "
        "prior written notice."
    ),
    (99, "Exclusivity"): (
        "GROUP VILLAR MIR demands the Customer to use the management services of the group, "
        "developed and maintained by EIT, andsubcontract the management of its IT "
        "infrastructure to EIT."
    ),
    (99, "Liquidated Damages"): (
        "In case the Customer cancels the Agreement in accordance with Articles 13.1, 13.2, "
        "EIT will pay the Customer the amountof 3.000 \u20ac, for the non observance of the "
        "Agreement of which it is responsible."
    ),
}

def norm(s):
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2018", "'").replace("\u2019", "'")
    return re.sub(r"\s+", " ", s).strip()

def norm_chunk(s):
    # same normalisation applied to chunk text
    return norm(s)

results = {}
for n in range(90, 100):
    with open(f"{STAB}/answers_stab_{n}.json") as f:
        stab = json.load(f)
    answers = []
    for a in stab["answers"]:
        cat, ans, ev = a["category"], a["answer"], a["evidence"]
        if (n, cat) in FIXES and FIXES[(n, cat)] is not None:
            ev = FIXES[(n, cat)]
        if n == 99 and cat == "Parties":
            ev = ev.replace("by and between: SILICON",
                            "by and between: Parties to this agreement SILICON", 1)
        if n == 91 and cat == "Post-Termination Services":
            ev = C91_PTS_EVIDENCE
        if n == 99 and cat == "Post-Termination Services":
            # v4 NO rule 3: bare cooperation to make a transfer possible,
            # without doing transition work -> NO (was YES in v3/stability)
            ans, ev = "no", ""
        answers.append({"category": cat, "answer": ans, "evidence": ev})
    # enforce exact v4 order
    assert [a["category"] for a in answers] == ORDER, f"order mismatch c{n}"
    out = {"contract_index": n, "title": manifest[str(n)]["title"], "answers": answers}
    with open(f"{V4}/answers_v4_{n}.json", "w") as f:
        json.dump(out, f, indent=1)
    results[n] = out

# --- chunk log ---
log = {}
for n in range(90, 100):
    m = manifest[str(n)]
    log[str(n)] = {
        "title": m["title"],
        "n_chunks": m["n_chunks"],
        "files": m["files"],
        "chunk_chars": m["chunk_chars"],
    }
with open(f"{V4}/chunk_log_v4_90_99.json", "w") as f:
    json.dump(log, f, indent=1)

# --- self-verify ---
errors = []
for n in range(90, 100):
    m = manifest[str(n)]
    chunk_text = ""
    for fn in m["files"]:
        with open(f"{CHUNKS}/{fn}") as f:
            chunk_text += "\n" + f.read()
    ntext = norm_chunk(chunk_text)
    out = results[n]
    assert len(out["answers"]) == 41, f"c{n}: not 41"
    nyes = 0
    for a in out["answers"]:
        if a["answer"] == "yes":
            nyes += 1
            if not a["evidence"]:
                errors.append(f"c{n} {a['category']}: YES without evidence")
            elif norm(a["evidence"]) not in ntext:
                errors.append(f"c{n} {a['category']}: evidence NOT verbatim: {a['evidence'][:120]!r}")
        elif a["answer"] == "no":
            if a["evidence"]:
                errors.append(f"c{n} {a['category']}: NO with evidence")
        else:
            errors.append(f"c{n} {a['category']}: bad answer {a['answer']!r}")
    print(f"c{n}: {m['n_chunks']} chunks, {nyes} YES")
    # chunk log consistency
    assert log[str(n)]["n_chunks"] == m["n_chunks"]
    assert log[str(n)]["files"] == m["files"]

if errors:
    print("ERRORS:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("ALL CHECKS PASSED")
