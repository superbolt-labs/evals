#!/usr/bin/env bash
# SuperBolt Labs — High-Concurrency Popular SuperBolt GGUF Runner on DGX Spark GB10 (128 GiB, SM121a)
#
# Usage:
#   bash scripts/run_gb10_popular_ggufs.sh nemochonk-nano gx10-worker 192.168.0.141 8046
#   bash scripts/run_gb10_popular_ggufs.sh qwen4          gx10-head   192.168.0.140 8045
#
# Serves our exact published SuperBolt GGUFs with llama-server --kv-unified -c 524288 -np 6..8
# --kv-unified-per-slot 262144 -cb (dynamic shared KV pool + continuous batching + native MTP / ngram spec).
set -euo pipefail

MODEL_KEY="${1:?Usage: $0 <nemochonk-nano|qwen4> <host> <ip> <port>}"
TARGET_HOST="${2:?Missing SSH host (gx10-head or gx10-worker)}"
TARGET_IP="${3:?Missing IP (192.168.0.140 or 192.168.0.141)}"
PORT="${4:-8045}"

REPO="/home/lou/Development/superbolt-evals"
PY="/home/lou/Development/quant-factory/.venv/bin/python"
SUBSET="${SUBSET:-stratified20}"
LOG="$REPO/raw_jobs/gb10_${MODEL_KEY}_${TARGET_HOST}.log"
mkdir -p "$(dirname "$LOG")"

case "$MODEL_KEY" in
  nemochonk-nano)
    SRC_GGUF="/mnt/truenas-models-fast/superbolt-gguf/NemoChonk-Nano-95B-A7B-Preview/NemoChonk-Nano-95B-A7B-Preview-SB-IQ4_XS.gguf"
    DRAFT_GGUF="/mnt/truenas-models-fast/superbolt-gguf/NemoChonk-Nano-95B-A7B-Preview/mtp-NemoChonk-Nano-95B-A7B-Preview-native-BF16.gguf"
    LLAMA_DIR="/home/lou/src/llama.cpp-nemochonk/build/bin"
    ALIAS="NemoChonk-Nano-95B-A7B-Preview-SB-IQ4_XS"
    LABEL="nemochonk-nano-95b-a7b-sb-iq4_xs-gb10"
    QUANT="SB-IQ4_XS (50 GiB + Native BF16 MTP)"
    SPEC_FLAGS="-md /home/lou/work/eval_models/mtp-NemoChonk-Nano-95B-A7B-Preview-native-BF16.gguf -ngld 99 -ctkd q8_0 -ctvd q8_0 --spec-type draft-mtp --spec-draft-n-max 3"
    N_CONC=4
    ;;
  qwen4)
    SRC_GGUF="/mnt/truenas-models-fast/gguf/Qwen4-35B-A3B/SB-Q4_K_XL/Qwen4-35B-A3B-SB-Q4_K_XL.gguf"
    DRAFT_GGUF=""
    LLAMA_DIR="/home/lou/work/llama.cpp-sm121/bin"
    ALIAS="Qwen4-35B-A3B-SB-Q4_K_XL"
    LABEL="qwen4-35b-a3b-sb-q4_k_xl-unified-gb10"
    QUANT="SB-Q4_K_XL (32 GiB)"
    SPEC_FLAGS="--spec-type ngram-mod"
    N_CONC=6
    ;;
  *)
    echo "Unknown MODEL_KEY=$MODEL_KEY (expected nemochonk-nano or qwen4)" >&2
    exit 1
    ;;
esac

log() {
  echo "[SB-GB10-GGUF $(date '+%Y-%m-%d %H:%M:%S %Z')] $*" | tee -a "$LOG"
}

