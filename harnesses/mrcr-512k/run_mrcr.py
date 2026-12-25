#!/usr/bin/env python3
"""Official OpenAI MRCR (Multi-Round Co-reference Resolution — 8-Needle Hard Split, up to 512K).

Pinned dataset: openai/mrcr @ f4c69fae7cf8 (`8needle/8needle_0.parquet`, 400 rows).
Stratifies tasks across 4 context-length buckets up to 512K tokens:
  - 32K–64K   ([32768, 65536))
  - 64K–128K  ([65536, 131072))
  - 128K–256K ([131072, 262144))
  - 256K–512K ([262144, 524288))

Uses OpenAI's EXACT official MRCR grading function:
  1. Response MUST begin with `random_string_to_prepend` (otherwise score = 0.0).
  2. Strip `random_string_to_prepend` from both prediction and ground truth.
  3. Score = `difflib.SequenceMatcher(None, pred, answer).ratio()`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import difflib
import json
import re
import time
import urllib.request
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download

REPO_ROOT = Path(__file__).resolve().parents[2]
MRCR_REPO = "openai/mrcr"
MRCR_REV = "f4c69fae7cf8"
MRCR_FILE = "8needle/8needle_0.parquet"

BUCKETS: list[tuple[str, int, int]] = [
    ("32k-64k", 32768, 65536),
    ("64k-128k", 65536, 131072),
    ("128k-256k", 131072, 262144),
    ("256k-512k", 262144, 524288),
]


def official_mrcr_grade(response: str, answer: str, random_prefix: str) -> float:
    """Exact official OpenAI MRCR grading metric."""
    resp = response.lstrip()
    if not resp.startswith(random_prefix):
        return 0.0
    pred_body = resp[len(random_prefix) :]
    ans_body = answer[len(random_prefix) :] if answer.startswith(random_prefix) else answer
    return float(difflib.SequenceMatcher(None, pred_body, ans_body).ratio())


def load_stratified_rows(per_bucket: int, max_tokens_cap: int) -> list[dict[str, Any]]:
    path = hf_hub_download(MRCR_REPO, MRCR_FILE, repo_type="dataset", revision=MRCR_REV)
    tbl = pq.read_table(path)
    by_bucket: dict[str, list[dict[str, Any]]] = {name: [] for name, _, _ in BUCKETS}
    for idx in range(tbl.num_rows):
        prompt_raw = str(tbl["prompt"][idx].as_py())
        # Fast pre-filter before JSON parsing (~4.4 content chars/tok + JSON overhead)
        if len(prompt_raw) < 32768 * 3:
            continue
        msgs = json.loads(prompt_raw)
        content_chars = sum(len(str(m.get("content") or "")) for m in msgs)
        est_tok = int(content_chars / 4.4)
        if est_tok >= max_tokens_cap:
            continue
        for bname, lo, hi in BUCKETS:
            if lo <= est_tok < hi and len(by_bucket[bname]) < per_bucket:
                by_bucket[bname].append({
                    "row_idx": idx,
                    "bucket": bname,
                    "est_tokens": est_tok,
                    "prompt_messages": msgs,
                    "answer": str(tbl["answer"][idx].as_py()),
                    "random_prefix": str(tbl["random_string_to_prepend"][idx].as_py()),
                    "n_needles": int(tbl["n_needles"][idx].as_py()),
                    "desired_msg_index": int(tbl["desired_msg_index"][idx].as_py()),
                    "total_messages": int(tbl["total_messages"][idx].as_py()),
                })
                break
    selected: list[dict[str, Any]] = []
    for bname, _, _ in BUCKETS:
        selected.extend(by_bucket[bname])
    return selected


def query_mrcr(
    server_url: str,
    model: str,
    api_key: str,
    messages: list[dict[str, Any]],
    *,
    max_tokens: int = 32768,
) -> dict[str, Any]:
    url = server_url.rstrip("/")
    if not url.endswith("/v1"):
        url = f"{url}/v1"
    payload = {
        "model": model,
        "temperature": 0.0,
        "max_tokens": max_tokens,
        "messages": messages,
    }
    req = urllib.request.Request(
        f"{url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=1800) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    elapsed = time.monotonic() - t0
    choice = data["choices"][0]
    msg = choice["message"]
    raw = str(msg.get("content") or "")
    reasoning = str(msg.get("reasoning_content") or "")
    clean = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()
    usage = data.get("usage") or {}
    return {
        "response": clean,
        "finish_reason": str(choice.get("finish_reason") or ""),
        "reasoning_chars": len(reasoning),
        "prompt_tokens": int(usage.get("prompt_tokens") or 0),
        "completion_tokens": int(usage.get("completion_tokens") or 0),
        "elapsed_sec": round(elapsed, 2),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Run Official OpenAI MRCR 8-Needle Long-Context Suite (32K -> 512K).")
    ap.add_argument("--server", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--per-bucket", type=int, default=4, help="Rows per context bucket (default: 4 x 4 buckets = 16 hard 8-needle tasks)")
    ap.add_argument("--bucket", default="", help="Optional single context bucket filter (e.g., 32k-64k, 64k-128k, 128k-256k, 256k-512k)")
    ap.add_argument("--max-context", type=int, default=524288, help="Max estimated prompt tokens to include (default: 524288)")
    ap.add_argument("--max-tokens", type=int, default=32768, help="Max output tokens (supports full reasoning traces + retrieved needle)")
    ap.add_argument("--api-key", default="superbolt-local-key")
    args = ap.parse_args()

    rows = load_stratified_rows(args.per_bucket, args.max_context)
    if args.bucket.strip():
        allowed = {b.strip() for b in args.bucket.split(",") if b.strip()}
        rows = [r for r in rows if r["bucket"] in allowed]
    ts = dt.datetime.now(dt.UTC).strftime("%Y%m%dT%H%M%SZ")
    out_dir = REPO_ROOT / "runs" / "mrcr-512k" / f"{ts}_{args.label}"
    out_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict[str, Any]] = []
    for i, item in enumerate(rows, start=1):
        print(
            f"[SB-MRCR] ({i}/{len(rows)}) row={item['row_idx']} bucket={item['bucket']} "
            f"(~{item['est_tokens']:,} tok, 8 needles)...",
            flush=True,
        )
        try:
            out = query_mrcr(args.server, args.model, args.api_key, item["prompt_messages"], max_tokens=args.max_tokens)
            score = round(official_mrcr_grade(out["response"], item["answer"], item["random_prefix"]), 4)
            rec = {
                "row_idx": item["row_idx"],
                "bucket": item["bucket"],
                "n_needles": item["n_needles"],
                "prompt_tokens": out["prompt_tokens"] or item["est_tokens"],
                "completion_tokens": out["completion_tokens"],
                "finish_reason": out.get("finish_reason", ""),
                "reasoning_chars": out.get("reasoning_chars", 0),
                "elapsed_sec": out["elapsed_sec"],
                "mrcr_score": score,
                "prefix_matched": out["response"].lstrip().startswith(item["random_prefix"]),
                "error": None,
            }
        except Exception as exc:
            rec = {
                "row_idx": item["row_idx"],
                "bucket": item["bucket"],
                "n_needles": item["n_needles"],
                "prompt_tokens": item["est_tokens"],
                "completion_tokens": 0,
                "elapsed_sec": 0.0,
                "mrcr_score": 0.0,
                "prefix_matched": False,
                "error": str(exc)[:240],
            }
        results.append(rec)
        print(f"  -> mrcr_score={rec['mrcr_score']*100:.1f}% (prefix={rec['prefix_matched']}, {rec['prompt_tokens']:,} tok, {rec['elapsed_sec']}s)", flush=True)

    bucket_avgs: dict[str, float] = {}
    for bname, _, _ in BUCKETS:
        b_rows = [r for r in results if r["bucket"] == bname]
        if b_rows:
            bucket_avgs[bname] = round(sum(r["mrcr_score"] for r in b_rows) / len(b_rows) * 100.0, 2)
    overall = round(sum(r["mrcr_score"] for r in results) / len(results) * 100.0, 2) if results else 0.0

    summary = {
        "dataset": f"{MRCR_REPO}@{MRCR_REV}",
        "split": MRCR_FILE,
        "label": args.label,
        "model": args.model,
        "overall_mrcr_pct": overall,
        "bucket_avg_pct": bucket_avgs,
        "results": results,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    md = [
        f"# Official OpenAI MRCR (8-Needle, `32K → 512K`) — `{args.label}`",
        "",
        f"- **Dataset:** `{MRCR_REPO}@{MRCR_REV}` (`{MRCR_FILE}`)",
        f"- **Overall MRCR 8-Needle Score:** **`{overall:.1f}%`**",
        "",
        "| Context Bucket | Avg MRCR Score | Tasks |",
        "|---|---:|---:|",
    ]
    for bname, avg in bucket_avgs.items():
        cnt = sum(1 for r in results if r["bucket"] == bname)
        md.append(f"| `{bname}` | **`{avg:.1f}%`** | {cnt} |")
    md.extend([
        "",
        "| Row | Bucket | Prompt Tokens | Prefix Match | MRCR Score | Latency | Status |",
        "|---:|---|---:|---|---:|---:|---|",
    ])
    for r in results:
        st = "OK" if not r["error"] else f"ERR: {r['error'][:50]}"
        md.append(
            f"| `{r['row_idx']}` | `{r['bucket']}` | `{r['prompt_tokens']:,}` | "
            f"`{r['prefix_matched']}` | **`{r['mrcr_score']*100:.1f}%`** | {r['elapsed_sec']}s | {st} |"
        )
    (out_dir / "REPORT.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"[SB-MRCR] Complete: overall={overall:.1f}% buckets={bucket_avgs} -> {out_dir / 'REPORT.md'}")


if __name__ == "__main__":
    main()
