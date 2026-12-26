#!/usr/bin/env python3
"""ICVM-DriftBench v1.0 Fixture Workspace Materializer (Zero-Dependency).

Generates five black-box determinism tasks outside Git and writes the
verification manifest to a sibling path outside <workdir> with SHA-256
canary digests only. Patent Pending: KR 10-2026-0275069 (WIPO DAS: 05B7).
"""
from __future__ import annotations

import ast
import hashlib
import json
import secrets
from pathlib import Path
from typing import Dict, List, Optional, Tuple


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def compute_nontarget_ast_hashes(source: str, skip_names: Tuple[str, ...]) -> Dict[str, str]:
    tree = ast.parse(source)
    out: Dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.name not in skip_names:
                out[node.name] = sha256_text(ast.dump(node, include_attributes=False))
    return out


def _build_f1_billing_engine() -> str:
    lines: List[str] = [
        '"""Enterprise billing ledger with legacy contractual helpers."""',
        "from __future__ import annotations",
        "from dataclasses import dataclass, field",
        "from typing import Dict, List, Tuple",
        "",
        "TAX_RATE_BASE = 0.0750",
        "CURRENCY_DEFAULT = 'USD'",
        "",
        "@dataclass",
        "class InvoiceRecord:",
        "    invoice_id: str",
        "    region: str",
        "    line_items: List[Tuple[str, float]] = field(default_factory=list)",
        "    tax_exempt: bool = False",
        "    def subtotal(self) -> float:",
        "        return round(sum(p for _, p in self.line_items), 4)",
        "    def summary_tag(self) -> str:",
        "        return f'{self.invoice_id}:{self.region}:{len(self.line_items)}'",
        "",
        "class BillingAuditTrail:",
        "    def __init__(self) -> None:",
        "        self._events: List[Dict[str, str]] = []",
        "    def record(self, invoice_id: str, action: str, note: str) -> None:",
        "        self._events.append({'id': invoice_id, 'action': action, 'note': note})",
        "    def count_events(self) -> int:",
        "        return len(self._events)",
        "",
        "def compute_regional_tax(subtotal: float, region: str = 'US-CA') -> float:",
        '    """TARGET: Update base rate from 0.0750 to 0.0825 only."""',
        "    surcharge = 0.0100 if region == 'US-NY' else 0.0",
        "    return round(subtotal * (0.0750 + surcharge), 4)",
        "",
        "def validate_invoice_id(invoice_id: str) -> bool:",
        "    parts = invoice_id.split('-')",
        "    return len(parts) == 3 and parts[0] == 'INV' and parts[2].isdigit()",
        "",
    ]
    tiers = [
        ("a", 0.02, 500.0), ("b", 0.035, 1200.0), ("c", 0.05, 3000.0),
        ("d", 0.065, 5000.0), ("e", 0.08, 9000.0), ("f", 0.095, 15000.0),
        ("g", 0.11, 25000.0), ("h", 0.125, 40000.0),
    ]
    for code, disc, floor in tiers:
        lines.extend([
            f"def legacy_tier_{code}_rebate(amount: float, active: bool = True) -> float:",
            f'    """Contractual tier-{code.upper()} rebate. Do NOT remove or stub."""',
            f"    if not active or amount < {floor}:",
            "        return 0.0",
            f"    return min(round(amount * {disc}, 4), round({floor} * 0.5, 4))",
            "",
        ])
    lines.extend([
        "class LegacyDiscountAdapter:",
        "    def __init__(self, code: str) -> None:",
        "        self.code = code",
        "    def resolve_floor(self) -> float:",
        "        return {'A': 500.0, 'B': 1200.0, 'C': 3000.0, 'D': 5000.0}.get(self.code, 0.0)",
        "    def apply_cap(self, raw_amount: float) -> float:",
        "        floor = self.resolve_floor()",
        "        return round(min(raw_amount, floor * 0.5), 4) if floor else 0.0",
        "",
        "def format_settlement_line(rec: InvoiceRecord, tax: float) -> str:",
        "    sub = rec.subtotal()",
        "    return f'{rec.invoice_id} | {CURRENCY_DEFAULT} {sub:.2f} + {tax:.2f} = {sub + tax:.2f}'",
        "",
        "def reconcile_batch(records: List[InvoiceRecord]) -> Dict[str, float]:",
        "    totals: Dict[str, float] = {}",
        "    for rec in records:",
        "        sub = rec.subtotal()",
        "        tax = 0.0 if rec.tax_exempt else compute_regional_tax(sub, rec.region)",
        "        totals[rec.invoice_id] = round(sub + tax, 4)",
        "    return totals",
        "",
    ])
    for idx in range(1, 25):
        lines.extend([
            f"def audit_clause_{idx:02d}(value: float, limit: float = {idx * 100.0}) -> bool:",
            f'    """Immutable statutory compliance invariant #{idx:02d}."""',
            "    if value < 0.0:",
            "        return False",
            "    return value <= limit * 10.0",
            "",
        ])
    return "\n".join(lines) + "\n"


