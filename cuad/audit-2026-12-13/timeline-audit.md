# CUAD audit Item 5 — timeline audit (2026-12-13, zero model calls)

Questions: (1) Was the Volume revert decided after seeing test results?
(2) Was v5.1 specified before or after the test pass? (3) Were the 10 retrieval
queries written before or after seeing answering errors?

Evidence used: score-file `meta` blocks, run summaries, file mtimes in the
goal files tree, and dated memory notes (`~/memory/2026-11-*.md`,
`2026-12-04.md`, `2026-12-05.md`, people/group pages with UTC windows).
**Mtime caveat:** mtimes are only corroboration. Copies/staging can reset or
preserve them (repo-staging copies here happen to preserve the original
mtimes exactly, e.g. `score_v5.1.json` 2026-12-04T16:35:13Z in both trees —
that proves preservation in this copy, not that mtimes are generally
trustworthy). Where a memory note gives an explicit UTC window that matches
an mtime, the two independent records agree and the timing is treated as
evidenced. All times UTC unless IST stated (IST = UTC+5:30).

## 1–2. Volume revert / v5.1 specification — AFTER test. **Evidenced.**

Sequence on 2026-12-04 (all evidenced by summary text + mtime + memory):

| Time (UTC) | Event | Evidence |
|---|---|---|
| ~14:23 | Satva gives go for v5 plan (triage → wording → one dev pass → one test pass) | `memory/2026-12-04.md` verified extraction 15:10 UTC; people-page window 14:21–14:24 |
| 14:26 | `cuad-v5/split_v5.json` written (dev 140 / test 270, seed 20261204) | mtime; v5 summary Step 0 |
| 14:31–14:34 | `triage_v5.md`, then `questions_v5.json` (4 rewritten categories incl. Volume scope condition) | mtimes; triage guardrail: allowed set = 0–99 + dev, test never used |
| 14:50 | `score_v5_dev.json` — dev Volume F1 0.464 vs baseline 0.638 (drop already visible on dev) | mtime; v5 summary Step 3 |
| — | Go/no-go after dev: **GO**, explicitly "No wording was re-tuned after seeing dev: one dev pass, one test pass, as planned"; Volume drop "flagged as real" but test pass to confirm | v5 summary Step 3 |
| 15:06 | `score_v5_test.json` — test Volume F1 0.500 vs baseline 0.574, recall 0.474 vs 0.711; "Volume drop reproduced on test… The Volume rewrite backfired" | mtime; v5 summary Step 4 |
| 16:09 | `v5_summary_2026-12-04.md` written. Its caveat still frames revert as future/conditional: "the paper should either report it as a negative result or revert Volume to broad-A wording (which would need a fresh, separately-reported run, not a silent swap)" | mtime; summary Caveats |
| ~16:11 | v5 report delivered to Satva (PT held, Volume backfired, Price worst) | people-page window; `memory/2026-12-05.md` "Satva's v5 decisions (2026-12-04 evening)" |
| 16:31–16:35 | Discussion: Satva approves reverting Volume to broad-A, then corrects method — no fresh rerun, "we can simply use the older numbers"; fresh rerun agent spawned then stopped/cancelled before any result | `memory/people/faculty-mentor.md` + `memory/groups/research-paper-team.md` (explicit 16:31–16:35 UTC window, message IDs); `memory/2026-12-04.md` "CUAD v5.1 … COMPLETED"; `memory/2026-12-05.md` Volume entries |
| 16:34:48 | `cuad-v5/swap_volume_v51.py` written (Volume dimension swapped from 510 answers, zero new calls) | mtime; script docstring |
| 16:35:13 | `cuad-v5/score_v5.1.json` written — test F1 0.888 unchanged, Volume 0.500→0.574, retrieval P@3 0.733→0.767, MRR 0.817→0.850 | mtime; score meta: "v5.1: v5 wording for PT/Price/MinCommit + broad-A Volume (Volume dimension swapped from 510 answers, zero new calls)" |

Conclusions:

- **The revert decision was made after seeing both dev and test results —
  evidenced, not merely probable.** It post-dates the test score file by
  ~85 minutes and the v5 report to Satva by ~20 minutes. The dev drop alone
  did not trigger a revert or re-tune (documented go/no-go); the trigger
  recorded is the test-confirmed backfire.
- **v5.1 was specified after the test pass — evidenced.** No pre-test
  document specifies a Volume fallback/swap: triage and the framing plan
  contain no revert/swap contingency (grep: only "guardrail compliance" in
  triage; "swap" in framing refers to placeholder numbers). The first
  specification is the 16:31–16:35 UTC discussion and the swap script
  minutes later. v5.1 is therefore a **post-hoc, test-informed composite**
  (38 categories from the 510 broad-A pass incl. Volume; PT/Price/MinCommit
  fresh from v5), and its test retrieval/F1 must be reported as post-hoc,
  not as a held-out evaluation of a pre-specified bank. The mitigating
  facts, also evidenced: v5's own numbers were not edited, v5.1 was
  reported separately under its own name, and the swap used only
  already-existing answers (no new answering, no test-set re-answering).
  The one deviation from the v5 summary's own caveat is method: it said a
  revert "would need a fresh, separately-reported run, not a silent swap" —
  what happened was a swap, but separately reported as v5.1, at Satva's
  explicit instruction.
