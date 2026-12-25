# Official OpenAI MRCR (8-Needle, Adaptive `32K → 1M`) — `nemochonk-nano-95b-a7b-sb-iq4_xs-max32k-gb10`

- **Dataset:** `openai/mrcr@f4c69fae7cf8` (`8needle_0 + 8needle_1`)
- **Overall MRCR 8-Needle Score:** **`52.9%`** (`max_tokens=32768`, server `n_ctx=524,288`)
- **Trace-Integrity Watchdog:** **`DISCREDITED_PROCESS_ERROR`** (`1` discrediting errors, `0` warnings, `0` known dataset artifacts — see [`TRACE_AUDIT.md`](TRACE_AUDIT.md))
- **512K → 1M Escalation:** `not_triggered`
- **Context-Cliff Bisection (±50K):** Holds through **`159,412` tok**, breaks down by **`182,669` tok** (width `23,257` tok, pinpointed≤50K: `True`)

| Context Bucket | Avg MRCR Score | Tasks |
|---|---:|---:|
| `32k-64k` | **`100.0%`** | 4 |
| `64k-128k` | **`80.0%`** | 4 |
| `128k-256k` | **`29.8%`** | 4 |
| `256k-512k` | **`1.7%`** | 4 |

| Phase | Row | Bucket | Prompt Tokens | Comp Tokens | Finish | Prefix | MRCR Score | Latency | Status |
|---|---:|---|---:|---:|---|---|---:|---:|---|
| `core` | `106` | `32k-64k` | `32,604` | `1,506` | `stop` | `True` | **`100.0%`** | 80.58s | OK |
| `core` | `113` | `32k-64k` | `33,047` | `3,498` | `stop` | `True` | **`99.9%`** | 143.99s | OK |
| `core` | `116` | `32k-64k` | `31,610` | `2,392` | `stop` | `True` | **`100.0%`** | 107.17s | OK |
| `core` | `128` | `32k-64k` | `31,813` | `2,183` | `stop` | `True` | **`100.0%`** | 96.5s | OK |
| `core` | `315` | `64k-128k` | `66,384` | `1,852` | `stop` | `True` | **`100.0%`** | 143.88s | OK |
| `core` | `322` | `64k-128k` | `65,103` | `3,386` | `stop` | `True` | **`99.8%`** | 184.16s | OK |
| `core` | `323` | `64k-128k` | `61,834` | `1,807` | `stop` | `True` | **`100.0%`** | 125.07s | OK |
| `core` | `327` | `64k-128k` | `62,469` | `2,458` | `stop` | `True` | **`20.3%`** | 147.35s | OK |
| `core` | `0` | `128k-256k` | `149,134` | `3,188` | `stop` | `True` | **`2.2%`** | 318.97s | OK |
| `core` | `1` | `128k-256k` | `159,412` | `17,025` | `stop` | `True` | **`100.0%`** | 829.69s | OK |
| `core` | `2` | `128k-256k` | `224,617` | `1,353` | `stop` | `True` | **`5.4%`** | 418.92s | OK |
| `core` | `3` | `128k-256k` | `231,032` | `17,593` | `stop` | `True` | **`11.6%`** | 1151.28s | OK |
| `core` | `23` | `256k-512k` | `261,368` | `471` | `stop` | `False` | **`0.0%`** | 460.3s | OK |
| `core` | `40` | `256k-512k` | `265,231` | `251` | `stop` | `False` | **`0.0%`** | 463.73s | OK |
| `core` | `51` | `256k-512k` | `261,788` | `2,665` | `stop` | `True` | **`6.8%`** | 554.54s | OK |
| `core` | `58` | `256k-512k` | `283,835` | `0` | `error` | `False` | **`0.0%`** | 0.0s | ERR: timed out |
| `cliff_bisection` | `8` | `bisect-187k` | `182,669` | `5,276` | `stop` | `True` | **`8.4%`** | 466.83s | OK |
