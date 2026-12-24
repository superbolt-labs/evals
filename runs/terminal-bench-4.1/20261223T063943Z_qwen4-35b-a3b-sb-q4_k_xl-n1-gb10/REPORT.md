# Terminal-Bench 4.1.1 Report — `qwen4-35b-a3b-sb-q4_k_xl-n1-gb10`

- **Model:** `Qwen4-35B-A3B-SB-Q4_K_XL` (`SB-Q4_K_XL (32 GiB)`)
- **Runtime / Hardware:** `llama.cpp SM121a (-c 524288, -np 1 single-slot, Q8_0 KV)` on `DGX Spark GB10 (128 GiB, SM121a)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `stratified20`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `60 min` (`3600s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`60m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **20** | **1** | 0 | 7 | **11** | 0 | 1 | **5.0%** | 0 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `bun-sourcemap-leak` | **`FAIL`** | `0.0` | 816s | 24 | 32,237 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/bun-sourcemap-leak/trajectory.md) |
| `cad-model` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 73 | 197,636 | 0 | Turn 73 @ 3600s (`bash`) [LOOP] | [trace](trajectories/cad-model/trajectory.md) |
| `cargo-flight-dispatch` | **`FAIL`** | `0.0` | 1006s | 12 | 43,050 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cargo-flight-dispatch/trajectory.md) |
| `embedding-drift-monitor` | **`PASS`** | `1.0` | 1127s | 29 | 38,447 | 0 | Verified pass | [trace](trajectories/embedding-drift-monitor/trajectory.md) |
| `foodstuff-beta-activity` | **`FAIL`** | `0.0` | 766s | 9 | 26,279 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/foodstuff-beta-activity/trajectory.md) |
| `heat-pump-warranty` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 33 | 88,956 | 0 | Turn 33 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/heat-pump-warranty/trajectory.md) |
| `interleaved-vigenere` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 71 | 124,210 | 0 | Turn 71 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/interleaved-vigenere/trajectory.md) |
| `intrastat-meldung` | **`FAIL`** | `0.0` | 1511s | 24 | 117,135 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/intrastat-meldung/trajectory.md) |
| `ks-solver-cpp` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 5 | 2,901 | 0 | Turn 5 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/ks-solver-cpp/trajectory.md) |
| `music-harmony` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 37 | 112,881 | 0 | Turn 37 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/music-harmony/trajectory.md) |
| `mvcc-lsm-compaction` | **`FAIL`** | `0.0` | 595s | 21 | 23,829 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/mvcc-lsm-compaction/trajectory.md) |
| `payments-pipeline-fix` | **`TIMEOUT_AGENT`** | `0.0` | 1830s | 26 | 58,147 | 0 | Turn 26 @ 1830s (`bash`) [PROGRESSING] | [trace](trajectories/payments-pipeline-fix/trajectory.md) |
| `photonic-waveguide-routing` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 5 | 12,750 | 0 | Turn 5 @ 3600s (`read`) [PROGRESSING] | [trace](trajectories/photonic-waveguide-routing/trajectory.md) |
| `pretrain-shard-corruption` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 61 | 151,867 | 0 | Turn 61 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/pretrain-shard-corruption/trajectory.md) |
| `protein-autointerp-disulfide` | **`FAIL`** | `0.0` | 2328s | 11 | 49,030 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/protein-autointerp-disulfide/trajectory.md) |
| `risk-scorer-replay` | **`INFRA_ERROR`** | `0.0` | 4s | 0 | 0 | 0 | NonZeroAgentExitCodeError: Command failed (exit 1): pi_instruction_363830c1f74d4a5c832f3a0 | [trace](trajectories/risk-scorer-replay/trajectory.md) |
| `shadow-relay` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 49 | 132,689 | 0 | Turn 49 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/shadow-relay/trajectory.md) |
| `sound-change-cascade` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 22 | 108,264 | 0 | Turn 22 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/sound-change-cascade/trajectory.md) |
| `vf2-speedup-networkx` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 32 | 116,134 | 0 | Turn 32 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/vf2-speedup-networkx/trajectory.md) |
| `wal-recovery-ordering` | **`FAIL`** | `0.0` | 553s | 15 | 23,811 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/wal-recovery-ordering/trajectory.md) |

## LLM-as-a-Judge Verdicts (`DeepSeek-V4.1-Flash-1214` · Avg Score: `None/5.0`)

| Task | Status | Score | Root Cause | Timeout Progress | Judge Diagnosis |
|---|---|---:|---|---:|---|
| `bun-sourcemap-leak` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `cad-model` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `cargo-flight-dispatch` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `embedding-drift-monitor` | `PASS` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `foodstuff-beta-activity` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `heat-pump-warranty` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `interleaved-vigenere` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `intrastat-meldung` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `ks-solver-cpp` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `music-harmony` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `mvcc-lsm-compaction` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `payments-pipeline-fix` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `photonic-waveguide-routing` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `pretrain-shard-corruption` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `protein-autointerp-disulfide` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `risk-scorer-replay` | `INFRA_ERROR` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `shadow-relay` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `sound-change-cascade` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `vf2-speedup-networkx` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `wal-recovery-ordering` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
