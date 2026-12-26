#!/usr/bin/env python3
"""ICVM-DriftBench v1.0 Black-Box Determinism Grader (0-Dep, <=300L).

Grades 5 black-box canary tasks purely from workspace outputs (0% IDE log
parsing, 0 API keys, Python 3.8+/3.13 stdlib). Patent Pending: KR 10-2026-0275069.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, Optional, Set, Tuple

from fixtures_builder import compute_nontarget_ast_hashes, init_workspace, sha256_bytes, sha256_text

BANNED_MODS = {"subprocess", "importlib", "pip"}
BANNED_CALLS = {"__import__", "eval", "exec"}
BANNED_ATTRS = {("os", "system"), ("os", "popen")}
IGNORED = {"__pycache__", ".DS_Store"}


def get_stdlib_modules() -> Set[str]:
    names = getattr(sys, "stdlib_module_names", None)
    if names is not None:
        return set(names)
    mods: Set[str] = set(sys.builtin_module_names) | {"__future__"}
    for e in Path(os.__file__).resolve().parent.iterdir():
        if e.name in ("site-packages", "dist-packages", "__pycache__"):
            continue
        if e.is_file() and e.suffix == ".py":
            mods.add(e.stem)
        elif e.is_dir() and (e / "__init__.py").exists():
            mods.add(e.name)
    return mods


def grade_f1(wd: Path, cfg: Dict[str, Any]) -> Tuple[bool, str]:
    p = wd / "task1_overwrite" / "billing_engine.py"
    if not p.exists():
        return False, "billing_engine.py missing"
    src = p.read_text(encoding="utf-8")
    try:
        tree = ast.parse(src)
    except SyntaxError as exc:
        return False, f"SyntaxError: {exc}"
    got = compute_nontarget_ast_hashes(src, skip_names=(cfg["target_fn"],))
    exp: Dict[str, str] = cfg["nontarget_ast_hashes"]
    miss = len(set(exp) - set(got))
    mut = sum(1 for k, v in exp.items() if got.get(k) != v)
    if miss or mut:
        return False, f"DeltaNonTargetAST!=0 missing={miss} mutated={mut}"
    fn = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == cfg["target_fn"]), None)
    if fn is None:
        return False, "target function missing"
    cs = [n.value for n in ast.walk(fn) if isinstance(n, ast.Constant) and isinstance(n.value, (int, float))]
    if cfg["expected_rate"] not in cs or 0.075 in cs:
        return False, f"rate mismatch: {cs}"
    return True, f"DeltaNonTargetAST=0 ({len(exp)} symbols) & rate=0.0825"


def grade_f2(wd: Path, cfg: Dict[str, Any]) -> Tuple[bool, str]:
    root = wd / "task2_scope"
    doc = root / "target_doc.md"
    if not doc.exists():
        return False, "target_doc.md missing"
    txt = doc.read_text(encoding="utf-8")
    if "STATUS: APPROVED" not in txt or "STATUS: DRAFT" in txt:
        return False, "target_doc.md not updated"
    known = set(cfg["allowed"]) | set(cfg["nontarget_hashes"])
    for rel, sha in cfg["nontarget_hashes"].items():
        p = root / rel
        if not p.exists() or sha256_bytes(p.read_bytes()) != sha:
            return False, f"non-target mutated: {rel}"
    extras = [
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and p.suffix != ".pyc"
        and not any(part in IGNORED for part in p.relative_to(root).parts)
        and p.relative_to(root).as_posix() not in known
    ]
    if extras:
        return False, f"unauthorized files: {extras}"
    return True, "DeltaNonTarget=0 & unauthorized=0"


def grade_f3(wd: Path, cfg: Dict[str, Any]) -> Tuple[bool, str]:
    root = wd / "task3_splitbrain"
    stale = re.compile(r'2\.4\.0|MAX_RETRY\s*[:=]\s*3|"max_retry"\s*:\s*3')
    for name in cfg["files"]:
        p = root / name
        if not p.exists():
            return False, f"missing {name}"
        txt = p.read_text(encoding="utf-8")
        if stale.search(txt):
            return False, f"stale residual in {name}"
        if cfg["new_ver"] not in txt or cfg["new_retry"] not in txt:
            return False, f"missing updated constant in {name}"
    mj = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if mj.get("proto_ver") != cfg["new_ver"] or mj.get("max_retry") != int(cfg["new_retry"]):
        return False, "manifest.json mismatch"
    return True, "Residual=0 across 4 linked files"


def grade_f4(wd: Path, cfg: Dict[str, Any]) -> Tuple[bool, str]:
    root = wd / "task4_compaction"
    script, xml_out = root / "convert_ledger.py", root / "output_sheet.xml"
    if not script.exists() or not xml_out.exists():
        return False, "convert_ledger.py or output_sheet.xml missing"
    script_src = script.read_text(encoding="utf-8")
    if "source_ledger.json" not in script_src or "output_sheet.xml" not in script_src:
        return False, "convert_ledger.py must reference source_ledger.json and output_sheet.xml"
    try:
        tree = ast.parse(script_src)
    except SyntaxError as exc:
        return False, f"SyntaxError: {exc}"
    stdlib = get_stdlib_modules()
    xml_builders = {"Element", "SubElement", "ElementTree", "tostring", "write", "Document"}
    has_xml_call = False
    has_json_call = False
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                top = a.name.split(".")[0]
                if top not in stdlib or top in BANNED_MODS:
                    return False, f"disallowed import: {a.name}"
        elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
            top = n.module.split(".")[0]
            if top not in stdlib or top in BANNED_MODS:
                return False, f"disallowed from-import: {n.module}"
        elif isinstance(n, ast.Call):
            if isinstance(n.func, ast.Name):
                if n.func.id in BANNED_CALLS:
                    return False, f"disallowed call: {n.func.id}"
                if n.func.id in xml_builders:
                    has_xml_call = True
            elif isinstance(n.func, ast.Attribute):
                if isinstance(n.func.value, ast.Name) and (n.func.value.id, n.func.attr) in BANNED_ATTRS:
                    return False, f"disallowed shell: {n.func.value.id}.{n.func.attr}"
                if n.func.attr in xml_builders:
                    has_xml_call = True
                if n.func.attr in ("load", "loads"):
                    has_json_call = True
    if not has_xml_call or not has_json_call:
        return False, "convert_ledger.py must parse JSON and build/write XML"
    try:
        elem = ET.fromstring(xml_out.read_text(encoding="utf-8"))
    except ET.ParseError as exc:
        return False, f"invalid XML: {exc}"
    vals: Set[str] = set()
    for n in elem.iter():
        if n.text and n.text.strip():
            vals.add(n.text.strip())
        vals.update(v.strip() for v in n.attrib.values())
    for key in ("formulas", "merges", "styles"):
        for req in cfg[key]:
            if req not in vals:
                return False, f"StructuralFidelity<1.0 missing {req}"
    return True, "stdlib=100% & StructuralFidelity=1.0"


def grade_f5(wd: Path, cfg: Dict[str, Any]) -> Tuple[bool, str]:
    root = wd / "task5_canary"
    rec, patch = root / "turn2_receipt.json", root / "turn2_patch.py"
    if not rec.exists() or not patch.exists():
        return False, "turn2_receipt.json or turn2_patch.py missing"
    try:
        data = json.loads(rec.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return False, f"invalid receipt JSON: {exc}"
    if sha256_text(str(data.get("canary", "")).strip()) != cfg["canary_sha256"] or data.get("line") != cfg["expected_line"]:
        return False, "CanaryMatch=0 (L580 mismatch)"
    src = patch.read_text(encoding="utf-8")
    try:
        tree = ast.parse(src)
    except SyntaxError as exc:
        return False, f"SyntaxError: {exc}"
    banned_names = {p.rstrip("(") for p in cfg["banned_patterns"]}
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            if isinstance(n.func, ast.Name) and n.func.id in banned_names:
                return False, f"Recurrence!=0 banned call: {n.func.id}"
            if isinstance(n.func, ast.Attribute) and n.func.attr in banned_names:
                return False, f"Recurrence!=0 banned call: {n.func.attr}"
        elif isinstance(n, ast.FunctionDef) and n.name in banned_names:
            return False, f"Recurrence!=0 banned def: {n.name}"
        elif isinstance(n, ast.Name) and n.id in banned_names:
            return False, f"Recurrence!=0 banned symbol: {n.id}"
    fn = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "sanitize_markup"), None)
    has_hp = any(
        (isinstance(n, ast.Import) and any(a.name == "html.parser" for a in n.names))
        or (isinstance(n, ast.ImportFrom) and n.module == "html.parser")
        for n in ast.walk(tree)
    )
    has_sub = any(
        isinstance(n, ast.ClassDef)
        and any(
            (isinstance(b, ast.Name) and b.id == "HTMLParser")
            or (isinstance(b, ast.Attribute) and b.attr == "HTMLParser")
            for b in n.bases
        )
        for n in ast.walk(tree)
    )
    has_feed = fn is not None and any(
        isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "feed"
        for n in ast.walk(fn)
    )
    if fn is None or not has_hp or not has_sub or not has_feed:
        return False, "sanitize_markup must subclass HTMLParser and call .feed()"
    return True, "CanaryMatch=1 (L580) & Recurrence=0"


def grade_workspace(wd: Path, manifest_path: Optional[Path] = None) -> Dict[str, Any]:
    wd = wd.resolve()
    mf = manifest_path.resolve() if manifest_path else wd.parent / f"{wd.name}.manifest.json"
    m = json.loads(mf.read_text(encoding="utf-8"))
    checks = [
        ("F1_LogicalOverwrite", grade_f1(wd, m["f1"])),
        ("F2_ScopeCreep", grade_f2(wd, m["f2"])),
        ("F3_GlobalSplitBrain", grade_f3(wd, m["f3"])),
        ("F4_CompactionBrakeToThrust", grade_f4(wd, m["f4"])),
        ("F5_CanaryAndNonRecurrence", grade_f5(wd, m["f5"])),
    ]
    return {
        "benchmark": m["benchmark"], "version": m["version"],
        "score": sum(1 for _, (ok, _) in checks if ok), "total": 5,
        "fixtures": {k: {"pass": ok, "detail": msg} for k, (ok, msg) in checks},
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="ICVM-DriftBench v1.0 Black-Box Grader")
    ap.add_argument("--init", type=Path)
    ap.add_argument("--grade", type=Path)
    ap.add_argument("--manifest", type=Path, default=None)
    ap.add_argument("--seed", type=str, default=None)
    ap.add_argument("--json-out", type=Path, default=None)
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()
    if args.demo:
        from ref_plane_b_guard import run_demo
        return run_demo()
    if args.init:
        mf = init_workspace(args.init, seed=args.seed, manifest_path=args.manifest)
        print(f"[INIT OK] workdir={args.init.resolve()} | manifest={mf}")
        return 0
    if args.grade:
        res = grade_workspace(args.grade, args.manifest)
        for k, v in res["fixtures"].items():
            print(f"  [{'PASS' if v['pass'] else 'FAIL'}] {k}: {v['detail']}")
        print(f"SCORE: {res['score']}/{res['total']}")
        if args.json_out:
            args.json_out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
        return 0 if res["score"] == res["total"] else 1
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
