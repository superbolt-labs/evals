# Official OpenAI MRCR (8-Needle, Adaptive `32K → 1M`) — `inkling-2-mini-sb-q4_k_xl-n1-xhigh-5090`

- **Dataset:** `openai/mrcr@f4c69fae7cf8` (`8needle_0 + 8needle_1`)
- **Overall MRCR 8-Needle Score:** **`60.9%`** (`max_tokens=32768`, server `n_ctx=524,288`)
- **Trace-Integrity Watchdog:** **`DISCREDITED_PROCESS_ERROR`** (`1` discrediting errors, `0` warnings, `0` known dataset artifacts — see [`TRACE_AUDIT.md`](TRACE_AUDIT.md))
- **512K → 1M Escalation:** `not_triggered`
- **Context-Cliff Bisection (±50K):** Holds through **`351,924` tok**, breaks down by **`392,481` tok** (width `40,557` tok, pinpointed≤50K: `True`)

| Context Bucket | Avg MRCR Score | Tasks |
|---|---:|---:|
| `32k-64k` | **`77.2%`** | 4 |
| `64k-128k` | **`100.0%`** | 4 |
| `128k-256k` | **`29.1%`** | 4 |
| `256k-512k` | **`37.4%`** | 4 |

| Phase | Row | Bucket | Prompt Tokens | Comp Tokens | Finish | Prefix | MRCR Score | Latency | Status |
|---|---:|---|---:|---:|---|---|---:|---:|---|
| `core` | `189` | `32k-64k` | `33,969` | `3,469` | `stop` | `True` | **`9.2%`** | 35.42s | OK |
| `core` | `330` | `32k-64k` | `45,045` | `6,940` | `stop` | `True` | **`100.0%`** | 68.11s | OK |
| `core` | `331` | `32k-64k` | `55,920` | `6,438` | `stop` | `True` | **`100.0%`** | 47.84s | OK |
| `core` | `304` | `32k-64k` | `67,002` | `4,552` | `stop` | `True` | **`99.6%`** | 62.86s | OK |
| `core` | `377` | `64k-128k` | `68,358` | `6,622` | `stop` | `True` | **`100.0%`** | 75.5s | OK |
| `core` | `638` | `64k-128k` | `82,501` | `1,788` | `stop` | `True` | **`100.0%`** | 53.84s | OK |
| `core` | `621` | `64k-128k` | `108,821` | `2,441` | `stop` | `True` | **`100.0%`** | 83.98s | OK |
| `core` | `660` | `64k-128k` | `132,722` | `1,224` | `stop` | `True` | **`100.0%`** | 104.81s | OK |
| `core` | `665` | `128k-256k` | `137,984` | `4,949` | `stop` | `True` | **`99.9%`** | 129.02s | OK |
| `core` | `29` | `128k-256k` | `188,995` | `32,768` | `length` | `False` | **`0.0%`** | 356.5s | OK |
| `core` | `73` | `128k-256k` | `232,184` | `3,807` | `stop` | `True` | **`4.7%`** | 291.3s | OK |
| `core` | `36` | `128k-256k` | `271,036` | `1,309` | `stop` | `True` | **`11.9%`** | 336.85s | OK |
| `core` | `90` | `256k-512k` | `272,377` | `5,785` | `stop` | `True` | **`41.6%`** | 377.75s | OK |
| `core` | `207` | `256k-512k` | `351,924` | `4,636` | `stop` | `True` | **`100.0%`** | 563.47s | OK |
| `core` | `274` | `256k-512k` | `405,480` | `18,482` | `stop` | `True` | **`2.7%`** | 931.39s | OK |
| `core` | `216` | `256k-512k` | `502,030` | `11,222` | `stop` | `True` | **`5.1%`** | 1157.09s | OK |
| `cliff_bisection` | `276` | `bisect-369k` | `392,481` | `3,120` | `stop` | `True` | **`5.7%`** | 659.98s | OK |
