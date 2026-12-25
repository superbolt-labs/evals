# Official OpenAI MRCR (8-Needle, Adaptive `32K → 1M`) — `qwen4-35b-a3b-sb-q4_k_xl-1m-adaptive-gb10`

- **Dataset:** `openai/mrcr@f4c69fae7cf8` (`8needle_0 + 8needle_1`)
- **Overall MRCR 8-Needle Score:** **`90.5%`** (`max_tokens=32768`, server `n_ctx=1,048,576`)
- **Trace-Integrity Watchdog:** **`CLEAN_VALID`** (`0` discrediting errors, `0` warnings, `0` known dataset artifacts — see [`TRACE_AUDIT.md`](TRACE_AUDIT.md))
- **512K → 1M Escalation:** `not_triggered`
- **Context-Cliff Bisection (±50K):** Holds through **`251,293` tok**, breaks down by **`252,649` tok** (width `1,356` tok, pinpointed≤50K: `True`)

| Context Bucket | Avg MRCR Score | Tasks |
|---|---:|---:|
| `32k-64k` | **`100.0%`** | 4 |
| `64k-128k` | **`100.0%`** | 4 |
| `128k-256k` | **`100.0%`** | 4 |
| `256k-512k` | **`62.1%`** | 4 |

| Phase | Row | Bucket | Prompt Tokens | Comp Tokens | Finish | Prefix | MRCR Score | Latency | Status |
|---|---:|---|---:|---:|---|---|---:|---:|---|
| `core` | `189` | `32k-64k` | `31,532` | `980` | `stop` | `True` | **`100.0%`** | 50.03s | OK |
| `core` | `330` | `32k-64k` | `41,678` | `566` | `stop` | `True` | **`100.0%`** | 55.75s | OK |
| `core` | `331` | `32k-64k` | `51,881` | `1,006` | `stop` | `True` | **`100.0%`** | 71.84s | OK |
| `core` | `304` | `32k-64k` | `61,879` | `626` | `stop` | `True` | **`100.0%`** | 74.28s | OK |
| `core` | `377` | `64k-128k` | `63,364` | `839` | `stop` | `True` | **`100.0%`** | 80.22s | OK |
| `core` | `638` | `64k-128k` | `76,208` | `616` | `stop` | `True` | **`100.0%`** | 92.28s | OK |
| `core` | `621` | `64k-128k` | `100,663` | `1,119` | `stop` | `True` | **`100.0%`** | 122.96s | OK |
| `core` | `660` | `64k-128k` | `123,240` | `161` | `stop` | `True` | **`100.0%`** | 135.99s | OK |
| `core` | `665` | `128k-256k` | `127,814` | `1,183` | `stop` | `True` | **`99.9%`** | 167.37s | OK |
| `core` | `29` | `128k-256k` | `174,942` | `1,323` | `stop` | `True` | **`100.0%`** | 219.93s | OK |
| `core` | `73` | `128k-256k` | `215,556` | `721` | `stop` | `True` | **`100.0%`** | 272.02s | OK |
| `core` | `36` | `128k-256k` | `251,293` | `1,001` | `stop` | `True` | **`100.0%`** | 342.4s | OK |
| `core` | `90` | `256k-512k` | `252,649` | `717` | `stop` | `True` | **`42.9%`** | 337.78s | OK |
| `core` | `230` | `256k-512k` | `328,798` | `1,534` | `stop` | `True` | **`5.6%`** | 473.01s | OK |
| `core` | `260` | `256k-512k` | `389,999` | `1,949` | `stop` | `True` | **`100.0%`** | 575.44s | OK |
| `core` | `214` | `256k-512k` | `498,033` | `4,987` | `stop` | `True` | **`100.0%`** | 934.44s | OK |
