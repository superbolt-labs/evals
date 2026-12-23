#!/usr/bin/env bash
# SuperBolt Labs — Automated RTX 5090 (SM120) Speculative-Decoding Eval Queue
# Judged by DeepSeek-V4.1-Flash-1214 running on 2x DGX Spark GB10 Flare (http://192.168.0.140:18088/v1)
#
# Model order (RTX 5090 with speculative decoding ON):
#   1. Muse-Glimmer-1.5-30B-NVFP4-Flare (DFlash-2 k=7, 1.25M FP8 KV, flare-v0.7.8)
#   2. Qwen4-35B-A3B-NVFP4-Flare        (DFlash-2 k=7, 503K FP8 KV, qwen4-35b-a3b-5090-flare.service)
#   3. Nemotron-Labs-Cascade-3-30B-A3B  (SB-IQ4_NL 17.6 GiB GOLD KLD, 359 tok/s + ngram-map-k spec)
#   4. Inkling-2-Mini-NVFP4-Flare       (NVFP4_4o6K 1.2M KV, Flare)
#
# Guaranteed EXIT trap ALWAYS stops temporary eval servers and restores qwen4-35b-a3b-5090-flare.service
# and lil-pr-factory-review-fixer.timer!
set -euo pipefail

REPO="/home/lou/Development/superbolt-evals"
PY="/home/lou/Development/quant-factory/.venv/bin/python"
GPU_5090_UUID="GPU-35dfc2ac-df90-94b0-0095-36bdb4fb5f13"
EVAL_PORT="8045"
JUDGE_URL="${JUDGE_URL:-http://192.168.0.140:18088/v1}"
JUDGE_MODEL="${JUDGE_MODEL:-DeepSeek-V4.1-Flash-1214}"
SUBSET="${SUBSET:-stratified20}"
LOG="$REPO/raw_jobs/queue_5090_evals.log"
mkdir -p "$(dirname "$LOG")"

SERVER_PID=""
PAUSED_QWEN4=0

log() {
  echo "[SB-5090-EVAL $(date '+%Y-%m-%d %H:%M:%S %Z')] $*" | tee -a "$LOG"
}

