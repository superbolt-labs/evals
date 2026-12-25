#!/usr/bin/env bash
# Clean patched Official OpenAI MRCR 8-Needle (32K -> 512K true-bucketed, max_tokens=32768)
# sweep on gx10-worker (128 GiB GB10, -np 1 single-slot, zero concurrency).
# Runs Muse-Glimmer-1.5 BF16 (strict zero-error baseline) + all 4 popular SuperBolt GGUF quants.
set -euo pipefail

REPO="/home/lou/Development/superbolt-evals"
QF_ROOT="/home/lou/Development/quant-factory"
PY="$QF_ROOT/.venv/bin/python"
HOST="gx10-worker"
SERVER_IP="192.168.0.141"
PORT=8047
SERVER_URL="http://${SERVER_IP}:${PORT}"
LOG="$REPO/raw_jobs/run_clean_mrcr32k_gx10worker.log"
mkdir -p "$(dirname "$LOG")"

log() {
  echo "[SB-MRCR32K-WORKER $(date '+%Y-%m-%d %H:%M:%S %Z')] $*" | tee -a "$LOG"
}

stop_remote() {
  ssh -n -o BatchMode=yes "$HOST" "pkill -f '[l]lama-server.*${PORT}' || true" 2>/dev/null || true
  sleep 2
}
trap stop_remote EXIT

run_mrcr_one() {
  local alias="$1"
  local label="$2"
  local bin_dir="$3"
  local gguf_path="$4"
  local kv_type="$5"
  local extra_flags="$6"
  local record_model_key="${7:-}"
  local record_hf_repo="${8:-}"
  local srv_log="/home/lou/work/eval_logs/mrcr32k_${label}_${PORT}.log"

  log "=== Launching ${alias} (KV=${kv_type}, max_tokens=32768) on gx10-worker ==="
  stop_remote
  ssh -n -o BatchMode=yes "$HOST" "mkdir -p /home/lou/work/eval_logs; setsid -f env LD_LIBRARY_PATH=${bin_dir} ${bin_dir}/llama-server -m ${gguf_path} --alias ${alias} --host 0.0.0.0 --port ${PORT} -ngl 99 -fa 1 -c 524288 -np 1 -ctk ${kv_type} -ctv ${kv_type} --jinja ${extra_flags} >${srv_log} 2>&1 </dev/null" >/dev/null 2>&1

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

  if "$PY" "$REPO/harnesses/mrcr-512k/run_mrcr.py" \
      --server "$SERVER_URL" --model "$alias" --label "$label" --per-bucket 4 --max-tokens 32768 2>&1 | tee -a "$LOG"; then
    if [ -n "$record_model_key" ]; then
      local mrcr_dir
      mrcr_dir="$(ls -dt "$REPO"/runs/mrcr-512k/*_"$label" 2>/dev/null | head -n1 || true)"
      if [ -n "$mrcr_dir" ] && [ -f "$mrcr_dir/summary.json" ]; then
        "$PY" - "$record_model_key" "$mrcr_dir/summary.json" "$record_hf_repo" <<'PY' 2>&1 | tee -a "$LOG"
import json, sys
from pathlib import Path
from quant_factory.publishing.agentic_benchmark_card import record_local_bf16_baseline
model_key, spath, hf_repo = sys.argv[1:4]
d = json.loads(Path(spath).read_text())
errs = sum(1 for r in (d.get("results") or []) if r.get("error"))
if errs > 0:
    print(f"[SKIPPED BF16 MRCR] {model_key} had {errs} errors")
else:
    rel = spath.replace("/home/lou/Development/superbolt-evals/", "superbolt-labs/evals:")
    record_local_bf16_baseline(model_key=model_key, suite_id="mrcr_512k", score_pct=float(d["overall_mrcr_pct"]), source_ref=rel, subset="8needle_32k_512k_max32k", hf_gguf_repo=hf_repo)
    print(f"[RECORDED BF16 MRCR STRICT] {model_key} = {d['overall_mrcr_pct']}% (0 errors)")
PY
      fi
    fi
  fi
  stop_remote
}

