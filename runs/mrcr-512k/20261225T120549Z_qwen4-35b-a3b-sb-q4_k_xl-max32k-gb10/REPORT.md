# Official OpenAI MRCR (8-Needle, Adaptive `32K → 1M`) — `qwen4-35b-a3b-sb-q4_k_xl-max32k-gb10`

- **Dataset:** `openai/mrcr@f4c69fae7cf8` (`8needle_0 + 8needle_1`)
- **Overall MRCR 8-Needle Score:** **`88.2%`** (`max_tokens=32768`, server `n_ctx=524,288`)
- **Trace-Integrity Watchdog:** **`CLEAN_VALID`** (`0` discrediting errors, `0` warnings, `0` known dataset artifacts — see [`TRACE_AUDIT.md`](TRACE_AUDIT.md))
- **512K → 1M Escalation:** `not_triggered`
- **Context-Cliff Bisection (±50K):** Holds through **`271,054` tok**, breaks down by **`271,502` tok** (width `448` tok, pinpointed≤50K: `True`)

| Context Bucket | Avg MRCR Score | Tasks |
|---|---:|---:|
| `32k-64k` | **`100.0%`** | 4 |
| `64k-128k` | **`100.0%`** | 4 |
| `128k-256k` | **`100.0%`** | 4 |
| `256k-512k` | **`53.0%`** | 4 |

| Phase | Row | Bucket | Prompt Tokens | Comp Tokens | Finish | Prefix | MRCR Score | Latency | Status |
|---|---:|---|---:|---:|---|---|---:|---:|---|
| `core` | `106` | `32k-64k` | `33,403` | `327` | `stop` | `True` | **`100.0%`** | 22.04s | OK |
| `core` | `113` | `32k-64k` | `33,824` | `863` | `stop` | `True` | **`99.9%`** | 27.05s | OK |
| `core` | `116` | `32k-64k` | `32,328` | `745` | `stop` | `True` | **`100.0%`** | 22.98s | OK |
| `core` | `128` | `32k-64k` | `32,473` | `560` | `stop` | `True` | **`100.0%`** | 21.85s | OK |
| `core` | `315` | `64k-128k` | `68,185` | `353` | `stop` | `True` | **`100.0%`** | 41.17s | OK |
| `core` | `322` | `64k-128k` | `66,795` | `856` | `stop` | `True` | **`100.0%`** | 41.24s | OK |
| `core` | `323` | `64k-128k` | `63,495` | `674` | `stop` | `True` | **`100.0%`** | 38.72s | OK |
| `core` | `327` | `64k-128k` | `64,243` | `807` | `stop` | `True` | **`100.0%`** | 46.66s | OK |
| `core` | `0` | `128k-256k` | `152,836` | `1,850` | `stop` | `True` | **`100.0%`** | 108.73s | OK |
| `core` | `1` | `128k-256k` | `163,133` | `1,934` | `stop` | `True` | **`100.0%`** | 120.13s | OK |
| `core` | `2` | `128k-256k` | `230,580` | `701` | `stop` | `True` | **`100.0%`** | 157.46s | OK |
| `core` | `3` | `128k-256k` | `236,667` | `974` | `stop` | `True` | **`100.0%`** | 165.02s | OK |
| `core` | `23` | `256k-512k` | `267,807` | `1,409` | `stop` | `True` | **`9.7%`** | 203.8s | OK |
| `core` | `40` | `256k-512k` | `271,502` | `1,058` | `stop` | `True` | **`2.3%`** | 198.14s | OK |
| `core` | `51` | `256k-512k` | `268,693` | `1,153` | `stop` | `True` | **`100.0%`** | 192.98s | OK |
| `core` | `58` | `256k-512k` | `271,054` | `1,769` | `stop` | `True` | **`100.0%`** | 208.8s | OK |
