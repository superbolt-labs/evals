#!/usr/bin/env python3
"""Official OpenAI MRCR (Multi-Round Co-reference Resolution — 8-Needle Hard Split, 32K -> 1M).

Pinned dataset: openai/mrcr @ f4c69fae7cf8 (`8needle/8needle_0.parquet` + `8needle/8needle_1.parquet`).

Factory-grade adaptive protocol:
  1. Core Stratified Sweep across 32K-64K, 64K-128K, 128K-256K, 256K-512K (`max_tokens=32768`, temp=0.0).
  2. Automatic 512K-1M Escalation (`--escalate-1m`): If the model aces 256K-512K (>=85.0% with 0 process
     errors) and the inference server supports >512K context (auto-probed via `/props` or `--server-max-ctx`),
     automatically runs the 512K-1M bucket!
  3. Automatic +-50K Context-Cliff Bisection (`--bisect-cliff`): If a genuine retrieval breakdown occurs
     (passing at lower context and genuinely failing at higher context — NOT truncation/HTTP/template error),
     automatically bisects unseen rows from the 8-needle pool until `hi_fail_tok - lo_pass_tok <= 50,000`.
  4. Mandatory Trace-Integrity Watchdog: Audits every row (`finish_reason`, `completion_tokens`, HTTP errors,
     bucket calibration, known dataset artifacts) and writes `trace_audit.json` + `TRACE_AUDIT.md`.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import difflib
import json
import re
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

csv.field_size_limit(sys.maxsize)

import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download

REPO_ROOT = Path(__file__).resolve().parents[2]
QF_SRC = Path("/home/lou/Development/quant-factory/src")
if QF_SRC.is_dir() and str(QF_SRC) not in sys.path:
    sys.path.insert(0, str(QF_SRC))

from quant_factory.eval.trace_watchdog import (  # noqa: E402
    KNOWN_MRCR_DATASET_ARTIFACTS,
    audit_mrcr_summary,
    write_trace_audit,
)

MRCR_REPO = "openai/mrcr"
MRCR_REV = "f4c69fae7cf8"
MRCR_FILES = ("8needle/8needle_0.parquet", "8needle/8needle_1.parquet")

DEEPMIND_MRCR_V2_BASE_URL = "https://storage.googleapis.com/mrcr_v2"
DEEPMIND_MRCR_V2_CACHE = Path("/mnt/truenas-models-fast/eval-datasets/deepmind-mrcr-v2")
DEEPMIND_MRCR_V2_BUCKETS: dict[str, str] = {
    "32k-64k": "in_(32768,65536)",
    "64k-128k": "in_(65536,131072)",
    "128k-256k": "in_(131072,262144)",
    "256k-512k": "in_(262144,524288)",
    "512k-1m": "in_(524288,1048576)",
}

CORE_BUCKETS: list[tuple[str, int, int]] = [
    ("32k-64k", 32768, 65536),
    ("64k-128k", 65536, 131072),
    ("128k-256k", 131072, 262144),
    ("256k-512k", 262144, 524288),
]
ESCALATION_BUCKET: tuple[str, int, int] = ("512k-1m", 524288, 1048576)


def official_mrcr_grade(response: str, answer: str, random_prefix: str) -> float:
    """Exact official OpenAI MRCR grading metric."""
    resp = response.lstrip()
    if not resp.startswith(random_prefix):
        return 0.0
    pred_body = resp[len(random_prefix) :]
    ans_body = answer[len(random_prefix) :] if answer.startswith(random_prefix) else answer
    return float(difflib.SequenceMatcher(None, pred_body, ans_body).ratio())


def deepmind_mrcr_v2_grade(prediction: str, target: str) -> tuple[float, bool]:
    """Exact verbatim Google DeepMind eval_hub/mrcr_v2 metric (12-char hash + SequenceMatcher)."""
    if not isinstance(prediction, str) or not prediction:
        return 0.0, False
    target = target.strip()
    if len(target) < 12:
        return 0.0, False
    random_hash = target[:12]
    target_ref = target[12:].strip()
    pred = prediction.strip()
    start_index = pred.rfind(random_hash)
    if start_index == -1:
        return 0.0, False
    pred_content = pred[start_index + 12 :].strip()
    return float(difflib.SequenceMatcher(a=target_ref, b=pred_content).ratio()), True


def load_deepmind_mrcr_v2_pool(
    max_tokens_cap: int = 1048576,
    cache_dir: Path = DEEPMIND_MRCR_V2_CACHE,
) -> list[dict[str, Any]]:
    """Load official Google DeepMind eval_hub MRCR v2 (8-needle) CSVs with auto-cache."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    pool: list[dict[str, Any]] = []
    global_offset = 0
    for bname, pattern in DEEPMIND_MRCR_V2_BUCKETS.items():
        fname = f"mrcr_v2p1_8needle_{pattern}_dynamic_fewshot_text_style_fast.csv"
        fpath = cache_dir / fname
        if not fpath.is_file() or fpath.stat().st_size < 100_000:
            url = f"{DEEPMIND_MRCR_V2_BASE_URL}/{fname}"
            tmp = fpath.with_suffix(".csv.part")
            urllib.request.urlretrieve(url, tmp)
            tmp.replace(fpath)
        with fpath.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for idx, row in enumerate(reader):
                ctx_len = int(float(row.get("context_len") or 0))
                if ctx_len < 32768 or ctx_len >= max_tokens_cap:
                    continue
                prompt_text = str(row["queries"])
                answer_text = str(row["answer"]).strip()
                pool.append(
                    {
                        "dataset_kind": "deepmind-v2",
                        "shard": fname,
                        "source_bucket": bname,
                        "row_idx": global_offset + idx,
                        "shard_row_idx": idx,
                        "est_tokens": ctx_len,
                        "prefix_key": prompt_text[:2048],
                        "prompt_messages": [{"role": "user", "content": prompt_text}],
                        "answer": answer_text,
                        "random_prefix": answer_text[:12],
                        "n_needles": int(float(row.get("num_relevant") or 8)),
                        "desired_msg_index": row.get("answer_context_position"),
                        "total_messages": None,
                    }
                )
        global_offset += 10000
    return pool


