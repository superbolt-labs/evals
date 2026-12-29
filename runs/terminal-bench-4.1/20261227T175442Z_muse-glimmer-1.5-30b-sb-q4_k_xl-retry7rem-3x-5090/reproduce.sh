#!/usr/bin/env bash
# Exact one-command reproduction script for this SuperBolt Labs Terminal-Bench 4.1.1 run.
set -euo pipefail

SERVER_URL="${SERVER_URL:-http://127.0.0.1:8040}"
MODEL_ID="${MODEL_ID:-Muse-Glimmer-1.5-30B-SB-Q4_K_XL}"

python harnesses/terminal-bench-4.1/run_tb41.py \
  --server "$SERVER_URL" \
  --model "$MODEL_ID" \
  --label muse-glimmer-1.5-30b-sb-q4_k_xl-retry7rem-3x-5090 \
  --subset /home/lou/Development/superbolt-evals/harnesses/terminal-bench-4.1/subsets/glimmer_7_remaining3x.txt \
  --context-window 262144 \
  --compact-at 190000 \
  --keep-recent 24000 \
  --max-output-tokens 32768 \
  --agent-timeout-sec 4500 \
  --agent-timeout-multiplier 3.00 \
  --pi-version 0.85.1 \
  --reasoning-effort xhigh \
  --n-concurrent 1
