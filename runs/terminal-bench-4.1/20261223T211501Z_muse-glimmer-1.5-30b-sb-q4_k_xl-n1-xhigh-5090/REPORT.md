# Terminal-Bench 4.1.1 Report — `muse-glimmer-1.5-30b-sb-q4_k_xl-n1-xhigh-5090`

- **Model:** `Muse-Glimmer-1.5-30B-SB-Q4_K_XL` (`SB-Q4_K_XL (19 GiB)`)
- **Runtime / Hardware:** `llama.cpp SM120 (-c 524288, -np 1 single-slot, -ub 256, Q8_0 KV, ngram-mod)` on `RTX 5090 (32 GiB, SM120)`
- **Dataset:** `terminal-bench/terminal-bench@4.1.1` (`sha256:bdba8bc617c2...`, subset `full63_cpu`)
- **Pi Compaction:** Window `262,144` · Compact at **`190,000`** · Keep recent `24,000`
- **Timeout Cap:** `75 min` base (`225 min` / 3× hardware-normalized cap for 2 retried timeout/infra tasks via `20261228T183938Z_muse-glimmer-1.5-30b-sb-q4_k_xl-retry3final-3x-5090`, Pi `0.85.1`)
- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)

## Score & Timeout Breakdown

| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **63** | **19** | 0 | 41 | **3** | 0 | 0 | **30.2%** | 43 |

## Per-Task Trajectories & Timeout Forensics

