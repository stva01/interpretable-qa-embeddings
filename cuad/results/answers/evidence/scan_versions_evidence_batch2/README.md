# Batch 2 (evidence) — scan versions, preserved

The batch-2 worker disclosed two protocol deviations in its report:
1. It keyword-scanned inside the listed chunk files and read full context around
   hits, instead of reading every listed chunk in full (the brief required full
   reads; same class of deviation as v5 Worker 3).
2. Accidental exposure: it ran a `diff` of a masked chunk against the original
   chunk (ev_100) and a grep glob briefly included the original chunk file
   (ev_160), so it saw the removed evidence for those two items.

Per the v5 precedent, all 22 items are being redone with full reads only.
The redo worker must NOT open these files. These preserved versions are kept
for the redo-vs-scan comparison only and are NOT used in scoring.