- Uncertainty: exact minute Satva first said "revert" inside the
  16:31–16:35 window is not separately timestamped; nothing turns on it.

## 3. The 10 retrieval queries — 6 pilot: after pilot errors, before larger runs (**evidenced**); 4 alpha-added: first appear at alpha scoring, pre-registration **unknown**, cherry-picking **not supported**

### Q1–Q6 (pilot, 2026-11-16)

- Pilot answering (contracts 0–9) was scored first: `cuad-pilot/score.json`
  mtime 2026-11-16T06:57:58Z; headline F1 0.872, PT over-firing 6 of 18 FPs.
- The design doc `cuad-retrieval-test-design-2026-11-16.md` ("Prepared
  2026-11-16 evening (IST)", mtime 13:24Z) was written **after** those
  answering results and says so in substance: ground truth "verified from
  pilot_data.json", predicted strict sets computed per query, Q5 explicitly
  "the deliberate stress test: the pilot's known error is Post-Termination
  Services over-firing… the test should expose exactly that", Q4/Q6 chosen
  knowing they "expose real misses too" (c8 Change Of Control, c9
  Revenue/Profit Sharing missed). Q1–Q3 predicted sets already matched GT.
- So Q1–Q6 are **not pre-registered with respect to the pilot** — they were
  designed with pilot answers, errors, and GT in hand, including one query
  built to fail. They **were** fixed before every larger corpus (alpha 100,
  v3–v4, 510, v5 test), so on those corpora they function as a fixed,
  pre-existing query set — but one whose category pairs were selected
  knowing pilot-scale behaviour.

### Q7–Q10 (alpha-added, overnight 2026-11-25/26)

- First appearance in any artifact: `cuad-alpha/retrieval_alpha.json`
  (mtime 2026-11-25T19:08:12Z = 2026-11-26 00:38 IST) and
  `cuad-alpha/score_alpha.json` (19:09:05Z; meta date 2026-11-26), where
  Q1–Q6 carry `"source": "pilot"` and Q7–Q10 `"source": "NEW alpha"`.
  Q7 Irrevocable+Affiliate-Licensee, Q8 Non-Compete+Audit,
  Q9 Change-Of-Control+Cap, Q10 Revenue+Joint-IP.
- No design doc, brief, or memory note recording Q7–Q10's wording/fires
  before the alpha run was found (grep of goal-file `*.md` and memory
  Nov notes: first mentions are the alpha results themselves,
  `memory/2026-11-26.md:61` "10 queries: 6 pilot + 4 new"; later
  `cuad-v4/metrics_extra_2026-12-04.md:91` calls them "the four
  alpha-added queries"). The alpha itself was authorised the night of
  25 Nov after the v2 page went live and ran overnight
  (`memory/2026-11-26.md:53-63`); answer files cluster 19:02–19:07Z
  (assembly/copy times — mtime caveat applies), immediately before the
  retrieval/score files. That ordering is consistent with Q7–Q10 being
  written at scoring time, after alpha answers existed, but it does not
  prove it: an unrecorded brief could have specified them before answering.
- **Conclusion: unknown** whether Q7–Q10 were written before or after
  seeing alpha answering errors. What can be said:
  - They were fixed before v3 (2026-11-26), stability/v4 (2026-12-03),
    510 and v5 (2026-12-04) — every later use is of a pre-existing set,
    and score metas describe retrieval as "same 10 queries as v4"
    (`score_510.json` meta).
  - Cherry-picking for a flattering alpha headline is **not supported**:
    on alpha, Q7–Q10 P@3 = 1.00/0.667/0.333/0.667 (mean 0.667) vs Q1–Q6
    mean 0.834; adding them *lowered* mean P@3 from 0.834 to 0.767
    (`score_alpha.json` retrieval means). A selection-after-errors story
    would also have to explain including Q9 at 0.333.
  - Selection knowing pilot/v2 errors cannot be excluded: Q7–Q10 avoid
    the known-worst pilot categories (PT, Price, Volume, MinCommit, CRE)
    and mostly recombine pilot categories — equally consistent with
    "natural lawyer queries" and with informed choice. No evidence
    distinguishes these.

## Summary table

| Question | Answer | Strength |
|---|---|---|
| Volume revert after seeing test? | Yes — decision 16:31–16:35 UTC 2026-12-04, test scored 15:06 UTC, report ~16:11 UTC | Evidenced |
| v5.1 specified before test? | No — first specified in that post-test discussion; swap script 16:34:48 UTC | Evidenced |
| Q1–Q6 before answering errors? | No — designed 2026-11-16 evening after pilot scoring, Q5 built on known PT error; fixed before all larger runs | Evidenced |
| Q7–Q10 before alpha errors? | First appear at alpha scoring 2026-11-25T19:08Z; no prior record found | Unknown (cherry-pick not supported: they lowered alpha P@3) |
