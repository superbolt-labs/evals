# Terminal-Bench 4.1.1 Report — `nemochonk-nano-95b-a7b-sb-iq4_xs-gb10`

- **Model:** `NemoChonk-Nano-95B-A7B-Preview-SB-IQ4_XS` (`SB-IQ4_XS (50 GiB + Native BF16 MTP)`)
- **Runtime / Hardware:** `llama.cpp SM121a (-c 524288, -np 1 single-slot, Q8_0 KV)` on `DGX Spark GB10 (128 GiB, SM121a)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `stratified20`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `60 min` (`3600s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`60m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **20** | **3** | 0 | 5 | **11** | 0 | 1 | **15.0%** | 6 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `bun-sourcemap-leak` | **`FAIL`** | `0.0` | 1246s | 38 | 45,067 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/bun-sourcemap-leak/trajectory.md) |
| `cad-model` | **`FAIL`** | `0.0` | 2544s | 58 | 187,976 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cad-model/trajectory.md) |
| `cargo-flight-dispatch` | **`FAIL`** | `0.0` | 1951s | 21 | 75,961 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cargo-flight-dispatch/trajectory.md) |
| `embedding-drift-monitor` | **`TIMEOUT_AGENT`** | `1.0` | 3600s | 87 | 103,962 | 0 | Turn 87 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/embedding-drift-monitor/trajectory.md) |
| `foodstuff-beta-activity` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 105 | 191,042 | 1 | Turn 105 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/foodstuff-beta-activity/trajectory.md) |
| `heat-pump-warranty` | **`PASS`** | `1.0` | 2940s | 69 | 139,563 | 0 | Verified pass | [trace](trajectories/heat-pump-warranty/trajectory.md) |
| `interleaved-vigenere` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 116 | 175,447 | 0 | Turn 116 @ 3600s (`bash`) [LOOP] | [trace](trajectories/interleaved-vigenere/trajectory.md) |
| `intrastat-meldung` | **`FAIL`** | `0.0` | 2374s | 43 | 194,916 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/intrastat-meldung/trajectory.md) |
| `ks-solver-cpp` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 70 | 92,405 | 0 | Turn 70 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/ks-solver-cpp/trajectory.md) |
| `music-harmony` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 83 | 202,586 | 1 | Turn 83 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/music-harmony/trajectory.md) |
| `mvcc-lsm-compaction` | **`PASS`** | `1.0` | 1353s | 18 | 36,396 | 0 | Verified pass | [trace](trajectories/mvcc-lsm-compaction/trajectory.md) |
| `payments-pipeline-fix` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 65 | 111,567 | 0 | Turn 65 @ 3600s (`edit`) [PROGRESSING] | [trace](trajectories/payments-pipeline-fix/trajectory.md) |
| `photonic-waveguide-routing` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 19 | 69,636 | 0 | Turn 19 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/photonic-waveguide-routing/trajectory.md) |
| `pretrain-shard-corruption` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 35 | 194,286 | 1 | Turn 35 @ 3600s (`bash`) [LOOP] | [trace](trajectories/pretrain-shard-corruption/trajectory.md) |
| `protein-autointerp-disulfide` | **`FAIL`** | `0.0` | 3515s | 98 | 191,088 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/protein-autointerp-disulfide/trajectory.md) |
| `risk-scorer-replay` | **`INFRA_ERROR`** | `0.0` | 4s | 0 | 0 | 0 | NonZeroAgentExitCodeError: Command failed (exit 1): pi_instruction_2e01b380abd24858a2fbc84 | [trace](trajectories/risk-scorer-replay/trajectory.md) |
| `shadow-relay` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 63 | 193,478 | 1 | Turn 63 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/shadow-relay/trajectory.md) |
| `sound-change-cascade` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 49 | 163,599 | 0 | Turn 49 @ 3600s (`bash`) [PROGRESSING] | [trace](trajectories/sound-change-cascade/trajectory.md) |
| `vf2-speedup-networkx` | **`TIMEOUT_AGENT`** | `0.0` | 3600s | 130 | 151,298 | 0 | Turn 130 @ 3600s (`read`) [PROGRESSING] | [trace](trajectories/vf2-speedup-networkx/trajectory.md) |
| `wal-recovery-ordering` | **`PASS`** | `1.0` | 2900s | 52 | 98,301 | 0 | Verified pass | [trace](trajectories/wal-recovery-ordering/trajectory.md) |

## LLM-as-a-Judge Verdicts (`DeepSeek-V4.1-Flash-1214` · Avg Score: `None/5.0`)

| Task | Status | Score | Root Cause | Timeout Progress | Judge Diagnosis |
|---|---|---:|---|---:|---|
| `bun-sourcemap-leak` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `cad-model` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `cargo-flight-dispatch` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `embedding-drift-monitor` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `foodstuff-beta-activity` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `heat-pump-warranty` | `PASS` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `interleaved-vigenere` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `intrastat-meldung` | `FAIL` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `ks-solver-cpp` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
| `music-harmony` | `TIMEOUT_AGENT` | **`None`** | `judge_error` | — | Judge call failed: <urlopen error [Errno 111] Connection refused> |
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
