# Official OpenAI MRCR (8-Needle, Adaptive `32K → 1M`) — `swift-qwen4-35b-a3b-sb-q4_k_xl-max32k-gb10`

- **Dataset:** `openai/mrcr@f4c69fae7cf8` (`8needle_0 + 8needle_1`)
- **Overall MRCR 8-Needle Score:** **`93.9%`** (`max_tokens=32768`, server `n_ctx=524,288`)
- **Trace-Integrity Watchdog:** **`CLEAN_VALID`** (`0` discrediting errors, `0` warnings, `0` known dataset artifacts — see [`TRACE_AUDIT.md`](TRACE_AUDIT.md))
- **512K → 1M Escalation:** `not_triggered`
- **Context-Cliff Bisection (±50K):** Holds through **`271,054` tok**, breaks down by **`271,502` tok** (width `448` tok, pinpointed≤50K: `True`)

| Context Bucket | Avg MRCR Score | Tasks |
|---|---:|---:|
| `32k-64k` | **`100.0%`** | 4 |
| `64k-128k` | **`100.0%`** | 4 |
| `128k-256k` | **`100.0%`** | 4 |
| `256k-512k` | **`75.6%`** | 4 |

| Phase | Row | Bucket | Prompt Tokens | Comp Tokens | Finish | Prefix | MRCR Score | Latency | Status |
|---|---:|---|---:|---:|---|---|---:|---:|---|
| `core` | `106` | `32k-64k` | `33,403` | `267` | `stop` | `True` | **`100.0%`** | 21.61s | OK |
| `core` | `113` | `32k-64k` | `33,824` | `1,146` | `stop` | `True` | **`99.9%`** | 31.0s | OK |
| `core` | `116` | `32k-64k` | `32,328` | `716` | `stop` | `True` | **`100.0%`** | 25.44s | OK |
| `core` | `128` | `32k-64k` | `32,473` | `570` | `stop` | `True` | **`100.0%`** | 23.86s | OK |
| `core` | `315` | `64k-128k` | `68,185` | `276` | `stop` | `True` | **`100.0%`** | 41.14s | OK |
| `core` | `322` | `64k-128k` | `66,795` | `830` | `stop` | `True` | **`100.0%`** | 47.08s | OK |
| `core` | `323` | `64k-128k` | `63,495` | `646` | `stop` | `True` | **`100.0%`** | 42.81s | OK |
| `core` | `327` | `64k-128k` | `64,243` | `802` | `stop` | `True` | **`100.0%`** | 45.63s | OK |
| `core` | `0` | `128k-256k` | `152,836` | `3,094` | `stop` | `True` | **`100.0%`** | 132.2s | OK |
| `core` | `1` | `128k-256k` | `163,133` | `1,853` | `stop` | `True` | **`100.0%`** | 125.08s | OK |
| `core` | `2` | `128k-256k` | `230,580` | `750` | `stop` | `True` | **`100.0%`** | 168.55s | OK |
| `core` | `3` | `128k-256k` | `236,667` | `946` | `stop` | `True` | **`100.0%`** | 177.37s | OK |
| `core` | `23` | `256k-512k` | `267,807` | `1,942` | `stop` | `True` | **`100.0%`** | 222.03s | OK |
| `core` | `40` | `256k-512k` | `271,502` | `1,150` | `stop` | `True` | **`2.3%`** | 214.48s | OK |
| `core` | `51` | `256k-512k` | `268,693` | `1,152` | `stop` | `True` | **`100.0%`** | 211.88s | OK |
| `core` | `58` | `256k-512k` | `271,054` | `2,234` | `stop` | `True` | **`100.0%`** | 230.67s | OK |
