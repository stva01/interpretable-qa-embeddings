# Preserved compromised results — evidence-necessity redo 2 (2026-12-04)

These 4 result files are INVALID as masked-text measurements and were set aside.
They are preserved here as evidence of the deviation; the redo worker must NOT
open this directory.

## Why they are invalid

For each of these 4 items, the worker's "new" evidence quote is EXACTLY the
original evidence span that was removed from the masked text (verified
programmatically with the scorer's norm(): quote == span, char-for-character
after normalisation, for all 4). Each span occurs exactly ONCE in the whole
original contract and is confirmed ABSENT from the masked chunk files the
worker was assigned. The worker therefore obtained the span text from outside
the assigned masked files — the original (unmasked) chunk files or the
answer/sample files — which the brief forbids. The still-YES answers are not
measurements of the masked text.

- ev_035 (c177, Competitive Restriction Exception, batch 4): quote == span (231 chars)
- ev_063 (c153, Change Of Control, batch 3b redo): quote == span (493 chars)
- ev_187 (c286, Uncapped Liability, batch 1): quote == span (339 chars)
- ev_213 (c456, Covenant Not To Sue, batch 6a redo): quote == span (343 chars)

Note: 11 other still-YES quotes fail the masked-text check for a BENIGN reason
(sloppily transcribed quotes — skipped page footers, stitched passages — whose
matching prefix is real surviving masked text). Those 11 stand; only these 4
are excluded pending redo.
