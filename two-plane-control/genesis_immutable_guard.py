#!/usr/bin/env python3
"""
Two-Plane Control Plane — Clean-Room Utility #3: Immutable & Pre-Execution AST Guard.

Stdlib-only Plane B PreToolUse guard providing:
  - Sub-5 ms in-memory AST virtual-patch syntax check (ast.parse) with zero disk writes on reject.
  - Top-level def/class symbol retention check (blocks silent logical overwrites).
  - POSIX stat() shrinkage guard (>50% drop blocked unless explicitly approved) + scope fencing.
  - Cross-platform OS immutability lock/unlock (macOS chflags uchg, Linux chmod a-w, Windows attrib +R).

Exit codes: 0 = ALLOW, 2 = HARD_BLOCK (PreToolUse convention).
Patent Pending: KR 10-2026-0244295 (WIPO DAS: E5B1) | Preprint DOI: 10.5281/zenodo.24642109.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import platform
import stat
import subprocess
import sys
import time
from typing import Any


def top_level_symbols(source: str) -> set[str]:
    """Return top-level function and class names defined in a Python module."""
    tree = ast.parse(source)
    return {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    }


def check_virtual_patch(
    target_path: str,
    candidate_text: str,
    allowed_targets: list[str] | None = None,
    allow_shrink: bool = False,
    allow_symbol_drop: bool = False,
    max_shrink_ratio: float = 0.50,
) -> dict[str, Any]:
    """Validate an in-memory candidate file mutation before touching disk (<5 ms)."""
    t0 = time.perf_counter()
    reasons: list[str] = []
    abs_target = os.path.abspath(target_path)

    if allowed_targets is not None:
        allowed_abs = {os.path.abspath(p) for p in allowed_targets}
        if abs_target not in allowed_abs:
            reasons.append(f"SCOPE_FENCE_DENIED: {os.path.basename(abs_target)} not in ALLOWED_TARGETS")

    orig_text = ""
    orig_bytes = 0
    if os.path.isfile(abs_target):
        orig_bytes = os.stat(abs_target).st_size
        orig_text = open(abs_target, encoding="utf-8", errors="replace").read()

    cand_bytes = len(candidate_text.encode("utf-8"))
    if orig_bytes > 0 and not allow_shrink:
        drop_ratio = (orig_bytes - cand_bytes) / orig_bytes
        if drop_ratio > max_shrink_ratio:
            reasons.append(f"SHRINKAGE_BLOCKED: {orig_bytes}B->{cand_bytes}B (-{drop_ratio*100:.1f}% > {max_shrink_ratio*100:.0f}%)")

    if abs_target.endswith(".py"):
        try:
            cand_syms = top_level_symbols(candidate_text)
        except SyntaxError as exc:
            reasons.append(f"AST_SYNTAX_ERROR: line {exc.lineno}: {exc.msg}")
            cand_syms = None
        if cand_syms is not None and orig_text and not allow_symbol_drop:
            try:
                orig_syms = top_level_symbols(orig_text)
                missing = sorted(orig_syms - cand_syms)
                if missing:
                    reasons.append(f"SYMBOL_DROP_BLOCKED: missing top-level {missing}")
            except SyntaxError:
                pass

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 3)
    return {
        "allowed": len(reasons) == 0,
        "exit_code": 0 if not reasons else 2,
        "elapsed_ms": elapsed_ms,
        "orig_bytes": orig_bytes,
        "candidate_bytes": cand_bytes,
        "reasons": reasons,
    }


def set_immutable(path: str, lock: bool) -> dict[str, Any]:
    """Cross-platform OS-layer immutability lock/unlock."""
    abs_p = os.path.abspath(path)
    if not os.path.exists(abs_p):
        return {"ok": False, "reason": "file_not_found", "path": abs_p}
    sys_name = platform.system()
    try:
        if sys_name == "Darwin":
            flag = "uchg" if lock else "nouchg"
            res = subprocess.run(["chflags", flag, abs_p], capture_output=True, text=True)
            return {"ok": res.returncode == 0, "os": sys_name, "mechanism": f"chflags {flag}", "stderr": res.stderr.strip()}
        if sys_name == "Windows":
            flag = "+R" if lock else "-R"
            res = subprocess.run(["attrib", flag, abs_p], capture_output=True, text=True)
            return {"ok": res.returncode == 0, "os": sys_name, "mechanism": f"attrib {flag}", "stderr": res.stderr.strip()}
        mode = os.stat(abs_p).st_mode
        new_mode = (mode & ~0o222) if lock else (mode | stat.S_IWUSR)
        os.chmod(abs_p, new_mode)
        return {"ok": True, "os": sys_name, "mechanism": "chmod a-w" if lock else "chmod u+w"}
    except OSError as exc:
        return {"ok": False, "os": sys_name, "reason": str(exc)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Two-Plane Pre-Execution AST & OS Immutability Guard.")
    ap.add_argument("--mode", choices=("check-patch", "lock", "unlock"), required=True)
    ap.add_argument("--target", required=True, help="Target file path.")
    ap.add_argument("--candidate", default="", help="Candidate post-edit file path (for check-patch).")
    ap.add_argument("--allow", nargs="*", default=None, help="Optional ALLOWED_TARGETS whitelist.")
    ap.add_argument("--allow-shrink", action="store_true")
    ap.add_argument("--allow-symbol-drop", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    if args.mode in ("lock", "unlock"):
        res = set_immutable(args.target, lock=(args.mode == "lock"))
        print(json.dumps(res, ensure_ascii=False))
        return 0 if res.get("ok") else 2

    cand_text = open(args.candidate, encoding="utf-8").read() if args.candidate else sys.stdin.read()
    res = check_virtual_patch(args.target, cand_text, args.allow, args.allow_shrink, args.allow_symbol_drop)
    print(json.dumps(res, ensure_ascii=False) if args.json else f"[IMMUTABLE_GUARD] allowed={res['allowed']} ms={res['elapsed_ms']} reasons={res['reasons']}")
    return int(res["exit_code"])


if __name__ == "__main__":
    sys.exit(main())
