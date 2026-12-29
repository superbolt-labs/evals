# Terminal-Bench 4.1.1 Report — `muse-glimmer-1.5-30b-sb-q4_k_xl-retry3connerr-3x-5090`

- **Model:** `Muse-Glimmer-1.5-30B-SB-Q4_K_XL` (`SB-Q4_K_XL (18.9 GiB)`)
- **Runtime / Hardware:** `llama.cpp SM120 unified (-c 262144, -np 1 single-slot, -ub 256, Q8_0 KV, ngram-mod, local NVMe)` on `RTX 5090 (32 GiB, SM120)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `/home/lou/Development/superbolt-evals/harnesses/terminal-bench-4.1/subsets/glimmer_3_connerr.txt`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `225 min` (`13500s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`225m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **3** | **2** | 0 | 0 | **1** | 0 | 0 | **66.7%** | 6 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `photonic-waveguide-routing` | **`PASS`** | `1.0` | 7007s | 81 | 198,412 | 1 | Verified pass | [trace](trajectories/photonic-waveguide-routing/trajectory.md) |
| `rs-archive-clone` | **`PASS`** | `1.0` | 4040s | 213 | 190,419 | 1 | Verified pass | [trace](trajectories/rs-archive-clone/trajectory.md) |
| `uefi-bootkit` | **`TIMEOUT_AGENT`** | `0.0` | 13500s | 268 | 189,410 | 4 | Turn 268 @ 13500s (`bash`) [LOOP] | [trace](trajectories/uefi-bootkit/trajectory.md) |

