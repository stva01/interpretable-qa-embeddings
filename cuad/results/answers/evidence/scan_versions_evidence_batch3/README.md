# Batch 3 (evidence) — scan versions, preserved

The batch-3 worker disclosed two protocol deviations:
1. It read every masked chunk and small contract in full, but for large
   contracts used broad keyword searches plus full reads of matching passages
   — it did not literally read every chunk end-to-end.
2. Its greps ran against the unmasked chunks_510 directory and exposed masked
   passages for ev_118, ev_158, ev_061, ev_063 (all four came out NO, but the
   reads were not clean blind reads).

Per the v5 precedent, all 22 items are being redone with full reads only
(split into two halves of 11 to keep the reading load comfortable).
The redo workers must NOT open these files. Preserved for the redo-vs-scan
comparison only and NOT used in scoring.
