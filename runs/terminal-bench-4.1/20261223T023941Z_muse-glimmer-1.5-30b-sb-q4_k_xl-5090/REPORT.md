# Terminal-Bench 4.1.1 Report — `muse-glimmer-1.5-30b-sb-q4_k_xl-5090`

- **Model:** `Muse-Glimmer-1.5-30B-SB-Q4_K_XL` (`SB-Q4_K_XL (19 GiB)`)
- **Runtime / Hardware:** `llama.cpp SM120 (--kv-unified 512K, -np 4 -cb, Q8_0 KV, ngram-mod)` on `RTX 5090 (32 GiB, SM120)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `stratified20`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `45 min` (`2700s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`45m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **20** | **4** | 0 | 7 | **8** | 0 | 1 | **20.0%** | 2 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `bun-sourcemap-leak` | **`FAIL`** | `0.0` | 790s | 35 | 53,897 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/bun-sourcemap-leak/trajectory.md) |
| `cad-model` | **`TIMEOUT_AGENT`** | `0.0` | 2700s | 79 | 135,838 | 0 | Turn 79 @ 2700s (`bash`) [LOOP] | [trace](trajectories/cad-model/trajectory.md) |
| `cargo-flight-dispatch` | **`FAIL`** | `0.0` | 1674s | 38 | 88,582 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cargo-flight-dispatch/trajectory.md) |
| `embedding-drift-monitor` | **`PASS`** | `1.0` | 1385s | 43 | 56,962 | 0 | Verified pass | [trace](trajectories/embedding-drift-monitor/trajectory.md) |
| `foodstuff-beta-activity` | **`FAIL`** | `0.0` | 552s | 26 | 36,936 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/foodstuff-beta-activity/trajectory.md) |
| `heat-pump-warranty` | **`FAIL`** | `0.0` | 1500s | 25 | 112,702 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/heat-pump-warranty/trajectory.md) |
| `interleaved-vigenere` | **`PASS`** | `1.0` | 1792s | 46 | 81,787 | 0 | Verified pass | [trace](trajectories/interleaved-vigenere/trajectory.md) |
| `intrastat-meldung` | **`FAIL`** | `0.0` | 1278s | 52 | 193,246 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/intrastat-meldung/trajectory.md) |
| `ks-solver-cpp` | **`TIMEOUT_AGENT`** | `0.0` | 2700s | 13 | 51,556 | 0 | Turn 13 @ 2700s (`bash`) [PROGRESSING] | [trace](trajectories/ks-solver-cpp/trajectory.md) |
| `music-harmony` | **`FAIL`** | `0.0` | 2419s | 43 | 181,715 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/music-harmony/trajectory.md) |
| `mvcc-lsm-compaction` | **`PASS`** | `1.0` | 691s | 15 | 31,331 | 0 | Verified pass | [trace](trajectories/mvcc-lsm-compaction/trajectory.md) |
| `payments-pipeline-fix` | **`TIMEOUT_AGENT`** | `0.0` | 2700s | 100 | 135,955 | 0 | Turn 100 @ 2700s (`bash`) [PROGRESSING] | [trace](trajectories/payments-pipeline-fix/trajectory.md) |
| `photonic-waveguide-routing` | **`TIMEOUT_AGENT`** | `0.0` | 2700s | 5 | 12,887 | 0 | Turn 5 @ 2700s (`read`) [PROGRESSING] | [trace](trajectories/photonic-waveguide-routing/trajectory.md) |
| `pretrain-shard-corruption` | **`TIMEOUT_AGENT`** | `0.0` | 2700s | 99 | 191,911 | 1 | Turn 99 @ 2700s (`bash`) [LOOP] | [trace](trajectories/pretrain-shard-corruption/trajectory.md) |
| `protein-autointerp-disulfide` | **`FAIL`** | `0.0` | 2419s | 72 | 180,629 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/protein-autointerp-disulfide/trajectory.md) |
| `risk-scorer-replay` | **`INFRA_ERROR`** | `0.0` | 1s | 0 | 0 | 0 | NonZeroAgentExitCodeError: Command failed (exit 1): chmod 600 /tmp/harbor-pi-agent/models. | [trace](trajectories/risk-scorer-replay/trajectory.md) |
| `shadow-relay` | **`TIMEOUT_AGENT`** | `0.0` | 2700s | 42 | 137,450 | 0 | Turn 42 @ 2700s (`bash`) [LOOP] | [trace](trajectories/shadow-relay/trajectory.md) |
| `sound-change-cascade` | **`TIMEOUT_AGENT`** | `0.0` | 2700s | 55 | 119,638 | 0 | Turn 55 @ 2700s (`bash`) [LOOP] | [trace](trajectories/sound-change-cascade/trajectory.md) |
| `vf2-speedup-networkx` | **`TIMEOUT_AGENT`** | `0.0` | 2700s | 56 | 92,604 | 0 | Turn 56 @ 2700s (`bash`) [PROGRESSING] | [trace](trajectories/vf2-speedup-networkx/trajectory.md) |
| `wal-recovery-ordering` | **`PASS`** | `1.0` | 1044s | 35 | 60,302 | 0 | Verified pass | [trace](trajectories/wal-recovery-ordering/trajectory.md) |

## LLM-as-a-Judge Verdicts (`DeepSeek-V4.1-Flash-1214` · Avg Score: `None/5.0`)

| Task | Status | Score | Root Cause | Timeout Progress | Judge Diagnosis |
|---|---|---:|---|---:|---|
| `bun-sourcemap-leak` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `cad-model` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `cargo-flight-dispatch` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `embedding-drift-monitor` | `PASS` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `foodstuff-beta-activity` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `heat-pump-warranty` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `interleaved-vigenere` | `PASS` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `intrastat-meldung` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `ks-solver-cpp` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `music-harmony` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `mvcc-lsm-compaction` | `PASS` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `payments-pipeline-fix` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `photonic-waveguide-routing` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `pretrain-shard-corruption` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `protein-autointerp-disulfide` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `risk-scorer-replay` | `INFRA_ERROR` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `shadow-relay` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `sound-change-cascade` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `vf2-speedup-networkx` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `wal-recovery-ordering` | `PASS` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
