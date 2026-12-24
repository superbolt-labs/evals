# Terminal-Bench 4.1.1 Report — `swift-qwen4-35b-a3b-sb-q4_k_xl-n1-xhigh-gb10`

- **Model:** `Swift-Qwen4-35B-A3B-SB-Q4_K_XL` (`SB-Q4_K_XL (21.9 GiB GOLD + BF16 Engram)`)
- **Runtime / Hardware:** `llama.cpp SM121a (-c 524288, -np 1 single-slot, Q8_0 KV, draft-mtp + BF16 Engram)` on `DGX Spark GB10 (128 GiB, SM121a)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `stratified20`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `75 min` (`4500s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`75m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **20** | **2** | 0 | 7 | **10** | 0 | 1 | **10.0%** | 8 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `bun-sourcemap-leak` | **`INFRA_ERROR`** | `—` | 27s | 0 | 0 | 0 | NonZeroAgentExitCodeError: Command failed (exit 3): set -euo pipefail; curl -o- https://ra | [trace](trajectories/bun-sourcemap-leak/trajectory.md) |
| `cad-model` | **`FAIL`** | `0.0` | 1420s | 82 | 186,936 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cad-model/trajectory.md) |
| `cargo-flight-dispatch` | **`FAIL`** | `0.0` | 1625s | 44 | 88,499 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cargo-flight-dispatch/trajectory.md) |
| `embedding-drift-monitor` | **`PASS`** | `1.0` | 1177s | 43 | 67,992 | 0 | Verified pass | [trace](trajectories/embedding-drift-monitor/trajectory.md) |
| `foodstuff-beta-activity` | **`FAIL`** | `0.0` | 355s | 10 | 30,525 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/foodstuff-beta-activity/trajectory.md) |
| `heat-pump-warranty` | **`FAIL`** | `0.0` | 1392s | 71 | 161,035 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/heat-pump-warranty/trajectory.md) |
| `interleaved-vigenere` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 143 | 191,258 | 1 | Turn 143 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/interleaved-vigenere/trajectory.md) |
| `intrastat-meldung` | **`FAIL`** | `0.0` | 954s | 40 | 145,536 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/intrastat-meldung/trajectory.md) |
| `ks-solver-cpp` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 134 | 191,321 | 1 | Turn 134 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/ks-solver-cpp/trajectory.md) |
| `music-harmony` | **`FAIL`** | `0.0` | 3221s | 99 | 187,335 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/music-harmony/trajectory.md) |
| `mvcc-lsm-compaction` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 23 | 86,519 | 0 | Turn 23 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/mvcc-lsm-compaction/trajectory.md) |
| `payments-pipeline-fix` | **`TIMEOUT_AGENT`** | `1.0` | 4500s | 160 | 190,352 | 1 | Turn 160 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/payments-pipeline-fix/trajectory.md) |
| `photonic-waveguide-routing` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 36 | 198,236 | 1 | Turn 36 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/photonic-waveguide-routing/trajectory.md) |
| `pretrain-shard-corruption` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 18 | 47,814 | 0 | Turn 18 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/pretrain-shard-corruption/trajectory.md) |
| `protein-autointerp-disulfide` | **`FAIL`** | `0.0` | 2072s | 13 | 66,161 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/protein-autointerp-disulfide/trajectory.md) |
| `risk-scorer-replay` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 110 | 258,295 | 1 | Turn 110 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/risk-scorer-replay/trajectory.md) |
| `shadow-relay` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 111 | 193,804 | 1 | Turn 111 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/shadow-relay/trajectory.md) |
| `sound-change-cascade` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 36 | 191,068 | 1 | Turn 36 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/sound-change-cascade/trajectory.md) |
| `vf2-speedup-networkx` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 138 | 190,862 | 1 | Turn 138 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/vf2-speedup-networkx/trajectory.md) |
| `wal-recovery-ordering` | **`PASS`** | `1.0` | 899s | 39 | 72,019 | 0 | Verified pass | [trace](trajectories/wal-recovery-ordering/trajectory.md) |

