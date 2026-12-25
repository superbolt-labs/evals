# Terminal-Bench 4.1.1 Report — `qwen4-35b-a3b-sb-q4_k_xl-n1-xhigh-gb10`

- **Model:** `Qwen4-35B-A3B-SB-Q4_K_XL` (`SB-Q4_K_XL (32 GiB)`)
- **Runtime / Hardware:** `llama.cpp SM121a (-c 524288, -np 1 single-slot, Q8_0 KV, ngram-mod)` on `DGX Spark GB10 (128 GiB, SM121a)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `stratified20`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `75 min` (`4500s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`75m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **20** | **2** | 0 | 6 | **11** | 0 | 1 | **10.0%** | 0 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `bun-sourcemap-leak` | **`FAIL`** | `0.0` | 3099s | 86 | 115,054 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/bun-sourcemap-leak/trajectory.md) |
| `cad-model` | **`FAIL`** | `0.0` | 3444s | 89 | 187,886 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cad-model/trajectory.md) |
| `cargo-flight-dispatch` | **`FAIL`** | `0.0` | 2731s | 43 | 107,963 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cargo-flight-dispatch/trajectory.md) |
| `embedding-drift-monitor` | **`PASS`** | `1.0` | 3194s | 54 | 102,571 | 0 | Verified pass | [trace](trajectories/embedding-drift-monitor/trajectory.md) |
| `foodstuff-beta-activity` | **`FAIL`** | `0.0` | 1958s | 14 | 67,200 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/foodstuff-beta-activity/trajectory.md) |
| `heat-pump-warranty` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 46 | 104,958 | 0 | Turn 46 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/heat-pump-warranty/trajectory.md) |
| `interleaved-vigenere` | **`INFRA_ERROR`** | `—` | 51s | 0 | 0 | 0 | NonZeroAgentExitCodeError: Command failed (exit 3): set -euo pipefail; curl -o- https://ra | [trace](trajectories/interleaved-vigenere/trajectory.md) |
| `intrastat-meldung` | **`FAIL`** | `0.0` | 2967s | 62 | 178,218 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/intrastat-meldung/trajectory.md) |
| `ks-solver-cpp` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 41 | 114,133 | 0 | Turn 41 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/ks-solver-cpp/trajectory.md) |
| `music-harmony` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 23 | 103,890 | 0 | Turn 23 @ 4500s (`bash`) [LOOP] | [trace](trajectories/music-harmony/trajectory.md) |
| `mvcc-lsm-compaction` | **`PASS`** | `1.0` | 2084s | 56 | 65,283 | 0 | Verified pass | [trace](trajectories/mvcc-lsm-compaction/trajectory.md) |
| `payments-pipeline-fix` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 28 | 62,159 | 0 | Turn 28 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/payments-pipeline-fix/trajectory.md) |
| `photonic-waveguide-routing` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 5 | 13,013 | 0 | Turn 5 @ 4500s (`read`) [PROGRESSING] | [trace](trajectories/photonic-waveguide-routing/trajectory.md) |
| `pretrain-shard-corruption` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 58 | 166,398 | 0 | Turn 58 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/pretrain-shard-corruption/trajectory.md) |
| `protein-autointerp-disulfide` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 6 | 65,662 | 0 | Turn 6 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/protein-autointerp-disulfide/trajectory.md) |
| `risk-scorer-replay` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 42 | 151,655 | 0 | Turn 42 @ 4500s (`bash`) [LOOP] | [trace](trajectories/risk-scorer-replay/trajectory.md) |
| `shadow-relay` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 21 | 178,637 | 0 | Turn 21 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/shadow-relay/trajectory.md) |
| `sound-change-cascade` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 22 | 131,466 | 0 | Turn 22 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/sound-change-cascade/trajectory.md) |
| `vf2-speedup-networkx` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 31 | 83,517 | 0 | Turn 31 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/vf2-speedup-networkx/trajectory.md) |
| `wal-recovery-ordering` | **`FAIL`** | `0.0` | 2015s | 38 | 74,871 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/wal-recovery-ordering/trajectory.md) |

