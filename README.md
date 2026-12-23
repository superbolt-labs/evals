# SuperBolt Labs — Reproducible Agentic Evaluations

Open-source, unsaturated, frontier-separating agentic evaluation harnesses, full sanitized task trajectories, timeout forensics, and LLM-as-a-Judge verdicts for SuperBolt Labs quantized & full-precision models.

Every published run includes:
- **Pinned official dataset & benchmark hashes** (zero silent benchmark drift)
- **Exact runtime manifest** (model SHA, quant format, inference engine, speculative decoding config, context window, compaction threshold, and per-task timeout cap)
- **One-command reproduction script** (`reproduce.sh`) so anyone can validate every reported number
- **Timeout vs. failure forensics** distinguishing `PASS`, `PARTIAL`, `FAIL`, `TIMEOUT_AGENT` (exact elapsed time vs cap, turn #, last tool call, loop detection, peak context tokens, compaction count), `TIMEOUT_VERIFIER`, and `INFRA_ERROR`
- **Full sanitized trajectories** (`trajectory.json` + human-readable `trajectory.md` + `verifier.txt`)
- **Batch LLM-as-a-Judge verdicts** graded by **`DeepSeek-V4.1-Flash-1214`** on 2×GB10 Flare ([`judge/rubric.md`](judge/rubric.md))

---

## Three Unsaturated Agentic Suites (Frontier vs. Local Separation)

We deliberately avoid saturated suites (classic IFEval, simple single-turn BFCL, single-needle NIAH) where most models cluster at 90–98%, focusing on three hard, reproducible benchmarks with real spread:

| Suite | Pinned Source | Scope | What It Separates | Harness |
|---|---|---|---|---|
| **Terminal-Bench `4.1.1`** | `terminal-bench/terminal-bench@sha256:bdba8bc6...` (rev 6) | `stratified20` → `cpu` (63 tasks) | Autonomous shell/engineering grit, multi-file debugging, error recovery, long-horizon compaction (`SuperBoltPi`, `256K` window, compact @ `190K`, `45m` cap) | [`harnesses/terminal-bench-4.1/`](harnesses/terminal-bench-4.1/) |
| **Official OpenAI MRCR (8-Needle)** | `openai/mrcr@f4c69fae7cf8` (`8needle_0.parquet`) | `32K–64K`, `64K–128K`, `128K–256K`, `256K–512K` | True long-context recall & KV-cache quantization fidelity across 8 lookalike needles up to **512K** (exact OpenAI prefix + `SequenceMatcher` grading) | [`harnesses/mrcr-512k/`](harnesses/mrcr-512k/) |
| **Official BFCL Hard Live** | `gorilla-llm/Berkeley-Function-Calling-Leaderboard@61fc0608cfd8` | `live_parallel_multiple` + `live_multiple` + `live_irrelevance` | Fast (~3–5 min) real-user parallel tool calling, overlapping schema disambiguation, and abstention traps (deterministic ground-truth grading) | [`harnesses/bfcl-hard/`](harnesses/bfcl-hard/) |

---

## Leaderboard (Popular SuperBolt Dynamic GGUFs & Flare Cores)

| Model / Quant | Engine / Hardware | TB 4.1.1 (`stratified20`) | Agent Timeouts (`45m`) | BFCL Hard Live | MRCR 8-Needle (`32K→512K`) | DeepSeek Judge Avg | Open Run |
|---|---|---:|---:|---:|---:|---:|---|
| *Muse-Glimmer-1.5-30B (`SB-Q4_K_XL` / `NVFP4`)* | RTX 5090 (`SM120`, spec on) | _running_ | — | — | — | _batch queued_ | — |
| *Qwen4-35B-A3B (`SB-Q4_K_XL`)* | DGX Spark GB10 (`SM121a`, spec on) | _running_ | — | — | — | _batch queued_ | — |
| *Mistral-5-Nano (`SB-IQ4_XS` / `TrellisMX 3bpw`)* | DGX Spark GB10 (`SM121a`, MTP-3) | _running_ | — | — | — | _batch queued_ | — |
| *Nemotron-Cascade-3-30B-A3B (`SB-IQ4_NL`)* | RTX 5090 (`SM120`, `ngram-map-k`) | _queued_ | — | — | — | _batch queued_ | — |
| *Inkling-2-Mini (`SB-Q4_K_XL`)* | RTX 5090 (`SM120`, spec on) | _queued_ | — | — | — | _batch queued_ | — |

---

## Quick Start

```bash
# 1. Terminal-Bench 4.1.1 (stratified20, 256K window, compact @ 190K, 45m timeout)
python harnesses/terminal-bench-4.1/run_tb41.py \
  --server http://127.0.0.1:8045 \
  --model Muse-Glimmer-1.5-30B-SB-Q4_K_XL \
  --label muse-glimmer-1.5-30b-sb-q4_k_xl \
  --subset stratified20 \
  --context-window 262144 --compact-at 190000 --keep-recent 24000 \
  --agent-timeout-sec 2700 --n-concurrent 4

# 2. Official BFCL Hard Live (~3-5 min)
python harnesses/bfcl-hard/run_bfcl_hard.py \
  --server http://127.0.0.1:8045 \
  --model Muse-Glimmer-1.5-30B-SB-Q4_K_XL \
  --label muse-glimmer-1.5-30b-sb-q4_k_xl --workers 4

# 3. Official OpenAI MRCR 8-Needle (32K -> 512K)
python harnesses/mrcr-512k/run_mrcr.py \
  --server http://127.0.0.1:8045 \
  --model Muse-Glimmer-1.5-30B-SB-Q4_K_XL \
  --label muse-glimmer-1.5-30b-sb-q4_k_xl --per-bucket 4

# 4. Batch LLM-as-a-Judge across all runs using DeepSeek-V4.1-Flash-1214 on 2xGB10
./scripts/batch_judge_deepseek.sh
```

---

## Related SuperBolt Labs Repositories

- **Serving Recipes & Launchers:** [`superbolt-labs/recipes`](https://github.com/superbolt-labs/recipes)
- **Quantized Models & Cards:** [`huggingface.co/superbolt-labs`](https://huggingface.co/superbolt-labs)
