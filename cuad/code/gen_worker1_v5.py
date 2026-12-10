#!/usr/bin/env python3
"""Worker 1 of 9 — v5 TEST pass, contracts 101-140.
Writes cuad-v5/answers_v5_test_raw_<i>.json + chunk log, then self-verifies.
Titles/chunk lists are taken byte-exact from the manifest.
"""
import json, re, os, sys

BASE = os.path.expanduser("~/workspace/goals/niche-q2-q3-paper-hunt/files")
MANIFEST = os.path.join(BASE, "cuad-510/chunks_510_manifest.json")
CHUNK_DIR = os.path.join(BASE, "cuad-510/chunks_510")
OUT_DIR = os.path.join(BASE, "cuad-v5")

CONTRACTS = [101, 103, 104, 105, 106, 107, 109, 110, 111, 113, 115, 116, 117, 118,
             119, 120, 121, 122, 124, 126, 128, 130, 131, 132, 134, 135, 136, 138, 139, 140]

CATS = ["Price Restrictions", "Minimum Commitment", "Volume Restriction",
        "Post-Termination Services"]

# (price, minimum, volume, pt) -> (answer, evidence)
A = {
101: [("no", ""),
      ("no", ""),
      ("no", ""),
      ("yes", "the Distributor shall be entitled to receive all orders accepted by the Principal prior to the date of termination and may sell the ordered Products in the Territory.")],
103: [("no", ""),
      ("no", ""),
      ("no", ""),
      ("yes", "the Sub-Advisor shall co-operate with Oaktree US and take all reasonable steps requested by Oaktree US in making an orderly transition to allow for continuity of management and to ensure that such termination shall not prejudice the completion of transactions already initiated.")],
104: [("no", ""),
      ("no", ""),
      ("yes", "This includes up to 10 G of bandwidth, with overages at $20 for each 1 G beyond 10 in any given month."),
      ("no", "")],
105: [("no", ""),
      ("no", ""),
      ("no", ""),
      ("yes", "MICOA agrees to purchase from Agency, and Agency agrees to sell to MICOA Agency's ownership interest in the expirations for the MICOA insurance issued pursuant to this Agreement.")],
106: [("no", ""), ("no", ""), ("no", ""), ("no", "")],
107: [("no", ""), ("no", ""), ("no", ""), ("no", "")],
109: [("no", ""),
      ("no", ""),
      ("no", ""),
      ("yes", "Continuing to perform, for a reasonable period (as determined by the Publishers) of up to six (6) months following the termination date, any or all of the Services then being performed by HealthGate.")],
110: [("no", ""),
      ("yes", "at the range of minimum of 10% to maximum of 20% of project revenue"),
      ("no", ""),
      ("no", "")],
111: [("no", ""),
      ("no", ""),
      ("yes", "Shipper shall not nominate a total quantity of natural gas at all Points of Delivery that exceeds the MDQ set forth in this Agreement."),
      ("no", "")],
113: [("no", ""),
      ("yes", "the Development Committee will confer (in person at the Company's brewery, or by telephone) at least weekly"),
      ("no", ""),
      ("no", "")],
115: [("yes", "there shall not be more than one (1) Purchase Price increase with respect to the same Miltenyi Product in any given Contract Year during the Term"),
      ("yes", "in each Calendar Month during the Term, Bellicum shall have the firm obligation to order at a minimum the amount of Miltenyi Product(s) specified for the first (1st) Calendar Month of the most recent rolling Monthly Forecast"),
      ("yes", "Miltenyi shall not be obligated to supply Bellicum with quantities of Miltenyi Product in excess of [...***...] percent ([...***...]%) of the most recent Forecast provided to Miltenyi"),
      ("no", "")],
116: [("no", ""), ("no", ""), ("no", ""), ("no", "")],
117: [("no", ""), ("no", ""), ("no", ""), ("no", "")],
118: [("no", ""), ("no", ""), ("no", ""), ("no", "")],
119: [("no", ""), ("no", ""), ("no", ""), ("no", "")],
120: [("no", ""),
      ("no", ""),
      ("yes", "Customer's license to use the Software shall be limited to, and Customer shall not use the Software in excess of, a single hardware chassis or card or that number of agent(s), concurrent users, sessions, IP addresses, port(s), seat(s), server(s) or site(s), as set forth in the applicable Purchase Order which has been accepted by Cisco and for which Customer has paid to Cisco the required license fee."),
      ("no", "")],
121: [("no", ""),
      ("no", ""),
      ("no", ""),
      ("yes", "and upon Owner's request, will promptly deliver all books and records and other property (including, without limitation, intellectual property) of Owner to Owner or the successor operator, as applicable.")],
122: [("no", ""), ("no", ""), ("no", ""), ("no", "")],
124: [("no", ""), ("no", ""), ("no", ""), ("no", "")],
126: [("no", ""),
      ("no", ""),
      ("no", ""),
      ("yes", "Each Party will retain such records for at least three (3) years following expiration or termination of this Agreement or such longer period as may be required by applicable law or regulation.")],
128: [("no", ""),
      ("no", ""),
      ("no", ""),
      ("yes", "after the effective date of such termination with respect to such country or other jurisdiction to sell or otherwise dispose of all Licensed Compound or Licensed Product then in its inventory and any in-progress inventory")],
130: [("no", ""),
      ("yes", "Converge shall pay to VNE a minimum fee of Four and One-Half Million Dollars ($4,500,000) for VNE's provision of the Services during the Initial Term"),
      ("yes", "that would cause VNE to exceed the Quarterly Allocation for any quarter, then Converge shall pay VNE's then-current time charges"),
      ("no", "")],
131: [("no", ""),
      ("no", ""),
      ("yes", "8. MAXIMUM DAILY QUANTITY (Dth/Day): 101,300"),
      ("no", "")],
132: [("no", ""),
      ("yes", "a minimum of 3,300 pictures to be edited for each 30 day period for a total of 90 days at USD1.50 per finished digital photo"),
      ("no", ""),
      ("no", "")],
134: [("no", ""),
      ("yes", "at least one person in Distributor's Oncology Care Systems sales group with a primary responsibility for sales of Products"),
      ("no", ""),
      ("yes", "Upon a termination of this Agreement, Accuray shall continue to make available to Customers support services on commercially reasonable terms, including, without limitation, spare parts for the Systems for a minimum period of 10 years after the last shipment of a System pursuant to this Agreement.")],
135: [("no", ""),
      ("no", ""),
      ("no", ""),
      ("yes", "upon termination or expiration of this Agreement for any reason, each party shall continue to maintain accurate records necessary to demonstrate compliance with applicable laws, regulations and guidelines, including, without limitation, records relating to MOXATAG promotion to DD Target Segment Prescribers")],
136: [("yes", "The parties agree that the Contract Price in Schedule IV shall be firm for a minimum period of twenty-four (24) months from the Effective Date."),
      ("no", ""),
      ("yes", "Airspan grants Distributor, and Distributor hereby accepts, a nonexclusive, non-transferable license to use, and to sublicense as set forth below, Software provided by Airspan hereunder only on a single System or unit of Equipment, as may be applicable."),
      ("yes", "For at least two (2) years after termination of this Agreement, Distributor will maintain its records, contracts, and accounts relating to distribution of Airspan Products, and will permit examination thereof by authorized representatives of Airspan at all reasonable times.")],
138: [("no", ""),
      ("no", ""),
      ("no", ""),
      ("yes", "Vendor will maintain and retain the records set forth in Subsection (a) during the term of the Agreement and for three (3) years thereafter")],
139: [("no", ""),
      ("yes", "Providing a dedicated sales staff of four (4) Surgical employees (the \"Sales Team\") in the provision of the Services."),
      ("no", ""),
      ("no", "")],
140: [("no", ""),
      ("yes", "Contractor shall maintain an amount of additional units of each Product as FGI, in a minimum level of two (2) weeks of supply and a maximum of four (4) weeks of supply of each Product set forth in the most recent Customer's Forecast."),
      ("no", ""),
      ("yes", "Contractor will deliver all Products, materials to Customer and Customer will pay all amounts due under this Agreement, for all Products, materials mentioned on a Purchase Order or Change Order accepted by Contractor before expiration or termination date.")],
}

