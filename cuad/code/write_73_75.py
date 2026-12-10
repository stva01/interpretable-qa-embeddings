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

build(73, "RareElementResourcesLtd_20171019_SC 13D_EX-99.4_10897534_EX-99.4_Intellectual Property Agreement", {
 "Document Name": Y("INTELLECTUAL PROPERTY RIGHTS AGREEMENT"),
 "Parties": Y('Synchron, a California corporation having a principal place of business at 3550 General Atomics Court, San Diego, CA 92121-1122 (or one or more Affiliates, the "Investor"), and Rare Element Resources Ltd., a British Columbia Corporation having a principal place of business at P.O. Box 271049, Littleton, Colorado 80127 (the "Company")'),
 "Agreement Date": Y("Date: October 2, 2017"),
 "Effective Date": Y('"Effective Date" has the meaning of the "Closing Date" set forth in the Investment Agreement.'),
 "Expiration Date": Y("Unless earlier terminated in accordance with the terms of this Article XVI, this IP Agreement and the licenses granted herein will continue in effect from the Effective Date until the expiration of the last to expire of the Patents and any additional period of time thereafter that any of the Patents remain enforceable such as in the United States where a party can sue for infringement after a patent expires and seek damages for any infringement of the patent during the six years immediately preceding the filing of a suit for infringement."),
 "Governing Law": Y("This IP Agreement will be construed in accordance with the substantive laws of the state of New York and of the United States of America."),
 "Exclusivity": Y("Company will not grant to any Third Party any rights to the Patents or to the Technical Information that extend beyond the expiration of the Option Period."),
 "Anti-Assignment": Y("Investor will not assign to any Third Party any rights under this IP Agreement not specifically transferable by its terms without the prior written consent of Company, such consent not to be unreasonably withheld."),
 "Ip Ownership Assignment": Y("Company agrees to and hereby does assign to Investor any right, title and interest it may otherwise have in any Joint Improvement."),
 "License Grant": Y("Company grants to Investor, for the duration of the Option Period, a worldwide, royalty-free, non-exclusive, irrevocable license (with the right to grant sublicenses to Affiliates) under the Patents to practice the methods therein described and claimed and to make and have made, use, offer to sell, sell and import products made using such methods, and to make Improvements, and to engage in any activity which would give rise to a claim of infringement (direct or indirect or otherwise) of one or more of the Patents in the absence of a license."),
 "Non-Transferable License": Y("Such reserved non-exclusive license shall be solely for use by the Company and its Affiliates and shall not be transferable to any Third Party, except in connection with a merger, consolidation, or the sale or transfer of substantially all of the Company's assets associated with the performance of this IP Agreement."),
 "Affiliate License-Licensee": Y("Company grants to Investor, for the duration of the Option Period, a worldwide, royalty-free, non-exclusive, irrevocable license (with the right to grant sublicenses to Affiliates) under the Patents to practice the methods therein described and claimed and to make and have made, use, offer to sell, sell and import products made using such methods, and to make Improvements, and to engage in any activity which would give rise to a claim of infringement (direct or indirect or otherwise) of one or more of the Patents in the absence of a license."),
 "Irrevocable Or Perpetual License": Y("Company grants to Investor, for the duration of the Option Period, a worldwide, royalty-free, non-exclusive, irrevocable license (with the right to grant sublicenses to Affiliates) under the Patents to practice the methods therein described and claimed and to make and have made, use, offer to sell, sell and import products made using such methods, and to make Improvements, and to engage in any activity which would give rise to a claim of infringement (direct or indirect or otherwise) of one or more of the Patents in the absence of a license."),
})

