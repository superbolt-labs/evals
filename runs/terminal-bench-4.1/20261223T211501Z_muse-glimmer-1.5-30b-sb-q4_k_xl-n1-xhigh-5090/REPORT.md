# Terminal-Bench 4.1.1 Report — `muse-glimmer-1.5-30b-sb-q4_k_xl-n1-xhigh-5090`

- **Model:** `Muse-Glimmer-1.5-30B-SB-Q4_K_XL` (`SB-Q4_K_XL (19 GiB)`)
- **Runtime / Hardware:** `llama.cpp SM120 (-c 524288, -np 1 single-slot, Q8_0 KV, ngram-mod)` on `RTX 5090 (32 GiB, SM120)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `stratified20`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `75 min` (`4500s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`75m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **20** | **6** | 0 | 13 | **1** | 0 | 0 | **30.0%** | 7 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `bun-sourcemap-leak` | **`FAIL`** | `0.0` | 1214s | 42 | 79,621 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/bun-sourcemap-leak/trajectory.md) |
| `cad-model` | **`FAIL`** | `0.0` | 2293s | 140 | 192,001 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cad-model/trajectory.md) |
| `cargo-flight-dispatch` | **`FAIL`** | `0.0` | 962s | 37 | 94,947 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cargo-flight-dispatch/trajectory.md) |
| `embedding-drift-monitor` | **`PASS`** | `1.0` | 962s | 46 | 79,648 | 0 | Verified pass | [trace](trajectories/embedding-drift-monitor/trajectory.md) |
| `foodstuff-beta-activity` | **`FAIL`** | `0.0` | 747s | 30 | 66,009 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/foodstuff-beta-activity/trajectory.md) |
| `heat-pump-warranty` | **`FAIL`** | `0.0` | 920s | 42 | 152,564 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/heat-pump-warranty/trajectory.md) |
| `interleaved-vigenere` | **`FAIL`** | `0.0` | 4440s | 147 | 193,711 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/interleaved-vigenere/trajectory.md) |
| `intrastat-meldung` | **`FAIL`** | `0.0` | 833s | 65 | 178,982 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/intrastat-meldung/trajectory.md) |
| `ks-solver-cpp` | **`FAIL`** | `0.0` | 1688s | 29 | 70,100 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/ks-solver-cpp/trajectory.md) |
| `music-harmony` | **`FAIL`** | `0.0` | 1728s | 47 | 184,358 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/music-harmony/trajectory.md) |
| `mvcc-lsm-compaction` | **`PASS`** | `1.0` | 396s | 19 | 35,343 | 0 | Verified pass | [trace](trajectories/mvcc-lsm-compaction/trajectory.md) |
| `payments-pipeline-fix` | **`PASS`** | `1.0` | 2257s | 89 | 134,606 | 0 | Verified pass | [trace](trajectories/payments-pipeline-fix/trajectory.md) |
| `photonic-waveguide-routing` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 10 | 49,471 | 0 | Turn 10 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/photonic-waveguide-routing/trajectory.md) |
| `pretrain-shard-corruption` | **`PASS`** | `1.0` | 2414s | 105 | 194,341 | 1 | Verified pass | [trace](trajectories/pretrain-shard-corruption/trajectory.md) |
| `protein-autointerp-disulfide` | **`FAIL`** | `0.0` | 4476s | 64 | 122,862 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/protein-autointerp-disulfide/trajectory.md) |
| `risk-scorer-replay` | **`FAIL`** | `0.0` | 2618s | 92 | 190,809 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/risk-scorer-replay/trajectory.md) |
| `shadow-relay` | **`PASS`** | `1.0` | 1948s | 108 | 191,300 | 1 | Verified pass | [trace](trajectories/shadow-relay/trajectory.md) |
| `sound-change-cascade` | **`FAIL`** | `0.0` | 4022s | 87 | 193,803 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/sound-change-cascade/trajectory.md) |
| `vf2-speedup-networkx` | **`FAIL`** | `0.0` | 4234s | 157 | 190,454 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/vf2-speedup-networkx/trajectory.md) |
| `wal-recovery-ordering` | **`PASS`** | `1.0` | 1011s | 42 | 70,699 | 0 | Verified pass | [trace](trajectories/wal-recovery-ordering/trajectory.md) |

