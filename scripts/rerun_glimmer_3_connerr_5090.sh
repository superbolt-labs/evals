#!/usr/bin/env bash
# Targeted 3x-timeout (225m = 13,500s) + Pi 0.85.1 rerun for the 3 Muse-Glimmer-1.5-30B-SB-Q4_K_XL
# Terminal-Bench 4.1.1 tasks whose previous runs terminated with API "Connection error." / "terminated"
# (rs-archive-clone, photonic-waveguide-routing, uefi-bootkit).
#
# Queues cleanly behind run_gemma4_qat_and_remeasure_5090.py on RTX 5090, stages GGUF to local NVMe
# /tmp/ (auto-cleaned on EXIT, zero NFSv3 mmap drops), merges into full63, pushes to superbolt-labs/evals,
# and invokes the tightened >=95% relative-retention gate before touching Hugging Face.
set -euo pipefail

REPO="/home/lou/Development/superbolt-evals"
PY="/home/lou/Development/quant-factory/.venv/bin/python"
LLAMA_BIN="/home/lou/src/llama.cpp-sm120/build/bin/llama-server"
LLAMA_LIB="/home/lou/src/llama.cpp-sm120/build/bin"
GPU_5090_UUID="GPU-35dfc2ac-df90-94b0-0095-36bdb4fb5f13"
EVAL_PORT=8045

if [ -f "/mnt/truenas-models-fast/superbolt-gguf/Muse-Glimmer-1.5-30B/Muse-Glimmer-1.5-30B-SB-Q4_K_XL.gguf" ]; then
  SRC_GGUF="/mnt/truenas-models-fast/superbolt-gguf/Muse-Glimmer-1.5-30B/Muse-Glimmer-1.5-30B-SB-Q4_K_XL.gguf"
else
  SRC_GGUF="/home/lou/TrueNAS-Models-ReadOnly/superbolt-gguf/Muse-Glimmer-1.5-30B/Muse-Glimmer-1.5-30B-SB-Q4_K_XL.gguf"
fi

ALIAS="Muse-Glimmer-1.5-30B-SB-Q4_K_XL"
LABEL="muse-glimmer-1.5-30b-sb-q4_k_xl-retry3connerr-3x-5090"
BASE_RUN_ID="20261223T211501Z_muse-glimmer-1.5-30b-sb-q4_k_xl-n1-xhigh-5090"
RETRY_RUN_ID="${RETRY_RUN_ID:-$(date -u +%Y%m%dT%H%M%SZ)_${LABEL}}"
SUBSET_FILE="$REPO/harnesses/terminal-bench-4.1/subsets/glimmer_3_connerr.txt"
LOG="$REPO/raw_jobs/rerun_glimmer_3_connerr_5090.log"
SRV_LOG="$REPO/raw_jobs/server_${LABEL}.log"
STAGE_GGUF="/tmp/Muse-Glimmer-1.5-30B-SB-Q4_K_XL.gguf"
mkdir -p "$(dirname "$LOG")"

SERVER_PID=""
PAUSED_QWEN4=0

log() {
  echo "[SB-GLIMMER-CONNERR-3X $(date '+%Y-%m-%d %H:%M:%S %Z')] $*" | tee -a "$LOG"
}

stop_eval_server() {
  if [ -n "$SERVER_PID" ] && kill -0 "$SERVER_PID" 2>/dev/null; then
    kill -TERM "$SERVER_PID" 2>/dev/null || true
    for _ in $(seq 1 15); do kill -0 "$SERVER_PID" 2>/dev/null || break; sleep 1; done
    kill -KILL "$SERVER_PID" 2>/dev/null || true
  fi
  SERVER_PID=""
  sleep 2
}

restore_5090() {
  stop_eval_server
  rm -f "$STAGE_GGUF" "${STAGE_GGUF}.part" 2>/dev/null || true
  if [ "$PAUSED_QWEN4" -eq 1 ]; then
    log "Restoring qwen4-35b-a3b-5090-flare.service & lil-pr-factory-review-fixer.timer..."
    systemctl --user start qwen4-35b-a3b-5090-flare.service 2>/dev/null || true
    systemctl --user start lil-pr-factory-review-fixer.timer 2>/dev/null || true
    PAUSED_QWEN4=0
  fi
}
trap restore_5090 EXIT

log "Queued 3 connection-error-killed tasks (rs-archive-clone, photonic-waveguide-routing, uefi-bootkit) [RETRY_RUN_ID=${RETRY_RUN_ID}]..."

while pgrep -f "run_gemma4_qat_and_remeasure_5090.py" >/dev/null 2>&1; do
  log "Waiting for Gemma 4 SM120 re-measure & QAT pipeline to release RTX 5090 (rechecking in 60s)..."
  sleep 60
done

FREE_TMP_MB=$(df -Pm /tmp | awk 'NR==2 {print $4}')
MODEL_PATH="$SRC_GGUF"
LOAD_MODE_ARGS=(--load-mode none)
if [ "${FREE_TMP_MB:-0}" -ge 28000 ]; then
  log "RTX 5090 queue clear! /tmp has ${FREE_TMP_MB} MiB free — staging ${SRC_GGUF} sequentially to local NVMe ${STAGE_GGUF}..."
  cp -f "$SRC_GGUF" "${STAGE_GGUF}.part" && mv -f "${STAGE_GGUF}.part" "$STAGE_GGUF"
  MODEL_PATH="$STAGE_GGUF"
  LOAD_MODE_ARGS=()
