# Batch 6 (evidence) — scan versions, preserved

The batch-6 worker disclosed two protocol deviations:
1. It worked by broad per-category keyword searches over the listed files plus
   supplementary checks, instead of reading every listed chunk in full
   (batch totals ~2.1M chars).
2. A supplementary grep mistakenly ran in the chunks_510/ directory and briefly
   showed output from the ORIGINAL chunk files for c109/c250/c323/c472/c476 —
   the originals contain the YES passages for ev_159 (irrevocable license) and
   ev_134 (perpetual license, transferable only to the Kuwait Government).
   Both came out NO, but the reads were not clean blind reads.

Per the v5 precedent, all 22 items are being redone with full reads only
(split into two halves of 11 to keep the reading load comfortable).
The redo workers must NOT open these files. Preserved for the redo-vs-scan
comparison only and NOT used in scoring.
