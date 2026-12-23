#!/usr/bin/env bash
# SuperBolt Labs — Single-Slot (n=1, Zero Concurrency Overhead) Popular SuperBolt GGUF Queue on RTX 5090 (SM120)
#
# Uses llama-server -c 524288 -np 1 -ctk q8_0 -ctv q8_0 (full single-stream Blackwell speed,
# zero KV cache evictions, zero per-slot decode throttling) + fastest verified speculative decoding.
#
# Three unsaturated frontier-separating suites:
#   1. Official BFCL Hard Live (live_parallel_multiple + live_multiple + live_irrelevance)
#   2. Terminal-Bench 4.1.1 (SuperBoltPi, 256K ctx, compact @ 190K, 45m cap, n=1)
#   3. Official OpenAI MRCR 8-Needle (32K -> 512K)
set -euo pipefail

REPO="/home/lou/Development/superbolt-evals"
PY="/home/lou/Development/quant-factory/.venv/bin/python"
LLAMA_BIN="/home/lou/src/llama.cpp-dory2/build/bin/llama-server"
LLAMA_LIB="/home/lou/src/llama.cpp-dory2/build/bin"
GPU_5090_UUID="GPU-35dfc2ac-df90-94b0-0095-36bdb4fb5f13"
EVAL_PORT="${EVAL_PORT:-8045}"
SUBSET="${SUBSET:-stratified20}"
REASONING_EFFORT="${REASONING_EFFORT:-xhigh}"
TIMEOUT_SEC="${TIMEOUT_SEC:-4500}"
LOG="$REPO/raw_jobs/queue_5090_popular_ggufs_n1.log"
mkdir -p "$(dirname "$LOG")"

SERVER_PID=""
PAUSED_QWEN4=0

log() {
  echo "[SB-5090-GGUF-N1 $(date '+%Y-%m-%d %H:%M:%S %Z')] $*" | tee -a "$LOG"
}

stop_eval_server() {
  if [ -n "$SERVER_PID" ] && kill -0 "$SERVER_PID" 2>/dev/null; then
    log "Stopping llama-server PID=$SERVER_PID..."
    kill -TERM "$SERVER_PID" 2>/dev/null || true
    for _ in $(seq 1 15); do
      kill -0 "$SERVER_PID" 2>/dev/null || break
      sleep 1
    done
    kill -KILL "$SERVER_PID" 2>/dev/null || true
  fi
  SERVER_PID=""
  sleep 2
}

pause_5090_service() {
  if [ "$PAUSED_QWEN4" -eq 0 ]; then
    log "Pausing lil-pr-factory-review-fixer.timer & qwen4-35b-a3b-5090-flare.service on RTX 5090..."
    systemctl --user stop lil-pr-factory-review-fixer.timer 2>/dev/null || true
    systemctl --user stop qwen4-35b-a3b-5090-flare.service 2>/dev/null || true
    PAUSED_QWEN4=1
    sleep 3
  fi
}

restore_5090_service() {
  stop_eval_server
  if [ "$PAUSED_QWEN4" -eq 1 ]; then
    log "Restoring qwen4-35b-a3b-5090-flare.service & lil-pr-factory-review-fixer.timer..."
    systemctl --user start qwen4-35b-a3b-5090-flare.service 2>/dev/null || true
    systemctl --user start lil-pr-factory-review-fixer.timer 2>/dev/null || true
    PAUSED_QWEN4=0
  fi
}
trap restore_5090_service EXIT

wait_for_health() {
  local url="$1"
  local logfile="$2"
  for i in $(seq 1 180); do
    if curl -fsS --max-time 2 "${url%/v1}/health" 2>/dev/null | grep -q '"ok"'; then
      log "Server healthy (HTTP 200 ok) at $url (after $((i*2))s)"
      return 0
    fi
    sleep 2
  done
  log "ERROR: Server at $url failed health check. Log tail:"
  tail -n 30 "$logfile" | tee -a "$LOG"
  return 1
}

