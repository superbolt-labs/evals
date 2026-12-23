#!/usr/bin/env bash
# SuperBolt Labs — High-Concurrency Popular SuperBolt GGUF Eval Queue on RTX 5090 (SM120)
#
# Uses llama-server --kv-unified -c 524288 -np 4 --kv-unified-per-slot 262144 -cb
# (bit-exact evaluation of our published SuperBolt Dynamic GGUFs with dynamic shared KV
# pool + continuous batching + zero-VRAM speculative decoding).
#
# Three unsaturated frontier-separating suites:
#   1. Official BFCL Hard Live (live_parallel_multiple + live_multiple + live_irrelevance)
#   2. Terminal-Bench 4.1.1 (SuperBoltPi, 256K ctx, compact @ 190K, 45m cap, n=4)
#   3. Official OpenAI MRCR 8-Needle (32K -> 512K)
#
# Batch-judged afterward by DeepSeek-V4.1-Flash-1214 on 2xGB10 Flare (:18088).
set -euo pipefail

REPO="/home/lou/Development/superbolt-evals"
PY="/home/lou/Development/quant-factory/.venv/bin/python"
LLAMA_BIN="/home/lou/src/llama.cpp-dory2/build/bin/llama-server"
LLAMA_LIB="/home/lou/src/llama.cpp-dory2/build/bin"
GPU_5090_UUID="GPU-35dfc2ac-df90-94b0-0095-36bdb4fb5f13"
EVAL_PORT="${EVAL_PORT:-8045}"
SUBSET="${SUBSET:-stratified20}"
LOG="$REPO/raw_jobs/queue_5090_popular_ggufs.log"
mkdir -p "$(dirname "$LOG")"

SERVER_PID=""
PAUSED_QWEN4=0

log() {
  echo "[SB-5090-GGUF $(date '+%Y-%m-%d %H:%M:%S %Z')] $*" | tee -a "$LOG"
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
    if curl -sS --max-time 2 "${url%/v1}/health" >/dev/null 2>&1 || curl -sS --max-time 2 "${url%/v1}/v1/models" 2>/dev/null | grep -q '"data"'; then
      log "Server healthy at $url (after $((i*2))s)"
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
  local n_conc="$6"

  local local_gguf="/tmp/$(basename "$src_gguf")"
  local srv_log="$REPO/raw_jobs/server_${label}.log"

  log "================================================================"
  log "POPULAR SUPERBOLT GGUF ON RTX 5090: $label ($alias_name)"
  log "Source: $src_gguf | Spec: $spec_type | Unified KV: 512K shared / 256K per slot / -np $n_conc -cb"
  log "================================================================"

  rsync -a --size-only "$src_gguf" "$local_gguf"

  LD_LIBRARY_PATH="${LLAMA_LIB}:${LD_LIBRARY_PATH:-}" \
  CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES="$GPU_5090_UUID" \
    "$LLAMA_BIN" \
      -m "$local_gguf" \
      --alias "$alias_name" \
      --host 0.0.0.0 --port "$EVAL_PORT" \
      -ngl 99 -fa 1 \
      --kv-unified -c 524288 -np "$n_conc" --kv-unified-per-slot 262144 -cb \
      -ctk q8_0 -ctv q8_0 --jinja --spec-type "$spec_type" \
      > "$srv_log" 2>&1 &
  SERVER_PID=$!
  wait_for_health "http://127.0.0.1:$EVAL_PORT" "$srv_log"

  local server_url="http://127.0.0.1:$EVAL_PORT"

  log "[$label] 1/3 Official BFCL Hard Live Tool-Calling (parallel_multiple + multiple + irrelevance)..."
  "$PY" "$REPO/harnesses/bfcl-hard/run_bfcl_hard.py" \
    --server "$server_url" --model "$alias_name" --label "$label" --workers "$n_conc" 2>&1 | tee -a "$LOG" || true

  local run_id
  run_id="$(date -u '+%Y%m%dT%H%M%SZ')_${label}"
  log "[$label] 2/3 Terminal-Bench 4.1.1 ($SUBSET, SuperBoltPi, 256K ctx, compact @ 190K, 45m cap, n=$n_conc)..."
  "$PY" "$REPO/harnesses/terminal-bench-4.1/run_tb41.py" \
    --server "$server_url" \
    --model "$alias_name" \
    --label "$label" \
    --quant "$quant" \
    --runtime "llama.cpp SM120 (--kv-unified 512K, -np $n_conc -cb, Q8_0 KV, $spec_type)" \
    --hardware "RTX 5090 (32 GiB, SM120)" \
    --subset "$SUBSET" \
    --context-window 262144 \
    --compact-at 190000 \
    --keep-recent 24000 \
    --max-output-tokens 32768 \
    --agent-timeout-sec 2700 \
    --n-concurrent "$n_conc" \
    --chunk-size 5 \
    --prune-images \
    --run-id "$run_id" 2>&1 | tee -a "$LOG"

  log "[$label] 3/3 Official OpenAI MRCR 8-Needle (32K -> 512K)..."
  "$PY" "$REPO/harnesses/mrcr-512k/run_mrcr.py" \
    --server "$server_url" --model "$alias_name" --label "$label" --per-bucket 4 2>&1 | tee -a "$LOG" || true

  stop_eval_server
  rm -f "$local_gguf"

  (
    cd "$REPO"
    git add runs/
    git commit -m "eval($label): TB 4.1.1 + Official MRCR 512K + BFCL Hard Live (popular GGUF)" 2>/dev/null || true
    git push origin main 2>/dev/null || true
  )
  log "=== COMPLETED POPULAR GGUF SUITE FOR: $label ==="
}

pause_5090_service

# 1. #1 Popular HF GGUF (21.6K downloads): Muse Glimmer 1.5 30B SB-Q4_K_XL (19 GiB)
run_gguf_model \
  "/mnt/truenas-models-fast/superbolt-gguf/Muse-Glimmer-1.5-30B/Muse-Glimmer-1.5-30B-SB-Q4_K_XL.gguf" \
  "Muse-Glimmer-1.5-30B-SB-Q4_K_XL" \
  "muse-glimmer-1.5-30b-sb-q4_k_xl-5090" \
  "SB-Q4_K_XL (19 GiB)" \
  "ngram-mod" \
  4

# 2. Brand-new Nemotron Cascade 3 30B-A3B SB-IQ4_NL (17.6 GiB GOLD KLD, 359 tok/s)
run_gguf_model \
  "/mnt/truenas-models-fast/superbolt-gguf/Nemotron-Labs-Cascade-3-30B-A3B/Nemotron-Labs-Cascade-3-30B-A3B-SB-IQ4_NL.gguf" \
  "Nemotron-Labs-Cascade-3-30B-A3B-SB-IQ4_NL" \
  "nemotron-cascade-3-30b-a3b-sb-iq4_nl-5090" \
  "SB-IQ4_NL (17.6 GiB GOLD)" \
  "ngram-map-k" \
  4

# 3. Inkling 2 Mini SB-Q4_K_XL (17 GiB)
run_gguf_model \
  "/mnt/truenas-models-fast/superbolt-gguf/Inkling-2-Mini/Inkling-2-Mini-SB-Q4_K_XL.gguf" \
  "Inkling-2-Mini-SB-Q4_K_XL" \
  "inkling-2-mini-sb-q4_k_xl-5090" \
  "SB-Q4_K_XL (17 GiB)" \
  "ngram-mod" \
  4

log "=== ALL POPULAR RTX 5090 GGUF EVALUATIONS COMPLETED (READY FOR BATCH DEEPSEEK JUDGE)! ==="
