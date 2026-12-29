# Terminal-Bench 4.1.1 Report — `muse-glimmer-1.5-30b-sb-q4_k_xl-retry3final-3x-5090`

- **Model:** `Muse-Glimmer-1.5-30B-SB-Q4_K_XL` (`SB-Q4_K_XL (18.9 GiB)`)
- **Runtime / Hardware:** `llama.cpp SM120 unified (-c 524288, -np 1 single-slot, -ub 256, Q8_0 KV, ngram-mod)` on `RTX 5090 (32 GiB, SM120)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `/home/lou/Development/superbolt-evals/harnesses/terminal-bench-4.1/subsets/glimmer_3_final3x.txt`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `225 min` (`13500s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`225m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **2** | **1** | 0 | 0 | **1** | 0 | 0 | **50.0%** | 6 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `takens-embedding-lean` | **`TIMEOUT_AGENT`** | `0.0` | 13500s | 648 | 190,216 | 5 | Turn 648 @ 13500s (`bash`) [PROGRESSING] | [trace](trajectories/takens-embedding-lean/trajectory.md) |
| `wdm-design` | **`PASS`** | `1.0` | 9998s | 140 | 189,586 | 1 | Verified pass | [trace](trajectories/wdm-design/trajectory.md) |

