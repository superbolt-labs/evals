#!/usr/bin/env bash
# Run Mistral 5 Nano (NemoChonk-Nano-95B-A7B TrellisMX 3bpw + Native MTP-3 Flare Core) on gx10-worker (:8046)
# in parallel with RTX 5090 (Muse Glimmer 1.5) and gx10-head (Qwen4)!
# Batch-judged afterward by DeepSeek-V4.1-Flash-1214 on 2xGB10 (zero idle judge GPU waste).
set -euo pipefail

REPO="/home/lou/Development/superbolt-evals"
PY="/home/lou/Development/quant-factory/.venv/bin/python"
WORKER_HOST="gx10-worker"
WORKER_IP="192.168.0.141"
PORT="8046"
LABEL="mistral-5-nano-95b-a7b-trellismx-3bpw-mtp3"
SUBSET="${SUBSET:-stratified20}"
LOG="$REPO/raw_jobs/gb10_worker_mistral_nano.log"
mkdir -p "$(dirname "$LOG")"

log() {
  echo "[SB-GB10-NANO $(date '+%Y-%m-%d %H:%M:%S %Z')] $*" | tee -a "$LOG"
}

stop_remote() {
  ssh -o BatchMode=yes "$WORKER_HOST" "
    if [ -f /home/lou/work/eval_logs/flare_${PORT}.pid ]; then
      pid=\$(cat /home/lou/work/eval_logs/flare_${PORT}.pid || true)
      [ -n \"\$pid\" ] && kill -TERM \"\$pid\" 2>/dev/null || true
    fi
  " >/dev/null 2>&1 || true
}
trap stop_remote EXIT

log "Launching Mistral 5 Nano (TrellisMX 3bpw + Native MTP-3 Flare Core) on $WORKER_HOST:$PORT..."
ssh -o BatchMode=yes "$WORKER_HOST" "
  set -euo pipefail
  mkdir -p /home/lou/work/eval_logs
  if [ -f /home/lou/work/eval_logs/flare_${PORT}.pid ]; then
    old=\$(cat /home/lou/work/eval_logs/flare_${PORT}.pid || true)
    [ -n \"\$old\" ] && kill -TERM \"\$old\" 2>/dev/null || true
    sleep 2
  fi
  ROOT=/home/lou/work/nano-trellismx-flare
  CORE=\"\$ROOT/cores/models/checkpoint-k3-native-mtp-local/gb10-tp1-202612182029\"
  FPR=\$(python3 -c 'import hashlib,json; p=json.load(open(\"/home/lou/work/nano-trellismx-flare/development-publisher.json\"))[0]; print(hashlib.sha256(bytes(p[\"public_key\"])).hexdigest())')
  nohup \"\$ROOT/target/release/flare\" run \"\$CORE\" \
    --config \"\$ROOT/export-k3-native-mtp.toml\" \
    --host 0.0.0.0 --port $PORT --no-advertise --offline --gpus 0 \
    --max-concurrency 2 --kv-cache-limit memory --mtp-draft-tokens 3 \
    --served-model-name Mistral-5-Nano-TrellisMX-3bpw \
    --publisher-keys \"\$ROOT/development-publisher.json\" \
    --trust-store \"\$ROOT/local-trust.json\" \
    --dangerously-approve-key \"\$FPR\" \
    --dangerously-accept-publisher local-development \
    > /home/lou/work/eval_logs/mistral_nano_${PORT}.log 2>&1 < /dev/null &
  echo \$! > /home/lou/work/eval_logs/flare_${PORT}.pid
  for i in \$(seq 1 180); do
    if curl -sS http://127.0.0.1:$PORT/v1/models 2>/dev/null | grep -q '\"data\"'; then
      echo 'HEALTHY'
      curl -sS http://127.0.0.1:$PORT/v1/models
      exit 0
    fi
    sleep 2
  done
  tail -n 30 /home/lou/work/eval_logs/mistral_nano_${PORT}.log
  exit 1
" 2>&1 | tee -a "$LOG"

SERVER_URL="http://$WORKER_IP:$PORT"
MODEL_ID="Mistral-5-Nano-TrellisMX-3bpw"

log "[$LABEL] 1/4 BFCL v3 Agentic Tool Calling..."
"$PY" "$REPO/harnesses/bfcl-v3-tool-calling/run_bfcl_agentic.py" \
  --server "$SERVER_URL" --model "$MODEL_ID" --label "$LABEL" 2>&1 | tee -a "$LOG" || true

log "[$LABEL] 2/4 IFEval Instruction Following..."
"$PY" "$REPO/harnesses/ifeval-instruction-following/run_ifeval.py" \
  --server "$SERVER_URL" --model "$MODEL_ID" --label "$LABEL" 2>&1 | tee -a "$LOG" || true

RUN_ID="$(date -u '+%Y%m%dT%H%M%SZ')_${LABEL}"
log "[$LABEL] 3/4 Terminal-Bench 4.1.1 ($SUBSET, SuperBoltPi, 256K ctx, compact @ 190K, 45m timeout, n=2)..."
"$PY" "$REPO/harnesses/terminal-bench-4.1/run_tb41.py" \
  --server "$SERVER_URL" \
  --model "$MODEL_ID" \
  --label "$LABEL" \
  --quant "TrellisMX 3.0bpw + Native MTP-3" \
  --runtime "Hyperflare GB10 (TrellisMX + Native MTP-3 spec)" \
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

log "[$LABEL] 4/4 RULER / MRCR Long-Context (32K -> 512K)..."
"$PY" "$REPO/harnesses/ruler-mrcr-512k/run_long_context.py" \
  --server "$SERVER_URL" \
  --model "$MODEL_ID" \
  --label "$LABEL" \
  --lengths "32768,65536,131072,262144,524288" 2>&1 | tee -a "$LOG" || true

(
  cd "$REPO"
  git add runs/
  git commit -m "Add $LABEL evals (TB 4.1.1 + RULER/MRCR 512K + BFCL v3 + IFEval, pending DeepSeek batch judge)" 2>/dev/null || true
  git push origin main 2>/dev/null || true
)
log "=== COMPLETED MISTRAL 5 NANO ON GX10-WORKER (READY FOR BATCH DEEPSEEK JUDGE) ==="
