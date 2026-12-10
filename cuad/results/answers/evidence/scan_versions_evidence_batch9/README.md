# Batch 9 (evidence) — scan versions, preserved

The batch-9 worker disclosed two protocol deviations:
1. It read every masked chunk in full, but for the unmasked chunks it scanned
   with targeted keyword greps rather than reading them character-for-character.
2. Its first grep used shell globs that briefly matched the original (unmasked)
   c341_chunk5.txt, c129_chunk4.txt, c450_chunk1.txt (items ev_166, ev_023,
   ev_022).

Per the v5 precedent, all 22 items are being redone with full reads only
(split into two halves of 11 to keep the reading load comfortable).
The redo workers must NOT open these files. Preserved for the redo-vs-scan
comparison only and NOT used in scoring.
