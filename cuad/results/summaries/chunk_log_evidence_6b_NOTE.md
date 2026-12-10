# Note on chunk_log_evidence_6b.json — corrected entry for ev_188

The worker's original log listed the masked chunk for ev_188 as
`.../cuad-510/chunks_510/c243_chunk2_mask_ev_188.txt`. That path does not
exist (verified 2026-12-04: no such file in chunks_510/); the masked chunk
lives at `.../cuad-experiments/masked_chunks/c243_chunk2_mask_ev_188.txt`.

Evidence the worker read the masked file, not the original:
- The worker's handoff describes "Section 7.4 opening masked" — the masked
  file indeed has the 7.4 opening removed ("7.4 Limitations of Liability. , or
  for any loss..."), while the original chunk has the full opening.
- The worker answered NO, consistent with masked reading (the removed passage
  was the original YES evidence); the original answer was YES.
- A read of the logged chunks_510 path would have failed (file does not exist).

Correction: the single path in the log was changed to the masked_chunks path.
The result file for ev_188 is untouched. No other 6b log entries were affected.
