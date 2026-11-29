#!/usr/bin/env python3
"""
Two-Plane Control Plane — Clean-Room Utility #2: Context & Density HUD Meter.

Stdlib-only Plane B PreInvocation telemetry:
  - 4-color CTX ceiling monitor (GREEN <50%, YELLOW 50-75%, ORANGE 75-87.5%, RED >=87.5%).
  - 4-color append-only log density monitor (<=300L / 301-400L / 401-500L / >500L).
  - Deterministic compaction cliff detector (delta_ctx <= -40,000 or explicit marker).

Patent Pending: KR 10-2026-0244295 (WIPO DAS: E5B1) | Preprint DOI: 10.5281/zenodo.24642109.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any

DEFAULT_CTX_LIMIT = 480_000
DEFAULT_CLIFF_DROP = 40_000
DENSITY_LIMITS = (300, 400, 500)


def classify_ctx_band(tokens: int, limit: int = DEFAULT_CTX_LIMIT) -> tuple[str, str]:
    ratio = (tokens / limit) if limit > 0 else 0.0
    if ratio < 0.50:
        return "GREEN", "Optimal"
    if ratio < 0.75:
        return "YELLOW", "Caution"
    if ratio < 0.875:
        return "ORANGE", "Warning"
    return "RED", "Critical"


def classify_density_band(lines: int) -> tuple[str, str]:
    if lines <= DENSITY_LIMITS[0]:
        return "GREEN", "Optimal"
    if lines <= DENSITY_LIMITS[1]:
        return "YELLOW", "Caution"
    if lines <= DENSITY_LIMITS[2]:
        return "ORANGE", "Warning"
    return "RED", "Critical"


def measure_transcript_tokens(jsonl_path: str) -> tuple[int, bool]:
    """Read latest explicit token usage from JSONL (with deterministic char/4 fallback)."""
    if not jsonl_path or not os.path.isfile(jsonl_path):
        return 0, False
    explicit: int | None = None
    total_chars = 0
    compacted = False
    with open(jsonl_path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            total_chars += len(line)
            s = line.strip()
            if not s or not s.startswith("{"):
                continue
            try:
                obj = json.loads(s)
            except json.JSONDecodeError:
                continue
            if not isinstance(obj, dict):
                continue
            if obj.get("type") in ("compaction", "summary", "checkpoint") or obj.get("compacted") is True:
                compacted = True
            usage = obj.get("usage")
            if isinstance(usage, dict):
                tok = usage.get("input_tokens") or usage.get("total_tokens") or usage.get("prompt_tokens")
                if isinstance(tok, int) and tok >= 0:
                    explicit = tok
            elif isinstance(obj.get("ctx_tokens"), int) and obj["ctx_tokens"] >= 0:
                explicit = obj["ctx_tokens"]
    return (explicit if explicit is not None else max(0, total_chars // 4)), compacted


def evaluate_hud(
    jsonl_path: str,
    log_path: str | None = None,
    state_path: str | None = None,
    ctx_limit: int = DEFAULT_CTX_LIMIT,
    cliff_drop: int = DEFAULT_CLIFF_DROP,
) -> dict[str, Any]:
    """Compute live CTX/DENSITY HUD telemetry and detect Sawtooth compaction cliffs."""
    state: dict[str, Any] = {"turn": 0, "last_ctx": 0}
    if state_path and os.path.isfile(state_path):
        try:
            state = json.loads(open(state_path, encoding="utf-8").read())
        except (OSError, json.JSONDecodeError):
            pass
    turn = int(state.get("turn", 0)) + 1
    prev_ctx = int(state.get("last_ctx", 0))
    ctx_tokens, explicit_marker = measure_transcript_tokens(jsonl_path)
    delta_ctx = ctx_tokens - prev_ctx
    cliff = explicit_marker or (prev_ctx > 0 and delta_ctx <= -abs(cliff_drop))

    log_lines = sum(1 for _ in open(log_path, "rb")) if (log_path and os.path.isfile(log_path)) else 0
    ctx_col, _ = classify_ctx_band(ctx_tokens, ctx_limit)
    den_col, den_lbl = classify_density_band(log_lines)
    rem = max(0, ctx_limit - ctx_tokens)
    alert = f" [COMPACTION_CLIFF: {prev_ctx/1000:.1f}k->{ctx_tokens/1000:.1f}k | RELOAD_D1+SAWTOOTH]" if cliff else ""
    hud_line = (
        f"[TWO_PLANE_HUD] T: {turn:02d} | CTX: {ctx_col} {ctx_tokens/1000:.1f}k/{ctx_limit/1000:.0f}k "
        f"(REM:{rem/1000:.1f}k){alert} | DENSITY: {den_col} {log_lines}L ({den_lbl})"
    )
    if state_path:
        os.makedirs(os.path.dirname(os.path.abspath(state_path)), exist_ok=True)
        with open(state_path, "w", encoding="utf-8") as fh:
            json.dump({"turn": turn, "last_ctx": ctx_tokens}, fh, indent=2)
    return {
        "turn": turn, "ctx_tokens": ctx_tokens, "prev_ctx": prev_ctx, "delta_ctx": delta_ctx,
        "ctx_limit": ctx_limit, "ctx_band": ctx_col, "log_lines": log_lines, "density_band": den_col,
        "compaction_cliff": cliff, "slice_read_required": log_lines > DENSITY_LIMITS[0], "hud_line": hud_line,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Two-Plane CTX & DENSITY Telemetry HUD.")
    ap.add_argument("--jsonl", required=True, help="Active session JSONL transcript.")
    ap.add_argument("--log", default="", help="Append-only Markdown session log for DENSITY.")
    ap.add_argument("--state", default="", help="State file for turn delta tracking.")
    ap.add_argument("--limit", type=int, default=DEFAULT_CTX_LIMIT)
    ap.add_argument("--cliff-drop", type=int, default=DEFAULT_CLIFF_DROP)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    res = evaluate_hud(args.jsonl, args.log or None, args.state or f"{args.jsonl}.hud_state.json", args.limit, args.cliff_drop)
    print(json.dumps(res, ensure_ascii=False) if args.json else res["hud_line"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