run_gguf_model() {
  local src_gguf="$1"
  local alias_name="$2"
  local label="$3"
  local quant="$4"
  local spec_type="$5"
  local skip_mrcr="${6:-0}"
  local skip_bfcl="${7:-0}"

  local local_gguf="/tmp/$(basename "$src_gguf")"
  local srv_log="$REPO/raw_jobs/server_${label}.log"

  log "================================================================"
  log "POPULAR SUPERBOLT GGUF ON RTX 5090 (n=1 SINGLE-SLOT): $label ($alias_name)"
  log "Source: $src_gguf | Spec: $spec_type | Context: 512K | -np 1 | reasoning=$REASONING_EFFORT | cap=${TIMEOUT_SEC}s"
  log "================================================================"

  rsync -a --size-only "$src_gguf" "$local_gguf"

  start_model_server() {
    stop_eval_server
    LD_LIBRARY_PATH="${LLAMA_LIB}:${LD_LIBRARY_PATH:-}" \
    CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES="$GPU_5090_UUID" \
      "$LLAMA_BIN" \
        -m "$local_gguf" \
        --alias "$alias_name" \
        --host 0.0.0.0 --port "$EVAL_PORT" \
        -ngl 99 -fa 1 \
        -c 524288 -np 1 \
        -ctk q8_0 -ctv q8_0 --jinja --spec-type "$spec_type" \
        > "$srv_log" 2>&1 &
    SERVER_PID=$!
    wait_for_health "http://127.0.0.1:$EVAL_PORT" "$srv_log"
  }

  start_model_server

  local server_url="http://127.0.0.1:$EVAL_PORT"

  if [ "$skip_bfcl" -eq 0 ]; then
    log "[$label] 1/3 Official BFCL Hard Live Tool-Calling (single-slot)..."
    "$PY" "$REPO/harnesses/bfcl-hard/run_bfcl_hard.py" \
      --server "$server_url" --model "$alias_name" --label "$label" --workers 1 2>&1 | tee -a "$LOG"
  else
    log "[$label] 1/3 Official BFCL Hard Live already verified clean — skipping."
  fi

  local run_id
  run_id="$(date -u '+%Y%m%dT%H%M%SZ')_${label}"
  log "[$label] 2/3 Terminal-Bench 4.1.1 ($SUBSET, SuperBoltPi, 256K ctx, compact @ 190K, ${TIMEOUT_SEC}s cap, n=1, reasoning=$REASONING_EFFORT)..."
  "$PY" "$REPO/harnesses/terminal-bench-4.1/run_tb41.py" \
    --server "$server_url" \
    --model "$alias_name" \
    --label "$label" \
    --quant "$quant" \
    --runtime "llama.cpp SM120 (-c 524288, -np 1 single-slot, Q8_0 KV, $spec_type)" \
    --hardware "RTX 5090 (32 GiB, SM120)" \
    --subset "$SUBSET" \
    --context-window 262144 \
    --compact-at 190000 \
    --keep-recent 24000 \
    --max-output-tokens 32768 \
    --reasoning-effort "$REASONING_EFFORT" \
    --agent-timeout-sec "$TIMEOUT_SEC" \
    --n-concurrent 1 \
    --chunk-size 5 \
    --prune-images \
    --run-id "$run_id" 2>&1 | tee -a "$LOG"

  if [ "$skip_mrcr" -eq 0 ]; then
    if ! curl -fsS --max-time 2 "${server_url}/health" 2>/dev/null | grep -q '"ok"'; then
      log "[$label] Server not healthy before MRCR — restarting cleanly..."
      start_model_server
    fi
    log "[$label] 3/3 Official OpenAI MRCR 8-Needle (32K -> 512K)..."
    "$PY" "$REPO/harnesses/mrcr-512k/run_mrcr.py" \
      --server "$server_url" --model "$alias_name" --label "$label" --per-bucket 4 2>&1 | tee -a "$LOG"
  fi

  stop_eval_server
  rm -f "$local_gguf"

  (
    cd "$REPO"
    git add runs/
    git commit -m "eval($label): n=1 ($REASONING_EFFORT, ${TIMEOUT_SEC}s cap) TB 4.1.1 + Official MRCR 512K" 2>/dev/null || true
    git push origin main 2>/dev/null || true
  )
  log "=== COMPLETED SINGLE-SLOT POPULAR GGUF SUITE FOR: $label ==="
}

pause_5090_service

# 1. #1 Popular HF GGUF (21.6K dl): Muse Glimmer 1.5 30B SB-Q4_K_XL (xhigh + 75m cap + chmod a+rX fix; BFCL 79.8% & MRCR 75.3% already clean)
run_gguf_model \
  "/mnt/truenas-models-fast/superbolt-gguf/Muse-Glimmer-1.5-30B/Muse-Glimmer-1.5-30B-SB-Q4_K_XL.gguf" \
  "Muse-Glimmer-1.5-30B-SB-Q4_K_XL" \
  "muse-glimmer-1.5-30b-sb-q4_k_xl-n1-xhigh-5090" \
  "SB-Q4_K_XL (19 GiB)" \
  "ngram-mod" \
  1 \
  1

# 2. Brand-new Nemotron Cascade 3 30B-A3B SB-IQ4_NL (xhigh + 75m cap + MRCR 512K; BFCL 65.4% already clean)
run_gguf_model \
  "/mnt/truenas-models-fast/superbolt-gguf/Nemotron-Labs-Cascade-3-30B-A3B/Nemotron-Labs-Cascade-3-30B-A3B-SB-IQ4_NL.gguf" \
  "Nemotron-Labs-Cascade-3-30B-A3B-SB-IQ4_NL" \
  "nemotron-cascade-3-30b-a3b-sb-iq4_nl-n1-xhigh-5090" \
  "SB-IQ4_NL (17.6 GiB GOLD)" \
  "ngram-map-k" \
  0 \
  1

# 3. Inkling 2 Mini SB-Q4_K_XL (xhigh + 75m cap + MRCR 512K; BFCL 65.4% already clean)
run_gguf_model \
  "/mnt/truenas-models-fast/superbolt-gguf/Inkling-2-Mini/Inkling-2-Mini-SB-Q4_K_XL.gguf" \
  "Inkling-2-Mini-SB-Q4_K_XL" \
  "inkling-2-mini-sb-q4_k_xl-n1-xhigh-5090" \
  "SB-Q4_K_XL (17 GiB)" \
  "ngram-mod" \
  0 \
  1

log "=== ALL SINGLE-SLOT RTX 5090 GGUF EVALUATIONS COMPLETED! ==="