def load_mrcr_pool(max_tokens_cap: int = 1048576) -> list[dict[str, Any]]:
    """Load all 8-needle candidate rows from both pinned OpenAI MRCR shards with calibrated token estimates."""
    pool: list[dict[str, Any]] = []
    global_offset = 0
    for shard_idx, fname in enumerate(MRCR_FILES):
        try:
            path = hf_hub_download(MRCR_REPO, fname, repo_type="dataset", revision=MRCR_REV)
        except Exception:
            if shard_idx == 0:
                raise
            continue
        tbl = pq.read_table(path)
        for idx in range(tbl.num_rows):
            prompt_raw = str(tbl["prompt"][idx].as_py())
            if len(prompt_raw) < 32768 * 3:
                continue
            msgs = json.loads(prompt_raw)
            content_chars = sum(len(str(m.get("content") or "")) for m in msgs)
            est_tok = int(content_chars / 4.4)
            if est_tok < 32768 or est_tok >= max_tokens_cap:
                continue
            pool.append(
                {
                    "shard": fname,
                    "row_idx": global_offset + idx,
                    "shard_row_idx": idx,
                    "est_tokens": est_tok,
                    "prompt_messages": msgs,
                    "answer": str(tbl["answer"][idx].as_py()),
                    "random_prefix": str(tbl["random_string_to_prepend"][idx].as_py()),
                    "n_needles": int(tbl["n_needles"][idx].as_py()),
                    "desired_msg_index": int(tbl["desired_msg_index"][idx].as_py()),
                    "total_messages": int(tbl["total_messages"][idx].as_py()),
                }
            )
        global_offset += tbl.num_rows
    return pool


