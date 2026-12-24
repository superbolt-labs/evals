# Terminal-Bench 4.1.1 Report — `muse-glimmer-1.5-30b-sb-q4_k_xl-n1-5090`

- **Model:** `Muse-Glimmer-1.5-30B-SB-Q4_K_XL` (`SB-Q4_K_XL (19 GiB)`)
- **Runtime / Hardware:** `llama.cpp SM120 (-c 524288, -np 1 single-slot, Q8_0 KV, ngram-mod)` on `RTX 5090 (32 GiB, SM120)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `stratified20`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `45 min` (`2700s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`45m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **20** | **4** | 0 | 10 | **5** | 0 | 1 | **20.0%** | 7 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `bun-sourcemap-leak` | **`FAIL`** | `0.0` | 570s | 30 | 62,208 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/bun-sourcemap-leak/trajectory.md) |
| `cad-model` | **`TIMEOUT_AGENT`** | `0.0` | 2700s | 122 | 191,119 | 1 | Turn 122 @ 2700s (`bash`) [PROGRESSING] | [trace](trajectories/cad-model/trajectory.md) |
| `cargo-flight-dispatch` | **`FAIL`** | `0.0` | 488s | 19 | 67,004 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cargo-flight-dispatch/trajectory.md) |
| `embedding-drift-monitor` | **`PASS`** | `1.0` | 732s | 40 | 56,425 | 0 | Verified pass | [trace](trajectories/embedding-drift-monitor/trajectory.md) |
| `foodstuff-beta-activity` | **`FAIL`** | `0.0` | 536s | 23 | 45,992 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/foodstuff-beta-activity/trajectory.md) |
| `heat-pump-warranty` | **`PASS`** | `1.0` | 667s | 24 | 127,251 | 0 | Verified pass | [trace](trajectories/heat-pump-warranty/trajectory.md) |
| `interleaved-vigenere` | **`TIMEOUT_AGENT`** | `0.0` | 2700s | 99 | 190,674 | 1 | Turn 99 @ 2700s (`bash`) [PROGRESSING] | [trace](trajectories/interleaved-vigenere/trajectory.md) |
| `intrastat-meldung` | **`FAIL`** | `0.0` | 640s | 30 | 168,496 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/intrastat-meldung/trajectory.md) |
| `ks-solver-cpp` | **`FAIL`** | `0.0` | 2145s | 38 | 77,009 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/ks-solver-cpp/trajectory.md) |
| `music-harmony` | **`FAIL`** | `0.0` | 2080s | 75 | 191,095 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/music-harmony/trajectory.md) |
| `mvcc-lsm-compaction` | **`PASS`** | `1.0` | 367s | 16 | 34,098 | 0 | Verified pass | [trace](trajectories/mvcc-lsm-compaction/trajectory.md) |
| `payments-pipeline-fix` | **`TIMEOUT_AGENT`** | `0.0` | 2700s | 17 | 30,539 | 0 | Turn 17 @ 2700s (`bash`) [PROGRESSING] | [trace](trajectories/payments-pipeline-fix/trajectory.md) |
| `photonic-waveguide-routing` | **`TIMEOUT_AGENT`** | `0.0` | 2700s | 6 | 12,850 | 0 | Turn 6 @ 2700s (`read`) [PROGRESSING] | [trace](trajectories/photonic-waveguide-routing/trajectory.md) |
| `pretrain-shard-corruption` | **`TIMEOUT_AGENT`** | `0.0` | 2700s | 178 | 190,988 | 1 | Turn 178 @ 2700s (`bash`) [LOOP] | [trace](trajectories/pretrain-shard-corruption/trajectory.md) |
| `protein-autointerp-disulfide` | **`FAIL`** | `0.0` | 1775s | 92 | 190,397 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/protein-autointerp-disulfide/trajectory.md) |
| `risk-scorer-replay` | **`INFRA_ERROR`** | `0.0` | 2s | 0 | 0 | 0 | NonZeroAgentExitCodeError: Command failed (exit 1): pi_instruction_04955ac42c8b4b6684143c8 | [trace](trajectories/risk-scorer-replay/trajectory.md) |
| `shadow-relay` | **`PASS`** | `1.0` | 2628s | 197 | 194,182 | 1 | Verified pass | [trace](trajectories/shadow-relay/trajectory.md) |
| `sound-change-cascade` | **`FAIL`** | `0.0` | 2524s | 125 | 191,152 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/sound-change-cascade/trajectory.md) |
| `vf2-speedup-networkx` | **`FAIL`** | `0.0` | 1984s | 93 | 129,457 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/vf2-speedup-networkx/trajectory.md) |
| `wal-recovery-ordering` | **`FAIL`** | `0.0` | 454s | 30 | 52,019 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/wal-recovery-ordering/trajectory.md) |

## LLM-as-a-Judge Verdicts (`DeepSeek-V4.1-Flash-1214` · Avg Score: `None/5.0`)

| Task | Status | Score | Root Cause | Timeout Progress | Judge Diagnosis |
|---|---|---:|---|---:|---|
| `bun-sourcemap-leak` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `cad-model` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `cargo-flight-dispatch` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `embedding-drift-monitor` | `PASS` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `foodstuff-beta-activity` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `heat-pump-warranty` | `PASS` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `interleaved-vigenere` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `intrastat-meldung` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `ks-solver-cpp` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `music-harmony` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `mvcc-lsm-compaction` | `PASS` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `payments-pipeline-fix` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `photonic-waveguide-routing` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `pretrain-shard-corruption` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `protein-autointerp-disulfide` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `risk-scorer-replay` | `INFRA_ERROR` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `shadow-relay` | `PASS` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `sound-change-cascade` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `vf2-speedup-networkx` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `wal-recovery-ordering` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
