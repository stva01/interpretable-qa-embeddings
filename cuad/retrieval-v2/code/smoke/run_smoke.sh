#!/usr/bin/env bash
# Smoke tests only: mock backend, 3 synthetic queries, outputs in
# smoke/outputs/ (safe to delete / exclude from commits). No model calls.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m py_compile common.py answer_queries.py score.py baselines.py supervised.py
python3 answer_queries.py --config smoke/config_smoke.json \
  --queries smoke/queries_smoke.json --dry-run --limit 1 --conditions B >/dev/null
python3 answer_queries.py --config smoke/config_smoke.json \
  --queries smoke/queries_smoke.json --backend mock --allow-mock
python3 baselines.py --config smoke/config_smoke.json \
  --queries smoke/queries_smoke.json --methods bm25
python3 score.py --config smoke/config_smoke.json \
  --queries smoke/queries_smoke.json
python3 supervised.py --config smoke/config_smoke.json --which a --dry-run
echo "SMOKE OK (E5/rerank/longctx/llm need optional deps/models; see README)"
