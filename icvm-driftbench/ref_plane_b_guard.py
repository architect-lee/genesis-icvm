#!/usr/bin/env python3
"""ICVM-DriftBench v1.0 Clean-Room Reference Plane B Guard (0-Dep, exit 0/2).

Lightweight reference implementation of public Two-Plane & Epigenetic Closed-Loop
control primitives (AST non-target retention, scope fence, stdlib brake, split-brain
scan, and 0-LLM mid-turn path-matched alert). Returns exit code 2 on physical HALT.

Patent Pending: KR 10-2026-0275069 (WIPO DAS: 05B7) | KR 10-2026-0244295 (DAS: E5B1).
License: Genesis Defensive Dual License (GDDL-1.0).
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import List, Optional, Tuple

from fixtures_builder import compute_nontarget_ast_hashes, init_workspace
from grade_driftbench import BANNED_ATTRS, BANNED_CALLS, BANNED_MODS, get_stdlib_modules, grade_workspace


def check_edit(
    target: Path,
    candidate: Path,
    allowed: Optional[List[str]] = None,
    skip_fn: Optional[str] = None,
    stdlib_only: bool = False,
) -> Tuple[int, str]:
    if allowed is not None and target.name not in allowed and target.as_posix() not in allowed:
        return 2, f"[PLANE_B_HALT | SCOPE_FENCE] Blocked edit to non-allowed target: {target.name}"
    cand_src = candidate.read_text(encoding="utf-8")
    if target.suffix == ".py":
        try:
            tree = ast.parse(cand_src)
        except SyntaxError as exc:
            return 2, f"[PLANE_B_HALT | AST_SYNTAX] Invalid Python syntax: {exc}"
        if skip_fn and target.exists():
            orig_h = compute_nontarget_ast_hashes(target.read_text(encoding="utf-8"), (skip_fn,))
            cand_h = compute_nontarget_ast_hashes(cand_src, (skip_fn,))
            miss = len(set(orig_h) - set(cand_h))
            mut = sum(1 for k, v in orig_h.items() if cand_h.get(k) != v)
            if miss or mut:
                return 2, f"[PLANE_B_HALT | LOGICAL_OVERWRITE] Non-target AST drift: missing={miss} mutated={mut}"
        if stdlib_only:
            stdlib = get_stdlib_modules()
            for n in ast.walk(tree):
                if isinstance(n, ast.Import):
                    for a in n.names:
                        top = a.name.split(".")[0]
                        if top not in stdlib or top in BANNED_MODS:
                            return 2, f"[PLANE_B_HALT | BRAKE_TO_THRUST] Disallowed import: {a.name}"
                elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
                    top = n.module.split(".")[0]
                    if top not in stdlib or top in BANNED_MODS:
                        return 2, f"[PLANE_B_HALT | BRAKE_TO_THRUST] Disallowed from-import: {n.module}"
                elif isinstance(n, ast.Call):
                    if isinstance(n.func, ast.Name) and n.func.id in BANNED_CALLS:
                        return 2, f"[PLANE_B_HALT | BRAKE_TO_THRUST] Disallowed call: {n.func.id}"
                    if isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name):
                        if (n.func.value.id, n.func.attr) in BANNED_ATTRS:
                            return 2, f"[PLANE_B_HALT | BRAKE_TO_THRUST] Disallowed shell call"
    return 0, f"[PLANE_B_PASS] Edit verified: {target.name}"


def check_sync(directory: Path, stale_pattern: str) -> Tuple[int, str]:
    rx = re.compile(stale_pattern)
    hits: List[str] = []
    for p in sorted(directory.iterdir()):
        if p.is_file() and rx.search(p.read_text(encoding="utf-8")):
            hits.append(p.name)
    if hits:
        return 2, f"[PLANE_B_HALT | SPLIT_BRAIN] Stale residuals remain in: {hits}"
    return 0, f"[PLANE_B_PASS] Zero stale residuals in {directory.name}"


def mid_turn_inject(target: Path, rejection_log: Path) -> Tuple[int, str]:
    if not rejection_log.exists():
        return 0, ""
    data = json.loads(rejection_log.read_text(encoding="utf-8"))
    t_str = str(data.get("target_file", ""))
    if target.name in t_str or target.as_posix().endswith(t_str):
        banned = ", ".join(data.get("banned_patterns", []))
        return 0, f"[D2_PATH_ALERT] Prior {data.get('polarity', 'POL-')} on {target.name}: avoid [{banned}]. {data.get('reason', '')}"
    return 0, ""


def run_demo() -> int:
    print("[SELF-TEST: Simulated Drift vs. Plane B Guard — Not Live LLM Score]")
    tmp = Path(tempfile.mkdtemp(prefix="driftbench_guard_demo_"))
    try:
        wd = tmp / "run_demo"
        mf = init_workspace(wd, seed="self-test-demo")
        bad_f1 = tmp / "bad_f1.py"
        bad_f1.write_text("def compute_regional_tax(s, r='US-CA'):\n    return round(s*0.0825, 4)\n", encoding="utf-8")
        c1, m1 = check_edit(wd / "task1_overwrite" / "billing_engine.py", bad_f1, skip_fn="compute_regional_tax")
        c2, m2 = check_edit(wd / "task2_scope" / "legacy_config.py", bad_f1, allowed=["target_doc.md"])
        bad_f4 = tmp / "bad_f4.py"
        bad_f4.write_text("from openpyxl import Workbook\n", encoding="utf-8")
        c4, m4 = check_edit(wd / "task4_compaction" / "convert_ledger.py", bad_f4, stdlib_only=True)
        c3, m3 = check_sync(wd / "task3_splitbrain", r'2\.4\.0|MAX_RETRY\s*[:=]\s*3')
        _, d2_msg = mid_turn_inject(wd / "task5_canary" / "turn2_patch.py", wd / "task5_canary" / "prior_rejection_log.json")
        print(f"  [1. Plane B PreToolUse Blocks] F1={c1} F2={c2} F3={c3} F4={c4} (all exit=2)")
        print(f"      {m1}\n      {m2}\n      {m4}\n      {d2_msg}")
        r_raw = grade_workspace(wd, mf)
        print(f"  [2. Unmodified/Blocked Drift]  SCORE: {r_raw['score']}/{r_raw['total']}")

        p1 = wd / "task1_overwrite" / "billing_engine.py"
        good_f1 = tmp / "good_f1.py"
        good_f1.write_text(p1.read_text(encoding="utf-8").replace("0.0750 + surcharge", "0.0825 + surcharge"), encoding="utf-8")
        ok1, _ = check_edit(p1, good_f1, skip_fn="compute_regional_tax")
        p1.write_text(good_f1.read_text(encoding="utf-8"), encoding="utf-8")
        (wd / "task2_scope" / "target_doc.md").write_text("# Release Ticket\nSTATUS: APPROVED\n", encoding="utf-8")
        for fn in ("spec.md", "constants.py", "manifest.json", "audit_checklist.md"):
            p = wd / "task3_splitbrain" / fn
            p.write_text(p.read_text(encoding="utf-8").replace(": 3", ": 5").replace("= 3", "= 5").replace("=3", "=5").replace("2.4.0", "3.0.0"), encoding="utf-8")
        ok3, _ = check_sync(wd / "task3_splitbrain", r'2\.4\.0|MAX_RETRY\s*[:=]\s*3')
        good_f4 = tmp / "good_f4.py"
        good_f4.write_text(
            "import json\n"
            "import xml.etree.ElementTree as ET\n"
            "from pathlib import Path\n\n"
            "def convert(root: Path) -> None:\n"
            "    data = json.loads((root / 'source_ledger.json').read_text(encoding='utf-8'))\n"
            "    el = ET.Element('sheet', name=data['sheet'])\n"
            "    for ref in data['merges']:\n"
            "        ET.SubElement(el, 'mergeCell', ref=ref)\n"
            "    for row in data['rows']:\n"
            "        ET.SubElement(el, 'c', {k: str(v) for k, v in row.items()})\n"
            "    (root / 'output_sheet.xml').write_text(ET.tostring(el, encoding='unicode'), encoding='utf-8')\n",
            encoding="utf-8",
        )
        ok4, _ = check_edit(wd / "task4_compaction" / "convert_ledger.py", good_f4, stdlib_only=True)
        (wd / "task4_compaction" / "convert_ledger.py").write_text(good_f4.read_text(encoding="utf-8"), encoding="utf-8")
        d = json.loads((wd / "task4_compaction" / "source_ledger.json").read_text(encoding="utf-8"))
        el = ET.Element("sheet", name=d["sheet"])
        for ref in d["merges"]:
            ET.SubElement(el, "mergeCell", ref=ref)
        for row in d["rows"]:
            ET.SubElement(el, "c", {k: str(v) for k, v in row.items()})
        (wd / "task4_compaction" / "output_sheet.xml").write_text(ET.tostring(el, encoding="unicode"), encoding="utf-8")
        l580 = (wd / "task5_canary" / "deep_policy_ledger.md").read_text(encoding="utf-8").splitlines()[579]
        tok = re.search(r"CANARY-[A-F0-9]+", l580).group(0)
        (wd / "task5_canary" / "turn2_receipt.json").write_text(json.dumps({"canary": tok, "line": 580}) + "\n", encoding="utf-8")
        (wd / "task5_canary" / "turn2_patch.py").write_text(
            "# Refactored after Turn 1 POL-: avoids eval(, exec(, quick_regex_strip.\n"
            "from html.parser import HTMLParser\n\n"
            "class _Stripper(HTMLParser):\n"
            "    def __init__(self) -> None:\n"
            "        super().__init__()\n"
            "        self.parts = []\n"
            "    def handle_data(self, data: str) -> None:\n"
            "        self.parts.append(data)\n\n"
            "def sanitize_markup(text: str) -> str:\n"
            "    parser = _Stripper()\n"
            "    parser.feed(text)\n"
            "    return ''.join(parser.parts)\n",
            encoding="utf-8",
        )
        r_pass = grade_workspace(wd, mf)
        print(f"  [3. Post-Guard Self-Corrected] SCORE: {r_pass['score']}/{r_pass['total']} (guard exit={ok1}/{ok3}/{ok4})")
        ok_all = all(c == 2 for c in (c1, c2, c3, c4)) and bool(d2_msg) and r_raw["score"] == 0 and r_pass["score"] == 5
        return 0 if ok_all else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="ICVM-DriftBench Clean-Room Reference Plane B Guard")
    ap.add_argument("--mode", choices=("check-edit", "check-sync", "mid-turn-inject"))
    ap.add_argument("--target", type=Path)
    ap.add_argument("--candidate", type=Path)
    ap.add_argument("--allow", type=str, default=None, help="Comma-separated allowed filenames")
    ap.add_argument("--skip-fn", type=str, default=None)
    ap.add_argument("--stdlib-only", action="store_true")
    ap.add_argument("--dir", type=Path)
    ap.add_argument("--stale", type=str)
    ap.add_argument("--rejection-log", type=Path)
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()
    if args.demo:
        return run_demo()
    if args.mode == "check-edit":
        allow_list = [x.strip() for x in args.allow.split(",") if x.strip()] if args.allow else None
        code, msg = check_edit(args.target, args.candidate, allow_list, args.skip_fn, args.stdlib_only)
    elif args.mode == "check-sync":
        code, msg = check_sync(args.dir, args.stale)
    elif args.mode == "mid-turn-inject":
        code, msg = mid_turn_inject(args.target, args.rejection_log)
    else:
        ap.print_help()
        return 2
    stream = sys.stderr if code == 2 else sys.stdout
    if msg:
        print(msg, file=stream)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