def norm(s):
    s = s.replace("\u2018", "'").replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s).strip()

def main():
    manifest = json.load(open(MANIFEST, encoding="utf-8"))
    os.makedirs(OUT_DIR, exist_ok=True)
    chunk_log = {}
    errors = []

    for i in CONTRACTS:
        entry = manifest[str(i)]
        title = entry["title"]
        files = entry["files"]
        # sanity: chunk files exist
        for f in files:
            if not os.path.exists(os.path.join(CHUNK_DIR, f)):
                errors.append(f"c{i}: missing chunk file {f}")
        ans = A[i]
        assert len(ans) == 4, f"c{i}: not 4 answers"
        obj = {"contract_index": i, "title": title,
               "answers": [{"category": CATS[k], "answer": ans[k][0], "evidence": ans[k][1]}
                           for k in range(4)]}
        with open(os.path.join(OUT_DIR, f"answers_v5_test_raw_{i}.json"), "w", encoding="utf-8") as fh:
            json.dump(obj, fh, ensure_ascii=False, indent=2)
        chunk_log[str(i)] = {"title": title, "chunks": files}

    with open(os.path.join(OUT_DIR, "chunk_log_v5_test_101_140.json"), "w", encoding="utf-8") as fh:
        json.dump(chunk_log, fh, ensure_ascii=False, indent=2)

    # ---- self-verify ----
    # 1. shape + evidence rules
    yes_counts = {c: 0 for c in CATS}
    for i in CONTRACTS:
        obj = json.load(open(os.path.join(OUT_DIR, f"answers_v5_test_raw_{i}.json"), encoding="utf-8"))
        if obj["contract_index"] != i:
            errors.append(f"c{i}: contract_index mismatch")
        if obj["title"] != manifest[str(i)]["title"]:
            errors.append(f"c{i}: title mismatch vs manifest")
        if len(obj["answers"]) != 4:
            errors.append(f"c{i}: {len(obj['answers'])} answers")
        for k, a in enumerate(obj["answers"]):
            if a["category"] != CATS[k]:
                errors.append(f"c{i}: answer {k} category {a['category']} != {CATS[k]}")
            if a["answer"] not in ("yes", "no"):
                errors.append(f"c{i}: answer {k} not lowercase yes/no: {a['answer']!r}")
            if a["answer"] == "yes" and not a["evidence"]:
                errors.append(f"c{i}: YES with empty evidence ({CATS[k]})")
            if a["answer"] == "no" and a["evidence"] != "":
                errors.append(f"c{i}: NO with non-empty evidence ({CATS[k]})")
            if a["answer"] == "yes":
                yes_counts[CATS[k]] += 1
        # 2. evidence substring check against chunk text
        full = ""
        for f in manifest[str(i)]["files"]:
            full += open(os.path.join(CHUNK_DIR, f), encoding="utf-8").read() + "\n"
        nfull = norm(full)
        for k, a in enumerate(obj["answers"]):
            if a["answer"] == "yes":
                if norm(a["evidence"]) not in nfull:
                    errors.append(f"c{i}: evidence NOT found verbatim in chunks ({CATS[k]}): {a['evidence'][:80]!r}")
    # 3. chunk log matches manifest exactly
    log = json.load(open(os.path.join(OUT_DIR, "chunk_log_v5_test_101_140.json"), encoding="utf-8"))
    if set(log.keys()) != {str(i) for i in CONTRACTS}:
        errors.append("chunk log contract set mismatch")
    for i in CONTRACTS:
        if log[str(i)]["chunks"] != manifest[str(i)]["files"]:
            errors.append(f"c{i}: chunk log files != manifest")
        if log[str(i)]["title"] != manifest[str(i)]["title"]:
            errors.append(f"c{i}: chunk log title != manifest")

    print("YES counts:", yes_counts)
    print("Contracts written:", len(CONTRACTS))
    if errors:
        print("ERRORS (%d):" % len(errors))
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print("ALL CHECKS PASSED")

if __name__ == "__main__":
    main()
