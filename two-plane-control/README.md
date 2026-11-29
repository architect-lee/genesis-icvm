# A Closed Self-Verifying Two-Plane Control Plane for Long-Horizon LLM Agents

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24642109.svg)](https://doi.org/10.5281/zenodo.24642109)
[![Concept DOI](https://img.shields.io/badge/Zenodo%20Concept%20DOI-10.5281%2Fzenodo.24642108-blue)](https://doi.org/10.5281/zenodo.24642108)
[![Patent Pending](https://img.shields.io/badge/KIPO%20Patent%20Pending-10--2026--0244295%20(DAS%3A%20E5B1)-darkgreen)](https://doi.org/10.5281/zenodo.24642109)
[![Python](https://img.shields.io/badge/Python-3.9%2B%20stdlib%20only-3776AB)](./run_demo.py)

Zero-dependency Python standard-library reference kit accompanying the preprint **"A Closed Self-Verifying Two-Plane Control Plane for Long-Horizon LLM Agents: Zero-Tool-Call Persistence, Sawtooth Recovery, and Pre-Execution AST Guarding"** (Dong-wook Lee / Architect Lee, Nov 29, 2026).

> **Clean-Room Air-Gap Notice**: Every script in this directory is freshly authored using only the Python standard library. No proprietary operational ledgers, private session archives, or host-specific paths are included.

---

## 10-Second Verification (Zero Dependencies)

```bash
git clone https://github.com/architect-lee/genesis-icvm.git
cd genesis-icvm/two-plane-control
python3 run_demo.py
```

Expected output (verified `< 15 ms` on Python 3.9+):

```text
=== TWO-PLANE CONTROL PLANE CLEAN-ROOM E2E VERIFICATION ===
  [PASS] 1. Zero-Tool-Call Stop Scribe (10 turns + idempotency + Ch1..Ch3) (lines=142)
  [PASS] 2. 4-Color CTX HUD & Compaction Cliff (254.9k->26.3k) (delta=-228600)
  [PASS] 3. Sawtooth Two-Tier Recovery (8-turn spine + 2 verbatim) (<1 ms)
  [PASS] 4. Pre-Exec AST Syntax & Symbol Guard (0B disk write on reject) (<1 ms)
  [PASS] 5. Scope Fencing & >50% Shrinkage Guard (exit=2/2)
  [PASS] 6. Cross-Platform OS Immutability Lock/Unlock (chflags uchg / chmod a-w / attrib +R)
SUMMARY: 6/6 PASS | Zero external dependencies.
```

---

## Architecture Overview: Plane A vs. Plane B

Long-horizon LLM agents degrade due to **compaction amnesia**, **post-hoc disk corruption**, and **silent control-plane disconnection**. This kit demonstrates decoupling stateless probabilistic inference (**Plane A**) from deterministic host-OS event hooks (**Plane B**):

```text
Plane A (LLM Inference)  :  [D1 Cached Policy] + [1,784 B D2 Frame] + [1-Line Metadata Trailer]
                                     ^                     |                       |
                                     | PreInvocation       v PreToolUse            v Stop Hook
Plane B (Host OS Hooks)  :  [CTX HUD & Sawtooth]    [<5 ms AST + Fence]    [0-Tool-Call Scribe]
                                     |                     |                       |
                                     +---------------------+-----------------------+
                                                           v
                                     Closure Gate: 4-Root AST Static Netlist DRC
```

---

## Clean-Room Utilities Included

| File | Plane B Hook | Core Capability |
|:---|:---|:---|
| [`genesis_shadow_scribe.py`](./genesis_shadow_scribe.py) | `Stop` / `PreInvocation` | **3-Link Zero-Tool-Call Scribe**: reverse-tails up to 512 KiB of JSONL (Claude Code & generic schemas), appends verbatim Markdown logs, upserts `[ChN]` index entries, and executes sub-ms Sawtooth 2-tier recovery (`turns 1..N-2` spine + last 2 verbatim turns). |
| [`genesis_ctx_hud.py`](./genesis_ctx_hud.py) | `PreInvocation` | **4-Color Telemetry & Cliff Detector**: tracks live `CTX` (`480k` default, configurable via `--limit`) and log `DENSITY` (`300/400/500L`), raising `COMPACTION_CLIFF` on drops `<= -40k` tokens or explicit compaction checkpoints. |
| [`genesis_immutable_guard.py`](./genesis_immutable_guard.py) | `PreToolUse` | **Pre-Execution Virtual-Patch & OS Guard**: runs in-memory `ast.parse`, top-level `def/class` retention, `ALLOWED_TARGETS` scope fencing, `>50%` shrinkage blocking (`exit 0/2`, zero disk writes on reject), and cross-platform OS immutability (`chflags uchg`, `chmod a-w`, `attrib +R`). |
| [`hooks_quickstart.json`](./hooks_quickstart.json) | All Hooks | Copy-pasteable hook configuration template for Claude Code, Antigravity, and generic OS hook runners. |
| [`run_demo.py`](./run_demo.py) | E2E Suite | Self-contained 6-test verification harness running inside an isolated temporary directory. |
| [`SPEC.md`](./SPEC.md) | Wire Spec | Normative interface specification for the Two-Plane Hook Bus, D1/D2 contract, and 4-Root AST DRC. |

---

## Quick CLI Examples

```bash
# 1. Print the 2-line Link 1 agent emission rule (paste into CLAUDE.md / AGENTS.md)
python3 genesis_shadow_scribe.py --mode rule

# 2. Out-of-band Stop-hook transcript compilation (zero agent tool calls)
python3 genesis_shadow_scribe.py --mode stop --jsonl transcript.jsonl --log session_log.md --index session_index.md

# 3. Sub-millisecond Sawtooth compaction recovery payload
python3 genesis_shadow_scribe.py --mode recover --log session_log.md --tail-turns 2

# 4. PreInvocation 4-color CTX/DENSITY HUD & compaction cliff check
python3 genesis_ctx_hud.py --jsonl transcript.jsonl --log session_log.md --limit 480000

# 5. PreToolUse <5 ms in-memory AST + symbol retention + scope fence check (exit 0 or 2)
python3 genesis_immutable_guard.py --mode check-patch --target app.py --candidate app_candidate.py --allow app.py
```

---

## Preprint, Patent Notice & Licensing

- **Zenodo Preprint (v1.0.0 PDF + LaTeX Source)**: [doi:10.5281/zenodo.24642109](https://doi.org/10.5281/zenodo.24642109) (Concept DOI: [10.5281/zenodo.24642108](https://doi.org/10.5281/zenodo.24642108)).
- **Patent Pending**: Republic of Korea Patent Application No. **`10-2026-0244295`** (Filed Nov 29, 2026; WIPO DAS: `E5B1`). Related prior filings: KR `10-2026-0179765` (DAS: `4FB1`) and KR `10-2026-0195821` (DAS: `497C`).
- **Data Availability**: Production telemetry summaries reported in the preprint derive from 10 months of continuous operational logs (1,100 indexed sessions, 10,335 indexed atomic assets as of Nov 29, 2026); host infrastructure providers may independently cross-verify longitudinal execution consistency against internal runtime telemetry.
- **License**: Dual-licensed under [`../LICENSE`](../LICENSE) — free for non-commercial research, academic verification, and individual evaluation under Apache-2.0 terms; commercial deployment or derivative SaaS integration requires a separate written license from the patent holder. All patent rights are strictly reserved.
