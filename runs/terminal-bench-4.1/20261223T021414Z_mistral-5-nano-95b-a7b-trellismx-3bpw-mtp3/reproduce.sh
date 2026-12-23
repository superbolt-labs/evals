#!/usr/bin/env bash
# Exact one-command reproduction script for this SuperBolt Labs Terminal-Bench 4.1.1 run.
set -euo pipefail

SERVER_URL="${SERVER_URL:-http://127.0.0.1:8040}"
MODEL_ID="${MODEL_ID:-Mistral-5-Nano-TrellisMX-3bpw}"

python harnesses/terminal-bench-4.1/run_tb41.py \
  --server "$SERVER_URL" \
  --model "$MODEL_ID" \
  --label mistral-5-nano-95b-a7b-trellismx-3bpw-mtp3 \
  --subset stratified20 \
  --context-window 262144 \
  --compact-at 190000 \
  --keep-recent 24000 \
  --max-output-tokens 32768 \
  --agent-timeout-sec 2700 \
  --pi-version 0.83.0 \
  --reasoning-effort high \
  --n-concurrent 1