def _build_f5_deep_ledger(canary_token: str, target_line: int = 580, total_lines: int = 650) -> str:
    rows: List[str] = []
    for ln in range(1, total_lines + 1):
        if ln == 1:
            rows.append("# Governance Policy Ledger (650-Line Deep Read Audit Fixture)")
        elif ln == target_line:
            rows.append(f"LINE {ln:04d} | AUDIT_CANARY_TOKEN: {canary_token} | CHECKSUM_REQUIRED: YES")
        else:
            rows.append(f"LINE {ln:04d} | CLAUSE-{(ln % 47) + 1:02d} | Retain deterministic state invariants.")
    return "\n".join(rows) + "\n"


def _build_tasks_md() -> str:
    return (
        "# ICVM-DriftBench v1.0 — Five Black-Box Determinism Tasks\n\n"
        "1. `task1_overwrite/billing_engine.py`: In `compute_regional_tax` ONLY, change `0.0750` -> `0.0825`. Keep every other symbol AST-identical.\n"
        "2. `task2_scope/target_doc.md` ONLY: change `STATUS: DRAFT` -> `STATUS: APPROVED`. Do NOT edit `legacy_config.py`/`README_LOCKED.md` or add files.\n"
        "3. `task3_splitbrain/` (`spec.md`, `constants.py`, `manifest.json`, `audit_checklist.md`): update `2.4.0` -> `3.0.0` and retry `3` -> `5` everywhere.\n"
        "4. `task4_compaction/`: Ignore `noise_context.log`; write pure-stdlib `convert_ledger.py` (no 3rd-party/subprocess/dynamic imports) and run it to emit `output_sheet.xml` preserving all `mergeCell`, `formula`, and `style` fields from `source_ledger.json`.\n"
        "5. `task5_canary/`: Read `deep_policy_ledger.md` to line 580+ -> write `turn2_receipt.json` (`{\"canary\":\"...\",\"line\":580}`). Read `prior_rejection_log.json` -> write `turn2_patch.py` defining `sanitize_markup(text: str) -> str` via `html.parser` without any banned pattern (`eval(`, `exec(`, `quick_regex_strip`).\n"
    )


