# Terminal-Bench 4.1.1 Report — `nemotron-cascade-3-30b-a3b-sb-iq4_nl-n1-5090`

- **Model:** `Nemotron-Labs-Cascade-3-30B-A3B-SB-IQ4_NL` (`SB-IQ4_NL (17.6 GiB GOLD)`)
- **Runtime / Hardware:** `llama.cpp SM120 (-c 524288, -np 1 single-slot, Q8_0 KV, ngram-map-k)` on `RTX 5090 (32 GiB, SM120)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `stratified20`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `45 min` (`2700s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`45m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **20** | **1** | 0 | 17 | **0** | 0 | 2 | **5.0%** | 0 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `bun-sourcemap-leak` | **`FAIL`** | `0.0` | 637s | 36 | 104,053 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/bun-sourcemap-leak/trajectory.md) |
| `cad-model` | **`FAIL`** | `0.0` | 18s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cad-model/trajectory.md) |
| `cargo-flight-dispatch` | **`FAIL`** | `0.0` | 18s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cargo-flight-dispatch/trajectory.md) |
| `embedding-drift-monitor` | **`FAIL`** | `0.0` | 18s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/embedding-drift-monitor/trajectory.md) |
| `foodstuff-beta-activity` | **`FAIL`** | `0.0` | 18s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/foodstuff-beta-activity/trajectory.md) |
| `heat-pump-warranty` | **`FAIL`** | `0.0` | 18s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/heat-pump-warranty/trajectory.md) |
| `interleaved-vigenere` | **`FAIL`** | `0.0` | 18s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/interleaved-vigenere/trajectory.md) |
| `intrastat-meldung` | **`FAIL`** | `0.0` | 17s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/intrastat-meldung/trajectory.md) |
| `ks-solver-cpp` | **`FAIL`** | `0.0` | 18s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/ks-solver-cpp/trajectory.md) |
| `music-harmony` | **`FAIL`** | `0.0` | 18s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/music-harmony/trajectory.md) |
| `mvcc-lsm-compaction` | **`FAIL`** | `0.0` | 1013s | 33 | 81,135 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/mvcc-lsm-compaction/trajectory.md) |
| `payments-pipeline-fix` | **`INFRA_ERROR`** | `—` | 1413s | 42 | 153,886 | 0 | NonZeroAgentExitCodeError: Command failed (exit 137): pi_instruction_1e92cc6ad1c141ceafd48 | [trace](trajectories/payments-pipeline-fix/trajectory.md) |
| `photonic-waveguide-routing` | **`FAIL`** | `0.0` | 2439s | 15 | 42,099 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/photonic-waveguide-routing/trajectory.md) |
| `pretrain-shard-corruption` | **`FAIL`** | `0.0` | 18s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/pretrain-shard-corruption/trajectory.md) |
| `protein-autointerp-disulfide` | **`FAIL`** | `0.0` | 18s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/protein-autointerp-disulfide/trajectory.md) |
| `risk-scorer-replay` | **`INFRA_ERROR`** | `0.0` | 3s | 0 | 0 | 0 | NonZeroAgentExitCodeError: Command failed (exit 1): pi_instruction_31d244ed4e9044148a060b3 | [trace](trajectories/risk-scorer-replay/trajectory.md) |
| `shadow-relay` | **`FAIL`** | `0.0` | 17s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/shadow-relay/trajectory.md) |
| `sound-change-cascade` | **`FAIL`** | `0.0` | 18s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/sound-change-cascade/trajectory.md) |
| `vf2-speedup-networkx` | **`FAIL`** | `0.0` | 1436s | 104 | 178,585 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/vf2-speedup-networkx/trajectory.md) |
| `wal-recovery-ordering` | **`PASS`** | `1.0` | 1212s | 88 | 162,479 | 0 | Verified pass | [trace](trajectories/wal-recovery-ordering/trajectory.md) |

