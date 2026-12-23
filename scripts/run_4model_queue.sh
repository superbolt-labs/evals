#!/usr/bin/env bash
# SuperBolt Labs — Automated 4-Model Agentic Benchmark Queue on gx10-head (128 GiB GB10, SM121a):
#   1. Muse-Glimmer-1.5-30B (SB-Q8_0)
#   2. Qwen4-35B-A3B (SB-Q6_K_XL)
#   3. Nemotron-Labs-Cascade-3-30B-A3B (SB-Q8_0)
#   4. Inkling-2-Mini (SB-Q8_0)
#
# For each model:
#   - Serves on gx10-head:8045 with 2x256K slots (-c 524288 -np 2 -ctk q8_0 -ctv q8_0 --jinja --spec-type ngram-mod)
#   - Runs BFCL v3 Agentic Tool Calling + IFEval Instruction Following
#   - Runs Terminal-Bench 4.1.1 (stratified20, SuperBoltPi, 256K ctx, compact @ 190K, keepRecent 24K, 45m timeout)
#   - Exports sanitized open-source trajectories & timeout forensics -> runs/terminal-bench-4.1/<run-id>/
#   - Grades every trajectory with local LLM-as-a-Judge (qwen4-35b-a3b-flare on :8041)
#   - Restarts gx10-head:8045 in single-slot 512K mode (-c 524288 -np 1) & runs RULER / MRCR 32K -> 512K!
set -euo pipefail

REPO="/home/lou/Development/superbolt-evals"
PY="/home/lou/Development/quant-factory/.venv/bin/python"
HEAD_HOST="gx10-head"
HEAD_IP="192.168.0.140"
PORT="8045"
JUDGE_URL="${JUDGE_URL:-http://127.0.0.1:8041/v1}"
JUDGE_MODEL="${JUDGE_MODEL:-qwen4-35b-a3b-flare}"
SUBSET="${SUBSET:-stratified20}"
LOG="$REPO/raw_jobs/queue_4models.log"
mkdir -p "$(dirname "$LOG")"

log() {
  echo "[SB-4MODEL $(date '+%Y-%m-%d %H:%M:%S %Z')] $*" | tee -a "$LOG"
}

