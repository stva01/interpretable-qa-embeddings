# Scan-version raw files (worker 3, range 224-290) — SUPERSEDED

Worker 3 (range 224-290) answered by scanning chunk files with keyword
patterns and reading only matching passages, instead of reading every chunk
file in full as the brief required. Its chunk log is fine (matches the
manifest), but the reading method deviates from protocol — the same class of
deviation as the 510 run's keyword reads, which were redone with full reads.

These 20 files are the scan-version answers, preserved for comparison.
The live `answers_v5_dev_raw_<i>.json` files for 224-290 are being redone by
a full-read worker; the merge uses the redo versions only.

Comparison (redo vs scan) to be recorded in v5_summary_2026-12-04.md.