| Task | Status | Reward | Elapsed | Cap | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| `atrx-vep-crispr` | **PASS** | 1.00 | 881s | 75m | 42 | 127,848 | 0 |  | [trace](./trajectories/atrx-vep-crispr/trajectory.md) |
| `batched-eval-parity` | **FAIL** | 0.00 | 1379s | 75m | 62 | 158,083 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/batched-eval-parity/trajectory.md) |
| `biped-contact-dynamics` | **FAIL** | 0.00 | 2416s | 75m | 77 | 194,615 | 1 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/biped-contact-dynamics/trajectory.md) |
| `bun-sourcemap-leak` | **FAIL** | 0.00 | 1214s | 75m | 42 | 79,621 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/bun-sourcemap-leak/trajectory.md) |
| `cad-model` | **FAIL** | 0.00 | 2293s | 75m | 140 | 192,001 | 1 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/cad-model/trajectory.md) |
| `cargo-flight-dispatch` | **FAIL** | 0.00 | 962s | 75m | 37 | 94,947 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/cargo-flight-dispatch/trajectory.md) |
| `coq-block-bound` | **TIMEOUT_AGENT** | 0.00 | 13500s | 225m | 16 | 34,573 | 0 | Turn 16 @ 13500s (`bash`) [PROGRESSING] [retried 3× from TIMEOUT_AGENT] | [trace](./trajectories/coq-block-bound/trajectory.md) |
| `ctr-optimization` | **TIMEOUT_AGENT** | 0.00 | 13500s | 225m | 162 | 189,519 | 1 | Turn 162 @ 13500s (`bash`) [PROGRESSING] [retried 3× from TIMEOUT_AGENT] | [trace](./trajectories/ctr-optimization/trajectory.md) |
| `cumulative-layout-shift` | **PASS** | 1.00 | 2950s | 75m | 154 | 190,085 | 1 |  | [trace](./trajectories/cumulative-layout-shift/trajectory.md) |
| `data-anonymization` | **FAIL** | 0.00 | 2139s | 75m | 73 | 192,741 | 1 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/data-anonymization/trajectory.md) |
| `distributed-dedup` | **FAIL** | 0.00 | 3184s | 75m | 85 | 114,597 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/distributed-dedup/trajectory.md) |
| `embedding-drift-monitor` | **PASS** | 1.00 | 962s | 75m | 46 | 79,648 | 0 |  | [trace](./trajectories/embedding-drift-monitor/trajectory.md) |
| `fin-saccr-rwa` | **PASS** | 1.00 | 821s | 75m | 23 | 67,432 | 0 |  | [trace](./trajectories/fin-saccr-rwa/trajectory.md) |
| `foodstuff-beta-activity` | **FAIL** | 0.00 | 747s | 75m | 30 | 66,009 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/foodstuff-beta-activity/trajectory.md) |
| `formal-crypto` | **PASS** | 1.00 | 1159s | 75m | 53 | 194,829 | 1 |  | [trace](./trajectories/formal-crypto/trajectory.md) |
| `freecad-impeller` | **FAIL** | 0.00 | 535s | 75m | 22 | 54,929 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/freecad-impeller/trajectory.md) |
| `freecad-platform-drawing` | **FAIL** | 0.00 | 2143s | 75m | 117 | 195,379 | 1 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/freecad-platform-drawing/trajectory.md) |
| `freecad-spring-clip` | **FAIL** | 0.00 | 2042s | 75m | 62 | 155,005 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/freecad-spring-clip/trajectory.md) |
| `freight-dispatch-shift` | **FAIL** | 0.00 | 1660s | 75m | 72 | 148,042 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/freight-dispatch-shift/trajectory.md) |
| `glycan-ms2-elucidation` | **FAIL** | 0.00 | 1566s | 75m | 36 | 151,074 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/glycan-ms2-elucidation/trajectory.md) |
| `gsea-proteomics` | **FAIL** | 0.00 | 981s | 75m | 76 | 166,697 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/gsea-proteomics/trajectory.md) |
| `heat-pump-warranty` | **FAIL** | 0.00 | 920s | 75m | 42 | 152,564 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/heat-pump-warranty/trajectory.md) |
| `hof-topology-interpenetration` | **FAIL** | 0.00 | 3119s | 75m | 106 | 192,885 | 2 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/hof-topology-interpenetration/trajectory.md) |
| `html-js-filter` | **FAIL** | 0.00 | 1369s | 75m | 50 | 108,194 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/html-js-filter/trajectory.md) |
| `interleaved-vigenere` | **FAIL** | 0.00 | 4440s | 75m | 147 | 193,711 | 1 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/interleaved-vigenere/trajectory.md) |
| `intrastat-meldung` | **FAIL** | 0.00 | 833s | 75m | 65 | 178,982 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/intrastat-meldung/trajectory.md) |
| `ks-solver-cpp` | **FAIL** | 0.00 | 1688s | 75m | 29 | 70,100 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/ks-solver-cpp/trajectory.md) |
| `kv-live-surgery` | **FAIL** | 0.00 | 2268s | 75m | 111 | 193,602 | 1 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/kv-live-surgery/trajectory.md) |
| `lake-temp-glm` | **FAIL** | 0.00 | 2809s | 75m | 91 | 194,899 | 1 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/lake-temp-glm/trajectory.md) |
| `layout-config-recreation` | **FAIL** | 0.00 | 8349s | 225m | 458 | 189,769 | 4 | Agent completed; verifier returned reward=0.0 [retried 3× from TIMEOUT_AGENT] | [trace](./trajectories/layout-config-recreation/trajectory.md) |
| `layout-config-recreation2` | **FAIL** | 0.00 | 1767s | 75m | 54 | 185,099 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/layout-config-recreation2/trajectory.md) |
| `legacy-utility-triage` | **PASS** | 1.00 | 3134s | 75m | 76 | 153,441 | 0 |  | [trace](./trajectories/legacy-utility-triage/trajectory.md) |
| `live-database-cutover` | **FAIL** | 0.00 | 6704s | 225m | 169 | 189,559 | 1 | Agent completed; verifier returned reward=0.0 [retried 3× from TIMEOUT_AGENT] | [trace](./trajectories/live-database-cutover/trajectory.md) |
| `medical-claims-processing` | **PASS** | 1.00 | 1314s | 225m | 74 | 186,064 | 1 | [retried 3× from INFRA_ERROR] | [trace](./trajectories/medical-claims-processing/trajectory.md) |
| `mp-checkpoint-consolidation` | **PASS** | 1.00 | 2471s | 75m | 63 | 163,850 | 0 |  | [trace](./trajectories/mp-checkpoint-consolidation/trajectory.md) |
| `music-harmony` | **FAIL** | 0.00 | 1728s | 75m | 47 | 184,358 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/music-harmony/trajectory.md) |
| `mvcc-lsm-compaction` | **PASS** | 1.00 | 396s | 75m | 19 | 35,343 | 0 |  | [trace](./trajectories/mvcc-lsm-compaction/trajectory.md) |
| `nextjs-performance` | **FAIL** | 0.00 | 1025s | 75m | 75 | 75,226 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/nextjs-performance/trajectory.md) |
| `ontology-kg-querying` | **FAIL** | 0.00 | 1803s | 75m | 53 | 194,938 | 1 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/ontology-kg-querying/trajectory.md) |
| `payments-pipeline-fix` | **PASS** | 1.00 | 2257s | 75m | 89 | 134,606 | 0 |  | [trace](./trajectories/payments-pipeline-fix/trajectory.md) |
| `photonic-waveguide-routing` | **FAIL** | 0.00 | 9235s | 225m | 135 | 235,037 | 1 | Agent completed; verifier returned reward=0.0 [retried 3× from TIMEOUT_AGENT] | [trace](./trajectories/photonic-waveguide-routing/trajectory.md) |
| `pretrain-shard-corruption` | **PASS** | 1.00 | 2414s | 75m | 105 | 194,341 | 1 |  | [trace](./trajectories/pretrain-shard-corruption/trajectory.md) |
| `production-planning` | **FAIL** | 0.00 | 2522s | 75m | 55 | 190,584 | 1 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/production-planning/trajectory.md) |
| `protein-autointerp-disulfide` | **FAIL** | 0.00 | 4476s | 75m | 64 | 122,862 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/protein-autointerp-disulfide/trajectory.md) |
| `react-lead-form` | **PASS** | 1.00 | 1122s | 75m | 42 | 105,970 | 0 |  | [trace](./trajectories/react-lead-form/trajectory.md) |
| `retro-console-soc` | **FAIL** | 0.00 | 7003s | 225m | 187 | 194,162 | 2 | Agent completed; verifier returned reward=0.0 [retried 3× from TIMEOUT_AGENT] | [trace](./trajectories/retro-console-soc/trajectory.md) |
| `risk-scorer-replay` | **FAIL** | 0.00 | 2618s | 75m | 92 | 190,809 | 1 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/risk-scorer-replay/trajectory.md) |
| `roy-polymorph-cn` | **FAIL** | 0.00 | 557s | 225m | 23 | 64,985 | 0 | Agent completed; verifier returned reward=0.0 [retried 3× from INFRA_ERROR] | [trace](./trajectories/roy-polymorph-cn/trajectory.md) |
| `rs-archive-clone` | **FAIL** | 0.00 | 16s | 225m | 4 | 0 | 0 | Agent completed; verifier returned reward=0.0 [retried 3× from TIMEOUT_AGENT] | [trace](./trajectories/rs-archive-clone/trajectory.md) |
| `satb-audio-transcription` | **PASS** | 1.00 | 2308s | 225m | 68 | 189,215 | 1 | [retried 3× from TIMEOUT_AGENT] | [trace](./trajectories/satb-audio-transcription/trajectory.md) |
| `session-window-debug` | **FAIL** | 0.00 | 871s | 75m | 25 | 65,273 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/session-window-debug/trajectory.md) |
| `sglang-qwen-burst` | **PASS** | 1.00 | 1861s | 75m | 163 | 190,186 | 1 |  | [trace](./trajectories/sglang-qwen-burst/trajectory.md) |
| `shadow-relay` | **PASS** | 1.00 | 1948s | 75m | 108 | 191,300 | 1 |  | [trace](./trajectories/shadow-relay/trajectory.md) |
| `sound-change-cascade` | **FAIL** | 0.00 | 4022s | 75m | 87 | 193,803 | 1 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/sound-change-cascade/trajectory.md) |
| `takens-embedding-lean` | **TIMEOUT_AGENT** | 0.00 | 13500s | 225m | 648 | 190,216 | 5 | Turn 648 @ 13500s (`bash`) [PROGRESSING] [retried 3× from TIMEOUT_AGENT] | [trace](./trajectories/takens-embedding-lean/trajectory.md) |
| `telecom-entity-resolution` | **PASS** | 1.00 | 2188s | 75m | 83 | 191,134 | 1 |  | [trace](./trajectories/telecom-entity-resolution/trajectory.md) |
| `uefi-bootkit` | **FAIL** | 0.00 | 11718s | 225m | 492 | 188,947 | 5 | Agent completed; verifier returned reward=0.0 [retried 3× from TIMEOUT_AGENT] | [trace](./trajectories/uefi-bootkit/trajectory.md) |
| `vba-userform-port` | **FAIL** | 0.00 | 1312s | 75m | 68 | 119,814 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/vba-userform-port/trajectory.md) |
| `vf2-speedup-networkx` | **FAIL** | 0.00 | 4234s | 75m | 157 | 190,454 | 1 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/vf2-speedup-networkx/trajectory.md) |
| `vllm-deepseek-streaming` | **FAIL** | 0.00 | 1292s | 75m | 75 | 189,410 | 0 | Agent completed; verifier returned reward=0.0 | [trace](./trajectories/vllm-deepseek-streaming/trajectory.md) |
| `vpp-loss-divergence` | **PASS** | 1.00 | 1259s | 75m | 121 | 191,519 | 1 |  | [trace](./trajectories/vpp-loss-divergence/trajectory.md) |
| `wal-recovery-ordering` | **PASS** | 1.00 | 1011s | 75m | 42 | 70,699 | 0 |  | [trace](./trajectories/wal-recovery-ordering/trajectory.md) |
| `wdm-design` | **PASS** | 1.00 | 9998s | 225m | 140 | 189,586 | 1 | [retried 3× from TIMEOUT_AGENT] | [trace](./trajectories/wdm-design/trajectory.md) |
