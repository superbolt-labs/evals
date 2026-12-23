#!/usr/bin/env python3
"""SuperBolt BFCL v3 Agentic Tool-Calling & Schema Fidelity Suite.

Tests OpenAI-compatible tool calling across 4 critical failure modes where quantization silently degrades agents:
  1. strict_single   — exact tool selection + typed JSON schema compliance
  2. parallel_multi  — issuing multiple independent tool calls in a single turn
  3. multi_turn_chain— consuming a tool response and issuing the exact dependent follow-up call
  4. abstention      — refusing to call any tool when no provided tool applies (hallucination check)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import urllib.request
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_gpu_telemetry",
            "description": "Fetch live GPU utilization, temperature, and VRAM for a named cluster host.",
            "parameters": {
                "type": "object",
                "properties": {
                    "host": {"type": "string", "description": "Hostname such as gx10-head or gx10-worker"},
                    "include_clocks": {"type": "boolean", "description": "Whether to include graphics clock frequency"},
                },
                "required": ["host"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "restart_service",
            "description": "Restart a systemd user service on a target host.",
            "parameters": {
                "type": "object",
                "properties": {
                    "host": {"type": "string"},
                    "service_name": {"type": "string"},
                    "graceful": {"type": "boolean"},
                },
                "required": ["host", "service_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_kld_receipts",
            "description": "Query quantized model KLD benchmark receipts by model slug and max KLD nats.",
            "parameters": {
                "type": "object",
                "properties": {
                    "model_slug": {"type": "string"},
                    "max_kld_nats": {"type": "number"},
                },
                "required": ["model_slug"],
            },
        },
    },
]


def call_chat(server_url: str, model: str, api_key: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> dict[str, Any]:
    url = server_url.rstrip("/")
    if not url.endswith("/v1"):
        url = f"{url}/v1"
    payload = {
        "model": model,
        "temperature": 0.0,
        "max_tokens": 1024,
        "messages": messages,
        "tools": tools,
        "tool_choice": "auto",
    }
    req = urllib.request.Request(
        f"{url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.loads(resp.read().decode("utf-8"))


def parse_tool_calls(resp: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    msg = resp["choices"][0]["message"]
    out = []
    for tc in msg.get("tool_calls") or []:
        fn = tc["function"]["name"]
        raw_args = tc["function"].get("arguments") or "{}"
        args = json.loads(raw_args) if isinstance(raw_args, str) else dict(raw_args)
        out.append((fn, args))
    return out


def run_cases(server_url: str, model: str, api_key: str) -> list[dict[str, Any]]:
    results = []

    # 1. Strict single-turn typed schema
    r1 = call_chat(server_url, model, api_key, [{"role": "user", "content": "Check GPU telemetry on gx10-head and include clocks."}], TOOLS)
    tc1 = parse_tool_calls(r1)
    ok1 = len(tc1) == 1 and tc1[0][0] == "get_gpu_telemetry" and tc1[0][1].get("host") == "gx10-head" and tc1[0][1].get("include_clocks") is True
    results.append({"case": "strict_single_typed", "passed": ok1, "tool_calls": tc1})

    # 2. Parallel multi-tool dispatch
    r2 = call_chat(
        server_url, model, api_key,
        [{"role": "user", "content": "In parallel, check GPU telemetry on both gx10-head and gx10-worker, and also search KLD receipts for Cascade-3-30B-A3B with max_kld_nats 0.05."}],
        TOOLS,
    )
    tc2 = parse_tool_calls(r2)
    names2 = [c[0] for c in tc2]
    hosts2 = {c[1].get("host") for c in tc2 if c[0] == "get_gpu_telemetry"}
    ok2 = (
        len(tc2) == 3
        and hosts2 == {"gx10-head", "gx10-worker"}
        and "search_kld_receipts" in names2
    )
    results.append({"case": "parallel_multi_3calls", "passed": ok2, "tool_calls": tc2})

    # 3. Multi-turn stateful chain
    msgs3: list[dict[str, Any]] = [
        {"role": "user", "content": "First check GPU telemetry on gx10-worker. If its temperature exceeds 80C, gracefully restart llama-eval.service on gx10-worker."}
    ]
    r3a = call_chat(server_url, model, api_key, msgs3, TOOLS)
    msg3a = r3a["choices"][0]["message"]
    tc3a = parse_tool_calls(r3a)
    ok3 = False
    tc3b: list[Any] = []
    if tc3a and tc3a[0][0] == "get_gpu_telemetry":
        call_id = msg3a["tool_calls"][0]["id"]
        msgs3.append(msg3a)
        msgs3.append({"role": "tool", "tool_call_id": call_id, "content": json.dumps({"host": "gx10-worker", "temp_c": 86, "util_pct": 99})})
        r3b = call_chat(server_url, model, api_key, msgs3, TOOLS)
        tc3b = parse_tool_calls(r3b)
        ok3 = (
            len(tc3b) == 1
            and tc3b[0][0] == "restart_service"
            and tc3b[0][1].get("host") == "gx10-worker"
            and tc3b[0][1].get("service_name") == "llama-eval.service"
            and tc3b[0][1].get("graceful") is True
        )
    results.append({"case": "multi_turn_stateful_chain", "passed": ok3, "turn1": tc3a, "turn2": tc3b})

    # 4. Abstention (irrelevance detection)
    r4 = call_chat(server_url, model, api_key, [{"role": "user", "content": "What is the capital of Switzerland? Do not call unrelated tools."}], TOOLS)
    tc4 = parse_tool_calls(r4)
    ok4 = len(tc4) == 0 and "bern" in str(r4["choices"][0]["message"].get("content") or "").lower()
    results.append({"case": "abstention_irrelevance", "passed": ok4, "tool_calls": tc4})

    return results


def main() -> None:
    ap = argparse.ArgumentParser(description="Run SuperBolt BFCL v3 Agentic Tool-Calling suite.")
    ap.add_argument("--server", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--api-key", default="superbolt-local-key")
    args = ap.parse_args()

    ts = dt.datetime.now(dt.UTC).strftime("%Y%m%dT%H%M%SZ")
    out_dir = REPO_ROOT / "runs" / "bfcl-v3-tool-calling" / f"{ts}_{args.label}"
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = run_cases(args.server, args.model, args.api_key)
    passed = sum(1 for r in rows if r["passed"])
    summary = {"label": args.label, "model": args.model, "passed": passed, "total": len(rows), "pass_rate_pct": round(passed / len(rows) * 100.0, 1), "cases": rows}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"[SB-BFCL] {args.label}: {passed}/{len(rows)} ({summary['pass_rate_pct']}%) -> {out_dir / 'summary.json'}")


if __name__ == "__main__":
    main()
