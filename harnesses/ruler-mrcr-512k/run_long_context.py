#!/usr/bin/env python3
"""SuperBolt RULER / MRCR Long-Context Suite (32K -> 64K -> 128K -> 256K -> 512K).

Deterministic, zero-external-download long-context benchmark measuring KV-cache and quantization
fidelity across three complementary retrieval & reasoning tasks up to 512K tokens:
  1. NIAH-MK (Multi-Needle Key-Value Retrieval): 4 unique passkeys hidden across 15%, 40%, 65%, 90% depth.
  2. VT (RULER Variable Tracking): 5-hop pointer chain (`VAR_A = 74821; VAR_B = VAR_A; ...`) scattered across depth.
  3. MRCR-N (Multi-Round / Multi-Occurrence Retrieval): Repeated similar entries requiring exact N-th occurrence recall.

Outputs exact per-length accuracy, prompt tokens, prefill tok/s, and sanitized traces to runs/ruler-mrcr-512k/.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import re
import time
import urllib.request
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]

FILLER_PARAGRAPHS = [
    "In distributed storage engines, write-ahead logging separates durable sequential appends from background LSM-tree compaction so tail latency stays bounded during bursty ingestion workloads.",
    "Modern GPU memory hierarchies balance high-bandwidth DRAM with compact on-chip SRAM; fused matrix-vector kernels amortize scale dequantization directly inside register files.",
    "Maritime logistics planners coordinate container berth allocations across tidal windows, crane throughput limits, and inland rail schedules to prevent yard congestion.",
    "Atmospheric radiative transfer models discretize spectral absorption bands across altitude layers to compute net surface energy flux under varying aerosol optical depths.",
    "Compiler register allocators build interference graphs over live value ranges and apply graph-coloring heuristics with spill-cost weighting to minimize stack traffic.",
]


def build_haystack(target_tokens: int, rng: random.Random) -> list[str]:
    # ~32 tokens per filler paragraph (~4 chars/token conservative calibration)
    n_paras = max(20, int(target_tokens / 34))
    return [f"[LOG-{i:06d}] {FILLER_PARAGRAPHS[rng.randrange(len(FILLER_PARAGRAPHS))]}" for i in range(n_paras)]


def make_niah_mk(target_tokens: int, seed: int) -> tuple[str, list[str], str]:
    rng = random.Random(seed)
    paras = build_haystack(target_tokens, rng)
    needles = [(f"ALPHA-{rng.randint(100000,999999)}", f"key_{k}") for k in range(1, 5)]
    depths = [0.12, 0.38, 0.64, 0.89]
    for (val, key), d in zip(needles, depths, strict=True):
        idx = min(len(paras) - 1, max(1, int(len(paras) * d)))
        paras.insert(idx, f"CRITICAL RECORD: The secret passkey for {key} is {val}. Remember {key}={val}.")
    prompt = (
        "Read the following document carefully and extract ALL four secret passkeys (key_1 through key_4). "
        "Reply ONLY with a JSON object mapping key_1..key_4 to their exact values.\n\n"
        + "\n".join(paras)
        + "\n\nReturn ONLY valid JSON: {\"key_1\": \"...\", \"key_2\": \"...\", \"key_3\": \"...\", \"key_4\": \"...\"}"
    )
    expected = [v for v, _ in needles]
    return prompt, expected, "niah_mk4"


def make_variable_tracking(target_tokens: int, seed: int) -> tuple[str, list[str], str]:
    rng = random.Random(seed)
    paras = build_haystack(target_tokens, rng)
    secret = str(rng.randint(100000, 999999))
    chain = [
        f"ASSIGNMENT: VAR_K0 = {secret}",
        "ASSIGNMENT: VAR_K1 = VAR_K0",
        "ASSIGNMENT: VAR_K2 = VAR_K1",
        "ASSIGNMENT: VAR_K3 = VAR_K2",
        "ASSIGNMENT: VAR_FINAL = VAR_K3",
    ]
    for stmt, d in zip(chain, [0.10, 0.30, 0.50, 0.70, 0.90], strict=True):
        idx = min(len(paras) - 1, max(1, int(len(paras) * d)))
        paras.insert(idx, stmt)
    prompt = (
        "Track the variable assignment chain scattered across the logs below and determine the exact integer value "
        "of VAR_FINAL. Reply with ONLY the integer value.\n\n"
        + "\n".join(paras)
        + "\n\nWhat is the exact integer value of VAR_FINAL?"
    )
    return prompt, [secret], "ruler_vt_5hop"


def make_mrcr_nth(target_tokens: int, seed: int) -> tuple[str, list[str], str]:
    rng = random.Random(seed)
    paras = build_haystack(target_tokens, rng)
    codes = [f"ORBIT-{rng.randint(1000,9999)}-{chr(65+i)}" for i in range(6)]
    for i, code in enumerate(codes):
        d = 0.08 + i * 0.16
        idx = min(len(paras) - 1, max(1, int(len(paras) * d)))
        paras.insert(idx, f"TELEMETRY CHECKPOINT #{i+1}: Mission beacon code is {code}.")
    target_idx = 4  # Ask specifically for the 4th checkpoint among 6 lookalikes
    prompt = (
        "Multiple TELEMETRY CHECKPOINT records appear in the log below. "
        f"Return ONLY the exact mission beacon code from TELEMETRY CHECKPOINT #{target_idx}.\n\n"
        + "\n".join(paras)
        + f"\n\nExact mission beacon code for TELEMETRY CHECKPOINT #{target_idx}:"
    )
    return prompt, [codes[target_idx - 1]], "mrcr_nth_recall"


def query_model(server_url: str, model: str, api_key: str, prompt: str, max_tokens: int = 4096) -> dict[str, Any]:
    url = server_url.rstrip("/")
    if not url.endswith("/v1"):
        url = f"{url}/v1"
    payload = {
        "model": model,
        "temperature": 0.0,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        f"{url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=900) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    elapsed = time.monotonic() - t0
    msg = str(data["choices"][0]["message"].get("content") or "")
    clean = re.sub(r"<think>.*?</think>", "", msg, flags=re.S).strip()
    usage = data.get("usage") or {}
    return {
        "response": clean,
        "prompt_tokens": int(usage.get("prompt_tokens") or 0),
        "completion_tokens": int(usage.get("completion_tokens") or 0),
        "elapsed_sec": round(elapsed, 2),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Run SuperBolt RULER / MRCR long-context suite up to 512K tokens.")
    ap.add_argument("--server", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--lengths", default="32768,65536,131072,262144,524288", help="Comma-separated target context lengths")
    ap.add_argument("--api-key", default="superbolt-local-key")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    lengths = [int(x.strip()) for x in args.lengths.split(",") if x.strip()]
    ts = dt.datetime.now(dt.UTC).strftime("%Y%m%dT%H%M%SZ")
    out_dir = REPO_ROOT / "runs" / "ruler-mrcr-512k" / f"{ts}_{args.label}"
    out_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict[str, Any]] = []
    for li, length in enumerate(lengths):
        for ti, builder in enumerate((make_niah_mk, make_variable_tracking, make_mrcr_nth)):
            prompt, expected, task_name = builder(length, args.seed + li * 100 + ti)
            print(f"[SB-LONGCTX] {task_name} @ {length:,} tokens...", flush=True)
            try:
                out = query_model(args.server, args.model, args.api_key, prompt)
                hits = sum(1 for e in expected if e in out["response"])
                score = round(hits / len(expected), 4)
                row = {
                    "target_tokens": length,
                    "task": task_name,
                    "score": score,
                    "hits": hits,
                    "expected_count": len(expected),
                    "prompt_tokens": out["prompt_tokens"],
                    "elapsed_sec": out["elapsed_sec"],
                    "response_excerpt": out["response"][:300],
                    "error": None,
                }
            except Exception as exc:
                row = {
                    "target_tokens": length,
                    "task": task_name,
                    "score": 0.0,
                    "hits": 0,
                    "expected_count": len(expected),
                    "prompt_tokens": 0,
                    "elapsed_sec": 0.0,
                    "response_excerpt": "",
                    "error": str(exc),
                }
            results.append(row)
            print(f"  -> score={row['score']*100:.1f}% (prompt={row['prompt_tokens']:,} tok, {row['elapsed_sec']}s)", flush=True)

    summary = {"label": args.label, "model": args.model, "lengths": lengths, "results": results}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    md = [
        f"# RULER / MRCR Long-Context Report (`32K → 512K`) — `{args.label}`",
        "",
        "| Context Target | Task | Actual Prompt Tokens | Score | Latency | Status |",
        "|---:|---|---:|---:|---:|---|",
    ]
    for r in results:
        st = "OK" if not r["error"] else f"ERR: {r['error'][:60]}"
        md.append(f"| `{r['target_tokens']:,}` | `{r['task']}` | `{r['prompt_tokens']:,}` | **`{r['score']*100:.0f}%`** | {r['elapsed_sec']}s | {st} |")
    (out_dir / "REPORT.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"[SB-LONGCTX] Complete -> {out_dir / 'REPORT.md'}")


if __name__ == "__main__":
    main()
