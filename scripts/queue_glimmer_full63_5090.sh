#!/usr/bin/env bash
# Wait cleanly for run_5090_popular_ggufs_n1.sh (Cascade-3 + Inkling-2-Mini) to finish,
# then complete the remaining 43 CPU tasks (Chunks 5-13) of full Terminal-Bench 4.1.1 (63 tasks total)
# for Muse-Glimmer-1.5-30B-SB-Q4_K_XL (n=1, xhigh, 75m cap, -ub 256, chmod a+rX),
# reusing already-completed Chunks 1-4 (6/20 = 30.0%) and exporting a unified 63-task REPORT.md!
set -euo pipefail

REPO="/home/lou/Development/superbolt-evals"
PY="/home/lou/Development/quant-factory/.venv/bin/python"
LLAMA_BIN="/home/lou/src/llama.cpp-dory2/build/bin/llama-server"
LLAMA_LIB="/home/lou/src/llama.cpp-dory2/build/bin"
GPU_5090_UUID="GPU-35dfc2ac-df90-94b0-0095-36bdb4fb5f13"
EVAL_PORT=8045

SRC_GGUF="/mnt/truenas-models-fast/superbolt-gguf/Muse-Glimmer-1.5-30B/Muse-Glimmer-1.5-30B-SB-Q4_K_XL.gguf"
LOCAL_GGUF="/tmp/Muse-Glimmer-1.5-30B-SB-Q4_K_XL.gguf"
ALIAS="Muse-Glimmer-1.5-30B-SB-Q4_K_XL"
LABEL="muse-glimmer-1.5-30b-sb-q4_k_xl-n1-xhigh-5090"
RUN_ID="20261223T211501Z_muse-glimmer-1.5-30b-sb-q4_k_xl-n1-xhigh-5090"
LOG="$REPO/raw_jobs/queue_glimmer_full63_5090.log"
SRV_LOG="$REPO/raw_jobs/server_${LABEL}_full63.log"
mkdir -p "$(dirname "$LOG")"

SERVER_PID=""
PAUSED_QWEN4=0

log() {
  echo "[SB-GLIMMER-FULL63 $(date '+%Y-%m-%d %H:%M:%S %Z')] $*" | tee -a "$LOG"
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
  rm -f "$LOCAL_GGUF"
  if [ "$PAUSED_QWEN4" -eq 1 ]; then
    log "Restoring qwen4-35b-a3b-5090-flare.service & lil-pr-factory-review-fixer.timer..."
    systemctl --user start qwen4-35b-a3b-5090-flare.service 2>/dev/null || true
    systemctl --user start lil-pr-factory-review-fixer.timer 2>/dev/null || true
    PAUSED_QWEN4=0
  fi
}
trap restore_5090 EXIT

log "Queued behind run_5090_popular_ggufs_n1.sh (Cascade-3 + Inkling-2-Mini)..."
while pgrep -f "[r]un_5090_popular_ggufs_n1.sh" >/dev/null 2>&1; do
  sleep 60
done
log "RTX 5090 queue finished! Starting Muse-Glimmer-1.5-30B-SB-Q4_K_XL Full 63-Task TB 4.1.1 (Chunks 5-13, remaining 43 tasks)..."

systemctl --user stop lil-pr-factory-review-fixer.timer 2>/dev/null || true
systemctl --user stop qwen4-35b-a3b-5090-flare.service 2>/dev/null || true
PAUSED_QWEN4=1
sleep 3

rsync -a --size-only "$SRC_GGUF" "$LOCAL_GGUF"

LD_LIBRARY_PATH="${LLAMA_LIB}:${LD_LIBRARY_PATH:-}" \
CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES="$GPU_5090_UUID" \
  "$LLAMA_BIN" \
    -m "$LOCAL_GGUF" \
    --alias "$ALIAS" \
    --host 0.0.0.0 --port "$EVAL_PORT" \
    -ngl 99 -fa 1 \
    -c 524288 -np 1 -ub 256 \
    -ctk q8_0 -ctv q8_0 --jinja --spec-type ngram-mod \
    > "$SRV_LOG" 2>&1 &
SERVER_PID=$!

for i in $(seq 1 180); do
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
  --quant "SB-Q4_K_XL (19 GiB)" \
  --runtime "llama.cpp SM120 (-c 524288, -np 1 single-slot, -ub 256, Q8_0 KV, ngram-mod)" \
  --hardware "RTX 5090 (32 GiB, SM120)" \
  --subset full63_cpu \
  --context-window 262144 \
  --compact-at 190000 \
  --keep-recent 24000 \
  --max-output-tokens 32768 \
  --reasoning-effort xhigh \
  --agent-timeout-sec 4500 \
  --n-concurrent 1 \
  --chunk-size 5 \
  --prune-images \
  --run-id "$RUN_ID" 2>&1 | tee -a "$LOG"

cd "$REPO"
git add runs/
git commit -m "eval(muse-glimmer-1.5-30b-sb-q4_k_xl-n1-xhigh-5090): COMPLETE full 63-task Terminal-Bench 4.1.1 (n=1, xhigh, 75m cap)" 2>/dev/null || true
git push origin main 2>/dev/null || true

# Run SuperBolt BF16-vs-Quant Regression Gate & Top-of-Card HF Infographic Publisher
# (Auto-publishes ONLY if gate passes; holds & writes root-cause triage report on significant loss!)
log "Running SuperBolt BF16-vs-Quant Regression Gate & Top-of-Card Infographic Publisher..."
"$PY" /home/lou/Development/quant-factory/scripts/publish_agentic_benchmark_card.py \
  --model-key "meta-models/Muse-Glimmer-1.5-30B" \
  --model-title "Muse-Glimmer-1.5-30B" \
  --hf-repo "superbolt-labs/Muse-Glimmer-1.5-30B-GGUF" \
  --quant-label "SB-Q4_K_XL" \
  --quant-size-gib 18.9 \
  --hardware "RTX 5090 (SM120)" \
  --staging-dir "/home/lou/Development/quant-factory/reports/release_staging/Muse-Glimmer-1.5-30B-GGUF" \
  --tb41-summary "$REPO/runs/terminal-bench-4.1/${RUN_ID}/summary.json" \
  --bfcl-summary "$REPO/runs/bfcl-hard/20261223T065957Z_muse-glimmer-1.5-30b-sb-q4_k_xl-n1-5090/summary.json" \
  --mrcr-summary "$REPO/runs/mrcr-512k/20261223T061520Z_muse-glimmer-1.5-30b-sb-q4_k_xl-5090/summary.json" \
  --require-full-tb41 \
  --publish 2>&1 | tee -a "$LOG" || log "HOLD_FOR_INVESTIGATION: HF upload blocked by regression gate — inspect eval_gate/agentic_diagnosis_required.md!"

log "=== COMPLETE: Muse-Glimmer-1.5-30B-SB-Q4_K_XL Full 63-Task Terminal-Bench 4.1.1! ==="
