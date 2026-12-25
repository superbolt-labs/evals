# Terminal-Bench 4.1.1 Report — `inkling-2-mini-sb-q4_k_xl-n1-xhigh-5090`

- **Model:** `Inkling-2-Mini-SB-Q4_K_XL` (`SB-Q4_K_XL (17 GiB)`)
- **Runtime / Hardware:** `llama.cpp SM120 (-c 524288, -np 1 single-slot, Q8_0 KV, ngram-mod)` on `RTX 5090 (32 GiB, SM120)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `stratified20`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `75 min` (`4500s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`75m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **20** | **3** | 0 | 10 | **6** | 0 | 1 | **15.0%** | 16 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `bun-sourcemap-leak` | **`FAIL`** | `0.0` | 694s | 31 | 105,724 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/bun-sourcemap-leak/trajectory.md) |
| `cad-model` | **`FAIL`** | `0.0` | 1607s | 135 | 190,594 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cad-model/trajectory.md) |
| `cargo-flight-dispatch` | **`FAIL`** | `0.0` | 1992s | 26 | 91,962 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cargo-flight-dispatch/trajectory.md) |
| `embedding-drift-monitor` | **`PASS`** | `1.0` | 690s | 43 | 73,585 | 0 | Verified pass | [trace](trajectories/embedding-drift-monitor/trajectory.md) |
| `foodstuff-beta-activity` | **`FAIL`** | `0.0` | 1051s | 22 | 118,764 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/foodstuff-beta-activity/trajectory.md) |
| `heat-pump-warranty` | **`PASS`** | `1.0` | 1953s | 113 | 169,074 | 1 | Verified pass | [trace](trajectories/heat-pump-warranty/trajectory.md) |
| `interleaved-vigenere` | **`FAIL`** | `0.0` | 3599s | 127 | 421,471 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/interleaved-vigenere/trajectory.md) |
| `intrastat-meldung` | **`FAIL`** | `0.0` | 2499s | 140 | 159,171 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/intrastat-meldung/trajectory.md) |
| `ks-solver-cpp` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 72 | 364,986 | 1 | Turn 72 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/ks-solver-cpp/trajectory.md) |
| `music-harmony` | **`FAIL`** | `0.0` | 4250s | 150 | 256,473 | 2 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/music-harmony/trajectory.md) |
| `mvcc-lsm-compaction` | **`INFRA_ERROR`** | `—` | 54s | 0 | 0 | 0 | NonZeroAgentExitCodeError: Command failed (exit 3): set -euo pipefail; curl -o- https://ra | [trace](trajectories/mvcc-lsm-compaction/trajectory.md) |
| `payments-pipeline-fix` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 14 | 40,137 | 0 | Turn 14 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/payments-pipeline-fix/trajectory.md) |
| `photonic-waveguide-routing` | **`FAIL`** | `0.0` | 4164s | 40 | 153,025 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/photonic-waveguide-routing/trajectory.md) |
| `pretrain-shard-corruption` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 394 | 207,075 | 4 | Turn 394 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/pretrain-shard-corruption/trajectory.md) |
| `protein-autointerp-disulfide` | **`FAIL`** | `0.0` | 2015s | 108 | 253,492 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/protein-autointerp-disulfide/trajectory.md) |
| `risk-scorer-replay` | **`FAIL`** | `0.0` | 2666s | 127 | 207,353 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/risk-scorer-replay/trajectory.md) |
| `shadow-relay` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 111 | 210,856 | 2 | Turn 111 @ 4500s (`bash`) [LOOP] | [trace](trajectories/shadow-relay/trajectory.md) |
| `sound-change-cascade` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 28 | 89,942 | 0 | Turn 28 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/sound-change-cascade/trajectory.md) |
| `vf2-speedup-networkx` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 162 | 191,702 | 1 | Turn 162 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/vf2-speedup-networkx/trajectory.md) |
| `wal-recovery-ordering` | **`PASS`** | `1.0` | 483s | 32 | 79,168 | 0 | Verified pass | [trace](trajectories/wal-recovery-ordering/trajectory.md) |

