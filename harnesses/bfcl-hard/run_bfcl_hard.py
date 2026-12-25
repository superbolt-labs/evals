#!/usr/bin/env python3
"""Official BFCL Hard Live Tool-Calling Benchmark (Fast & Unsaturated).

Pinned dataset: gorilla-llm/Berkeley-Function-Calling-Leaderboard @ 61fc0608cfd8
Runs the three fastest, highest-signal unsaturated real-user splits (~3-5 min total, zero user-sim LLM):
  1. `live_parallel_multiple` (24 tasks): Parallel calls across multiple overlapping real-world APIs
  2. `live_multiple`          (sampled 40 tasks): Overlapping schema disambiguation & strict argument typing
  3. `live_irrelevance`       (sampled 40 tasks): Real-user abstention traps (must NOT hallucinate tool calls)

Uses deterministic BFCL possible_answer ground-truth matching + concurrent worker requests.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import urllib.request
from pathlib import Path
from typing import Any

from huggingface_hub import hf_hub_download

REPO_ROOT = Path(__file__).resolve().parents[2]
BFCL_REPO = "gorilla-llm/Berkeley-Function-Calling-Leaderboard"
BFCL_REV = "61fc0608cfd8"


def _bfcl_type_to_json(t: str) -> str:
    m = {
        "dict": "object",
        "float": "number",
        "int": "integer",
        "integer": "integer",
        "bool": "boolean",
        "boolean": "boolean",
        "array": "array",
        "list": "array",
        "tuple": "array",
        "string": "string",
        "str": "string",
        "any": "string",
    }
    return m.get(str(t).lower(), "string")


def _convert_schema(node: Any) -> Any:
    if not isinstance(node, dict):
        return node
    out = dict(node)
    if "type" in out:
        out["type"] = _bfcl_type_to_json(out["type"])
    if "properties" in out and isinstance(out["properties"], dict):
        out["properties"] = {k: _convert_schema(v) for k, v in out["properties"].items()}
    if "items" in out:
        out["items"] = _convert_schema(out["items"])
    return out


def _sanitize_fn_name(name: str) -> tuple[str, str]:
    # OpenAI tool names disallow dots in some servers; map `.` -> `__` and keep reverse map
    safe = name.replace(".", "__")
    return safe, name


def build_openai_tools(funcs: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, str]]:
    tools = []
    rev: dict[str, str] = {}
    for fn in funcs:
        safe, orig = _sanitize_fn_name(str(fn["name"]))
        rev[safe] = orig
        rev[orig] = orig
        params = _convert_schema(fn.get("parameters") or {"type": "object", "properties": {}})
        tools.append({
            "type": "function",
            "function": {
                "name": safe,
                "description": str(fn.get("description") or "")[:512],
                "parameters": params,
            },
        })
    return tools, rev


def _val_matches(pred: Any, allowed: Any) -> bool:
    if isinstance(allowed, list):
        for cand in allowed:
            if _val_matches(pred, cand):
                return True
        return False
    if isinstance(allowed, dict) and isinstance(pred, dict):
        for k, v in allowed.items():
            if k not in pred:
                if isinstance(v, list) and "" in v:
                    continue
                return False
            if not _val_matches(pred[k], v):
                return False
        return True
    if isinstance(pred, (int, float)) and isinstance(allowed, (int, float)):
        return abs(float(pred) - float(allowed)) <= 1e-4
    return str(pred).strip().lower() == str(allowed).strip().lower()


def grade_calls(preds: list[tuple[str, dict[str, Any]]], gt_list: list[dict[str, Any]]) -> bool:
    if len(preds) != len(gt_list):
        return False
    used = [False] * len(preds)
    for gt_entry in gt_list:
        gt_name, gt_args = next(iter(gt_entry.items()))
        matched = False
        for i, (pname, pargs) in enumerate(preds):
            if used[i] or pname != gt_name:
                continue
            ok = True
            for k, allowed in gt_args.items():
                if k not in pargs:
                    if isinstance(allowed, list) and ("" in allowed or None in allowed):
                        continue
                    ok = False
                    break
                if not _val_matches(pargs[k], allowed):
                    ok = False
                    break
            if ok:
                used[i] = True
                matched = True
                break
        if not matched:
            return False
    return True


def call_one(server_url: str, model: str, api_key: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]], rev: dict[str, str]) -> list[tuple[str, dict[str, Any]]]:
    url = server_url.rstrip("/")
    if not url.endswith("/v1"):
        url = f"{url}/v1"
    payload = {
        "model": model,
        "temperature": 0.0,
        "max_tokens": 2048,
        "messages": messages,
        "tools": tools,
        "tool_choice": "auto",
    }
    req = urllib.request.Request(
        f"{url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    with urllib.request.urlopen(req, timeout=600) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    msg = data["choices"][0]["message"]
    out: list[tuple[str, dict[str, Any]]] = []
    for tc in msg.get("tool_calls") or []:
        fn = rev.get(tc["function"]["name"], tc["function"]["name"])
        raw = tc["function"].get("arguments") or "{}"
        args = json.loads(raw) if isinstance(raw, str) else dict(raw)
        out.append((fn, args))
    return out


def load_jsonl(filename: str) -> list[dict[str, Any]]:
    fp = hf_hub_download(BFCL_REPO, filename, repo_type="dataset", revision=BFCL_REV)
    return [json.loads(line) for line in Path(fp).read_text(encoding="utf-8").splitlines() if line.strip()]


def eval_split(
    split_name: str,
    rows: list[dict[str, Any]],
    answers: dict[str, list[dict[str, Any]]] | None,
    server: str,
    model: str,
    api_key: str,
    workers: int,
) -> dict[str, Any]:
    def _run(row: dict[str, Any]) -> dict[str, Any]:
        rid = str(row["id"])
        msgs = row["question"][0]
        tools, rev = build_openai_tools(row["function"])
        try:
            preds = call_one(server, model, api_key, msgs, tools, rev)
            if answers is None:
                # Irrelevance split: PASS iff model abstains (0 tool calls)
                passed = len(preds) == 0
            else:
                passed = grade_calls(preds, answers[rid])
            return {"id": rid, "passed": passed, "pred_calls": len(preds), "error": None}
        except Exception as exc:
            return {"id": rid, "passed": False, "pred_calls": -1, "error": str(exc)[:180]}

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        recs = list(ex.map(_run, rows))
    passed = sum(1 for r in recs if r["passed"])
    pct = round(passed / len(recs) * 100.0, 2) if recs else 0.0
    print(f"[SB-BFCL-HARD] {split_name:24s}: {passed:3d}/{len(recs):3d} ({pct:5.1f}%)", flush=True)
    return {"split": split_name, "passed": passed, "total": len(recs), "pass_rate_pct": pct, "cases": recs}


def main() -> None:
    ap = argparse.ArgumentParser(description="Run Official BFCL Hard Live Tool-Calling Suite (fast & unsaturated).")
    ap.add_argument("--server", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--max-per-split", type=int, default=40, help="Cap large splits (live_multiple, live_irrelevance) to N tasks for fast ~3-5m runs")
    ap.add_argument("--workers", type=int, default=4, help="Concurrent API requests")
    ap.add_argument("--api-key", default="superbolt-local-key")
    args = ap.parse_args()

    ts = dt.datetime.now(dt.UTC).strftime("%Y%m%dT%H%M%SZ")
    out_dir = REPO_ROOT / "runs" / "bfcl-hard" / f"{ts}_{args.label}"
    out_dir.mkdir(parents=True, exist_ok=True)

    pm_rows = load_jsonl("BFCL_v3_live_parallel_multiple.json")
    pm_ans = {r["id"]: r["ground_truth"] for r in load_jsonl("possible_answer/BFCL_v3_live_parallel_multiple.json")}

    lm_rows = load_jsonl("BFCL_v3_live_multiple.json")[: args.max_per_split]
    lm_ans = {r["id"]: r["ground_truth"] for r in load_jsonl("possible_answer/BFCL_v3_live_multiple.json")}

    irr_rows = load_jsonl("BFCL_v3_live_irrelevance.json")[: args.max_per_split]

    splits = [
        eval_split("live_parallel_multiple", pm_rows, pm_ans, args.server, args.model, args.api_key, args.workers),
        eval_split("live_multiple", lm_rows, lm_ans, args.server, args.model, args.api_key, args.workers),
        eval_split("live_irrelevance", irr_rows, None, args.server, args.model, args.api_key, args.workers),
    ]
    tot_pass = sum(s["passed"] for s in splits)
    tot_n = sum(s["total"] for s in splits)
    overall = round(tot_pass / tot_n * 100.0, 2) if tot_n else 0.0

    summary = {
        "dataset": f"{BFCL_REPO}@{BFCL_REV}",
        "label": args.label,
        "model": args.model,
        "overall_pass_rate_pct": overall,
        "passed": tot_pass,
        "total": tot_n,
        "splits": [{k: v for k, v in s.items() if k != "cases"} for s in splits],
        "details": splits,
    }
    import sys as _sys
    _qf_src = Path("/home/lou/Development/quant-factory/src")
    if _qf_src.is_dir() and str(_qf_src) not in _sys.path:
        _sys.path.insert(0, str(_qf_src))
    from quant_factory.eval.trace_watchdog import audit_bfcl_summary, write_trace_audit

    audit = audit_bfcl_summary(summary)
    write_trace_audit(audit, out_dir)
    summary["trace_audit"] = audit.to_dict()
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    md = [
        f"# Official BFCL Hard Live Tool-Calling Report — `{args.label}`",
        "",
        f"- **Dataset:** `{BFCL_REPO}@{BFCL_REV}`",
        f"- **Overall Score:** **`{tot_pass}/{tot_n}` (`{overall:.1f}%`)**",
        f"- **Trace-Integrity Watchdog:** **`{audit.verdict}`** (`{audit.discrediting_count}` errors — see [`TRACE_AUDIT.md`](TRACE_AUDIT.md))",
        "",
        "| Split | Passed | Total | Pass Rate |",
        "|---|---:|---:|---:|",
    ]
    for s in splits:
        md.append(f"| `{s['split']}` | **{s['passed']}** | {s['total']} | **`{s['pass_rate_pct']:.1f}%`** |")
    (out_dir / "REPORT.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"[SB-BFCL-HARD] Overall {args.label}: {tot_pass}/{tot_n} ({overall:.1f}%) watchdog={audit.verdict} -> {out_dir / 'REPORT.md'}")


if __name__ == "__main__":
    main()
