# Preserved keyword-scan versions — paraphrase batch 1 (2026-12-04)

These 10 answer files are INVALID as full-read measurements and were set aside.
They are preserved here as evidence of the deviation; the redo worker must NOT
open this directory.

## Why they are invalid

The batch 1 worker disclosed in its handoff that it did NOT read the contracts
in full: it used "a keyword-context extraction script (/tmp/cuad_work/extract.py)
plus targeted verification greps against the chunk files for every ambiguous
category". That is keyword scanning — explicitly forbidden by the protocol
(full reads only; the v5 Worker 3 precedent). The worker's YES quotes ARE
verbatim (its verify.py checked them, and the central scorer confirmed
verbatim 686/686), so the quotes are real text — but keyword extraction can
miss clauses entirely, so the answers (especially the NOs) are not trustworthy
as measurements. Per the task rule, any worker that keyword-scans gets its
contracts redone.

Contracts: 106, 126, 161, 229, 243, 265, 318, 378, 414, 481.
The worker's reported tallies: 106: 4/37, 126: 18/23, 161: 18/23, 229: 18/23,
243: 14/27, 265: 15/26, 318: 19/22, 378: 12/29, 414: 14/27, 481: 16/25 (yes/no).
