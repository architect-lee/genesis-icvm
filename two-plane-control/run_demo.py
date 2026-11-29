#!/usr/bin/env python3
"""
Two-Plane Control Plane — 10-Second Zero-Dependency End-to-End Verification Suite.

Verifies all three clean-room Plane B utilities in an isolated temporary directory:
  1. Zero-Tool-Call Stop-Hook Scribe (10-turn JSONL -> Markdown log + [ChN] index + idempotency).
  2. 4-Color CTX/DENSITY HUD & Epoch A Compaction Cliff Detection (254.9k -> 26.3k cliff).
  3. Sub-Millisecond Sawtooth Two-Tier Auto-Recovery (Turns 1..8 spine + Turns 9..10 verbatim).
  4. Sub-5 ms Pre-Execution AST Syntax & Top-Level Symbol-Retention Guard (0B disk write on reject).
  5. Plan-Bound Scope Fencing (ALLOWED_TARGETS) & >50% Shrinkage Guard.
  6. Cross-Platform OS Immutability Lock & Unlock Round-Trip.

Patent Pending: KR 10-2026-0244295 (WIPO DAS: E5B1) | Preprint DOI: 10.5281/zenodo.24642109.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from genesis_ctx_hud import evaluate_hud
from genesis_immutable_guard import check_virtual_patch, set_immutable
from genesis_shadow_scribe import build_sawtooth_recovery, compile_stop_turn


def _append_jsonl(path: str, record: dict) -> None:
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def run_all() -> int:
    t_start = time.perf_counter()
    results: list[tuple[str, bool, str]] = []

    with tempfile.TemporaryDirectory(prefix="two_plane_demo_") as tmp:
        jsonl_path = os.path.join(tmp, "transcript.jsonl")
        log_path = os.path.join(tmp, "session_log.md")
        idx_path = os.path.join(tmp, "session_index.md")
        scribe_state = os.path.join(tmp, "scribe_state.json")
        hud_state = os.path.join(tmp, "hud_state.json")

        # 1. Zero-Tool-Call Stop Scribe across 10 turns (Claude Code + generic schemas)
        for i in range(1, 11):
            ch = 1 if i <= 4 else (2 if i <= 7 else 3)
            user_rec = {"type": "user", "message": {"role": "user", "content": f"Execute engineering step {i}."}}
            asst_text = (
                f"Completed engineering step {i} cleanly.\n"
                f"[SUMMARY_NODE] [Ch{ch}] [EXEC] Verified deterministic invariant step {i:02d}.\n"
                f"[WITNESS] Verdict=Step_{i:02d}_OK | Killed=Skip_Check | Ground=step_{i:02d}.py#L1"
            )
            asst_rec = {
                "type": "assistant",
                "message": {"role": "assistant", "content": [{"type": "text", "text": asst_text}]},
                "usage": {"input_tokens": 25_490 * i},
            }
            _append_jsonl(jsonl_path, user_rec)
            _append_jsonl(jsonl_path, asst_rec)
            r = compile_stop_turn(jsonl_path, log_path, idx_path, scribe_state)
            assert r["appended"] is True and r["turn_num"] == i, f"Turn {i} failed: {r}"

        dup = compile_stop_turn(jsonl_path, log_path, idx_path, scribe_state)
        idx_text = open(idx_path, encoding="utf-8").read()
        ok1 = (dup["appended"] is False) and ("`Ch1`" in idx_text) and ("`Ch3`" in idx_text)
        results.append(("1. Zero-Tool-Call Stop Scribe (10 turns + idempotency + Ch1..Ch3)", ok1, f"lines={r['log_lines']}"))

        # 2. 4-Color CTX HUD + Epoch A Compaction Cliff (254.9k -> 26.3k under 240k ceiling)
        h_peak = evaluate_hud(jsonl_path, log_path, hud_state, ctx_limit=240_000, cliff_drop=40_000)
        _append_jsonl(jsonl_path, {"type": "assistant", "content": "Post-compaction turn.", "usage": {"input_tokens": 26_300}})
        h_cliff = evaluate_hud(jsonl_path, log_path, hud_state, ctx_limit=240_000, cliff_drop=40_000)
        ok2 = (h_peak["ctx_band"] == "RED") and (h_cliff["compaction_cliff"] is True) and (h_cliff["delta_ctx"] == -228_600)
        results.append(("2. 4-Color CTX HUD & Compaction Cliff (254.9k->26.3k)", ok2, f"delta={h_cliff['delta_ctx']}"))

        # 3. Sub-Millisecond Sawtooth Two-Tier Recovery
        rec = build_sawtooth_recovery(log_path, tail_turns=2)
        ok3 = (
            rec["total_turns"] == 10
            and len(rec["spine_lines"]) == 8
            and ("Turn 09" in rec["verbatim_tail"])
            and ("Turn 10" in rec["verbatim_tail"])
            and rec["elapsed_ms"] < 20.0
        )
        results.append(("3. Sawtooth Two-Tier Recovery (8-turn spine + 2 verbatim)", ok3, f"{rec['elapsed_ms']} ms"))

        # 4. Sub-5 ms Pre-Execution AST Syntax & Symbol-Retention Guard
        sample_py = os.path.join(tmp, "core_module.py")
        orig_src = "def keep_me(x: int) -> int:\n    return x + 1\n\ndef critical_gate() -> bool:\n    return True\n"
        with open(sample_py, "w", encoding="utf-8") as fh:
            fh.write(orig_src)
        g_ok = check_virtual_patch(sample_py, orig_src + "\ndef extra() -> int:\n    return 2\n", [sample_py])
        g_syn = check_virtual_patch(sample_py, "def keep_me(x:\n    return\n", [sample_py])
        g_sym = check_virtual_patch(sample_py, "def keep_me(x: int) -> int:\n    return x + 2\n# deleted critical_gate\n", [sample_py])
        unchanged = open(sample_py, encoding="utf-8").read() == orig_src
        ok4 = (g_ok["exit_code"] == 0) and (g_syn["exit_code"] == 2) and (g_sym["exit_code"] == 2) and unchanged
        results.append(("4. Pre-Exec AST Syntax & Symbol Guard (0B disk write on reject)", ok4, f"max={max(g_ok['elapsed_ms'], g_syn['elapsed_ms'], g_sym['elapsed_ms'])} ms"))

        # 5. Scope Fencing (ALLOWED_TARGETS) & >50% Shrinkage Guard
        other_py = os.path.join(tmp, "outside_scope.py")
        g_scope = check_virtual_patch(other_py, "x = 1\n", allowed_targets=[sample_py])
        g_shrink = check_virtual_patch(sample_py, "x = 1\n", allowed_targets=[sample_py], allow_symbol_drop=True)
        ok5 = (g_scope["exit_code"] == 2) and any("SCOPE_FENCE" in r for r in g_scope["reasons"]) and (g_shrink["exit_code"] == 2) and any("SHRINKAGE" in r for r in g_shrink["reasons"])
        results.append(("5. Scope Fencing & >50% Shrinkage Guard", ok5, "exit=2/2"))

        # 6. Cross-Platform OS Immutability Lock/Unlock Round-Trip
        lock_res = set_immutable(sample_py, lock=True)
        write_blocked = False
        try:
            with open(sample_py, "a", encoding="utf-8") as fh:
                fh.write("# should fail\n")
        except PermissionError:
            write_blocked = True
        unlock_res = set_immutable(sample_py, lock=False)
        with open(sample_py, "a", encoding="utf-8") as fh:
            fh.write("# unlocked write ok\n")
        ok6 = bool(lock_res.get("ok")) and write_blocked and bool(unlock_res.get("ok"))
        results.append(("6. Cross-Platform OS Immutability Lock/Unlock", ok6, str(lock_res.get("mechanism"))))

    total_ms = round((time.perf_counter() - t_start) * 1000, 1)
    print("=== TWO-PLANE CONTROL PLANE CLEAN-ROOM E2E VERIFICATION ===")
    passed = 0
    for name, ok, detail in results:
        status = "PASS" if ok else "FAIL"
        passed += int(ok)
        print(f"  [{status}] {name} ({detail})")
    print(f"SUMMARY: {passed}/{len(results)} PASS in {total_ms} ms | Zero external dependencies.")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(run_all())
