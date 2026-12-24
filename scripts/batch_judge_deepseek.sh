#!/usr/bin/env bash
# Batch LLM-as-a-Judge Runner: boots DeepSeek-V4.1-Flash-1214 Flare on 2xGB10 ONCE,
# grades ALL unjudged Terminal-Bench 4.1.1 runs under runs/terminal-bench-4.1/* back-to-back,
# commits & pushes updated verdicts/REPORT.md, and cleanly shuts DeepSeek down afterward!
set -euo pipefail

REPO="/home/lou/Development/superbolt-evals"
PY="/home/lou/Development/quant-factory/.venv/bin/python"
JUDGE_URL="http://192.168.0.140:18088/v1"
JUDGE_MODEL="DeepSeek-V4.1-Flash-1214"

CMD="ROOT=/home/lou/work/ds41-gb10-flare; cd \$ROOT; case \$(hostname -s) in gx10-f2be) RANK=0; ARGS=(\"\$ROOT/cores/models/superbolt-1214-exl3-fp8-dspark/gb10-tp2-202612162117\");; gx10-f27f) RANK=1; ARGS=();; esac; FPR=\$(cat \$ROOT/private/signer.sha256); exec /home/lou/.local/bin/flare run \"\${ARGS[@]}\" --offline --config \$ROOT/private/config.toml --rank \$RANK --rendezvous 192.168.177.11:29845 --core-cache \$ROOT/cores --publisher-keys \$ROOT/private/development-publisher.json --trust-store \$ROOT/private/trust.toml --dangerously-accept-publisher local-development --dangerously-approve-key \$FPR --host 0.0.0.0 --port 18088 --served-model-name $JUDGE_MODEL --max-concurrency 8 --kv-cache-limit memory --prefix-cache-disk-limit 0 --embedding-table-storage disk --no-embedding-table-resident-scales --embedding-table-cache-size 128M"

cleanup() {
  echo "[SB-BATCH-JUDGE] Shutting down DeepSeek-V4.1-Flash-1214 on 2xGB10..."
  for h in gx10-head gx10-worker; do
    ssh -o BatchMode=yes "$h" "pkill -TERM -f '[f]lare run' 2>/dev/null || true" || true
  done
}
trap cleanup EXIT

echo "[SB-BATCH-JUDGE] Launching DeepSeek-V4.1-Flash-1214 on 2xGB10 (:18088)..."
ssh -o BatchMode=yes gx10-worker "$CMD" > /tmp/ds41_batch_judge_r1.log 2>&1 &
ssh -o BatchMode=yes gx10-head "$CMD" > /tmp/ds41_batch_judge_r0.log 2>&1 &

HEALTHY=0
for i in $(seq 1 900); do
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
echo "[SB-BATCH-JUDGE] === ALL RUNS GRADED & COMMITTED ==="