build(74, "VARIABLESEPARATEACCOUNT_04_30_2014-EX-13.C-UNCONDITIONAL CAPITAL MAINTENANCE AGREEMENT", {
 "Document Name": Y("AMENDED AND RESTATED UNCONDITIONAL CAPITAL MAINTENANCE AGREEMENT"),
 "Parties": Y('is made, entered into and effective as of February 18, 2014, by and between American International Group, Inc., a corporation organized under the laws of the State of Delaware ("AIG"), and American General Life Insurance Company, a corporation organized under the laws of the Texas (the "Company")'),
 "Agreement Date": Y("is made, entered into and effective as of February 18, 2014"),
 "Effective Date": Y("is made, entered into and effective as of February 18, 2014"),
 "Expiration Date": Y("Unless earlier terminated in accordance with this paragraph 7, this Agreement shall continue indefinitely."),
 "Governing Law": Y("This Agreement shall be governed by and construed in accordance with the laws of New York, without giving effect to the principles of conflict of laws."),
 "Termination For Convenience": Y("AIG shall have the absolute right to terminate this Agreement upon thirty (30) days' prior written notice to the Company, which notice shall state the effective date of termination (the \"Termination Date\")"),
 "Minimum Commitment": Y("AIG shall, within the respective time periods set forth under paragraph 3, in accordance with paragraph 4 and in compliance with applicable law, provide to the Company cash, cash equivalents, securities or other instruments that qualify (as admitted assets) for purposes of calculating the Company's Total Adjusted Capital, as a contribution and not as a loan, in an amount such that the Company's Total Adjusted Capital as of the end of each of the Company's second and fourth fiscal quarter, as the case may be, will be projected to be at least equal to the Specified Minimum Percentage of the Company's Company Action Level RBC."),
 "Third Party Beneficiary": Y("Any policyholder holding a policy issued by the Company prior to the termination of this Agreement shall have the right to demand that the Company enforce the Company's rights under paragraphs 1, 3 and 4 of this Agreement, and, if the Company fails or refuses to take timely action to enforce such rights or the Company defaults in any claim or other payment owed to any such policyholder when due, such policyholder may proceed directly against AIG to enforce the Company's rights under paragraphs 1, 3 and 4 of this Agreement"),
})

build(75, "ABILITYINC_06_15_2020-EX-4.25-SERVICES AGREEMENT", {
 "Document Name": Y("SERVICES AGREEMENT"),
 "Parties": Y('by and between [ * * * ] (the "Provider"), and TELCOSTAR PTE, LTD., a company organized and existing under the laws of Singapore and Ability Computer & Software Industries Ltd, a company organized and existing under the laws of the State of Israel (each and both of them "Recipient")'),
 "Agreement Date": Y('This Services Agreement (this "Agreement") is entered into on October 1, 2019'),
 "Effective Date": Y('is made effective as of November 1, 2019 (the "Effective Date")'),
 "Expiration Date": Y("This Agreement be deemed effective as of the Effective Date, Agreement and shall terminate on December 31, 2020, unless terminated earlier in accordance with Section 3.2."),
 "Governing Law": Y("shall be governed by and construed in accordance with the domestic laws of the State of Israel"),
 "Termination For Convenience": Y("Each of the Recipient and the Provider may, in their sole discretion, terminate this Agreement in whole or in part, at any time without cause, and without liability except, in the case of the Recipient, for required payment for services rendered and reimbursement for authorized expenses incurred, by providing at least 90 (ninety) days' prior written notice to the other party (such date, the \"Services Termination Date\")."),
 "Anti-Assignment": Y("Provider may not assign, delegate or otherwise transfer either this Agreement or any of its rights, interests, or obligations hereunder without the prior written approval of Recipient."),
 "Ip Ownership Assignment": Y("Recipient shall own, and Provider hereby irrevocably assigns to the Recipient, all rights, title, and interest in any invention, technique, process, device, discovery, improvement, or know-how, whether patentable or not and all other proprietary rights, industrial rights and any other similar rights, in each case on a worldwide basis, and all copies and tangible embodiments thereof, or any part thereof, in whatever form or medium hereafter made or conceived solely or jointly by Provider while working for or on behalf of the Recipient, which relate to, is suggested by, or results from the Services."),
})
print("wrote 73-75")
for n in (73, 74, 75):
    d = json.load(open(os.path.join(BASE, f"answers_v4_{n}.json")))
    print(n, len(d["answers"]), sum(1 for a in d["answers"] if a["answer"] == "yes"))
