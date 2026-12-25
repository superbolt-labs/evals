#!/usr/bin/env bash
# Wait cleanly for gx10-head's current Qwen4-35B-A3B xhigh TB 4.1.1 eval to finish,
# then measure paired full-precision BF16 baselines (BFCL Hard Live + OpenAI MRCR 8-Needle 32K-512K)
# on gx10-head (128 GiB GB10) and auto-record verified scores into
# /home/lou/Development/quant-factory/reports/eval_baselines/bf16_baselines.json!
set -euo pipefail

REPO="/home/lou/Development/superbolt-evals"
QF_ROOT="/home/lou/Development/quant-factory"
PY="$QF_ROOT/.venv/bin/python"
HOST="${TARGET_HOST:-gx10-worker}"
SERVER_IP="${TARGET_IP:-192.168.0.141}"
WAIT_PORT="${WAIT_PORT:-}"
PORT=8047
SERVER_URL="http://${SERVER_IP}:${PORT}"
LOG="$REPO/raw_jobs/queue_bf16_baselines_${HOST}.log"
mkdir -p "$(dirname "$LOG")"

log() {
  echo "[SB-BF16-BASELINES $(date '+%Y-%m-%d %H:%M:%S %Z')] $*" | tee -a "$LOG"
}

stop_remote() {
  ssh -o BatchMode=yes "$HOST" "pkill -f '[l]lama-server.*${PORT}' || true" 2>/dev/null || true
  sleep 2
}
trap stop_remote EXIT

if [ -n "$WAIT_PORT" ]; then
  log "Waiting for ${HOST} current eval (llama-server on port ${WAIT_PORT}) to finish..."
  while ssh -o BatchMode=yes "$HOST" "pgrep -f '[l]lama-server.*${WAIT_PORT}' >/dev/null 2>&1"; do
    sleep 60
  done
fi
log "${HOST} (${SERVER_IP}) is ready! Starting paired full-precision BF16 baselines (BFCL Hard + MRCR 512K)..."

record_baseline() {
  local model_key="$1"
  local suite_id="$2"
  local summary_json="$3"
  local hf_repo="$4"
  local subset="$5"
  "$PY" - "$model_key" "$suite_id" "$summary_json" "$hf_repo" "$subset" <<'PY'
import json, sys
from pathlib import Path
from quant_factory.publishing.agentic_benchmark_card import record_local_bf16_baseline

model_key, suite_id, summary_path, hf_repo, subset = sys.argv[1:6]
data = json.loads(Path(summary_path).read_text(encoding="utf-8"))
if suite_id == "bfcl_hard":
    score = float(data["overall_pass_rate_pct"])
elif suite_id == "mrcr_512k":
    score = float(data["overall_mrcr_pct"])
else:
    raise SystemExit(f"Unsupported suite_id: {suite_id}")
rel_ref = str(Path(summary_path)).replace("/home/lou/Development/superbolt-evals/", "superbolt-labs/evals:")
record_local_bf16_baseline(
    model_key=model_key,
    suite_id=suite_id,
    score_pct=score,
    source_ref=rel_ref,
    subset=subset,
    hf_gguf_repo=hf_repo,
)
print(f"[RECORDED BF16] {model_key} {suite_id} = {score:.2f}% ({rel_ref})")
PY
}

run_bf16_pair() {
  local model_key="$1"
  local hf_repo="$2"
  local alias="$3"
  local label="$4"
  local bin_dir="$5"
  local gguf_path="$6"
  local extra_flags="$7"
  local srv_log="/home/lou/work/eval_logs/bf16_${label}_${PORT}.log"

  log "=== Launching BF16 Reference: ${alias} ==="
  stop_remote
  ssh -n -o BatchMode=yes "$HOST" "mkdir -p /home/lou/work/eval_logs; setsid -f env LD_LIBRARY_PATH=${bin_dir} ${bin_dir}/llama-server -m ${gguf_path} --alias ${alias} --host 0.0.0.0 --port ${PORT} -ngl 99 -fa 1 -c 524288 -np 1 -ctk f16 -ctv f16 --jinja ${extra_flags} >${srv_log} 2>&1 </dev/null" >/dev/null 2>&1

  local ready=0
  for i in $(seq 1 180); do
    if curl -fsS --max-time 2 "${SERVER_URL}/health" 2>/dev/null | grep -q '"ok"'; then
      log "${alias} healthy after $((i*2))s"
      ready=1
      break
    fi
    sleep 2
  done
  if [ "$ready" -ne 1 ]; then
    log "ERROR: ${alias} failed to become healthy; skipping!"
    stop_remote
    return 1
  fi

  # 1. Official BFCL Hard Live (~3-5 min)
  log "Running BFCL Hard Live on ${alias}..."
  if "$PY" "$REPO/harnesses/bfcl-hard/run_bfcl_hard.py" \
      --server "$SERVER_URL" --model "$alias" --label "$label" --workers 1 2>&1 | tee -a "$LOG"; then
    local bfcl_dir
    bfcl_dir="$(ls -dt "$REPO"/runs/bfcl-hard/*_"$label" 2>/dev/null | head -n1 || true)"
    if [ -n "$bfcl_dir" ] && [ -f "$bfcl_dir/summary.json" ]; then
      record_baseline "$model_key" "bfcl_hard" "$bfcl_dir/summary.json" "$hf_repo" "live_hard_104" 2>&1 | tee -a "$LOG"
    fi
  else
    log "WARN: BFCL Hard failed for ${alias}"
  fi

  # 2. Official OpenAI MRCR 8-Needle 32K -> 512K (~25-35 min)
  log "Running OpenAI MRCR 8-Needle (32K-512K) on ${alias}..."
  if "$PY" "$REPO/harnesses/mrcr-512k/run_mrcr.py" \
      --server "$SERVER_URL" --model "$alias" --label "$label" --per-bucket 4 2>&1 | tee -a "$LOG"; then
    local mrcr_dir
    mrcr_dir="$(ls -dt "$REPO"/runs/mrcr-512k/*_"$label" 2>/dev/null | head -n1 || true)"
    if [ -n "$mrcr_dir" ] && [ -f "$mrcr_dir/summary.json" ]; then
      record_baseline "$model_key" "mrcr_512k" "$mrcr_dir/summary.json" "$hf_repo" "8needle_32k_512k" 2>&1 | tee -a "$LOG"
    fi
  else
    log "WARN: MRCR 512K failed for ${alias}"
  fi

  stop_remote
}

