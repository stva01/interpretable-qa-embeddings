import json, os
BASE = os.path.expanduser("~/workspace/goals/niche-q2-q3-paper-hunt/files/cuad-v4")
with open(os.path.join(BASE, "questions_v4.json")) as f:
    cats = [q["category"] for q in json.load(f)["questions"]]

def build(n, title, d):
    ans = []
    for c in cats:
        a, e = d.get(c, ("no", ""))
        ans.append({"category": c, "answer": a, "evidence": e})
    with open(os.path.join(BASE, f"answers_v4_{n}.json"), "w") as f:
        json.dump({"contract_index": n, "title": title, "answers": ans}, f, indent=1)

Y = lambda e: ("yes", e)

build(76, "ELECTRAMECCANICA VEHICLES CORP. - Manufacturing Agreement", {
 "Document Name": Y("MANUFACTURING AGREEMENT"),
 "Parties": Y('BETWEEN: ELECTRAMECCANICA VEHICLES CORP., an entity incorporated under the laws of the Province of British Columbia, Canada, with an address of Suite 102 East 1st Avenue, Vancouver, British Columbia, Canada, V5T 1A4 ("EMV"); AND: CHONGQING ZONGSHEN AUTOMOBILE INDUSTRY CO., LTD., a company organized and existing under the laws of China, with its head office located at: Zongshen Industry Zone Banan District, Chongqing PC: 400054("Manufacturer")'),
 "Effective Date": Y("This agreement shall come into effect immediately when it is signed by duly authoried representatives of both parties."),
 "Expiration Date": Y("This Agreement shall have a term of four (4) years from the effective date first set forth above, and shall automatically renew for additional one year terms unless earlier terminated by either party."),
 "Renewal Term": Y("This Agreement shall have a term of four (4) years from the effective date first set forth above, and shall automatically renew for additional one year terms unless earlier terminated by either party."),
 "Governing Law": Y("This Agreement shall be governed by and construed under the laws of Hong Kong without regard to choice of laws principles."),
 "Exclusivity": Y("The manufacturing license granted in this Agreement is exclusive within the Territory."),
 "Anti-Assignment": Y("Neither Party shall assign any of its rights or obligations under this Agreement to any third party directly or indirectly without the prior written consent of the other Party."),
 "Minimum Commitment": Y("the minimum purchase volume of the Product (Solo) is 50,000 units within the period of three (3) years (calendar year of 2018, 2019, 2020)."),
 "License Grant": Y("EMV hereby grants Manufacturer an exclusive, non-transferable, license (without the right to sublicense) under EMV's Proprietary Rights in the Territory, during the term of this Agreement, to use the Specifications solely for the purpose of manufacturing the Products to fulfil Purchase Orders for EMV."),
 "Non-Transferable License": Y("EMV hereby grants Manufacturer an exclusive, non-transferable, license (without the right to sublicense) under EMV's Proprietary Rights in the Territory, during the term of this Agreement, to use the Specifications solely for the purpose of manufacturing the Products to fulfil Purchase Orders for EMV."),
 "Audit Rights": Y("EMV will have the right to perform on-site inspections at Manufacturer's manufacturing facilities and Manufacturer will fully cooperate with EMV in that regard at mutually agreed upon times."),
 "Warranty Duration": Y("Manufacturer warrants to EMV that the Products assembled or manufactured by Manufacturer will (i) conform in all respects to their Specifications; (ii) will be merchantable, of good material and workmanship, with respect to such assembly or manufacture under normal use and service for three (3) years from the manufacture and assembly of the Products, not including the easily worn parts, list to be confirmed by both parties."),
})

