# Terminal-Bench 4.1.1 Report — `muse-glimmer-1.5-30b-sb-q4_k_xl-retry7rem-3x-5090`

- **Model:** `Muse-Glimmer-1.5-30B-SB-Q4_K_XL` (`SB-Q4_K_XL (18.9 GiB)`)
- **Runtime / Hardware:** `llama.cpp SM120 unified (-c 524288, -np 1 single-slot, -ub 256, Q8_0 KV, ngram-mod)` on `RTX 5090 (32 GiB, SM120)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `/home/lou/Development/superbolt-evals/harnesses/terminal-bench-4.1/subsets/glimmer_7_remaining3x.txt`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `225 min` (`13500s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`225m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **4** | **1** | 0 | 3 | **0** | 0 | 0 | **25.0%** | 4 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `photonic-waveguide-routing` | **`FAIL`** | `0.0` | 9235s | 135 | 235,037 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/photonic-waveguide-routing/trajectory.md) |
| `retro-console-soc` | **`FAIL`** | `0.0` | 7003s | 187 | 194,162 | 2 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/retro-console-soc/trajectory.md) |
| `rs-archive-clone` | **`FAIL`** | `0.0` | 16s | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/rs-archive-clone/trajectory.md) |
| `satb-audio-transcription` | **`PASS`** | `1.0` | 2308s | 68 | 189,215 | 1 | Verified pass | [trace](trajectories/satb-audio-transcription/trajectory.md) |