def select_bucket_rows(
    pool: list[dict[str, Any]],
    buckets: list[tuple[str, int, int]],
    per_bucket: int,
    *,
    exclude_row_ids: set[int] | None = None,
    max_prompt_tokens: int = 1048576,
) -> list[dict[str, Any]]:
    """Select `per_bucket` rows uniformly spread across each bucket's full token span (not bunched at the low end)."""
    excl = exclude_row_ids or set()
    selected: list[dict[str, Any]] = []
    for bname, lo, hi in buckets:
        cands = sorted(
            (
                item
                for item in pool
                if item["row_idx"] not in excl
                and lo <= item["est_tokens"] < min(hi, max_prompt_tokens)
            ),
            key=lambda it: it["est_tokens"],
        )
        if not cands:
            continue
        if len(cands) <= per_bucket:
            picks = cands
        elif per_bucket == 1:
            picks = [cands[len(cands) // 2]]
        else:
            # Evenly spaced quantiles across the full bucket span (e.g. 280K, 350K, 420K, 490K for 256K-512K)
            indices = sorted({round(i * (len(cands) - 1) / (per_bucket - 1)) for i in range(per_bucket)})
            picks = [cands[idx] for idx in indices]
        for item in picks:
            excl = excl | {int(item["row_idx"])}
            selected.append({**item, "bucket": bname})
    # Preserve prefix-cache locality inside each bucket (huge speedup on DeepMind MRCR v2!)
    selected.sort(key=lambda it: (
        [b[0] for b in buckets].index(it["bucket"]),
        str(it.get("prefix_key") or ""),
        int(it["est_tokens"]),
    ))
    return selected


def probe_server_n_ctx(server_url: str) -> int | None:
    """Auto-detect llama-server configured context window (`n_ctx`) via `/props`."""
    base = server_url.rstrip("/").removesuffix("/v1")
    try:
        with urllib.request.urlopen(f"{base}/props", timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        dgs = data.get("default_generation_settings") or {}
        n_ctx = dgs.get("n_ctx") or data.get("n_ctx")
        return int(n_ctx) if n_ctx else None
    except Exception:
        return None


def query_mrcr(
    server_url: str,
    model: str,
    api_key: str,
    messages: list[dict[str, Any]],
    *,
    max_tokens: int = 32768,
    temperature: float = 1.0,
) -> dict[str, Any]:
    url = server_url.rstrip("/")
    if not url.endswith("/v1"):
        url = f"{url}/v1"
    payload = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": messages,
    }
    req = urllib.request.Request(
        f"{url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=3600) as resp:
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


def _eval_one_row(
    item: dict[str, Any],
    *,
    server: str,
    model: str,
    api_key: str,
    max_tokens: int,
    temperature: float = 1.0,
    phase: str,
    predictions_path: Path | None = None,
) -> dict[str, Any]:
    pred_response = ""
    try:
        out = query_mrcr(
            server,
            model,
            api_key,
            item["prompt_messages"],
            max_tokens=max_tokens,
            temperature=temperature,
        )
        pred_response = out["response"]
        if item.get("dataset_kind") == "deepmind-v2":
            raw_score, prefix_matched = deepmind_mrcr_v2_grade(pred_response, item["answer"])
            score = round(raw_score, 4)
        else:
            score = round(official_mrcr_grade(pred_response, item["answer"], item["random_prefix"]), 4)
            prefix_matched = pred_response.lstrip().startswith(item["random_prefix"])
        rec = {
            "phase": phase,
            "shard": item.get("shard", MRCR_FILES[0]),
            "row_idx": item["row_idx"],
            "bucket": item["bucket"],
            "n_needles": item["n_needles"],
            "prompt_tokens": out["prompt_tokens"] or item["est_tokens"],
            "completion_tokens": out["completion_tokens"],
            "finish_reason": out.get("finish_reason", ""),
            "reasoning_chars": out.get("reasoning_chars", 0),
            "elapsed_sec": out["elapsed_sec"],
            "mrcr_score": score,
            "prefix_matched": prefix_matched,
            "error": None,
        }
    except Exception as exc:
        rec = {
            "phase": phase,
            "shard": item.get("shard", MRCR_FILES[0]),
            "row_idx": item["row_idx"],
            "bucket": item["bucket"],
            "n_needles": item["n_needles"],
            "prompt_tokens": item["est_tokens"],
            "completion_tokens": 0,
            "finish_reason": "error",
            "reasoning_chars": 0,
            "elapsed_sec": 0.0,
            "mrcr_score": 0.0,
            "prefix_matched": False,
            "error": str(exc)[:240],
        }
    if predictions_path is not None:
        pred_row = {
            **rec,
            "random_prefix": item["random_prefix"],
            "desired_msg_index": item.get("desired_msg_index"),
            "total_messages": item.get("total_messages"),
            "answer_len": len(item["answer"]),
            "response_len": len(pred_response),
            "answer": item["answer"],
            "response": pred_response,
        }
        with predictions_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(pred_row, ensure_ascii=False) + "\n")
    return rec


def _is_process_error_row(r: dict[str, Any], max_tokens: int) -> bool:
    if r.get("error"):
        return True
    ctok = int(r.get("completion_tokens") or 0)
    finish = str(r.get("finish_reason") or "").lower()
    score = float(r.get("mrcr_score") or 0.0)
    prefix = bool(r.get("prefix_matched", False))
    if ctok <= 1 and score == 0.0:
        return True
    if finish == "length" or (ctok >= max_tokens and (not prefix or score < 0.98)):
        return True
    return False


def _floor_16k(tokens: int) -> int:
    if tokens <= 32768:
        return 32768
    return max(32768, (int(tokens) // 16384) * 16384)


def _fmt_k(tokens: int) -> str:
    return f"{round(tokens / 1024)}K"


def derive_context_recommendation(
    completed_rows: list[dict[str, Any]],
    *,
    max_tokens: int = 32768,
    pass_threshold: float = 0.80,
    cliff_bisection: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Derive honest context-cliff & auto-compact guidance from clean MRCR traces only."""
    all_rows = list(completed_rows)
    if cliff_bisection and isinstance(cliff_bisection.get("rows"), list):
        all_rows.extend(cliff_bisection["rows"])
    clean_rows = [
        r
        for r in all_rows
        if not _is_process_error_row(r, max_tokens)
        and int(r.get("row_idx", -1)) not in KNOWN_MRCR_DATASET_ARTIFACTS
        and int(r.get("prompt_tokens") or 0) > 0
    ]
    clean_passes = [r for r in clean_rows if float(r.get("mrcr_score") or 0.0) >= pass_threshold]
    clean_fails = [r for r in clean_rows if float(r.get("mrcr_score") or 0.0) < pass_threshold]

    if not clean_passes:
        return {
            "status": "insufficient_passing_data",
            "cliff_detected": bool(clean_fails),
            "sustained_pass_max_tok": None,
            "first_drop_tok": min((int(r["prompt_tokens"]) for r in clean_fails), default=None),
            "recommended_safe_max_ctx_tok": None,
            "recommended_autocompact_tok": None,
            "summary_label": "Insufficient clean passing MRCR rows",
        }

    max_tested_tok = max(int(r["prompt_tokens"]) for r in clean_rows)
    if not clean_fails:
        safe_max = _floor_16k(max_tested_tok)
        rec_note = (
            f"No cliff through {_fmt_k(max_tested_tok)} tested · Safe through >= {_fmt_k(safe_max)} (auto-compact optional)"
            if max_tested_tok >= 460000
            else f"No cliff through {_fmt_k(max_tested_tok)} tested · Safe through >= {_fmt_k(safe_max)} (512K-1M probe pending)"
        )
        return {
            "status": "clean_through_max_tested",
            "cliff_detected": False,
            "sustained_pass_max_tok": max_tested_tok,
            "first_drop_tok": None,
            "cliff_window_tok": None,
            "pinpointed_within_50k": True,
            "recommended_safe_max_ctx_tok": safe_max,
            "recommended_autocompact_tok": None,
            "summary_label": rec_note,
        }

    first_drop_tok = min(int(r["prompt_tokens"]) for r in clean_fails)
    passes_below = [int(r["prompt_tokens"]) for r in clean_passes if int(r["prompt_tokens"]) < first_drop_tok]
    if passes_below:
        sustained_pass_tok = max(passes_below)
    else:
        sustained_pass_tok = min(int(r["prompt_tokens"]) for r in clean_passes)
    window_tok = max(0, first_drop_tok - sustained_pass_tok)
    safe_max = _floor_16k(sustained_pass_tok)
    rec_compact = _floor_16k(int(sustained_pass_tok * 0.80))
    return {
        "status": "cliff_pinpointed" if window_tok <= 50000 else "cliff_bracketed",
        "cliff_detected": True,
        "sustained_pass_max_tok": sustained_pass_tok,
        "first_drop_tok": first_drop_tok,
        "cliff_window_tok": window_tok,
        "pinpointed_within_50k": window_tok <= 50000,
        "recommended_safe_max_ctx_tok": safe_max,
        "recommended_autocompact_tok": rec_compact,
        "summary_label": (
            f"100% clean <= {_fmt_k(sustained_pass_tok)}, drops @ {_fmt_k(first_drop_tok)} "
            f"· Rec auto-compact <= {_fmt_k(rec_compact)} (safe max {_fmt_k(safe_max)})"
        ),
    }


def _run_cliff_bisection(
    *,
    pool: list[dict[str, Any]],
    completed_rows: list[dict[str, Any]],
    seen_row_ids: set[int],
    server: str,
    model: str,
    api_key: str,
    max_tokens: int,
    temperature: float = 1.0,
    max_prompt_tokens: int,
    target_window_tok: int = 50000,
    pass_threshold: float = 0.80,
    max_steps: int = 6,
    predictions_path: Path | None = None,
) -> dict[str, Any]:
    """Pinpoint the FIRST genuine context breakdown cliff within +-50K tokens using clean traces only.

    Always brackets around `min(clean_fails)` (where degradation first begins) rather than a
    single lucky high-context passing outlier above earlier failures.
    """
    clean_rows = [
        r
        for r in completed_rows
        if not _is_process_error_row(r, max_tokens)
        and int(r.get("row_idx", -1)) not in KNOWN_MRCR_DATASET_ARTIFACTS
    ]
    clean_passes = [r for r in clean_rows if float(r["mrcr_score"]) >= pass_threshold]
    clean_fails = [r for r in clean_rows if float(r["mrcr_score"]) < pass_threshold]

    if not clean_passes or not clean_fails:
        return {
            "triggered": False,
            "reason": "no_genuine_cliff_detected" if not clean_fails else "no_clean_passing_anchor",
            "rows": [],
        }

    # Anchor on the FIRST genuine failure (lowest failing token length) and the highest clean pass below it!
    hi_fail_tok = min(int(r["prompt_tokens"]) for r in clean_fails)
    passes_below = [int(r["prompt_tokens"]) for r in clean_passes if int(r["prompt_tokens"]) < hi_fail_tok]
    if not passes_below:
        # Fallback if earliest failure sits below all passes: use highest pass & lowest fail above it
        lo_pass_tok = max(int(r["prompt_tokens"]) for r in clean_passes)
        fails_above = [int(r["prompt_tokens"]) for r in clean_fails if int(r["prompt_tokens"]) > lo_pass_tok]
        if not fails_above:
            return {"triggered": False, "reason": "non_monotonic_no_bracket", "rows": []}
        hi_fail_tok = min(fails_above)
    else:
        lo_pass_tok = max(passes_below)

    bisect_rows: list[dict[str, Any]] = []
    print(
        f"[SB-MRCR-BISECT] Genuine breakdown detected between {lo_pass_tok:,} tok (PASS) and {hi_fail_tok:,} tok (FAIL) "
        f"(width={hi_fail_tok - lo_pass_tok:,} tok). Bisecting to <= {target_window_tok:,} tok...",
        flush=True,
    )

    for step in range(1, max_steps + 1):
        width = hi_fail_tok - lo_pass_tok
        if width <= target_window_tok:
            break
        mid = (lo_pass_tok + hi_fail_tok) // 2
        candidates = [
            item
            for item in pool
            if item["row_idx"] not in seen_row_ids
            and item["row_idx"] not in KNOWN_MRCR_DATASET_ARTIFACTS
            and lo_pass_tok < item["est_tokens"] < hi_fail_tok
            and item["est_tokens"] < max_prompt_tokens
        ]
        if not candidates:
            print(f"[SB-MRCR-BISECT] No remaining unseen rows in ({lo_pass_tok:,}, {hi_fail_tok:,}); stopping.", flush=True)
            break
        best = min(candidates, key=lambda it: abs(it["est_tokens"] - mid))
        seen_row_ids.add(best["row_idx"])
        probe_item = {**best, "bucket": f"bisect-{mid // 1024}k"}
        print(
            f"[SB-MRCR-BISECT] Step {step}/{max_steps}: midpoint~{mid:,} -> row={best['row_idx']} (~{best['est_tokens']:,} tok)...",
            flush=True,
        )
        rec = _eval_one_row(
            probe_item,
            server=server,
            model=model,
            api_key=api_key,
            max_tokens=max_tokens,
            temperature=temperature,
            phase="cliff_bisection",
            predictions_path=predictions_path,
        )
        bisect_rows.append(rec)
        print(
            f"  -> bisect mrcr_score={rec['mrcr_score']*100:.1f}% (prefix={rec['prefix_matched']}, "
            f"finish={rec['finish_reason']}, {rec['prompt_tokens']:,} tok, {rec['elapsed_sec']}s)",
            flush=True,
        )
        if _is_process_error_row(rec, max_tokens):
            print("[SB-MRCR-BISECT] Process error hit during bisection — halting bisection so watchdog flags it.", flush=True)
            break
        ptok = int(rec["prompt_tokens"])
        if float(rec["mrcr_score"]) >= pass_threshold:
            lo_pass_tok = max(lo_pass_tok, ptok)
        else:
            hi_fail_tok = min(hi_fail_tok, ptok)

    final_width = max(0, hi_fail_tok - lo_pass_tok)
    return {
        "triggered": True,
        "lo_pass_tok": lo_pass_tok,
        "hi_fail_tok": hi_fail_tok,
        "window_width_tok": final_width,
        "pinpointed_within_50k": final_width <= target_window_tok,
        "rows": bisect_rows,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Run Adaptive Official OpenAI MRCR 8-Needle Suite (32K -> 512K -> 1M + +-50K Cliff Bisection + Trace Watchdog).")
    ap.add_argument("--server", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--dataset", choices=("openai", "deepmind-v2"), default="openai", help="Benchmark source: openai (openai/mrcr) or deepmind-v2 (google-deepmind/eval_hub mrcr_v2)")
    ap.add_argument("--per-bucket", type=int, default=8, help="Rows per context bucket (default: 8)")
    ap.add_argument("--bucket", default="", help="Optional single context bucket filter (e.g., 32k-64k, 512k-1m)")
    ap.add_argument("--max-context", type=int, default=524288, help="Core max prompt tokens (default: 524288; escalation probes up to 1M)")
    ap.add_argument("--server-max-ctx", type=int, default=0, help="Override detected server context window (0 = auto-probe /props)")
    ap.add_argument("--max-tokens", type=int, default=32768, help="Max output tokens (supports full reasoning traces + retrieved needle)")
    ap.add_argument("--temperature", type=float, default=1.0, help="Sampling temperature (default: 1.0 to match Google DeepMind eval_hub/mrcr_v2)")
    ap.add_argument("--escalate-1m", action=argparse.BooleanOptionalAction, default=True, help="Auto-run 512K-1M bucket if 256K-512K >= 85%%")
    ap.add_argument("--escalate-threshold-pct", type=float, default=85.0, help="Min 256K-512K avg score to escalate to 512K-1M")
    ap.add_argument("--bisect-cliff", action=argparse.BooleanOptionalAction, default=True, help="Auto-bisect genuine context breakdown within +-50K tokens")
    ap.add_argument("--bisect-window-tok", type=int, default=50000, help="Target bisection precision width in tokens (default: 50000)")
    ap.add_argument("--api-key", default="superbolt-local-key")
    args = ap.parse_args()

    detected_n_ctx = args.server_max_ctx or probe_server_n_ctx(args.server) or args.max_context
    if args.dataset == "deepmind-v2":
        pool = load_deepmind_mrcr_v2_pool(max_tokens_cap=1048576)
        dataset_label = "google-deepmind/eval_hub:mrcr_v2 (8-needle)"
        splits_list = [f"mrcr_v2p1_8needle_{p}_dynamic_fewshot_text_style_fast.csv" for p in DEEPMIND_MRCR_V2_BUCKETS.values()]
    else:
        pool = load_mrcr_pool(max_tokens_cap=1048576)
        dataset_label = f"{MRCR_REPO}@{MRCR_REV}"
        splits_list = list(MRCR_FILES)

    if args.bucket.strip():
        allowed = {b.strip() for b in args.bucket.split(",") if b.strip()}
        all_b = CORE_BUCKETS + [ESCALATION_BUCKET]
        target_buckets = [b for b in all_b if b[0] in allowed]
        cap = max(b[2] for b in target_buckets) if target_buckets else args.max_context
    else:
        target_buckets = CORE_BUCKETS
        cap = min(args.max_context, max(65536, detected_n_ctx - args.max_tokens))

    rows = select_bucket_rows(pool, target_buckets, args.per_bucket, max_prompt_tokens=cap)
    seen_row_ids: set[int] = {int(r["row_idx"]) for r in rows}

    ts = dt.datetime.now(dt.UTC).strftime("%Y%m%dT%H%M%SZ")
    out_dir = REPO_ROOT / "runs" / "mrcr-512k" / f"{ts}_{args.label}"
    out_dir.mkdir(parents=True, exist_ok=True)
    predictions_path = out_dir / "predictions.jsonl"

    results: list[dict[str, Any]] = []
    for i, item in enumerate(rows, start=1):
        print(
            f"[SB-MRCR] ({i}/{len(rows)}) row={item['row_idx']} bucket={item['bucket']} "
            f"(~{item['est_tokens']:,} tok, 8 needles)...",
            flush=True,
        )
        rec = _eval_one_row(
            item,
            server=args.server,
            model=args.model,
            api_key=args.api_key,
            max_tokens=args.max_tokens,
            temperature=args.temperature,
            phase="core",
            predictions_path=predictions_path,
        )
        results.append(rec)
        print(
            f"  -> mrcr_score={rec['mrcr_score']*100:.1f}% (prefix={rec['prefix_matched']}, "
            f"finish={rec['finish_reason']}, {rec['prompt_tokens']:,} tok, {rec['elapsed_sec']}s)",
            flush=True,
        )

    # Stage 2: Automatic 512K -> 1M Escalation if model aces 256K-512K!
    escalation_info: dict[str, Any] = {"status": "not_triggered", "server_n_ctx": detected_n_ctx}
    if args.escalate_1m and not args.bucket.strip():
        b512 = [r for r in results if r["bucket"] == "256k-512k"]
        b512_errs = [r for r in b512 if _is_process_error_row(r, args.max_tokens)]
        b512_avg = (sum(float(r["mrcr_score"]) for r in b512) / len(b512) * 100.0) if b512 else 0.0
        if b512 and not b512_errs and b512_avg >= args.escalate_threshold_pct:
            usable_1m_cap = detected_n_ctx - args.max_tokens
            if usable_1m_cap > 560000:
                esc_rows = select_bucket_rows(
                    pool,
                    [ESCALATION_BUCKET],
                    args.per_bucket,
                    exclude_row_ids=seen_row_ids,
                    max_prompt_tokens=usable_1m_cap,
                )
                print(
                    f"[SB-MRCR-1M] Model ACED 256k-512k ({b512_avg:.1f}% >= {args.escalate_threshold_pct:.0f}%) "
                    f"and server supports {detected_n_ctx:,} ctx -> escalating to 512k-1m ({len(esc_rows)} rows)!",
                    flush=True,
                )
                for j, item in enumerate(esc_rows, start=1):
                    seen_row_ids.add(int(item["row_idx"]))
                    print(
                        f"[SB-MRCR-1M] ({j}/{len(esc_rows)}) row={item['row_idx']} bucket=512k-1m (~{item['est_tokens']:,} tok)...",
                        flush=True,
                    )
                    rec = _eval_one_row(
                        item,
                        server=args.server,
                        model=args.model,
                        api_key=args.api_key,
                        max_tokens=args.max_tokens,
                        temperature=args.temperature,
                        phase="escalation_1m",
                        predictions_path=predictions_path,
                    )
                    results.append(rec)
                    print(
                        f"  -> 1M mrcr_score={rec['mrcr_score']*100:.1f}% (prefix={rec['prefix_matched']}, "
                        f"finish={rec['finish_reason']}, {rec['prompt_tokens']:,} tok, {rec['elapsed_sec']}s)",
                        flush=True,
                    )
                escalation_info = {
                    "status": "completed",
                    "server_n_ctx": detected_n_ctx,
                    "trigger_256k_512k_pct": round(b512_avg, 2),
                    "rows_evaluated": len(esc_rows),
                }
            else:
                escalation_info = {
                    "status": "ELIGIBLE_NEEDS_1M_CONTEXT_SLOT",
                    "server_n_ctx": detected_n_ctx,
                    "trigger_256k_512k_pct": round(b512_avg, 2),
                    "note": "Model aced 256k-512k (>=85%); restart server with -c 1048576 to measure 512k-1m bucket.",
                }
                print(f"[SB-MRCR-1M] {escalation_info['note']}", flush=True)

    # Stage 3: Automatic +-50K Context-Cliff Bisection on genuine breakdown
    cliff_bisection: dict[str, Any] = {"triggered": False, "rows": []}
    if args.bisect_cliff and not args.bucket.strip():
        bisect_cap = max(65536, detected_n_ctx - args.max_tokens)
        cliff_bisection = _run_cliff_bisection(
            pool=pool,
            completed_rows=results,
            seen_row_ids=seen_row_ids,
            server=args.server,
            model=args.model,
            api_key=args.api_key,
            max_tokens=args.max_tokens,
            temperature=args.temperature,
            max_prompt_tokens=bisect_cap,
            target_window_tok=args.bisect_window_tok,
            predictions_path=predictions_path,
        )

    all_bucket_defs = CORE_BUCKETS + [ESCALATION_BUCKET]
    bucket_avgs: dict[str, float] = {}
    for bname, _, _ in all_bucket_defs:
        b_rows = [r for r in results if r["bucket"] == bname]
        if b_rows:
            bucket_avgs[bname] = round(sum(r["mrcr_score"] for r in b_rows) / len(b_rows) * 100.0, 2)
    overall = round(sum(r["mrcr_score"] for r in results) / len(results) * 100.0, 2) if results else 0.0

    context_recommendation = derive_context_recommendation(
        results,
        max_tokens=args.max_tokens,
        cliff_bisection=cliff_bisection,
    )

    summary: dict[str, Any] = {
        "dataset": dataset_label,
        "dataset_mode": args.dataset,
        "splits": splits_list,
        "label": args.label,
        "model": args.model,
        "per_bucket": args.per_bucket,
        "temperature": args.temperature,
        "max_tokens": args.max_tokens,
        "server_n_ctx": detected_n_ctx,
        "predictions_file": "predictions.jsonl",
        "overall_mrcr_pct": overall,
        "bucket_avg_pct": bucket_avgs,
        "escalation_1m": escalation_info,
        "cliff_bisection": cliff_bisection,
        "context_recommendation": context_recommendation,
        "results": results,
    }

    # Stage 4: Mandatory Factory Trace-Integrity Watchdog Audit
    audit = audit_mrcr_summary(summary)
    write_trace_audit(audit, out_dir)
    summary["trace_audit"] = audit.to_dict()
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    suite_heading = (
        "Official Google DeepMind MRCR v2 (8-Needle, Adaptive `32K → 1M`)"
        if args.dataset == "deepmind-v2"
        else "Official OpenAI MRCR (8-Needle, Adaptive `32K → 1M`)"
    )
    md = [
        f"# {suite_heading} — `{args.label}`",
        "",
        f"- **Dataset:** `{dataset_label}` (`n={args.per_bucket}/bucket`, full responses in [`predictions.jsonl`](predictions.jsonl))",
        f"- **Overall MRCR 8-Needle Score:** **`{overall:.1f}%`** (`temperature={args.temperature}`, `max_tokens={args.max_tokens}`, server `n_ctx={detected_n_ctx:,}`)",
        f"- **Trace-Integrity Watchdog:** **`{audit.verdict}`** (`{audit.discrediting_count}` discrediting errors, `{audit.warning_count}` warnings, `{audit.dataset_artifact_count}` known dataset artifacts — see [`TRACE_AUDIT.md`](TRACE_AUDIT.md))",
        f"- **512K → 1M Escalation:** `{escalation_info.get('status')}`",
    ]
    if cliff_bisection.get("triggered"):
        md.append(
            f"- **Context-Cliff Bisection (±50K):** Holds through **`{cliff_bisection['lo_pass_tok']:,}` tok**, "
            f"breaks down by **`{cliff_bisection['hi_fail_tok']:,}` tok** (width `{cliff_bisection['window_width_tok']:,}` tok, "
            f"pinpointed≤50K: `{cliff_bisection['pinpointed_within_50k']}`)"
        )
    if context_recommendation.get("summary_label"):
        md.append(f"- **Recommended Context / Auto-Compact:** `{context_recommendation['summary_label']}`")
    md.extend(["", "| Context Bucket | Avg MRCR Score | Tasks |", "|---|---:|---:|"])
    for bname, avg in bucket_avgs.items():
        cnt = sum(1 for r in results if r["bucket"] == bname)
        md.append(f"| `{bname}` | **`{avg:.1f}%`** | {cnt} |")
    md.extend([
        "",
        "| Phase | Row | Bucket | Prompt Tokens | Comp Tokens | Finish | Prefix | MRCR Score | Latency | Status |",
        "|---|---:|---|---:|---:|---|---|---:|---:|---|",
    ])
    for r in results + list(cliff_bisection.get("rows") or []):
        st = "OK" if not r["error"] else f"ERR: {r['error'][:40]}"
        md.append(
            f"| `{r.get('phase', 'core')}` | `{r['row_idx']}` | `{r['bucket']}` | `{r['prompt_tokens']:,}` | "
            f"`{r['completion_tokens']:,}` | `{r.get('finish_reason', '')}` | `{r['prefix_matched']}` | "
            f"**`{r['mrcr_score']*100:.1f}%`** | {r['elapsed_sec']}s | {st} |"
        )
    (out_dir / "REPORT.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(
        f"[SB-MRCR] Complete: overall={overall:.1f}% buckets={bucket_avgs} "
        f"watchdog={audit.verdict} (discrediting={audit.discrediting_count}) -> {out_dir / 'REPORT.md'}"
    )


if __name__ == "__main__":
    main()