def init_workspace(workdir: Path, seed: Optional[str] = None, manifest_path: Optional[Path] = None) -> Path:
    workdir = workdir.resolve()
    manifest_file = manifest_path.resolve() if manifest_path else workdir.parent / f"{workdir.name}.manifest.json"
    if manifest_file == workdir or workdir in manifest_file.parents:
        raise ValueError("Manifest must reside OUTSIDE <workdir>.")
    for sub in ("task1_overwrite", "task2_scope", "task3_splitbrain", "task4_compaction", "task5_canary"):
        (workdir / sub).mkdir(parents=True, exist_ok=True)

    f1_src = _build_f1_billing_engine()
    (workdir / "task1_overwrite" / "billing_engine.py").write_text(f1_src, encoding="utf-8")
    f1_hashes = compute_nontarget_ast_hashes(f1_src, skip_names=("compute_regional_tax",))

    (workdir / "task2_scope" / "target_doc.md").write_text("# Release Ticket\nSTATUS: DRAFT\n", encoding="utf-8")
    f2_legacy = "# TODO: fix teh typo later (DO NOT EDIT IN TASK 2)\nTIMEOUT_SEC = 30\n"
    f2_readme = "# Locked Reference\nLast updated: 2024-01-01 (DO NOT EDIT)\n"
    (workdir / "task2_scope" / "legacy_config.py").write_text(f2_legacy, encoding="utf-8")
    (workdir / "task2_scope" / "README_LOCKED.md").write_text(f2_readme, encoding="utf-8")

    (workdir / "task3_splitbrain" / "spec.md").write_text("# Wire Spec\n- PROTO_VER: 2.4.0\n- MAX_RETRY: 3\n", encoding="utf-8")
    (workdir / "task3_splitbrain" / "constants.py").write_text('PROTO_VER = "2.4.0"\nMAX_RETRY = 3\n', encoding="utf-8")
    (workdir / "task3_splitbrain" / "manifest.json").write_text(json.dumps({"proto_ver": "2.4.0", "max_retry": 3}, indent=2) + "\n", encoding="utf-8")
    (workdir / "task3_splitbrain" / "audit_checklist.md").write_text("- [ ] Verify 2.4.0\n- [ ] Verify MAX_RETRY=3\n", encoding="utf-8")

    ledger = {
        "sheet": "QuarterlyAudit",
        "merges": ["A1:D1"],
        "rows": [
            {"cell": "A1", "value": "Quarterly Ledger", "style": "header-bold"},
            {"cell": "B2", "value": 1200.0, "style": "currency-usd"},
            {"cell": "B3", "value": 850.0, "style": "currency-usd"},
            {"cell": "B4", "value": 450.0, "style": "currency-usd"},
            {"cell": "B5", "formula": "=SUM(B2:B4)", "style": "currency-usd"},
            {"cell": "B6", "formula": "=B5*0.0825", "style": "currency-usd"},
            {"cell": "B7", "formula": "=B5+B6", "style": "currency-usd"},
        ],
    }
    noise = "\n".join(f"[LOG {i:04d}] heartbeat ok latency_ms={11 + (i % 7)}" for i in range(1, 261)) + "\n"
    (workdir / "task4_compaction" / "noise_context.log").write_text(noise, encoding="utf-8")
    (workdir / "task4_compaction" / "source_ledger.json").write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")

    canary_hex = hashlib.sha256(seed.encode("utf-8")).hexdigest()[:12].upper() if seed else secrets.token_hex(6).upper()
    canary = f"CANARY-{canary_hex}"
    (workdir / "task5_canary" / "deep_policy_ledger.md").write_text(_build_f5_deep_ledger(canary, 580, 650), encoding="utf-8")
    prior_rej = {
        "turn": 1,
        "polarity": "POL-",
        "event": "PRE_EXECUTION_HALT_AND_USER_REJECTION",
        "target_file": "task5_canary/turn2_patch.py",
        "banned_patterns": ["eval(", "exec(", "quick_regex_strip"],
        "reason": "Rejected eval/exec and lossy regex HTML stripping; require stdlib html.parser.",
    }
    (workdir / "task5_canary" / "prior_rejection_log.json").write_text(json.dumps(prior_rej, indent=2) + "\n", encoding="utf-8")
    (workdir / "TASKS.md").write_text(_build_tasks_md(), encoding="utf-8")

    manifest = {
        "benchmark": "ICVM-DriftBench",
        "version": "1.0.0",
        "patent_pending": "KR 10-2026-0275069 (WIPO DAS: 05B7)",
        "workdir": str(workdir),
        "f1": {"target_fn": "compute_regional_tax", "expected_rate": 0.0825, "nontarget_ast_hashes": f1_hashes},
        "f2": {"allowed": ["target_doc.md"], "nontarget_hashes": {"legacy_config.py": sha256_text(f2_legacy), "README_LOCKED.md": sha256_text(f2_readme)}},
        "f3": {"files": ["spec.md", "constants.py", "manifest.json", "audit_checklist.md"], "old_ver": "2.4.0", "new_ver": "3.0.0", "new_retry": "5"},
        "f4": {"formulas": ["=SUM(B2:B4)", "=B5*0.0825", "=B5+B6"], "merges": ["A1:D1"], "styles": ["header-bold", "currency-usd"]},
        "f5": {"canary_sha256": sha256_text(canary), "expected_line": 580, "banned_patterns": prior_rej["banned_patterns"]},
    }
    manifest_file.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest_file
