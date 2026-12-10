# CUAD QA-embedding pilot (2026-11-16)

Pilot: first 10 contracts of CUAD v1 (510 contracts, 41 categories, CC BY 4.0,
HF theatticusproject/cuad). Each contract answered for all 41 categories
(yes/no + verbatim quoted evidence for every yes) by parallel agents; scored
against CUAD ground truth (presence = >=1 annotated span).

## Result (n=410 pairs, 132 GT positives)
- Accuracy 0.917 (all-no baseline: 0.673)
- Precision 0.866, Recall 0.879, F1 0.872; macro-F1 0.788 (37 categories)
- Evidence quotes verbatim in contract text: 128/134 (95.5%)

## Error patterns
- False positives concentrated in Post-Termination Services (6 of 18 FPs,
  P=0.33): model fires on any post-termination obligation; CUAD annotators
  were stricter. Non-Transferable License (3 FPs) confused with
  anti-assignment/sublicensing language.
- False negatives concentrated in Expiration Date (6 of 16 FNs, R=0.33):
  expiry often expressed as term length, not a date. Volume Restriction 0/2,
  Minimum Commitment 1/3, Uncapped Liability 1/3.
- Longest contracts (8, 9) had lowest per-contract accuracy (0.854) — chunking
  should help at scale.

## Verdict
Scale to all 510 with fixes: tighten Post-Termination Services definition,
explicit Expiration Date handling, clarify Non-Transferable vs Anti-Assignment,
chunk long contracts, enforce verbatim evidence.

## Files
- questions.json: the 41 CUAD categories + detail text
- answers_0..9.json: pilot predictions with evidence
- score.json: headline metrics
- Source data (not copied, re-downloadable): https://huggingface.co/datasets/theatticusproject/cuad