else
  log "RTX 5090 queue clear! /tmp has only ${FREE_TMP_MB} MiB free (<28 GiB) — loading ${SRC_GGUF} directly with --load-mode none (0 GiB /tmp, sequential 1-shot VRAM load, zero NFS mmap stalls)..."
fi

systemctl --user stop lil-pr-factory-review-fixer.timer 2>/dev/null || true
systemctl --user stop qwen4-35b-a3b-5090-flare.service 2>/dev/null || true
PAUSED_QWEN4=1
sleep 2

log "Launching unified SM120 llama-server on RTX 5090 (${MODEL_PATH}, -c 262144, -np 1)..."
LD_LIBRARY_PATH="${LLAMA_LIB}:${LD_LIBRARY_PATH:-}" \
CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES="$GPU_5090_UUID" \
  "$LLAMA_BIN" \
    -m "$MODEL_PATH" \
    "${LOAD_MODE_ARGS[@]}" \
    --alias "$ALIAS" \
    --host 0.0.0.0 --port "$EVAL_PORT" \
    -ngl 99 -fa 1 \
    -c 262144 -np 1 -ub 256 \
    -ctk q8_0 -ctv q8_0 --jinja --spec-type ngram-mod \
    > "$SRV_LOG" 2>&1 &
SERVER_PID=$!

for i in $(seq 1 120); do
  if curl -fsS --max-time 2 "http://127.0.0.1:${EVAL_PORT}/health" 2>/dev/null | grep -q '"ok"'; then
    log "Server healthy (HTTP 200 ok) after $((i*2))s"
    break
  fi
  sleep 2
done
curl -fsS --max-time 5 "http://127.0.0.1:${EVAL_PORT}/health" | grep -q '"ok"'

"$PY" "$REPO/harnesses/terminal-bench-4.1/run_tb41.py" \
  --server "http://127.0.0.1:${EVAL_PORT}" \
  --model "$ALIAS" \
  --label "$LABEL" \
  --quant "SB-Q4_K_XL (18.9 GiB)" \
  --runtime "llama.cpp SM120 unified (-c 262144, -np 1 single-slot, -ub 256, Q8_0 KV, ngram-mod, local NVMe)" \
  --hardware "RTX 5090 (32 GiB, SM120)" \
  --subset "$SUBSET_FILE" \
  --context-window 262144 \
  --compact-at 190000 \
  --keep-recent 24000 \
  --max-output-tokens 32768 \
  --reasoning-effort xhigh \
  --pi-version 0.85.1 \
  --agent-timeout-sec 4500 \
  --agent-timeout-multiplier 3.0 \
  --n-concurrent 1 \
  --chunk-size 1 \
  --prune-images \
  --run-id "$RETRY_RUN_ID" 2>&1 | tee -a "$LOG"

log "Merging 3 repaired connection-error tasks into full63 run ${BASE_RUN_ID}..."
"$PY" "$REPO/harnesses/terminal-bench-4.1/merge_retry_run.py" \
  --base-run-dir "$REPO/runs/terminal-bench-4.1/${BASE_RUN_ID}" \
  --retry-run-dir "$REPO/runs/terminal-bench-4.1/${RETRY_RUN_ID}" 2>&1 | tee -a "$LOG"

cd "$REPO"
git add runs/ harnesses/terminal-bench-4.1/ scripts/rerun_glimmer_3_connerr_5090.sh
git commit -m "eval(muse-glimmer-1.5-30b-sb-q4_k_xl): rerun 3 API connection-error tasks on local NVMe and classify terminal API errors as INFRA_ERROR" 2>/dev/null || true
git push origin main 2>/dev/null || true

log "Running SuperBolt BF16-vs-Quant Regression Gate (>=95% relative retention + trace watchdog)..."
"$PY" /home/lou/Development/quant-factory/scripts/publish_agentic_benchmark_card.py \
  --model-key "meta-models/Muse-Glimmer-1.5-30B" \
  --model-title "Muse-Glimmer-1.5-30B" \
  --hf-repo "superbolt-labs/Muse-Glimmer-1.5-30B-GGUF" \
  --quant-label "SB-Q4_K_XL" \
  --quant-size-gib 18.9 \
  --hardware "RTX 5090 & DGX Spark GB10" \
  --staging-dir "/home/lou/Development/quant-factory/reports/release_staging/Muse-Glimmer-1.5-30B-GGUF" \
  --tb41-summary "$REPO/runs/terminal-bench-4.1/${BASE_RUN_ID}/summary.json" \
  --bfcl-summary "$REPO/runs/bfcl-hard/20261223T065957Z_muse-glimmer-1.5-30b-sb-q4_k_xl-n1-5090/summary.json" \
  --mrcr-summary "$REPO/runs/mrcr-512k/20261225T092605Z_muse-glimmer-1.5-30b-sb-q4_k_xl-max32k-gb10/summary.json" \
  --require-full-tb41 \
  --publish 2>&1 | tee -a "$LOG" || log "HOLD_FOR_INVESTIGATION: HF upload blocked by >=95% relative-retention gate — inspect eval_gate/agentic_diagnosis_required.md!"

log "=== COMPLETE: Muse-Glimmer-1.5-30B-SB-Q4_K_XL 3 Connection-Error Task Rerun & Gate Check! ==="
