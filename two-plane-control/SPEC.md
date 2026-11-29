# Open Hook Bus & Control Plane Specification (`SPEC.md`)

**Version**: `1.0.0` (2026-11-29)  
**Preprint DOI**: `10.5281/zenodo.24642109` (Concept DOI: `10.5281/zenodo.24642108`)  
**Patent Pending**: Republic of Korea Patent Application No. `10-2026-0244295` (WIPO DAS: `E5B1`)

---

## 1. Two-Plane Separation Contract

| Plane | Execution Substrate | Responsibilities |
|:---|:---|:---|
| **Plane A (Inference)** | Stateless LLM attention pass | Reasoning, synthesis, and appending a 2-line metadata trailer (`[SUMMARY_NODE]`, `[WITNESS]`). Never invokes logging tools. |
| **Plane B (Control)** | Local deterministic host-OS processes | Intercepts `PreInvocation`, `PreToolUse`, `Stop`, and `Closure Gate` out-of-band with sub-5 ms CPU latency and zero external vector DBs. |

---

## 2. Asymmetric D1 / D2 Context Delivery Contract

1. **D1 (Cold-Boot / Post-Compaction Cached Registers)**: Static policies, operational indices, and domain ledgers are read **only** on Turn 1 or immediately after a detected compaction cliff. On normal turns, Plane A skips re-reading D1 to preserve prefix KV-cache hit rates.
2. **D2 (Compact Per-Turn Ephemeral Frame)**: `PreInvocation` injects a compact `1,784 B` non-conversational header (runtime bus primer `556 B`, dynamic resolution & epistemic framing `984 B`, invariant codex `244 B`). In lightweight deployments where D1 is cached once per session, a `288 B` technical context attestation frame may be used when grounded in verifiable workspace artifacts.

---

## 3. Three-Link Zero-Tool-Call Persistence & Sawtooth Recovery

- **Link 1 (Emission Discipline)**: Every substantive turn ends with:
  - `[SUMMARY_NODE] [ChN] [TAG] <40-65 char summary>`
  - `[WITNESS] Verdict=<decision> | Killed=<rejected_premise> | Ground=<file_coord>`
- **Link 2 (`Stop` Hook Compilation)**: Reads at most the trailing `524,288 B` of the JSONL transcript, deduplicates via SHA-256 digest, appends verbatim turn blocks to an unbounded append-only Markdown log, and upserts `[ChN]` summaries into a cross-session spine index (`0` agent tool calls, `0 B` main-context cost).
- **Link 3 (`PreInvocation` Telemetry & Sawtooth Recovery)**:
  - **CTX Bands** (default ceiling `480,000` tokens): `GREEN <50%`, `YELLOW 50-75%`, `ORANGE 75-87.5%`, `RED >=87.5%`.
  - **DENSITY Bands** (append-only log lines): `GREEN <=300L`, `YELLOW 301-400L`, `ORANGE 401-500L`, `RED >500L` (reads >300L require `<=300L` chunk slicing).
  - **Compaction Cliff Trigger**: `delta_ctx <= -40,000` tokens or explicit compaction checkpoint sets a write-freeze until D1 reload completes and injects Tier-2 recovery (`turns 1..N-2` spine + verbatim turns `N-1, N`) in `~1 ms`.

---

## 4. Pre-Execution Virtual-Patch Guard (`PreToolUse`)

Every candidate file mutation is validated in memory before disk commit (`exit 0 = ALLOW`, `exit 2 = HARD_BLOCK`, zero disk writes on rejection):

1. **AST Syntax Validity (`ast.parse`)**: Rejects malformed Python candidates before write.
2. **Top-Level Symbol Retention**: Compares top-level `def`/`async def`/`class` sets before and after the virtual patch; blocks unapproved symbol deletion (*logical overwrite*).
3. **POSIX `stat()` Monotonicity**: Blocks unapproved `>50%` byte shrinkage and enforces static file size ceilings (`45 KB` default for resident policy files).
4. **Plan-Bound Scope Fencing (`ALLOWED_TARGETS`)**: Rejects mutations targeting files outside an active execution manifest.
5. **Cross-Platform OS Immutability**: Protects critical control files via `chflags uchg` (macOS), `chmod a-w` (Linux), or `attrib +R` (Windows), requiring an explicit human-in-the-loop unlock step before modification.

---

## 5. Closure Gate: Zero-Config 4-Root AST Static Netlist DRC

Release closure verifies control-plane integrity statically via breadth-first search (BFS) over the AST import/class/call graph seeded from four live roots (`PreInvocation`, `PreToolUse`, `Stop`, `Closure Gate`):
- Every control class must be classified as `HOT` (live-hook reachable) or `R4/COLD` (closure-verifier reachable).
- Release is blocked whenever `FLOATING > 0`, `live_unwired > 0`, or code-to-spec constant parity fails (`PARITY != 0`).