# 1. Muse-Glimmer-1.5-30B-BF16 (Full BF16 reference, f16 KV)
run_mrcr_one \
  "Muse-Glimmer-1.5-30B-BF16" \
  "muse-glimmer-1.5-30b-bf16-max32k-gb10" \
  "/home/lou/src/llama.cpp-muse-glimmer-1p5/build/bin" \
  "/mnt/truenas-models-fast/superbolt-gguf/Muse-Glimmer-1.5-30B/Muse-Glimmer-1.5-30B-BF16.gguf" \
  "f16" "--spec-type ngram-mod" \
  "meta-models/Muse-Glimmer-1.5-30B" "superbolt-labs/Muse-Glimmer-1.5-30B-GGUF" || true

# 2. Muse-Glimmer-1.5-30B-SB-Q4_K_XL (Quant paired on identical 32K-512K true buckets, max_tokens=32768)
run_mrcr_one \
  "Muse-Glimmer-1.5-30B-SB-Q4_K_XL" \
  "muse-glimmer-1.5-30b-sb-q4_k_xl-max32k-gb10" \
  "/home/lou/src/llama.cpp-muse-glimmer-1p5/build/bin" \
  "/mnt/truenas-models-fast/superbolt-gguf/Muse-Glimmer-1.5-30B/Muse-Glimmer-1.5-30B-SB-Q4_K_XL.gguf" \
  "q8_0" "--spec-type ngram-mod" || true

# 3. Qwen4-35B-A3B-SB-Q4_K_XL
run_mrcr_one \
  "Qwen4-35B-A3B-SB-Q4_K_XL" \
  "qwen4-35b-a3b-sb-q4_k_xl-max32k-gb10" \
  "/home/lou/work/llama.cpp-sm121/bin" \
  "/mnt/truenas-models-fast/gguf/Qwen4-35B-A3B/SB-Q4_K_XL/Qwen4-35B-A3B-SB-Q4_K_XL.gguf" \
  "q8_0" "--spec-type ngram-mod" || true

# 4. Swift-Qwen4-35B-A3B-SB-Q4_K_XL (+ Lossless BF16 Engram + Native MTP)
run_mrcr_one \
  "Swift-Qwen4-35B-A3B-SB-Q4_K_XL" \
  "swift-qwen4-35b-a3b-sb-q4_k_xl-max32k-gb10" \
  "/home/lou/src/llama.cpp-muse-glimmer-1p5/build/bin" \
  "/mnt/truenas-models-fast/superbolt-gguf/Swift-Qwen4-35B-A3B/Swift-Qwen4-35B-A3B-SB-Q4_K_XL.gguf" \
  "q8_0" "--ple /mnt/truenas-models-fast/superbolt-gguf/Swift-Qwen4-35B-A3B/Swift-Qwen4-35B-A3B-engram-BF16.gguf -md /mnt/truenas-models-fast/superbolt-gguf/Swift-Qwen4-35B-A3B/mtp-Swift-Qwen4-35B-A3B-BF16.gguf -ngld 99 --spec-type draft-mtp --spec-draft-n-max 3" || true

# 5. NemoChonk-Nano-95B-A7B-SB-IQ4_XS (+ Native MTP)
run_mrcr_one \
  "NemoChonk-Nano-95B-A7B-SB-IQ4_XS" \
  "nemochonk-nano-95b-a7b-sb-iq4_xs-max32k-gb10" \
  "/home/lou/src/llama.cpp-nemochonk/build/bin" \
  "/mnt/truenas-models-fast/superbolt-gguf/NemoChonk-Nano-95B-A7B-Preview/NemoChonk-Nano-95B-A7B-Preview-SB-IQ4_XS.gguf" \
  "q8_0" "-md /mnt/truenas-models-fast/superbolt-gguf/NemoChonk-Nano-95B-A7B-Preview/mtp-NemoChonk-Nano-95B-A7B-Preview-native-BF16.gguf -ngld 99 --spec-type draft-mtp --spec-draft-n-max 3" || true

cd "$REPO"
git add runs/mrcr-512k/
git commit -m "eval(mrcr-32k): clean max_tokens=32768 true-bucketed MRCR 512K sweep (Glimmer BF16+Q4, Qwen4, Swift-Qwen4, NemoChonk)" 2>/dev/null || true
git push origin main 2>/dev/null || true
log "=== COMPLETE: Clean Patched MRCR 512K Sweep on gx10-worker! ==="