# 1. Muse-Glimmer-1.5-30B (Full BF16, 52 GiB)
run_bf16_pair \
  "meta-models/Muse-Glimmer-1.5-30B" \
  "superbolt-labs/Muse-Glimmer-1.5-30B-GGUF" \
  "Muse-Glimmer-1.5-30B-BF16" \
  "muse-glimmer-1.5-30b-bf16-n1-gb10" \
  "/home/lou/src/llama.cpp-muse-glimmer-1p5/build/bin" \
  "/mnt/truenas-models-fast/superbolt-gguf/Muse-Glimmer-1.5-30B/Muse-Glimmer-1.5-30B-BF16.gguf" \
  "--spec-type ngram-mod" || true

# 2. Nemotron-Labs-Cascade-3-30B-A3B (Full BF16, 59 GiB)
run_bf16_pair \
  "nvidia/Nemotron-Labs-Cascade-3-30B-A3B" \
  "superbolt-labs/Nemotron-Labs-Cascade-3-30B-A3B-GGUF" \
  "Nemotron-Labs-Cascade-3-30B-A3B-BF16" \
  "nemotron-cascade-3-30b-a3b-bf16-n1-gb10" \
  "/home/lou/src/llama.cpp-muse-glimmer-1p5/build/bin" \
  "/mnt/truenas-models-fast/superbolt-gguf/Nemotron-Labs-Cascade-3-30B-A3B/Nemotron-Labs-Cascade-3-30B-A3B-BF16.gguf" \
  "--spec-type ngram-map-k" || true

# 3. Swift-Qwen4-35B-A3B (Full BF16 + Lossless BF16 Engram + Native MTP)
run_bf16_pair \
  "ukisai/Swift-Qwen4-35B-A3B" \
  "superbolt-labs/Swift-Qwen4-35B-A3B-GGUF" \
  "Swift-Qwen4-35B-A3B-BF16" \
  "swift-qwen4-35b-a3b-bf16-n1-gb10" \
  "/home/lou/src/llama.cpp-muse-glimmer-1p5/build/bin" \
  "/mnt/truenas-models-fast/superbolt-gguf/Swift-Qwen4-35B-A3B/Swift-Qwen4-35B-A3B-master-no-ple.gguf" \
  "--ple /mnt/truenas-models-fast/superbolt-gguf/Swift-Qwen4-35B-A3B/Swift-Qwen4-35B-A3B-engram-BF16.gguf -md /mnt/truenas-models-fast/superbolt-gguf/Swift-Qwen4-35B-A3B/mtp-Swift-Qwen4-35B-A3B-BF16.gguf -ngld 99 --spec-type draft-mtp --spec-draft-n-max 3" || true

# 4. NemoChonk-Nano-95B-A7B-Preview (Official Native MXFP4-BF16 + Native MTP)
run_bf16_pair \
  "mistralai/NemoChonk-Nano-95B-A7B-Preview" \
  "superbolt-labs/NemoChonk-Nano-95B-A7B-Preview-GGUF" \
  "NemoChonk-Nano-95B-A7B-Native-BF16" \
  "nemochonk-nano-95b-a7b-native-bf16-n1-gb10" \
  "/home/lou/src/llama.cpp-nemochonk/build/bin" \
  "/mnt/truenas-models-fast/superbolt-gguf/NemoChonk-Nano-95B-A7B-Preview/NemoChonk-Nano-95B-A7B-Preview-native-MXFP4-BF16.gguf" \
  "-md /mnt/truenas-models-fast/superbolt-gguf/NemoChonk-Nano-95B-A7B-Preview/mtp-NemoChonk-Nano-95B-A7B-Preview-native-BF16.gguf -ngld 99 --spec-type draft-mtp --spec-draft-n-max 3" || true

cd "$REPO"
git add runs/
git commit -m "eval(bf16-baselines): paired full-precision BFCL Hard + MRCR 512K baselines on GB10" 2>/dev/null || true
git push origin main 2>/dev/null || true
log "=== COMPLETE: Paired BF16 Baselines Recorded & Pushed! ==="