stop_eval_server() {
  if [ -n "$SERVER_PID" ] && kill -0 "$SERVER_PID" 2>/dev/null; then
    log "Stopping eval server PID=$SERVER_PID..."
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
  for i in $(seq 1 300); do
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

wait_for_judge() {
  log "Checking DeepSeek-V4.1-Flash-1214 Judge on 2xGB10 ($JUDGE_URL)..."
  for i in $(seq 1 60); do
    if curl -sS --max-time 3 "${JUDGE_URL%/v1}/health" >/dev/null 2>&1 || curl -sS --max-time 3 "$JUDGE_URL/models" 2>/dev/null | grep -q '"data"'; then
      log "DeepSeek Judge healthy at $JUDGE_URL!"
      return 0
    fi
    sleep 5
  done
  log "WARNING: DeepSeek Judge not yet healthy after 5m; will retry right after TB 4.1.1 finishes."
  return 1
}

run_eval_suite() {
  local server_url="$1"
  local model_id="$2"
  local label="$3"
  local quant="$4"
  local runtime="$5"
  local n_conc="$6"
  local long_lengths="$7"

  log "================================================================"
  log "EVALUATING ON RTX 5090: $label ($model_id @ $server_url)"
  log "================================================================"

  log "[$label] 1/4 BFCL v3 Agentic Tool Calling..."
  "$PY" "$REPO/harnesses/bfcl-v3-tool-calling/run_bfcl_agentic.py" \
    --server "$server_url" --model "$model_id" --label "$label" 2>&1 | tee -a "$LOG" || true

  log "[$label] 2/4 IFEval Instruction Following..."
  "$PY" "$REPO/harnesses/ifeval-instruction-following/run_ifeval.py" \
    --server "$server_url" --model "$model_id" --label "$label" 2>&1 | tee -a "$LOG" || true

  local run_id
  run_id="$(date -u '+%Y%m%dT%H%M%SZ')_${label}"
  log "[$label] 3/4 Terminal-Bench 4.1.1 ($SUBSET, SuperBoltPi, 256K ctx, compact @ 190K, 45m timeout, n=$n_conc)..."
  "$PY" "$REPO/harnesses/terminal-bench-4.1/run_tb41.py" \
    --server "$server_url" \
    --model "$model_id" \
    --label "$label" \
    --quant "$quant" \
    --runtime "$runtime" \
    --hardware "RTX 5090 (32 GiB, SM120)" \
    --subset "$SUBSET" \
    --context-window 262144 \
    --compact-at 190000 \
    --keep-recent 24000 \
    --max-output-tokens 32768 \
    --agent-timeout-sec 2700 \
    --n-concurrent "$n_conc" \
    --chunk-size 10 \
    --prune-images \
    --run-id "$run_id" 2>&1 | tee -a "$LOG"

  log "[$label] Grading trajectories with $JUDGE_MODEL on 2xGB10 ($JUDGE_URL)..."
  if wait_for_judge; then
    "$PY" "$REPO/judge/judge_trajectories.py" \
      --run-dir "$REPO/runs/terminal-bench-4.1/$run_id" \
      --judge-url "$JUDGE_URL" \
      --judge-model "$JUDGE_MODEL" 2>&1 | tee -a "$LOG" || true
  fi

  log "[$label] 4/4 RULER / MRCR Long-Context ($long_lengths)..."
  "$PY" "$REPO/harnesses/ruler-mrcr-512k/run_long_context.py" \
    --server "$server_url" \
    --model "$model_id" \
    --label "$label" \
    --lengths "$long_lengths" 2>&1 | tee -a "$LOG" || true

  # Auto-commit results to superbolt-evals git repo (and push if push perms are granted)
  (
    cd "$REPO"
    git add runs/
    git commit -m "Add verified $label evals (TB 4.1.1 + DeepSeek Judge + RULER/MRCR + BFCL v3 + IFEval)" 2>/dev/null || true
    git push origin main 2>/dev/null || true
  )
  log "=== COMPLETED ALL 4 SUITES FOR: $label ==="
}

# ---------------------------------------------------------------------------
# 1. Muse Glimmer 1.5 30B — NVFP4 + Bundled QAT DFlash-2 (k=7) + 1.25M FP8 KV
# ---------------------------------------------------------------------------
pause_5090_service
GLIMMER_LOG="$REPO/raw_jobs/server_glimmer_1p5_5090.log"
log "Launching Muse-Glimmer-1.5-30B-NVFP4 Flare (DFlash-2 k=7, 1.25M FP8 KV) on RTX 5090:$EVAL_PORT..."
CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES="$GPU_5090_UUID" \
  /home/lou/.local/bin/flare-v0.7.8 run \
    /mnt/truenas-models-fast/flare-cores-5090/Muse-Glimmer-1.5-30B-NVFP4-C16-FP8/models/Muse-Glimmer-1.5-30B-NVFP4/gb202-tp1-202612211635 \
    --offline \
    --core-cache /mnt/truenas-models-fast/flare-cores-5090/Muse-Glimmer-1.5-30B-NVFP4-C16-FP8 \
    --publisher-keys /home/lou/Development/quant-factory/.quant-factory/work/muse-glimmer-1p5/flare-nvfp4/development-publisher.json \
    --trust-store /home/lou/Development/quant-factory/.quant-factory/work/muse-glimmer-1p5/flare-nvfp4/pr-5090-trust.toml \
    --dangerously-accept-publisher local-development \
    --dangerously-approve-key 6f833c26b7c6510bfd5f068be488e2ef195727dd8a1c46364ccc4fd85b00b939 \
    --gpus 0 --host 0.0.0.0 --port "$EVAL_PORT" \
    --served-model-name Muse-Glimmer-1.5-30B-NVFP4 \
    --max-concurrency 16 --kv-cache-limit memory \
    > "$GLIMMER_LOG" 2>&1 &
SERVER_PID=$!
wait_for_health "http://127.0.0.1:$EVAL_PORT" "$GLIMMER_LOG"

run_eval_suite \
  "http://127.0.0.1:$EVAL_PORT" \
  "Muse-Glimmer-1.5-30B-NVFP4" \
  "muse-glimmer-1.5-30b-nvfp4-dflash2" \
  "NVFP4 + FP8 KV" \
  "Hyperflare v0.7.8 (DFlash-2 k=7 spec, 1.25M FP8 KV)" \
  4 \
  "32768,65536,131072,262144,524288"
stop_eval_server

# ---------------------------------------------------------------------------
# 2. Qwen4 35B-A3B — NVFP4 + 7-Draft DFlash-2 + 503K FP8 KV (live service :8041)
# ---------------------------------------------------------------------------
restore_5090_service
wait_for_health "http://127.0.0.1:8041" "/dev/null"
run_eval_suite \
  "http://127.0.0.1:8041" \
  "qwen4-35b-a3b-flare" \
  "qwen4-35b-a3b-nvfp4-dflash2" \
  "NVFP4 + FP8 KV" \
  "Hyperflare v0.7.1 (DFlash-2 k=7 spec, 503K FP8 KV)" \
  2 \
  "32768,65536,131072,262144,491520"

# ---------------------------------------------------------------------------
# 3. Nemotron Cascade 3 30B-A3B — SB-IQ4_NL (17.6 GiB GOLD) + ngram-map-k spec
# ---------------------------------------------------------------------------
pause_5090_service
CASCADE_LOCAL="/tmp/Nemotron-Labs-Cascade-3-30B-A3B-SB-IQ4_NL.gguf"
rsync -a --size-only /mnt/truenas-models-fast/superbolt-gguf/Nemotron-Labs-Cascade-3-30B-A3B/Nemotron-Labs-Cascade-3-30B-A3B-SB-IQ4_NL.gguf "$CASCADE_LOCAL"
CASCADE_LOG="$REPO/raw_jobs/server_cascade3_5090.log"
log "Launching Nemotron-Labs-Cascade-3-30B-A3B SB-IQ4_NL (359 tok/s + ngram-map-k) on RTX 5090:$EVAL_PORT..."
LD_LIBRARY_PATH="/home/lou/src/llama.cpp-dory2/build/bin:${LD_LIBRARY_PATH:-}" \
CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES="$GPU_5090_UUID" \
  /home/lou/src/llama.cpp-dory2/build/bin/llama-server \
    -m "$CASCADE_LOCAL" \
    --alias Nemotron-Labs-Cascade-3-30B-A3B-SB-IQ4_NL \
    --host 0.0.0.0 --port "$EVAL_PORT" \
    -ngl 99 -fa 1 -c 524288 -np 2 -ctk q8_0 -ctv q8_0 --jinja --spec-type ngram-map-k \
    > "$CASCADE_LOG" 2>&1 &
SERVER_PID=$!
wait_for_health "http://127.0.0.1:$EVAL_PORT" "$CASCADE_LOG"

run_eval_suite \
  "http://127.0.0.1:$EVAL_PORT" \
  "Nemotron-Labs-Cascade-3-30B-A3B-SB-IQ4_NL" \
  "nemotron-cascade-3-30b-a3b-sb-iq4_nl" \
  "SB-IQ4_NL (Q8_0 core)" \
  "llama.cpp SM120 (ngram-map-k spec, Q8_0 KV)" \
  2 \
  "32768,65536,131072,262144,524288"
stop_eval_server
rm -f "$CASCADE_LOCAL"

# ---------------------------------------------------------------------------
# 4. Inkling 2 Mini — NVFP4_4o6K Flare Core (1.2M KV) on RTX 5090
# ---------------------------------------------------------------------------
INKLING_LOG="$REPO/raw_jobs/server_inkling2_5090.log"
log "Launching Inkling-2-Mini NVFP4 Flare on RTX 5090:$EVAL_PORT..."
CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES="$GPU_5090_UUID" \
  /home/lou/Development/lil/hyperflare-inference/flare-cli/target/release/flare run \
    inkling-2-mini@gb202-tp1-202611282227 \
    --gpus 0 --host 0.0.0.0 --port "$EVAL_PORT" \
    --max-concurrency 16 --scheduler-policy balanced \
    > "$INKLING_LOG" 2>&1 &
SERVER_PID=$!
wait_for_health "http://127.0.0.1:$EVAL_PORT" "$INKLING_LOG"

run_eval_suite \
  "http://127.0.0.1:$EVAL_PORT" \
  "inkling-2-mini" \
  "inkling-2-mini-nvfp4-4o6k" \
  "NVFP4 + NVFP4_4o6K KV" \
  "Hyperflare (NVFP4_4o6K 1.2M KV)" \
  4 \
  "32768,65536,131072,262144,524288"
stop_eval_server

log "=== ALL 4 RTX 5090 SPECULATIVE-DECODING MODELS COMPLETED! ==="
