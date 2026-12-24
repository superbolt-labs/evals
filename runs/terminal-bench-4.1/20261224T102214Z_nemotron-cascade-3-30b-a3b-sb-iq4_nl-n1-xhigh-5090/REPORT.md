# Terminal-Bench 4.1.1 Report — `nemotron-cascade-3-30b-a3b-sb-iq4_nl-n1-xhigh-5090`

- **Model:** `Nemotron-Labs-Cascade-3-30B-A3B-SB-IQ4_NL` (`SB-IQ4_NL (17.6 GiB GOLD)`)
- **Runtime / Hardware:** `llama.cpp SM120 (-c 524288, -np 1 single-slot, Q8_0 KV, ngram-map-k)` on `RTX 5090 (32 GiB, SM120)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `stratified20`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `75 min` (`4500s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`75m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **20** | **2** | 0 | 14 | **4** | 0 | 0 | **10.0%** | 12 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `bun-sourcemap-leak` | **`FAIL`** | `0.0` | 567s | 40 | 137,501 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/bun-sourcemap-leak/trajectory.md) |
| `cad-model` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 78 | 108,415 | 0 | Turn 78 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/cad-model/trajectory.md) |
| `cargo-flight-dispatch` | **`FAIL`** | `0.0` | 1042s | 34 | 143,405 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cargo-flight-dispatch/trajectory.md) |
| `embedding-drift-monitor` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 24 | 40,927 | 0 | Turn 24 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/embedding-drift-monitor/trajectory.md) |
| `foodstuff-beta-activity` | **`FAIL`** | `0.0` | 2347s | 28 | 92,650 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/foodstuff-beta-activity/trajectory.md) |
| `heat-pump-warranty` | **`FAIL`** | `0.0` | 1106s | 76 | 246,597 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/heat-pump-warranty/trajectory.md) |
| `interleaved-vigenere` | **`FAIL`** | `0.0` | 2569s | 170 | 209,230 | 2 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/interleaved-vigenere/trajectory.md) |
| `intrastat-meldung` | **`FAIL`** | `0.0` | 951s | 72 | 253,311 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/intrastat-meldung/trajectory.md) |
| `ks-solver-cpp` | **`FAIL`** | `0.0` | 1475s | 94 | 407,276 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/ks-solver-cpp/trajectory.md) |
| `music-harmony` | **`FAIL`** | `0.0` | 2974s | 75 | 273,952 | 2 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/music-harmony/trajectory.md) |
| `mvcc-lsm-compaction` | **`PASS`** | `1.0` | 328s | 21 | 72,910 | 0 | Verified pass | [trace](trajectories/mvcc-lsm-compaction/trajectory.md) |
| `payments-pipeline-fix` | **`FAIL`** | `0.0` | 1174s | 112 | 192,834 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/payments-pipeline-fix/trajectory.md) |
| `photonic-waveguide-routing` | **`FAIL`** | `0.0` | 1556s | 17 | 47,256 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/photonic-waveguide-routing/trajectory.md) |
| `pretrain-shard-corruption` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 82 | 214,597 | 0 | Turn 82 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/pretrain-shard-corruption/trajectory.md) |
| `protein-autointerp-disulfide` | **`FAIL`** | `0.0` | 16s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/protein-autointerp-disulfide/trajectory.md) |
| `risk-scorer-replay` | **`FAIL`** | `0.0` | 2186s | 241 | 257,778 | 2 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/risk-scorer-replay/trajectory.md) |
| `shadow-relay` | **`FAIL`** | `0.0` | 2563s | 61 | 257,248 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/shadow-relay/trajectory.md) |
| `sound-change-cascade` | **`FAIL`** | `0.0` | 2920s | 230 | 255,102 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/sound-change-cascade/trajectory.md) |
| `vf2-speedup-networkx` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 13 | 32,822 | 0 | Turn 13 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/vf2-speedup-networkx/trajectory.md) |
| `wal-recovery-ordering` | **`PASS`** | `1.0` | 737s | 60 | 156,776 | 0 | Verified pass | [trace](trajectories/wal-recovery-ordering/trajectory.md) |