serve_on_head() {
  local src_gguf="$1"
  local alias="$2"
  local ctx_total="$3"
  local np_slots="$4"
  local fname
  fname="$(basename "$src_gguf")"
  log "Serving $alias on $HEAD_HOST:$PORT (ctx=$ctx_total, np=$np_slots)..."
  ssh -o BatchMode=yes "$HEAD_HOST" "
    set -euo pipefail
    mkdir -p /home/lou/work/eval_models /home/lou/work/eval_logs
    # Keep NVMe clean: remove older staged eval models if different
    find /home/lou/work/eval_models -maxdepth 1 -type f -name '*.gguf' ! -name '$fname' -delete
    rsync -a --size-only '$src_gguf' '/home/lou/work/eval_models/$fname'
    if [ -f /home/lou/work/eval_logs/llama_${PORT}.pid ]; then
      old_pid=\$(cat /home/lou/work/eval_logs/llama_${PORT}.pid || true)
      if [ -n \"\$old_pid\" ] && kill -0 \"\$old_pid\" 2>/dev/null; then
        kill -TERM \"\$old_pid\" || true
        sleep 2
      fi
    fi
    nohup env LD_LIBRARY_PATH=/home/lou/work/llama.cpp-sm121/bin \
      /home/lou/work/llama.cpp-sm121/bin/llama-server \
      -m '/home/lou/work/eval_models/$fname' \
      --alias '$alias' \
      --host 0.0.0.0 --port '$PORT' \
      -ngl 99 -fa 1 -c '$ctx_total' -np '$np_slots' -ctk q8_0 -ctv q8_0 --jinja --spec-type ngram-mod \
      > '/home/lou/work/eval_logs/${alias}_np${np_slots}.log' 2>&1 < /dev/null &
    echo \$! > /home/lou/work/eval_logs/llama_${PORT}.pid
    for i in \$(seq 1 90); do
      if curl -sS http://127.0.0.1:$PORT/health 2>/dev/null | grep -q 'ok'; then
        echo 'HEALTHY'
        exit 0
      fi
      sleep 2
    done
    tail -n 30 '/home/lou/work/eval_logs/${alias}_np${np_slots}.log'
    exit 1
  " 2>&1 | tee -a "$LOG"
}

run_one_model() {
  local label="$1"
  local quant="$2"
  local alias="$3"
  local gguf_path="$4"
  local long_ctx_lengths="${5:-32768,65536,131072,262144,524288}"

  log "================================================================"
  log "STARTING FULL BENCHMARK SUITE FOR: $label ($alias)"
  log "================================================================"

  # Phase A: Serve 2x256K slots (-c 524288 -np 2) for BFCL v3, IFEval, and Terminal-Bench 4.1.1
  serve_on_head "$gguf_path" "$alias" 524288 2

  log "[$label] Running BFCL v3 Agentic Tool Calling..."
  "$PY" "$REPO/harnesses/bfcl-v3-tool-calling/run_bfcl_agentic.py" \
    --server "http://$HEAD_IP:$PORT" --model "$alias" --label "$label" 2>&1 | tee -a "$LOG" || true

  log "[$label] Running IFEval Instruction Following..."
  "$PY" "$REPO/harnesses/ifeval-instruction-following/run_ifeval.py" \
    --server "http://$HEAD_IP:$PORT" --model "$alias" --label "$label" 2>&1 | tee -a "$LOG" || true

  local run_id
  run_id="$(date -u '+%Y%m%dT%H%M%SZ')_${label}"
  log "[$label] Running Terminal-Bench 4.1.1 ($SUBSET, 256K ctx, compact @ 190K, 45m timeout)..."
  "$PY" "$REPO/harnesses/terminal-bench-4.1/run_tb41.py" \
    --server "http://$HEAD_IP:$PORT" \
    --model "$alias" \
    --label "$label" \
    --quant "$quant" \
    --runtime "llama.cpp (SM121a, Q8_0 KV, ngram-mod spec)" \
    --hardware "DGX Spark GB10 (128 GiB, SM121a)" \
    --subset "$SUBSET" \
    --context-window 262144 \
    --compact-at 190000 \
    --keep-recent 24000 \
    --max-output-tokens 32768 \
    --agent-timeout-sec 2700 \
    --n-concurrent 2 \
    --chunk-size 10 \
    --prune-images \
    --run-id "$run_id" 2>&1 | tee -a "$LOG"

  # Run Local LLM-as-a-Judge if local judge server (:8041) is reachable
  if curl -sS --max-time 3 "${JUDGE_URL%/v1}/health" >/dev/null 2>&1 || curl -sS --max-time 3 "$JUDGE_URL/models" >/dev/null 2>&1; then
    log "[$label] Grading all trajectories with local LLM-as-a-Judge ($JUDGE_MODEL @ $JUDGE_URL)..."
    "$PY" "$REPO/judge/judge_trajectories.py" \
      --run-dir "$REPO/runs/terminal-bench-4.1/$run_id" \
      --judge-url "$JUDGE_URL" \
      --judge-model "$JUDGE_MODEL" 2>&1 | tee -a "$LOG" || true
  else
    log "[$label] WARNING: Local judge endpoint $JUDGE_URL not reachable right now; skipping judge (re-run judge_trajectories.py later)."
  fi

  # Phase B: Restart in single-slot 512K mode (-c 524288 -np 1) for RULER/MRCR 32K -> 512K
  log "[$label] Switching gx10-head:$PORT to single-slot 512K mode for RULER/MRCR ($long_ctx_lengths)..."
  serve_on_head "$gguf_path" "$alias" 524288 1
  "$PY" "$REPO/harnesses/ruler-mrcr-512k/run_long_context.py" \
    --server "http://$HEAD_IP:$PORT" \
    --model "$alias" \
    --label "$label" \
    --lengths "$long_ctx_lengths" 2>&1 | tee -a "$LOG" || true

  log "=== COMPLETED FULL SUITE FOR: $label ==="
}

# 1. Muse Glimmer 1.5 (30B)
run_one_model \
  "muse-glimmer-1.5-30b-sb-q8_0" \
  "SB-Q8_0" \
  "Muse-Glimmer-1.5-30B-SB-Q8_0" \
  "/mnt/truenas-models-fast/superbolt-gguf/Muse-Glimmer-1.5-30B/Muse-Glimmer-1.5-30B-SB-Q8_0.gguf"

# 2. Qwen4 (35B-A3B)
run_one_model \
  "qwen4-35b-a3b-sb-q6_k_xl" \
  "SB-Q6_K_XL" \
  "Qwen4-35B-A3B-SB-Q6_K_XL" \
  "/mnt/truenas-models-fast/gguf/Qwen4-35B-A3B/SB-Q6_K_XL/Qwen4-35B-A3B-SB-Q6_K_XL.gguf"

# 3. Nemotron Cascade 3 (30B-A3B)
run_one_model \
  "nemotron-cascade-3-30b-a3b-sb-q8_0" \
  "SB-Q8_0" \
  "Nemotron-Labs-Cascade-3-30B-A3B-SB-Q8_0" \
  "/mnt/truenas-models-fast/superbolt-gguf/Nemotron-Labs-Cascade-3-30B-A3B/Nemotron-Labs-Cascade-3-30B-A3B-SB-Q8_0.gguf"

# 4. Inkling 2 Mini
run_one_model \
  "inkling-2-mini-sb-q8_0" \
  "SB-Q8_0" \
  "Inkling-2-Mini-SB-Q8_0" \
  "/mnt/truenas-models-fast/superbolt-gguf/Inkling-2-Mini/Inkling-2-Mini-SB-Q8_0.gguf"

log "=== ALL 4 MODELS COMPLETED! ==="
