# SuperBolt Labs — Reproducible Agentic Evaluations

Open-source, reproducible evaluation harnesses, full sanitized task trajectories, timeout forensics, and LLM-as-a-Judge trace verdicts for SuperBolt Labs quantized & full-precision models.

Every published run includes:
- **Pinned benchmark & dataset hashes** (zero silent benchmark drift)
- **Exact runtime manifest** (model SHA, quant format, server flags, sampling params, context window, compaction threshold, and per-task timeout cap)
- **One-command reproduction script** (`reproduce.sh`) so anyone can validate every reported number
- **Timeout vs. failure forensics** distinguishing `PASS`, `PARTIAL`, `FAIL`, `TIMEOUT_AGENT` (with exact elapsed time, turn #, last tool call, peak context tokens, and compaction count), `TIMEOUT_VERIFIER`, and `INFRA_ERROR`
- **Full sanitized trajectories** (`trajectory.json` + human-readable `trajectory.md` + `verifier.txt`)
- **Automated LLM-as-a-Judge verdicts** (`judge.json` + exact judge prompt & model ID)

---

## Evaluation Suites

| Suite | Scope | What It Measures | Harness |
|---|---|---|---|
| **Terminal-Bench 4.1.1** | `stratified20` → `cpu` (63 tasks) | Long-horizon autonomous terminal engineering, debugging, systems, security, ML, science, databases (`Harbor 0.27+` + `Pi` with configurable auto-compaction) | [`harnesses/terminal-bench-4.1/`](harnesses/terminal-bench-4.1/) |
| **RULER / MRCR Long-Context** | `32K → 512K` tokens | Multi-needle retrieval, multi-hop variable tracking, and KV-cache quantization fidelity up to **512K** | [`harnesses/ruler-mrcr-512k/`](harnesses/ruler-mrcr-512k/) |
| **BFCL v3 Agentic Tool Calling** | Multi-turn + Parallel + Abstention | Tool-call JSON schema fidelity, multi-turn state tracking, parallel tool dispatch, and hallucination resistance | [`harnesses/bfcl-v3-tool-calling/`](harnesses/bfcl-v3-tool-calling/) |
| **IFEval Instruction Following** | Deterministic verifiable constraints | Strict adherence to formatting, length, keyword, JSON, and negative constraints under quantization | [`harnesses/ifeval-instruction-following/`](harnesses/ifeval-instruction-following/) |

---

## Standardized Terminal-Bench 4.1.1 Protocol

- **Dataset:** `terminal-bench/terminal-bench@sha256:bdba8bc617c2c6564db8745ace4339142e1a2c72d134ac7573d806be98980aa6` (`v4.1.1`, rev 6)
- **Agent Harness:** `Pi` (`SuperBoltPi` Harbor adapter — mid-loop steering auto-compaction, automatic post-compaction resume, `length`/raw-JSON tool-call recovery, V8 heap OOM guard)
- **Context & Compaction:** `262,144` (`256K`) context window, automatic compaction triggered at **`190,000` tokens** (`reserveTokens = 72,144`, `keepRecentTokens = 24,000`) — configurable via `--compact-at <tokens>`
- **Per-Task Timeout Cap:** **`45 minutes` (`2,700s`)** — every timeout is logged separately from failures with exact progress forensics
- **Trace Grading:** Local LLM-as-a-Judge ([`judge/rubric.md`](judge/rubric.md)) grading every trajectory on a reproducible 5-axis rubric + failure/timeout root-cause taxonomy

---

## Leaderboard (Terminal-Bench 4.1.1 · `stratified20`)

| Model / Quant | Runtime / Hardware | Pass | Partial | Fail | Agent Timeout (`45m`) | Avg Judge Score | Run & Open Trajectories |
|---|---|---:|---:|---:|---:|---:|---|
| *Muse-Glimmer-1.5-30B (`SB-Q8_0`)* | DGX Spark GB10 (`SM121a`) | _in progress_ | — | — | — | — | — |
| *Qwen4-35B-A3B* | DGX Spark GB10 (`SM121a`) | _queued_ | — | — | — | — | — |
| *Nemotron-Labs-Cascade-3-30B-A3B* | DGX Spark GB10 (`SM121a`) | _queued_ | — | — | — | — | — |
| *Inkling-2-Mini* | DGX Spark GB10 (`SM121a`) | _queued_ | — | — | — | — | — |

---

## Quick Start

```bash
# 1. Run Terminal-Bench 4.1.1 (stratified20) against any OpenAI-compatible server
python harnesses/terminal-bench-4.1/run_tb41.py \
  --server http://127.0.0.1:8040 \
  --model Muse-Glimmer-1.5-30B-SB-Q8_0 \
  --subset stratified20 \
  --context-window 262144 \
  --compact-at 190000 \
  --keep-recent 24000 \
  --agent-timeout-sec 2700 \
  --n-concurrent 2

# 2. Export sanitized open-source trajectories & timeout forensics
python harnesses/terminal-bench-4.1/analyze_and_export.py \
  --run-dir runs/terminal-bench-4.1/<run-id>

# 3. Run local LLM-as-a-Judge over all exported trajectories
python judge/judge_trajectories.py \
  --run-dir runs/terminal-bench-4.1/<run-id> \
  --judge-url http://127.0.0.1:8041/v1 \
  --judge-model qwen4-35b-a3b-flare
```

---

## Related SuperBolt Labs Repositories

- **Serving Recipes & Launchers:** [`superbolt-labs/recipes`](https://github.com/superbolt-labs/recipes)
- **Quantized Models & Cards:** [`huggingface.co/superbolt-labs`](https://huggingface.co/superbolt-labs)
