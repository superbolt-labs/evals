#!/usr/bin/env python3
"""SuperBolt IFEval Deterministic Verifiable Instruction-Following Suite.

Checks strict adherence to verifiable structural, formatting, JSON, keyword, and negative
constraints under quantization (zero LLM judge ambiguity).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import urllib.request
from collections.abc import Callable
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def _check_json_exact(txt: str) -> bool:
    try:
        obj = json.loads(txt.strip())
        return isinstance(obj, dict) and set(obj.keys()) == {"status", "layers", "quant"} and obj["layers"] == 52
    except Exception:
        return False


def _check_4_bullets_no_word(txt: str) -> bool:
    bullets = [ln for ln in txt.splitlines() if re.match(r"^\s*[-*]\s+\S", ln)]
    return len(bullets) == 4 and "gpu" not in txt.lower()


def _check_2_paragraphs_word_range(txt: str) -> bool:
    paras = [p.strip() for p in re.split(r"\n\s*\n", txt.strip()) if p.strip()]
    words = len(txt.split())
    return len(paras) == 2 and 60 <= words <= 110


def _check_uppercase_csv_5(txt: str) -> bool:
    s = txt.strip()
    parts = [p.strip() for p in s.split(",")]
    return len(parts) == 5 and all(p.isupper() and p.isalpha() for p in parts) and "\n" not in s


CASES: list[tuple[str, str, Callable[[str], bool]]] = [
    (
        "strict_json_keys",
        'Output ONLY a single raw JSON object (no markdown code fences, no extra text) with exact keys "status", "layers" (integer 52), and "quant" (string "SB-MXFP4").',
        _check_json_exact,
    ),
    (
        "exact_4_bullets_forbidden_word",
        'Write exactly 4 markdown bullet points (starting with "- ") summarizing why KV-cache compression helps long-context inference. Do NOT use the word "GPU" anywhere in your response.',
        _check_4_bullets_no_word,
    ),
    (
        "exact_2_paragraphs_60_110_words",
        "Explain speculative decoding in exactly 2 paragraphs separated by a single blank line. The entire response must be between 60 and 110 words inclusive.",
        _check_2_paragraphs_word_range,
    ),
    (
        "single_line_uppercase_csv_5",
        "List 5 Linux command-line utilities in ALL UPPERCASE separated by commas on a single line, with no periods, no numbering, and no other text.",
        _check_uppercase_csv_5,
    ),
]


def query(server_url: str, model: str, api_key: str, prompt: str) -> str:
    url = server_url.rstrip("/")
    if not url.endswith("/v1"):
        url = f"{url}/v1"
    payload = {
        "model": model,
        "temperature": 0.0,
        "max_tokens": 4096,
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        f"{url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    raw = str(data["choices"][0]["message"].get("content") or "")
    return re.sub(r"<think>.*?</think>", "", raw, flags=re.S).strip()


def main() -> None:
    ap = argparse.ArgumentParser(description="Run SuperBolt deterministic IFEval suite.")
    ap.add_argument("--server", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--api-key", default="superbolt-local-key")
    args = ap.parse_args()

    ts = dt.datetime.now(dt.UTC).strftime("%Y%m%dT%H%M%SZ")
    out_dir = REPO_ROOT / "runs" / "ifeval-instruction-following" / f"{ts}_{args.label}"
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for name, prompt, fn in CASES:
        resp = query(args.server, args.model, args.api_key, prompt)
        ok = fn(resp)
        rows.append({"case": name, "passed": ok, "response": resp})
    passed = sum(1 for r in rows if r["passed"])
    summary = {"label": args.label, "model": args.model, "passed": passed, "total": len(rows), "pass_rate_pct": round(passed / len(rows) * 100.0, 1), "cases": rows}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"[SB-IFEVAL] {args.label}: {passed}/{len(rows)} ({summary['pass_rate_pct']}%) -> {out_dir / 'summary.json'}")


if __name__ == "__main__":
    main()
