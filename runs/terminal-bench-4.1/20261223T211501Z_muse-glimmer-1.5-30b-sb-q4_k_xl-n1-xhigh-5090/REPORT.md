# Terminal-Bench 4.1.1 Report — `muse-glimmer-1.5-30b-sb-q4_k_xl-n1-xhigh-5090`

- **Model:** `Muse-Glimmer-1.5-30B-SB-Q4_K_XL` (`SB-Q4_K_XL (19 GiB)`)
- **Runtime / Hardware:** `llama.cpp SM120 (-c 524288, -np 1 single-slot, -ub 256, Q8_0 KV, ngram-mod)` on `RTX 5090 (32 GiB, SM120)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `full63_cpu`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `75 min` (`4500s`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`75m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **63** | **16** | 0 | 34 | **11** | 0 | 2 | **25.4%** | 30 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---|---|
| `atrx-vep-crispr` | **`PASS`** | `1.0` | 881s | 42 | 127,848 | 0 | Verified pass | [trace](trajectories/atrx-vep-crispr/trajectory.md) |
| `batched-eval-parity` | **`FAIL`** | `0.0` | 1379s | 62 | 158,083 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/batched-eval-parity/trajectory.md) |
| `biped-contact-dynamics` | **`FAIL`** | `0.0` | 2416s | 77 | 194,615 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/biped-contact-dynamics/trajectory.md) |
| `bun-sourcemap-leak` | **`FAIL`** | `0.0` | 1214s | 42 | 79,621 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/bun-sourcemap-leak/trajectory.md) |
| `cad-model` | **`FAIL`** | `0.0` | 2293s | 140 | 192,001 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cad-model/trajectory.md) |
| `cargo-flight-dispatch` | **`FAIL`** | `0.0` | 962s | 37 | 94,947 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/cargo-flight-dispatch/trajectory.md) |
| `coq-block-bound` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 6 | 21,183 | 0 | Turn 6 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/coq-block-bound/trajectory.md) |
| `ctr-optimization` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 78 | 186,576 | 0 | Turn 78 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/ctr-optimization/trajectory.md) |
| `cumulative-layout-shift` | **`PASS`** | `1.0` | 2950s | 154 | 190,085 | 1 | Verified pass | [trace](trajectories/cumulative-layout-shift/trajectory.md) |
| `data-anonymization` | **`FAIL`** | `0.0` | 2139s | 73 | 192,741 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/data-anonymization/trajectory.md) |
| `distributed-dedup` | **`FAIL`** | `0.0` | 3184s | 85 | 114,597 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/distributed-dedup/trajectory.md) |
| `embedding-drift-monitor` | **`PASS`** | `1.0` | 962s | 46 | 79,648 | 0 | Verified pass | [trace](trajectories/embedding-drift-monitor/trajectory.md) |
| `fin-saccr-rwa` | **`PASS`** | `1.0` | 821s | 23 | 67,432 | 0 | Verified pass | [trace](trajectories/fin-saccr-rwa/trajectory.md) |
| `foodstuff-beta-activity` | **`FAIL`** | `0.0` | 747s | 30 | 66,009 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/foodstuff-beta-activity/trajectory.md) |
| `formal-crypto` | **`PASS`** | `1.0` | 1159s | 53 | 194,829 | 1 | Verified pass | [trace](trajectories/formal-crypto/trajectory.md) |
| `freecad-impeller` | **`FAIL`** | `0.0` | 535s | 22 | 54,929 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/freecad-impeller/trajectory.md) |
| `freecad-platform-drawing` | **`FAIL`** | `0.0` | 2143s | 117 | 195,379 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/freecad-platform-drawing/trajectory.md) |
| `freecad-spring-clip` | **`FAIL`** | `0.0` | 2042s | 62 | 155,005 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/freecad-spring-clip/trajectory.md) |
| `freight-dispatch-shift` | **`FAIL`** | `0.0` | 1660s | 72 | 148,042 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/freight-dispatch-shift/trajectory.md) |
| `glycan-ms2-elucidation` | **`FAIL`** | `0.0` | 1566s | 36 | 151,074 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/glycan-ms2-elucidation/trajectory.md) |
| `gsea-proteomics` | **`FAIL`** | `0.0` | 981s | 76 | 166,697 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/gsea-proteomics/trajectory.md) |
| `heat-pump-warranty` | **`FAIL`** | `0.0` | 920s | 42 | 152,564 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/heat-pump-warranty/trajectory.md) |
| `hof-topology-interpenetration` | **`FAIL`** | `0.0` | 3119s | 106 | 192,885 | 2 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/hof-topology-interpenetration/trajectory.md) |
| `html-js-filter` | **`FAIL`** | `0.0` | 1369s | 50 | 108,194 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/html-js-filter/trajectory.md) |
| `interleaved-vigenere` | **`FAIL`** | `0.0` | 4440s | 147 | 193,711 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/interleaved-vigenere/trajectory.md) |
| `intrastat-meldung` | **`FAIL`** | `0.0` | 833s | 65 | 178,982 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/intrastat-meldung/trajectory.md) |
| `ks-solver-cpp` | **`FAIL`** | `0.0` | 1688s | 29 | 70,100 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/ks-solver-cpp/trajectory.md) |
| `kv-live-surgery` | **`FAIL`** | `0.0` | 2268s | 111 | 193,602 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/kv-live-surgery/trajectory.md) |
| `lake-temp-glm` | **`FAIL`** | `0.0` | 2809s | 91 | 194,899 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/lake-temp-glm/trajectory.md) |
| `layout-config-recreation` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 229 | 193,725 | 2 | Turn 229 @ 4500s (`bash`) [LOOP] | [trace](trajectories/layout-config-recreation/trajectory.md) |
| `layout-config-recreation2` | **`FAIL`** | `0.0` | 1767s | 54 | 185,099 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/layout-config-recreation2/trajectory.md) |
| `legacy-utility-triage` | **`PASS`** | `1.0` | 3134s | 76 | 153,441 | 0 | Verified pass | [trace](trajectories/legacy-utility-triage/trajectory.md) |
| `live-database-cutover` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 54 | 125,051 | 0 | Turn 54 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/live-database-cutover/trajectory.md) |
| `medical-claims-processing` | **`INFRA_ERROR`** | `—` | 26s | 0 | 0 | 0 | RuntimeError: Agent setup failed: Pi MCP adapter pi-mcp-adapter@2.34.0 requires Pi <0.86.0 | [trace](trajectories/medical-claims-processing/trajectory.md) |
| `mp-checkpoint-consolidation` | **`PASS`** | `1.0` | 2471s | 63 | 163,850 | 0 | Verified pass | [trace](trajectories/mp-checkpoint-consolidation/trajectory.md) |
| `music-harmony` | **`FAIL`** | `0.0` | 1728s | 47 | 184,358 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/music-harmony/trajectory.md) |
| `mvcc-lsm-compaction` | **`PASS`** | `1.0` | 396s | 19 | 35,343 | 0 | Verified pass | [trace](trajectories/mvcc-lsm-compaction/trajectory.md) |
| `nextjs-performance` | **`FAIL`** | `0.0` | 1025s | 75 | 75,226 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/nextjs-performance/trajectory.md) |
| `ontology-kg-querying` | **`FAIL`** | `0.0` | 1803s | 53 | 194,938 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/ontology-kg-querying/trajectory.md) |
| `payments-pipeline-fix` | **`PASS`** | `1.0` | 2257s | 89 | 134,606 | 0 | Verified pass | [trace](trajectories/payments-pipeline-fix/trajectory.md) |
| `photonic-waveguide-routing` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 10 | 49,471 | 0 | Turn 10 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/photonic-waveguide-routing/trajectory.md) |
| `pretrain-shard-corruption` | **`PASS`** | `1.0` | 2414s | 105 | 194,341 | 1 | Verified pass | [trace](trajectories/pretrain-shard-corruption/trajectory.md) |
| `production-planning` | **`FAIL`** | `0.0` | 2522s | 55 | 190,584 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/production-planning/trajectory.md) |
| `protein-autointerp-disulfide` | **`FAIL`** | `0.0` | 4476s | 64 | 122,862 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/protein-autointerp-disulfide/trajectory.md) |
| `react-lead-form` | **`PASS`** | `1.0` | 1122s | 42 | 105,970 | 0 | Verified pass | [trace](trajectories/react-lead-form/trajectory.md) |
| `retro-console-soc` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 100 | 192,499 | 1 | Turn 100 @ 4500s (`edit`) [PROGRESSING] | [trace](trajectories/retro-console-soc/trajectory.md) |
| `risk-scorer-replay` | **`FAIL`** | `0.0` | 2618s | 92 | 190,809 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/risk-scorer-replay/trajectory.md) |
| `roy-polymorph-cn` | **`INFRA_ERROR`** | `—` | 54s | 0 | 0 | 0 | NonZeroAgentExitCodeError: Command failed (exit 3): set -euo pipefail; curl -o- https://ra | [trace](trajectories/roy-polymorph-cn/trajectory.md) |
| `rs-archive-clone` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 166 | 190,241 | 1 | Turn 166 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/rs-archive-clone/trajectory.md) |
| `satb-audio-transcription` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 85 | 210,691 | 1 | Turn 85 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/satb-audio-transcription/trajectory.md) |
| `session-window-debug` | **`FAIL`** | `0.0` | 871s | 25 | 65,273 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/session-window-debug/trajectory.md) |
| `sglang-qwen-burst` | **`PASS`** | `1.0` | 1861s | 163 | 190,186 | 1 | Verified pass | [trace](trajectories/sglang-qwen-burst/trajectory.md) |
| `shadow-relay` | **`PASS`** | `1.0` | 1948s | 108 | 191,300 | 1 | Verified pass | [trace](trajectories/shadow-relay/trajectory.md) |
| `sound-change-cascade` | **`FAIL`** | `0.0` | 4022s | 87 | 193,803 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/sound-change-cascade/trajectory.md) |
| `takens-embedding-lean` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 184 | 190,222 | 1 | Turn 184 @ 4500s (`bash`) [LOOP] | [trace](trajectories/takens-embedding-lean/trajectory.md) |
| `telecom-entity-resolution` | **`PASS`** | `1.0` | 2188s | 83 | 191,134 | 1 | Verified pass | [trace](trajectories/telecom-entity-resolution/trajectory.md) |
| `uefi-bootkit` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 169 | 198,144 | 3 | Turn 169 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/uefi-bootkit/trajectory.md) |
| `vba-userform-port` | **`FAIL`** | `0.0` | 1312s | 68 | 119,814 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/vba-userform-port/trajectory.md) |
| `vf2-speedup-networkx` | **`FAIL`** | `0.0` | 4234s | 157 | 190,454 | 1 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/vf2-speedup-networkx/trajectory.md) |
| `vllm-deepseek-streaming` | **`FAIL`** | `0.0` | 1292s | 75 | 189,410 | 0 | Agent completed; verifier returned reward=0.0 | [trace](trajectories/vllm-deepseek-streaming/trajectory.md) |
| `vpp-loss-divergence` | **`PASS`** | `1.0` | 1259s | 121 | 191,519 | 1 | Verified pass | [trace](trajectories/vpp-loss-divergence/trajectory.md) |
| `wal-recovery-ordering` | **`PASS`** | `1.0` | 1011s | 42 | 70,699 | 0 | Verified pass | [trace](trajectories/wal-recovery-ordering/trajectory.md) |
| `wdm-design` | **`TIMEOUT_AGENT`** | `0.0` | 4500s | 48 | 90,871 | 0 | Turn 48 @ 4500s (`bash`) [PROGRESSING] | [trace](trajectories/wdm-design/trajectory.md) |

