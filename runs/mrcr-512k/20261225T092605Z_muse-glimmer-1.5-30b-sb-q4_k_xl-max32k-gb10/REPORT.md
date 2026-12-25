# Official OpenAI MRCR (8-Needle, Adaptive `32K → 1M`) — `muse-glimmer-1.5-30b-sb-q4_k_xl-max32k-gb10`

- **Dataset:** `openai/mrcr@f4c69fae7cf8` (`8needle_0 + 8needle_1`)
- **Overall MRCR 8-Needle Score:** **`99.8%`** (`max_tokens=32768`, server `n_ctx=524,288`)
- **Trace-Integrity Watchdog:** **`CLEAN_VALID`** (`0` discrediting errors, `0` warnings, `0` known dataset artifacts — see [`TRACE_AUDIT.md`](TRACE_AUDIT.md))
- **512K → 1M Escalation:** `ELIGIBLE_NEEDS_1M_CONTEXT_SLOT`

| Context Bucket | Avg MRCR Score | Tasks |
|---|---:|---:|
| `32k-64k` | **`99.3%`** | 4 |
| `64k-128k` | **`100.0%`** | 4 |
| `128k-256k` | **`100.0%`** | 4 |
| `256k-512k` | **`100.0%`** | 4 |

| Phase | Row | Bucket | Prompt Tokens | Comp Tokens | Finish | Prefix | MRCR Score | Latency | Status |
|---|---:|---|---:|---:|---|---|---:|---:|---|
| `core` | `106` | `32k-64k` | `32,559` | `1,999` | `stop` | `True` | **`100.0%`** | 178.53s | OK |
| `core` | `113` | `32k-64k` | `32,922` | `6,496` | `stop` | `True` | **`97.4%`** | 422.76s | OK |
| `core` | `116` | `32k-64k` | `31,592` | `3,048` | `stop` | `True` | **`100.0%`** | 159.05s | OK |
| `core` | `128` | `32k-64k` | `31,738` | `2,133` | `stop` | `True` | **`100.0%`** | 155.67s | OK |
| `core` | `315` | `64k-128k` | `66,373` | `2,654` | `stop` | `True` | **`100.0%`** | 306.29s | OK |
| `core` | `322` | `64k-128k` | `64,977` | `6,593` | `stop` | `True` | **`100.0%`** | 486.43s | OK |
| `core` | `323` | `64k-128k` | `61,697` | `2,654` | `stop` | `True` | **`100.0%`** | 182.67s | OK |
| `core` | `327` | `64k-128k` | `62,375` | `5,044` | `stop` | `True` | **`100.0%`** | 475.04s | OK |
| `core` | `0` | `128k-256k` | `148,744` | `8,337` | `stop` | `True` | **`100.0%`** | 732.39s | OK |
| `core` | `1` | `128k-256k` | `158,838` | `7,552` | `stop` | `True` | **`100.0%`** | 942.64s | OK |
| `core` | `2` | `128k-256k` | `224,052` | `6,631` | `stop` | `True` | **`100.0%`** | 1072.12s | OK |
| `core` | `3` | `128k-256k` | `230,448` | `8,151` | `stop` | `True` | **`100.0%`** | 1033.37s | OK |
| `core` | `23` | `256k-512k` | `260,727` | `2,007` | `stop` | `True` | **`100.0%`** | 492.5s | OK |
| `core` | `40` | `256k-512k` | `264,424` | `1,172` | `stop` | `True` | **`99.9%`** | 458.49s | OK |
| `core` | `51` | `256k-512k` | `261,168` | `2,567` | `stop` | `True` | **`100.0%`** | 562.97s | OK |
| `core` | `58` | `256k-512k` | `263,648` | `13,129` | `stop` | `True` | **`100.0%`** | 1756.74s | OK |
