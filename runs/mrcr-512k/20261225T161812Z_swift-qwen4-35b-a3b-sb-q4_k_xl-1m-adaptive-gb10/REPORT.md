# Official OpenAI MRCR (8-Needle, Adaptive `32K → 1M`) — `swift-qwen4-35b-a3b-sb-q4_k_xl-1m-adaptive-gb10`

- **Dataset:** `openai/mrcr@f4c69fae7cf8` (`8needle_0 + 8needle_1`)
- **Overall MRCR 8-Needle Score:** **`84.8%`** (`max_tokens=32768`, server `n_ctx=1,048,576`)
- **Trace-Integrity Watchdog:** **`CLEAN_VALID`** (`0` discrediting errors, `0` warnings, `0` known dataset artifacts — see [`TRACE_AUDIT.md`](TRACE_AUDIT.md))
- **512K → 1M Escalation:** `not_triggered`
- **Context-Cliff Bisection (±50K):** Holds through **`389,999` tok**, breaks down by **`425,950` tok** (width `35,951` tok, pinpointed≤50K: `True`)

| Context Bucket | Avg MRCR Score | Tasks |
|---|---:|---:|
| `32k-64k` | **`100.0%`** | 4 |
| `64k-128k` | **`100.0%`** | 4 |
| `128k-256k` | **`100.0%`** | 4 |
| `256k-512k` | **`39.2%`** | 4 |

| Phase | Row | Bucket | Prompt Tokens | Comp Tokens | Finish | Prefix | MRCR Score | Latency | Status |
|---|---:|---|---:|---:|---|---|---:|---:|---|
| `core` | `189` | `32k-64k` | `31,532` | `1,026` | `stop` | `True` | **`100.0%`** | 29.53s | OK |
| `core` | `330` | `32k-64k` | `41,678` | `568` | `stop` | `True` | **`100.0%`** | 29.06s | OK |
| `core` | `331` | `32k-64k` | `51,881` | `968` | `stop` | `True` | **`100.0%`** | 39.62s | OK |
| `core` | `304` | `32k-64k` | `61,879` | `626` | `stop` | `True` | **`100.0%`** | 41.48s | OK |
| `core` | `377` | `64k-128k` | `63,364` | `717` | `stop` | `True` | **`100.0%`** | 45.68s | OK |
| `core` | `638` | `64k-128k` | `76,208` | `625` | `stop` | `True` | **`100.0%`** | 58.66s | OK |
| `core` | `621` | `64k-128k` | `100,663` | `751` | `stop` | `True` | **`100.0%`** | 67.43s | OK |
| `core` | `660` | `64k-128k` | `123,240` | `161` | `stop` | `True` | **`100.0%`** | 75.61s | OK |
| `core` | `665` | `128k-256k` | `127,814` | `1,049` | `stop` | `True` | **`99.9%`** | 89.14s | OK |
| `core` | `29` | `128k-256k` | `174,942` | `772` | `stop` | `True` | **`100.0%`** | 120.31s | OK |
| `core` | `73` | `128k-256k` | `215,556` | `704` | `stop` | `True` | **`100.0%`** | 153.5s | OK |
| `core` | `36` | `128k-256k` | `251,293` | `896` | `stop` | `True` | **`100.0%`** | 191.77s | OK |
| `core` | `90` | `256k-512k` | `252,649` | `746` | `stop` | `True` | **`42.9%`** | 189.68s | OK |
| `core` | `230` | `256k-512k` | `328,798` | `1,775` | `stop` | `True` | **`5.6%`** | 283.12s | OK |
| `core` | `260` | `256k-512k` | `389,999` | `7,253` | `stop` | `True` | **`100.0%`** | 442.42s | OK |
| `core` | `214` | `256k-512k` | `498,033` | `1,348` | `stop` | `True` | **`8.3%`** | 486.92s | OK |
| `cliff_bisection` | `231` | `bisect-433k` | `425,950` | `1,134` | `stop` | `True` | **`2.7%`** | 386.86s | OK |