build(77, "GopageCorp_20140221_10-K_EX-10.1_8432966_EX-10.1_Content License Agreement", {
 "Document Name": Y("WEBSITE CONTENT LICENSE AGREEMENT"),
 "Parties": Y('is by and between PSiTech Corporation, a BVI Corporation, with offices located at 303, 3rdFl, St. Georges Bldg, 2 Ice House St, Central, Hong Kong("Licensor"), and Empirical Ventures, Inc., a Nevada corporation with offices located at 100, 40 Lake Bellevue Dr, Bellevue, WA("Licensee")'),
 "Agreement Date": Y('This Content License Agreement ("Agreement"), dated as of Feb 10, 2014 (the "Effective Date")'),
 "Effective Date": Y('This Content License Agreement ("Agreement"), dated as of Feb 10, 2014 (the "Effective Date")'),
 "Expiration Date": Y('The initial term of this Agreement commences as of the Effective Date and, unless terminated earlier pursuant to any express provision of this Agreement, shall continue until five (5) years following the Effective Date (the "Initial Term").'),
 "Renewal Term": Y('Thereafter, this Agreement shall renew automatically for one (1) additional three (3) year period (the "Renewal Term" and collectively, together with the Initial Term, the "Term") unless either party provides the other with written notice of non-renewal at least ninety (90) days before the expiration of the Initial Term]'),
 "Notice Period To Terminate Renewal": Y("unless either party provides the other with written notice of non-renewal at least ninety (90) days before the expiration of the Initial Term"),
 "Governing Law": Y("This Agreement shall be governed by and construed in accordance with the internal laws of the State of Nevada without giving effect to any choice or conflict of law provision or rule."),
 "Exclusivity": Y("Licensor grants to Licensee an exclusive (save for rights reserved to Licensor hereunder), non-transferable (except as provided in Section 11.7) and non- sublicensable license, during the License Term, to reproduce, perform, display, transmit and distribute the Licensed Content on the Licensee Site"),
 "Change Of Control": Y("any merger, consolidation or reorganization involving Licensee (regardless of whether Licensee is a surviving or disappearing entity) will be deemed to be a transfer of rights, obligations or performance under this Agreement for which Licensor's prior written consent is required."),
 "Anti-Assignment": Y("Licensee shall not assign or otherwise transfer any of its rights, or delegate or otherwise transfer any of its obligations or performance, under this Agreement, in each case whether voluntarily, involuntarily, by operation of law or otherwise, without Licensor's prior written consent."),
 "Revenue/Profit Sharing": Y('In addition to the License Fee payable in accordance with Section 5.1, Licensee shall pay a royalty ("Royalty") to Licensor according to the following schedule ("Royalty Schedule")'),
 "License Grant": Y("Licensor grants to Licensee an exclusive (save for rights reserved to Licensor hereunder), non-transferable (except as provided in Section 11.7) and non- sublicensable license, during the License Term, to reproduce, perform, display, transmit and distribute the Licensed Content on the Licensee Site"),
 "Non-Transferable License": Y("Licensor grants to Licensee an exclusive (save for rights reserved to Licensor hereunder), non-transferable (except as provided in Section 11.7) and non- sublicensable license, during the License Term, to reproduce, perform, display, transmit and distribute the Licensed Content on the Licensee Site"),
 "Audit Rights": Y("Licensee shall make such books and records, and appropriate personnel, available during normal business hours for audit by Licensor or its authorized representative"),
 "Uncapped Liability": Y("The provisions of Section 9.1 and Section 9.2 will not apply to limit the Licensee's indemnification obligations under Section 8.2, or in the case of Licensee's gross negligence or wilful misconduct."),
 "Cap On Liability": Y("EACH PARTY'S LIABILITY ARISING OUT OF OR RELATED TO THIS AGREEMENT WILL NOT EXCEED AN AMOUNT EQUAL TO THE AGGREGATE AMOUNTS PAID OR PAYABLE TO LICENSOR IN THE TWELVE (12) MONTHS PRECEDING THE COMMENCEMENT OF THE CLAIM."),
 "Liquidated Damages": Y("If termination is by Licensor pursuant to Section 6.2(a), all License Fees that would have been payable through the end of the then- current Term had the Agreement not been terminated early shall become immediately due and payable."),
})
print("wrote 76-77")
for n in (76, 77):
    d = json.load(open(os.path.join(BASE, f"answers_v4_{n}.json")))
    print(n, len(d["answers"]), sum(1 for a in d["answers"] if a["answer"] == "yes"))
