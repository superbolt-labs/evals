# Official OpenAI MRCR (8-Needle, Adaptive `32K → 1M`) — `muse-glimmer-1.5-30b-sb-q4_k_xl-1m-adaptive-gb10`

- **Dataset:** `openai/mrcr@f4c69fae7cf8` (`8needle_0 + 8needle_1`)
- **Overall MRCR 8-Needle Score:** **`75.0%`** (`max_tokens=32768`, server `n_ctx=1,048,576`)
- **Trace-Integrity Watchdog:** **`DISCREDITED_PROCESS_ERROR`** (`4` discrediting errors, `0` warnings, `0` known dataset artifacts — see [`TRACE_AUDIT.md`](TRACE_AUDIT.md))
- **512K → 1M Escalation:** `not_triggered`

| Context Bucket | Avg MRCR Score | Tasks |
|---|---:|---:|
| `32k-64k` | **`100.0%`** | 4 |
| `64k-128k` | **`100.0%`** | 4 |
| `128k-256k` | **`75.0%`** | 4 |
| `256k-512k` | **`25.0%`** | 4 |

| Phase | Row | Bucket | Prompt Tokens | Comp Tokens | Finish | Prefix | MRCR Score | Latency | Status |
|---|---:|---|---:|---:|---|---|---:|---:|---|
| `core` | `189` | `32k-64k` | `30,725` | `7,314` | `stop` | `True` | **`100.0%`** | 813.81s | OK |
| `core` | `330` | `32k-64k` | `40,624` | `2,385` | `stop` | `True` | **`100.0%`** | 395.53s | OK |
| `core` | `331` | `32k-64k` | `50,488` | `4,610` | `stop` | `True` | **`100.0%`** | 571.08s | OK |
| `core` | `304` | `32k-64k` | `60,501` | `4,085` | `stop` | `True` | **`100.0%`** | 644.27s | OK |
| `core` | `377` | `64k-128k` | `61,828` | `3,994` | `stop` | `True` | **`100.0%`** | 454.73s | OK |
| `core` | `638` | `64k-128k` | `74,256` | `1,532` | `stop` | `True` | **`100.0%`** | 353.46s | OK |
| `core` | `621` | `64k-128k` | `97,983` | `4,726` | `stop` | `True` | **`100.0%`** | 869.99s | OK |
| `core` | `660` | `64k-128k` | `120,030` | `6,708` | `stop` | `True` | **`100.0%`** | 1522.73s | OK |
| `core` | `665` | `128k-256k` | `124,289` | `9,288` | `stop` | `True` | **`99.9%`** | 1459.45s | OK |
| `core` | `29` | `128k-256k` | `170,392` | `7,152` | `stop` | `True` | **`100.0%`** | 1701.56s | OK |
| `core` | `73` | `128k-256k` | `218,803` | `0` | `error` | `False` | **`0.0%`** | 0.0s | ERR: timed out |
| `core` | `36` | `128k-256k` | `244,722` | `1,038` | `stop` | `True` | **`100.0%`** | 1209.04s | OK |
| `core` | `90` | `256k-512k` | `262,664` | `0` | `error` | `False` | **`0.0%`** | 0.0s | ERR: timed out |
| `core` | `230` | `256k-512k` | `319,667` | `1,882` | `stop` | `True` | **`100.0%`** | 1637.7s | OK |
| `core` | `260` | `256k-512k` | `408,494` | `0` | `error` | `False` | **`0.0%`** | 0.0s | ERR: timed out |
| `core` | `214` | `256k-512k` | `520,412` | `0` | `error` | `False` | **`0.0%`** | 0.0s | ERR: timed out |
