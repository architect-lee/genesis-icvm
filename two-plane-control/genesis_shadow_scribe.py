#!/usr/bin/env python3
"""
Genesis Two-Plane Control Plane — Clean-Room Utility #1: Shadow Scribe (3-Link).

Zero-dependency Python standard-library implementation of:
  - Link 1: One-line metadata emission discipline ([SUMMARY_NODE] + [WITNESS]).
  - Link 2: Out-of-band Stop-hook JSONL reverse-tail transcript compiler (0 tool calls).
  - Link 3: Sub-millisecond Sawtooth Two-Tier Compaction Auto-Recovery (spine + last 2 turns).

Compatible with Claude Code (.claude/projects/*.jsonl) and generic role/content JSONL logs.

Patent Pending: Republic of Korea Patent Application No. 10-2026-0244295 (WIPO DAS: E5B1).
Preprint DOI:   10.5281/zenodo.24642109 (Concept DOI: 10.5281/zenodo.24642108).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import time
from typing import Any

MAX_TAIL_BYTES = 524_288  # Bounded 512 KiB reverse-tail window
SUMMARY_RE = re.compile(r"\[SUMMARY_NODE\]\s*(.+)")
WITNESS_RE = re.compile(r"\[WITNESS\]\s*(.+)")
TURN_HEADER_RE = re.compile(r"^##\s+Turn\s+(\d+)\b(.*)$", re.MULTILINE)
CHAPTER_RE = re.compile(r"\[Ch(\d+)\]")

EMISSION_PROTOCOL_SNIPPET = """\
# Link 1: Append these two compact lines at the end of every substantive turn (0 extra LLM calls):
# [SUMMARY_NODE] [Ch1] [TAG] Concise 40-65 char operational summary of this turn.
# [WITNESS] Verdict=<decision> | Killed=<rejected_option> | Ground=<verified_file_or_line>
"""


def tail_jsonl_objects(path: str, max_bytes: int = MAX_TAIL_BYTES) -> list[dict[str, Any]]:
    """Reverse-read up to max_bytes from a JSONL file and parse valid JSON lines."""
    if not path or not os.path.isfile(path):
        return []
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        if size > max_bytes:
            fh.seek(size - max_bytes)
            fh.readline()  # Discard partial seam line cleanly
        raw = fh.read().decode("utf-8", errors="replace")
    records: list[dict[str, Any]] = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
            if isinstance(obj, dict):
                records.append(obj)
        except json.JSONDecodeError:
            continue
    return records


def _extract_text(content: Any) -> str:
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("type") in ("text", "output_text", None):
                txt = item.get("text") or item.get("content") or ""
                if isinstance(txt, str):
                    parts.append(txt)
        return "\n".join(p for p in parts if p).strip()
    return ""


def _normalize_record(rec: dict[str, Any]) -> tuple[str | None, str]:
    """Normalize Claude Code, OpenAI-style, or generic JSONL transcript entries."""
    if "prompt" in rec and "response" in rec:
        return "pair", ""
    role = rec.get("role") or rec.get("type")
    msg = rec.get("message")
    if isinstance(msg, dict):
        role = msg.get("role") or role
        text = _extract_text(msg.get("content"))
    else:
        text = _extract_text(rec.get("content") or rec.get("text"))
    if role in ("user", "human"):
        return "user", text
    if role in ("assistant", "model"):
        return "assistant", text
    return None, ""


def extract_latest_turn(records: list[dict[str, Any]]) -> dict[str, str] | None:
    """Extract the most recent completed (user, assistant) pair from normalized records."""
    last_user = ""
    last_pair: dict[str, str] | None = None
    for rec in records:
        kind, text = _normalize_record(rec)
        if kind == "pair":
            last_pair = {
                "user": str(rec.get("prompt", "")).strip(),
                "assistant": str(rec.get("response", "")).strip(),
            }
        elif kind == "user" and text:
            last_user = text
        elif kind == "assistant" and text:
            last_pair = {"user": last_user, "assistant": text}
    return last_pair


def parse_metadata_trailer(text: str) -> tuple[str, str]:
    """Extract Link 1 [SUMMARY_NODE] and [WITNESS] markers with deterministic fallback."""
    sm = SUMMARY_RE.search(text)
    wm = WITNESS_RE.search(text)
    if sm:
        summary = sm.group(1).strip()
    else:
        first_line = next((ln.strip() for ln in text.splitlines() if ln.strip()), "Turn recorded.")
        summary = f"[Ch1] [AUTO] {first_line[:65]}"
    witness = wm.group(1).strip() if wm else "N/A"
    return summary, witness


def _load_state(state_path: str | None) -> dict[str, Any]:
    if state_path and os.path.isfile(state_path):
        try:
            return json.loads(open(state_path, encoding="utf-8").read())
        except (OSError, json.JSONDecodeError):
            pass
    return {"turn_count": 0, "last_digest": ""}


def _save_state(state_path: str | None, state: dict[str, Any]) -> None:
    if not state_path:
        return
    os.makedirs(os.path.dirname(os.path.abspath(state_path)), exist_ok=True)
    with open(state_path, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2, ensure_ascii=False)


def _upsert_index(index_path: str, session_name: str, turn_num: int, summary: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(index_path)), exist_ok=True)
    ch_match = CHAPTER_RE.search(summary)
    chapter_key = f"Ch{ch_match.group(1)}" if ch_match else "Ch1"
    key_prefix = f"- `{session_name}` | `{chapter_key}` |"
    entry = f"{key_prefix} Turn {turn_num:02d} | {summary}"
    lines = open(index_path, encoding="utf-8").read().splitlines() if os.path.isfile(index_path) else ["# Cross-Session Spine Index", ""]
    updated = False
    for idx, ln in enumerate(lines):
        if ln.startswith(key_prefix):
            lines[idx] = entry
            updated = True
            break
    if not updated:
        lines.append(entry)
    with open(index_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def compile_stop_turn(
    jsonl_path: str,
    log_path: str,
    index_path: str | None = None,
    state_path: str | None = None,
) -> dict[str, Any]:
    """Link 2: Out-of-band Stop-hook compilation into append-only Markdown log + index."""
    records = tail_jsonl_objects(jsonl_path)
    pair = extract_latest_turn(records)
    if not pair or not pair["assistant"]:
        return {"appended": False, "reason": "no_completed_turn"}
    digest = hashlib.sha256((pair["user"] + "\n---\n" + pair["assistant"]).encode("utf-8")).hexdigest()[:16]
    state = _load_state(state_path)
    if state.get("last_digest") == digest:
        return {"appended": False, "reason": "duplicate_turn", "turn_num": state["turn_count"]}

    turn_num = int(state.get("turn_count", 0)) + 1
    summary, witness = parse_metadata_trailer(pair["assistant"])
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    os.makedirs(os.path.dirname(os.path.abspath(log_path)), exist_ok=True)
    is_new = not os.path.isfile(log_path) or os.path.getsize(log_path) == 0
    block = (
        ("# Append-Only Session Transcript Log\n\n" if is_new else "")
        + f"## Turn {turn_num:02d} ({ts}) | {summary}\n\n"
        + f"**User:**\n{pair['user']}\n\n"
        + f"**Assistant:**\n{pair['assistant']}\n\n"
        + f"- **Witness:** `{witness}`\n\n---\n\n"
    )
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write(block)
    state.update({"turn_count": turn_num, "last_digest": digest})
    _save_state(state_path, state)
    if index_path:
        _upsert_index(index_path, os.path.basename(log_path), turn_num, summary)
    log_lines = sum(1 for _ in open(log_path, "rb"))
    return {"appended": True, "turn_num": turn_num, "summary": summary, "witness": witness, "log_lines": log_lines}


def build_sawtooth_recovery(log_path: str, tail_turns: int = 2) -> dict[str, Any]:
    """Link 3: Sub-millisecond 2-tier Sawtooth recovery (turns 1..N-2 spine + last 2 verbatim)."""
    t0 = time.perf_counter()
    if not log_path or not os.path.isfile(log_path):
        return {"total_turns": 0, "elapsed_ms": 0.0, "spine_lines": [], "verbatim_tail": "", "payload": ""}
    text = open(log_path, encoding="utf-8", errors="replace").read()
    matches = list(TURN_HEADER_RE.finditer(text))
    total = len(matches)
    if total == 0:
        return {"total_turns": 0, "elapsed_ms": round((time.perf_counter() - t0) * 1000, 3), "spine_lines": [], "verbatim_tail": "", "payload": ""}
    split_idx = max(0, total - max(1, tail_turns))
    spine_lines = [m.group(0).lstrip("# ").strip() for m in matches[:split_idx]]
    tail_start = matches[split_idx].start()
    verbatim_tail = text[tail_start:].strip()
    payload = (
        f"[SAWTOOTH_RECOVERY | TOTAL_TURNS={total} | SPINE=1..{split_idx} | VERBATIM={split_idx + 1}..{total}]\n"
        + "### Tier-2A: Operational Spine\n"
        + ("\n".join(f"- {ln}" for ln in spine_lines) if spine_lines else "- (None)")
        + "\n\n### Tier-2B: Verbatim Recent Turns\n"
        + verbatim_tail
    )
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 3)
    return {"total_turns": total, "elapsed_ms": elapsed_ms, "spine_lines": spine_lines, "verbatim_tail": verbatim_tail, "payload": payload}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Two-Plane Shadow Scribe (3-Link Zero-Tool-Call Logger & Sawtooth Recovery).")
    parser.add_argument("--mode", choices=("stop", "recover", "rule"), required=True)
    parser.add_argument("--jsonl", default="", help="Path to raw JSONL transcript.")
    parser.add_argument("--log", default="session_log.md", help="Path to append-only Markdown session log.")
    parser.add_argument("--index", default="", help="Optional cross-session Markdown spine index.")
    parser.add_argument("--state", default="", help="Optional JSON state file for idempotent turn counting.")
    parser.add_argument("--tail-turns", type=int, default=2, help="Number of trailing verbatim turns for Sawtooth recovery.")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON output.")
    args = parser.parse_args(argv)

    if args.mode == "rule":
        print(EMISSION_PROTOCOL_SNIPPET.strip())
        return 0
    if args.mode == "stop":
        state_path = args.state or f"{args.log}.state.json"
        res = compile_stop_turn(args.jsonl, args.log, args.index or None, state_path)
        print(json.dumps(res, ensure_ascii=False) if args.json else f"[SHADOW_SCRIBE] appended={res.get('appended')} turn={res.get('turn_num', 0)} lines={res.get('log_lines', 0)}")
        return 0
    res = build_sawtooth_recovery(args.log, tail_turns=args.tail_turns)
    print(json.dumps(res, ensure_ascii=False) if args.json else res["payload"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
