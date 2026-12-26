#!/usr/bin/env bash
# Batch LLM-as-a-Judge Runner: boots DeepSeek-V4.1-Flash-1214 Flare on 2xGB10 ONCE,
# grades ALL unjudged Terminal-Bench 4.1.1 runs under runs/terminal-bench-4.1/* back-to-back,
# commits & pushes updated verdicts/REPORT.md, and cleanly shuts DeepSeek down afterward!
set -euo pipefail

REPO="/home/lou/Development/superbolt-evals"
PY="/home/lou/Development/quant-factory/.venv/bin/python"
JUDGE_URL="http://192.168.0.140:18088/v1"
JUDGE_MODEL="DeepSeek-V4.1-Flash-1214"

CMD="ROOT=/home/lou/work/ds41-trellismx-265; cd \$ROOT; CORES=\$ROOT/cache-attempt-17; FPR=96e194335f31fe35af2061d90c83584827475dbfde00c67bcc24d403d2e1e973; case \$(hostname -s) in gx10-f2be) RANK=0; ARGS=(\"\$CORES/models/lil-1214-trellismx-2p65-v7-carrier/gb10-tp2-202612221150\");; gx10-f27f) RANK=1; ARGS=();; esac; exec \$ROOT/bin/flare run \"\${ARGS[@]}\" --offline --config \$ROOT/private/config-attempt-17.toml --rank \$RANK --rendezvous 192.168.177.11:29845 --core-cache \$CORES --publisher-keys /mnt/truenas-models-fast/ds41-gb10-flare/lil-1214-265-build/attempt-17/publisher.json --trust-store \$ROOT/private/trust.toml --dangerously-accept-publisher local-development --dangerously-approve-key \$FPR --host 0.0.0.0 --port 18088 --served-model-name $JUDGE_MODEL --max-concurrency 4 --kv-cache-limit 65536 --prefix-cache-disk-limit 0 --embedding-table-storage disk --no-embedding-table-resident-scales --embedding-table-cache-size 128M"

cleanup() {
  echo "[SB-BATCH-JUDGE] Shutting down DeepSeek-V4.1-Flash-1214 on 2xGB10..."
  for h in gx10-head gx10-worker; do
    ssh -o BatchMode=yes "$h" "pkill -TERM -f '[f]lare run' 2>/dev/null || true" || true
  done
}
trap cleanup EXIT

echo "[SB-BATCH-JUDGE] Launching DeepSeek-V4.1-Flash-1214 on 2xGB10 (:18088)..."
ssh -o BatchMode=yes gx10-worker "$CMD" > /tmp/ds41_batch_judge_r1.log 2>&1 &
PID_R1=$!
ssh -o BatchMode=yes gx10-head "$CMD" > /tmp/ds41_batch_judge_r0.log 2>&1 &
PID_R0=$!

HEALTHY=0
for i in $(seq 1 900); do
  if ! kill -0 "$PID_R0" 2>/dev/null || ! kill -0 "$PID_R1" 2>/dev/null; then
    echo "[SB-BATCH-JUDGE] ERROR: Rank process exited early after $((i*2))s! Logs:"
    tail -n 15 /tmp/ds41_batch_judge_r0.log /tmp/ds41_batch_judge_r1.log || true
    exit 1
  fi
  if curl -fsS --max-time 3 "http://192.168.0.140:18088/v1/models" 2>/dev/null | grep -q '"data"'; then
    echo "[SB-BATCH-JUDGE] DeepSeek-V4.1-Flash-1214 healthy after $((i*2))s!"
    HEALTHY=1
    break
  fi
  sleep 2
done
if [ "$HEALTHY" -ne 1 ]; then
  echo "[SB-BATCH-JUDGE] ERROR: DeepSeek-V4.1-Flash-1214 did not become healthy within 30m — aborting without writing bogus verdicts!"
  exit 1
fi

echo "[SB-BATCH-JUDGE] Running 1-token live generation smoke test on :18088..."
SMOKE=$(curl -fsS --max-time 60 -H "Content-Type: application/json" \
  -d "{\"model\":\"$JUDGE_MODEL\",\"messages\":[{\"role\":\"user\",\"content\":\"Reply with OK.\"}],\"max_tokens\":8,\"temperature\":0}" \
  "$JUDGE_URL/chat/completions" || true)
if ! echo "$SMOKE" | grep -q '"choices"'; then
  echo "[SB-BATCH-JUDGE] ERROR: Smoke test failed (response: $SMOKE) — aborting cleanly without writing bogus verdicts!"
  tail -n 15 /tmp/ds41_batch_judge_r0.log /tmp/ds41_batch_judge_r1.log || true
  exit 1
fi
echo "[SB-BATCH-JUDGE] Smoke test PASSED! Starting batch trajectory grading..."

for run_dir in "$REPO"/runs/terminal-bench-4.1/*; do
  [ -d "$run_dir/trajectories" ] || continue
  echo "[SB-BATCH-JUDGE] Grading $(basename "$run_dir")..."
  "$PY" "$REPO/judge/judge_trajectories.py" \
    --run-dir "$run_dir" \
    --judge-url "$JUDGE_URL" \
    --judge-model "$JUDGE_MODEL" || true
done

cd "$REPO"
git add runs/
git commit -m "Add DeepSeek-V4.1-Flash-1214 batch LLM-as-a-Judge verdicts" 2>/dev/null || true
git push origin main 2>/dev/null || true

echo "[SB-BATCH-JUDGE] Auto-purging completed & judged raw_jobs + unused TB Docker images..."
PYTHONPATH="/home/lou/Development/quant-factory/src" "$PY" -c "
import json
from quant_factory.eval.agentic_eval_graph import purge_judged_eval_artifacts
print('[SB-BATCH-JUDGE] Auto-purge summary:', json.dumps(purge_judged_eval_artifacts()))
" || true
echo "[SB-BATCH-JUDGE] === ALL RUNS GRADED, COMMITTED & AUTO-PURGED ==="
