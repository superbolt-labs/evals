# Terminal-Bench 4.1.1 Report — `muse-glimmer-1.5-30b-sb-q4_k_xl-retry13-3x-5090`

- **Model:** `Muse-Glimmer-1.5-30B-SB-Q4_K_XL` (`SB-Q4_K_XL (18.9 GiB)`)
- **Runtime / Hardware:** `llama.cpp SM120 (-c 524288, -np 1 single-slot, -ub 256, Q8_0 KV, ngram-mod)` on `RTX 5090 (32 GiB, SM120)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `/home/lou/Development/superbolt-evals/harnesses/terminal-bench-4.1/subsets/glimmer_13_retry3x.txt`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `225 min` (`13500s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`225m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **6** | **1** | 0 | 3 | **2** | 0 | 0 | **16.7%** | 7 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `coq-block-bound` | **`TIMEOUT_AGENT`** | `0.0` | 13500s | 16 | 34,573 | 0 | Turn 16 @ 13500s (`bash`) [PROGRESSING] | [trace](trajectories/coq-block-bound/trajectory.md) |
| `ctr-optimization` | **`TIMEOUT_AGENT`** | `0.0` | 13500s | 162 | 189,519 | 1 | Turn 162 @ 13500s (`bash`) [PROGRESSING] | [trace](trajectories/ctr-optimization/trajectory.md) |
| `layout-config-recreation` | **`FAIL`** | `0.0` | 8349s | 458 | 189,769 | 4 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/layout-config-recreation/trajectory.md) |
| `live-database-cutover` | **`FAIL`** | `0.0` | 6704s | 169 | 189,559 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/live-database-cutover/trajectory.md) |
| `medical-claims-processing` | **`PASS`** | `1.0` | 1314s | 74 | 186,064 | 1 | Verified pass | [trace](trajectories/medical-claims-processing/trajectory.md) |
| `roy-polymorph-cn` | **`FAIL`** | `0.0` | 557s | 23 | 64,985 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/roy-polymorph-cn/trajectory.md) |