stop_remote() {
  ssh -o BatchMode=yes "$TARGET_HOST" "
    if [ -f /home/lou/work/eval_logs/llama_${PORT}.pid ]; then
      pid=\$(cat /home/lou/work/eval_logs/llama_${PORT}.pid || true)
      [ -n \"\$pid\" ] && kill -TERM \"\$pid\" 2>/dev/null || true
    fi
  " >/dev/null 2>&1 || true
}
trap stop_remote EXIT

FNAME="$(basename "$SRC_GGUF")"
DRAFT_SYNC=""
if [ -n "$DRAFT_GGUF" ]; then
  DRAFT_SYNC="rsync -a --size-only '$DRAFT_GGUF' '/home/lou/work/eval_models/$(basename "$DRAFT_GGUF")'"
fi

log "Staging & serving $ALIAS on $TARGET_HOST:$PORT (--kv-unified -c 524288 -np $N_CONC --kv-unified-per-slot 262144 -cb)..."
ssh -o BatchMode=yes "$TARGET_HOST" "
  set -euo pipefail
  mkdir -p /home/lou/work/eval_models /home/lou/work/eval_logs
  rsync -a --size-only '$SRC_GGUF' '/home/lou/work/eval_models/$FNAME'
  $DRAFT_SYNC
  if [ -f /home/lou/work/eval_logs/llama_${PORT}.pid ]; then
    old=\$(cat /home/lou/work/eval_logs/llama_${PORT}.pid || true)
    [ -n \"\$old\" ] && kill -TERM \"\$old\" 2>/dev/null || true
    sleep 2
  fi
  LLAMA_DIR='$LLAMA_DIR'
  nohup env LD_LIBRARY_PATH=\"\$LLAMA_DIR\" \
    \"\$LLAMA_DIR/llama-server\" \
    -m '/home/lou/work/eval_models/$FNAME' \
    --alias '$ALIAS' \
    --host 0.0.0.0 --port $PORT \
    -ngl 99 -fa 1 \
    --kv-unified -c 524288 -np $N_CONC --kv-unified-per-slot 262144 -cb \
    -ctk q8_0 -ctv q8_0 --jinja $SPEC_FLAGS \
    > '/home/lou/work/eval_logs/${ALIAS}_unified.log' 2>&1 < /dev/null &
  echo \$! > /home/lou/work/eval_logs/llama_${PORT}.pid
  for i in \$(seq 1 180); do
    if curl -sS http://127.0.0.1:$PORT/health 2>/dev/null | grep -q 'ok'; then
      echo 'HEALTHY'
      exit 0
    fi
    sleep 2
  done
  tail -n 30 '/home/lou/work/eval_logs/${ALIAS}_unified.log'
  exit 1
" 2>&1 | tee -a "$LOG"

SERVER_URL="http://$TARGET_IP:$PORT"

log "[$LABEL] 1/3 Official BFCL Hard Live Tool-Calling..."
"$PY" "$REPO/harnesses/bfcl-hard/run_bfcl_hard.py" \
  --server "$SERVER_URL" --model "$ALIAS" --label "$LABEL" --workers "$N_CONC" 2>&1 | tee -a "$LOG" || true

RUN_ID="$(date -u '+%Y%m%dT%H%M%SZ')_${LABEL}"
log "[$LABEL] 2/3 Terminal-Bench 4.1.1 ($SUBSET, SuperBoltPi, 256K ctx, compact @ 190K, 45m cap, n=$N_CONC)..."
"$PY" "$REPO/harnesses/terminal-bench-4.1/run_tb41.py" \
  --server "$SERVER_URL" \
  --model "$ALIAS" \
  --label "$LABEL" \
  --quant "$QUANT" \
  --runtime "llama.cpp SM121a (--kv-unified 512K, -np $N_CONC -cb, Q8_0 KV)" \
  --hardware "DGX Spark GB10 (128 GiB, SM121a)" \
  --subset "$SUBSET" \
  --context-window 262144 \
  --compact-at 190000 \
  --keep-recent 24000 \
  --max-output-tokens 32768 \
  --agent-timeout-sec 2700 \
  --n-concurrent "$N_CONC" \
  --chunk-size 5 \
  --run-id "$RUN_ID" 2>&1 | tee -a "$LOG"

log "[$LABEL] 3/3 Official OpenAI MRCR 8-Needle (32K -> 512K)..."
"$PY" "$REPO/harnesses/mrcr-512k/run_mrcr.py" \
  --server "$SERVER_URL" --model "$ALIAS" --label "$LABEL" --per-bucket 4 2>&1 | tee -a "$LOG" || true

(
  cd "$REPO"
  git add runs/
  git commit -m "eval($label): TB 4.1.1 + Official MRCR 512K + BFCL Hard Live (popular GB10 GGUF)" 2>/dev/null || true
  git push origin main 2>/dev/null || true
)
log "=== COMPLETED $LABEL ON $TARGET_HOST (READY FOR BATCH DEEPSEEK JUDGE) ==="
