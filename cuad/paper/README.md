# Paper build source

Builds the 27-page paper PDF ("Crafting Interpretable Contract
Embeddings by Asking Asymmetric Questions", dense NeurIPS-style
register, 10 figures, Appendices A–G). The PDF and the PNG figures are
**not in the repo** (binary) — build them with:

```bash
cd cuad/paper
python3 make_figures.py   # renders figs/*.png from the score files
python3 build_paper.py    # writes cuad-paper-2026-12-05.pdf
```

Dependencies: Python 3, `reportlab`, `matplotlib`, `Pillow`, and the
Liberation font family (`/usr/share/fonts/truetype/liberation` on this
machine). Every number in the paper is loaded from the saved score
artifacts or asserted against them — no invented metrics.

## Path caveat (read before rebuilding from a clone)

Both scripts were written against the original workspace and hardcode
its paths:

- `build_paper.py`: `ROOT = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"`,
  and it loads score files by their original relative paths
  (`cuad-510/score_510.json`, `cuad-v5/score_v5.1.json`,
  `cuad-experiments/score_paraphrase.json`, …). It writes the PDF to
  `<ROOT>/cuad-paper-2026-12-05.pdf` and reads figures from `figs/`
  next to the script.
- `make_figures.py`: `BASE` is the same original root, with the same
  original relative score paths. It writes PNGs to `figs/` next to the
  script.

To rebuild from a clone, either (a) point `ROOT` / `BASE` at a
directory that has the original layout, or (b) update the `load(...)`
paths to the new repo layout (`cuad/results/scores/...`). The mapping
is one-to-one: every original path `cuad-*/<file>` is now
`cuad/results/scores/<file>` for scores, `cuad/questions/<file>` for
question banks, and `cuad/results/answers/<run>/<file>` for answers.

## Reporting note

Per the author's 5 Dec 2026 decision, the evidence-necessity
experiment is omitted entirely from the paper, and no general
evidence-grounding claim is made anywhere in it. The experiment and
its results remain in the repo
(`cuad/results/scores/evidence_necessity.json`,
`cuad/results/summaries/experiments_summary_2026-12-04.md`).
