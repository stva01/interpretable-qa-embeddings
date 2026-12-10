# Batch 1 (evidence) — exposed items, preserved

The batch-1 worker disclosed that a glob pulled in the ORIGINAL (unmasked)
chunk file for ev_088 (c223_chunk8.txt) and ev_143 (c371_chunk1.txt), so it
saw the removed evidence for those two items. Both decisions were NO, but the
protocol was violated, so only these two items are being redone with full
reads only. The other 21 batch-1 results were not affected and stand.
The redo worker must NOT open these files. Preserved for comparison only,
NOT used in scoring.
