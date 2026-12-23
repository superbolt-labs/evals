#!/usr/bin/env bash
# Run Qwen4-35B-A3B (SB-Q4_K_XL 32 GiB, 2x256K Q8_0 KV, ngram-mod spec) on gx10-head (:8045)
# in parallel with RTX 5090 (Muse Glimmer 1.5) and gx10-worker (Mistral 5 Nano)!
# Batch-judged afterward by DeepSeek-V4.1-Flash-1214 on 2xGB10 (zero idle judge GPU waste).
set -euo pipefail

REPO="/home/lou/Development/superbolt-evals"
PY="/home/lou/Development/quant-factory/.venv/bin/python"
HEAD_HOST="gx10-head"
HEAD_IP="192.168.0.140"
PORT="8045"
LABEL="qwen4-35b-a3b-sb-q4_k_xl-gb10"
ALIAS="Qwen4-35B-A3B-SB-Q4_K_XL"
SRC_GGUF="/mnt/truenas-models-fast/gguf/Qwen4-35B-A3B/SB-Q4_K_XL/Qwen4-35B-A3B-SB-Q4_K_XL.gguf"
SUBSET="${SUBSET:-stratified20}"
LOG="$REPO/raw_jobs/gb10_head_qwen4.log"
mkdir -p "$(dirname "$LOG")"

log() {
  echo "[SB-GB10-QWEN4 $(date '+%Y-%m-%d %H:%M:%S %Z')] $*" | tee -a "$LOG"
}

stop_remote() {
  ssh -o BatchMode=yes "$HEAD_HOST" "
    if [ -f /home/lou/work/eval_logs/llama_${PORT}.pid ]; then
      pid=\$(cat /home/lou/work/eval_logs/llama_${PORT}.pid || true)
      [ -n \"\$pid\" ] && kill -TERM \"\$pid\" 2>/dev/null || true
    fi
  " >/dev/null 2>&1 || true
}
trap stop_remote EXIT

serve_qwen4() {
  local ctx_total="$1"
  local np_slots="$2"
  local fname
  fname="$(basename "$SRC_GGUF")"
  log "Staging & serving $ALIAS on $HEAD_HOST:$PORT (ctx=$ctx_total, np=$np_slots)..."
  ssh -o BatchMode=yes "$HEAD_HOST" "
    set -euo pipefail
    mkdir -p /home/lou/work/eval_models /home/lou/work/eval_logs
    find /home/lou/work/eval_models -maxdepth 1 -type f -name '*.gguf' ! -name '$fname' -delete
    rsync -a --size-only '$SRC_GGUF' '/home/lou/work/eval_models/$fname'
    if [ -f /home/lou/work/eval_logs/llama_${PORT}.pid ]; then
      old=\$(cat /home/lou/work/eval_logs/llama_${PORT}.pid || true)
      [ -n \"\$old\" ] && kill -TERM \"\$old\" 2>/dev/null || true
      sleep 2
    fi
    nohup env LD_LIBRARY_PATH=/home/lou/work/llama.cpp-sm121/bin \
      /home/lou/work/llama.cpp-sm121/bin/llama-server \
      -m '/home/lou/work/eval_models/$fname' \
      --alias '$ALIAS' \
      --host 0.0.0.0 --port $PORT \
      -ngl 99 -fa 1 -c '$ctx_total' -np '$np_slots' -ctk q8_0 -ctv q8_0 --jinja --spec-type ngram-mod \
      > '/home/lou/work/eval_logs/${ALIAS}_np${np_slots}.log' 2>&1 < /dev/null &
    echo \$! > /home/lou/work/eval_logs/llama_${PORT}.pid
    for i in \$(seq 1 120); do
      if curl -sS http://127.0.0.1:$PORT/health 2>/dev/null | grep -q 'ok'; then
        echo 'HEALTHY'
        exit 0
      fi
      sleep 2
    done
    tail -n 30 '/home/lou/work/eval_logs/${ALIAS}_np${np_slots}.log'
    exit 1
  " 2>&1 | tee -a "$LOG"
}

SERVER_URL="http://$HEAD_IP:$PORT"
serve_qwen4 524288 2

log "[$LABEL] 1/4 BFCL v3 Agentic Tool Calling..."
"$PY" "$REPO/harnesses/bfcl-v3-tool-calling/run_bfcl_agentic.py" \
  --server "$SERVER_URL" --model "$ALIAS" --label "$LABEL" 2>&1 | tee -a "$LOG" || true

log "[$LABEL] 2/4 IFEval Instruction Following..."
"$PY" "$REPO/harnesses/ifeval-instruction-following/run_ifeval.py" \
  --server "$SERVER_URL" --model "$ALIAS" --label "$LABEL" 2>&1 | tee -a "$LOG" || true

RUN_ID="$(date -u '+%Y%m%dT%H%M%SZ')_${LABEL}"
log "[$LABEL] 3/4 Terminal-Bench 4.1.1 ($SUBSET, SuperBoltPi, 256K ctx, compact @ 190K, 45m timeout, n=2)..."
"$PY" "$REPO/harnesses/terminal-bench-4.1/run_tb41.py" \
  --server "$SERVER_URL" \
  --model "$ALIAS" \
  --label "$LABEL" \
  --quant "SB-Q4_K_XL" \
  --runtime "llama.cpp SM121a (Q8_0 KV, ngram-mod spec)" \
  --hardware "DGX Spark GB10 (128 GiB, SM121a)" \
  --subset "$SUBSET" \
  --context-window 262144 \
  --compact-at 190000 \
  --keep-recent 24000 \
  --max-output-tokens 32768 \
  --agent-timeout-sec 2700 \
  --n-concurrent 2 \
  --chunk-size 10 \
  --run-id "$RUN_ID" 2>&1 | tee -a "$LOG"

log "[$LABEL] 4/4 Switching gx10-head:$PORT to single-slot 512K for RULER/MRCR 32K -> 512K..."
serve_qwen4 524288 1
"$PY" "$REPO/harnesses/ruler-mrcr-512k/run_long_context.py" \
  --server "$SERVER_URL" \
  --model "$ALIAS" \
  --label "$LABEL" \
  --lengths "32768,65536,131072,262144,524288" 2>&1 | tee -a "$LOG" || true

(
  cd "$REPO"
  git add runs/
  git commit -m "Add $LABEL evals (TB 4.1.1 + RULER/MRCR 512K + BFCL v3 + IFEval, pending DeepSeek batch judge)" 2>/dev/null || true
  git push origin main 2>/dev/null || true
)
log "=== COMPLETED QWEN4 ON GX10-HEAD (READY FOR BATCH DEEPSEEK JUDGE) ==="
