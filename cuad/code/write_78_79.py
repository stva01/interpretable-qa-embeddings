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

build(78, "BICYCLETHERAPEUTICSPLC_03_10_2020-EX-10.11-SERVICE AGREEMENT", {
 "Document Name": Y("SERVICE AGREEMENT"),
 "Parties": Y('(1) BICYCLETX LIMITED a company incorporated under the laws of England and Wales (Company Number 11036101) whose registered office is at Building 900 Babraham Research Campus, Babraham, Cambridgeshire, CB22 3AT, United Kingdom (the "Company"); and (2) NIGEL CROCKETT'),
 "Agreement Date": Y("THIS AGREEMENT is made on 26 September 2019"),
 "Effective Date": Y('This Agreement shall take effect 26 September 2019 (the "Effective Date").'),
 "Expiration Date": Y("Your employment shall commence on 26 September 2019 and shall continue unless and until either party gives notice to the other in accordance with paragraph 11 below."),
 "Governing Law": Y("This Agreement shall be governed by and interpreted in accordance with the laws of England and Wales and the parties to this Agreement submit to the exclusive jurisdiction of the Courts of England and Wales in relation to any claim, dispute or matter arising out of or relating to this Agreement."),
 "Non-Compete": Y("in the Restricted Territory, compete with the business of the Company or any Group Company by being directly or indirectly employed or engaged in any capacity by any person, firm or company which engages in or provides Restricted Business or commercial activities competitive with the Restricted Business to Restricted Customers or Prospective Customers;"),
 "No-Solicit Of Customers": Y("in the Restricted Territory, compete with the business of the Company or any Group Company either on your own account or for any person, firm or company directly or indirectly in competition with the Restricted Business by soliciting or endeavouring to solicit or entice the business or custom of any Restricted Customer or Prospective Customer and with whom you personally dealt in respect of Restricted Business in the pursuance of the employment hereunder in the twelve (12) months prior to the Termination Date;"),
 "Competitive Restriction Exception": Y("nor from continuing to deal with any Prospective Customer or Restricted Customer where you either have a social or business relationship unconnected to the Company and that relationship does not compete with the Restricted Business."),
 "No-Solicit Of Employees": Y("either on your own account or for any person, firm or company directly or indirectly solicit or entice away or endeavour to solicit or entice away any director or senior employee of the Company or any Group Company employed in a managerial, scientific or technical role with whom you have had material personal dealings in the twelve (12) months prior to the Termination Date;"),
 "Termination For Convenience": Y("either you or the Company may terminate your employment by giving to the other not less than six months' notice in writing."),
 "Ip Ownership Assignment": Y("you hereby assign and agree to assign to the Company all of your right, title and interest in any existing and future IPRs which may subsist in any Works for their full term of protection (including any extensions, revivals and renewals) together with the right to sue and claim remedies for past infringement and all materials embodying these rights to the fullest extent permitted by law in any and all countries of the world."),
})

build(79, "FreezeTagInc_20180411_8-K_EX-10.1_11139603_EX-10.1_Sponsorship Agreement", {
 "Document Name": Y("Corporate Sponsorship Agreement"),
 "Parties": Y('by and between Freeze Tag Inc., a Delaware Corporation ("Company"), with its principal place of business located at 1720 Bray Central Drive, McKinney, TX 75069 and the American Diabetes Association, Inc. ("Association"), an Ohio not-for profit corporation, with its principal place of business located at 2451 Crystal Drive, Suite 900, Arlington, VA 22202'),
 "Agreement Date": Y('This Agreement ("Agreement") is made effective March 22, 2018'),
 "Effective Date": Y('This Agreement ("Agreement") is made effective March 22, 2018'),
 "Expiration Date": Y('This Agreement shall commence on March 15, 2018 and will expire on March 14, 2020 unless terminated earlier pursuant to Section 13 of the Agreement (the "Term").'),
 "Governing Law": Y("This Agreement is subject to and shall be construed in accordance with the laws of the Commonwealth of Virginia with jurisdiction and venue in federal and Virginia courts in Alexandria and Arlington, Virginia."),
 "Termination For Convenience": Y("ten (10) business days written notice to the other Party whenever the notifying Party in its sole discretion determines that the continuation of the Agreement will damage its reputation or good will"),
 "Change Of Control": Y("or (e) is subject to a change of control (whether by merger, stock transfer or otherwise), except in the case of an initial public offering."),
 "Anti-Assignment": Y("This Agreement may not be assigned by either Party without the prior written consent of the other Party."),
 "Revenue/Profit Sharing": Y("co-venture arrangement (% of every purchase of in store apps goes to Association)"),
 "License Grant": Y("The Association grants Company a non-exclusive, limited, revocable and conditional license during the term to use the Association Marks, solely to identify Company as a supporter of the Association."),
 "Insurance": Y("Company shall obtain and maintain at its expense, Commercial General Liability Insurance coverage with an insurance carrier with a Best's rating of A+."),
 "Covenant Not To Sue": Y("Company shall not, during the period of this Agreement, or any time thereafter, challenge Association's exclusive ownership or registration of Association's Marks, including any and all moral rights."),
})
print("wrote 78-79")
for n in (78, 79):
    d = json.load(open(os.path.join(BASE, f"answers_v4_{n}.json")))
    print(n, len(d["answers"]), sum(1 for a in d["answers"] if a["answer"] == "yes"))
