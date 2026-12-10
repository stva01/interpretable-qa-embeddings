# Batch 5 (evidence) — scan versions, preserved

The batch-5 worker disclosed two protocol deviations:
1. It searched every listed file with category keywords and read matching
   passages, instead of reading every listed chunk in full.
2. Follow-up greps briefly used globs that also matched ORIGINAL (unmasked)
   chunk files for ev_201, ev_212, ev_214, ev_037, ev_092, ev_182.

Per the v5 precedent, all 22 items are being redone with full reads only.
The redo worker must NOT open these files. These preserved versions are kept
for the redo-vs-scan comparison only and are NOT used in scoring.
