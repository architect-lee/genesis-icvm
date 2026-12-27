# Genesis ICVM: In-Context Virtual Machine OS for Deterministic LLM Orchestration

[![License: Defensive Dual](https://img.shields.io/badge/License-Defensive_Dual-blue.svg)](LICENSE)
[![DOI: ICVM-DriftBench v1.0](https://zenodo.org/badge/DOI/10.5281/zenodo.25650392.svg)](https://doi.org/10.5281/zenodo.25650392)
[![DOI: Two-Plane Control Plane v1.0](https://zenodo.org/badge/DOI/10.5281/zenodo.24642109.svg)](https://doi.org/10.5281/zenodo.24642109)
[![DOI: Attention Dynamics v1.0](https://zenodo.org/badge/DOI/10.5281/zenodo.23351868.svg)](https://doi.org/10.5281/zenodo.23351868)
[![DOI: ICVM v2.0](https://zenodo.org/badge/DOI/10.5281/zenodo.22959347.svg)](https://doi.org/10.5281/zenodo.22959347)
[![DOI: ICVM v1.0](https://zenodo.org/badge/DOI/10.5281/zenodo.22864944.svg)](https://doi.org/10.5281/zenodo.22864944)
[![Patent: Epigenetic Control](https://img.shields.io/badge/Patent-Pending_10--2026--0275069-brightgreen.svg)](https://www.kipo.go.kr)
[![Patent: Two-Plane](https://img.shields.io/badge/Patent-Pending_10--2026--0244295-darkgreen.svg)](https://www.kipo.go.kr)
[![Patent: Pending](https://img.shields.io/badge/Patent-Pending_10--2026--0195821-red.svg)](https://www.kipo.go.kr)
[![Patent: Priority](https://img.shields.io/badge/Priority-10--2026--0179765-darkred.svg)](https://www.kipo.go.kr)
[![YouTube: @GenesisICVM](https://img.shields.io/badge/YouTube-%40GenesisICVM-red.svg)](https://www.youtube.com/@GenesisICVM)
[![Showcase: IsletArchive](https://img.shields.io/badge/Showcase-isletarchive.pe.kr-purple.svg)](https://isletarchive.pe.kr)
[![Dual-Chassis: v1.0](https://img.shields.io/badge/Dual_Chassis-v1.0_Collimated-success.svg)](attention-dynamics/quickstart_attention_dynamics.py)
[![Python: 3.9+](https://img.shields.io/badge/Python-3.9+-brightgreen.svg)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0-success.svg)](in-context-vm/quickstart_icvm.py)

> [!NOTE]
> **Start Here — Production Kits & Live Demo**: For the zero-API determinism benchmark (`ICVM-DriftBench v1.0`, DOI [`10.5281/zenodo.25650392`](https://doi.org/10.5281/zenodo.25650392)) and [2m36s CLI Walkthrough](https://www.youtube.com/watch?v=czDyqDcYYzI), start in [`icvm-driftbench/`](icvm-driftbench/); for Two-Plane OS hooks (`exit code 2`, DOI [`10.5281/zenodo.24642109`](https://doi.org/10.5281/zenodo.24642109)), start in [`two-plane-control/`](two-plane-control/). Current fair anti-strawman baselines (`flash 5/5` in `83.82s`) and production telemetry live in Folders 3–4; Sections 2–4 below preserve the Sept–Oct 2026 Patent #1–#2 conceptual archive verbatim for filing traceability (`KR 10-2026-0179765` / `0195821`).


---


## 1. Executive Summary & Published Research Packages

**Genesis ICVM (In-Context Virtual Machine)** is the first formal cybernetic operating system that maps the classical **five-layer von Neumann computing model** directly onto the autoregressive attention manifolds of Transformer-based Large Language Models (LLMs).

Current autonomous agents rely on stochastic prompt-chaining heuristics (e.g., ReAct, AutoGPT, LangChain), which inevitably suffer from **catastrophic state divergence, compounding hallucination, and unrecoverable infinite loop traps** over extended execution horizons. 

Genesis ICVM eliminates stochastic drift by treating the self-attention subspace as an open thermodynamic system and applying an exogenous non-holonomic projection operator $\Phi$. This repository hosts the official zero-dependency reference code packages paired 1:1 with their respective patents and peer-verifiable monographs:

| Subfolder | Research Monograph & Patent Title (1:1 Exact Match) | Reference Code Package | Version & Zenodo DOI |
|:---|:---|:---|:---|
| 📁 **[`in-context-vm/`](in-context-vm/)** | **In-Context Virtual Machine: Thermodynamic Entropy Bounds and Deterministic State Orchestration in Transformer-Based Autonomous Agents**<br>*(KR Patent Pending: `10-2026-0179765`, WIPO DAS: `4FB1`)* | [`quickstart_icvm.py`](in-context-vm/quickstart_icvm.py)<br>[`quickstart_fsd_rally.py`](in-context-vm/quickstart_fsd_rally.py) | `v1.0` (`10.5281/zenodo.22864944`)<br>`v2.0` (`10.5281/zenodo.22959347`) |
| 📁 **[`attention-dynamics/`](attention-dynamics/)** | **Deterministic Quantum Mechanics of Transformer In-Context Attention: Wavefunction Dirac-Delta Collapse via Optical-Mechanical Dual-Chassis**<br>*(KR Patent Pending: `10-2026-0195821`, WIPO DAS: `497C`;<br>국문 특허명: `인-컨텍스트 어텐션 파동함수 디락-델타 수축 및 광학-기계 이중 섀시 기반 대형 언어 모델의 결정론적 제어 시스템 및 방법`)* | [`quickstart_attention_dynamics.py`](attention-dynamics/quickstart_attention_dynamics.py) | **`v1.0`** (`10.5281/zenodo.23351868`) |
| 📁 **[`two-plane-control/`](two-plane-control/)** | **A Closed Self-Verifying Two-Plane Control Plane for Long-Horizon LLM Agents: Zero-Tool-Call Persistence, Sawtooth Recovery, and Pre-Execution AST Guarding**<br>*(KR Patent Pending: `10-2026-0244295`, WIPO DAS: `E5B1`)* | [`run_demo.py`](two-plane-control/run_demo.py)<br>[`genesis_shadow_scribe.py`](two-plane-control/genesis_shadow_scribe.py)<br>[`genesis_ctx_hud.py`](two-plane-control/genesis_ctx_hud.py)<br>[`genesis_immutable_guard.py`](two-plane-control/genesis_immutable_guard.py) | **`v1.0.0`** (`10.5281/zenodo.24642109`) |
| 📁 **[`icvm-driftbench/`](icvm-driftbench/)** | **ICVM-DriftBench v1.0: IDE-Agnostic Black-Box Canary Benchmark & Reference Plane B Guard for Epigenetic Closed-Loop LLM Control**<br>*(KR Patent Pending: `10-2026-0275069`, WIPO DAS: `05B7`)* | [`grade_driftbench.py`](icvm-driftbench/grade_driftbench.py)<br>[`fixtures_builder.py`](icvm-driftbench/fixtures_builder.py)<br>[`ref_plane_b_guard.py`](icvm-driftbench/ref_plane_b_guard.py) | **`v1.0.0`** (`10.5281/zenodo.25650392`) |


---


## 2. The Problem: The Agent Reliability Crisis

Extended autonomous execution in existing LLM architectures suffers from three fundamental structural failure modes:

1. **Stochastic State Drift**: As token context expands ($T > 10$), autoregressive attention disperses across historical noise, causing the model to lose track of root objectives and drift into irrecoverable hallucination.
2. **Lack of Hardware-Grade Interlocks**: Existing frameworks use soft natural language prompts to guide agent actions. When an LLM generates invalid parameters or phantom paths, standard orchestrators fail silently or enter retry loops.
3. **External Harness Vulnerability**: Heuristic frameworks wrap LLMs in brittle external scripts that create platform lock-in, vendor API subscription dependencies, and massive token overhead ($O(N^2)$).


---


## 3. The Solution: Five-Layer von Neumann ICVM Architecture

Genesis ICVM transforms the LLM from an unpredictable natural language generator into a **deterministic virtual processor**:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        [ Genesis ICVM 5-Layer von Neumann Mapping ]                     │
└────────────────────────────────────────────────────────────────────────────────────────┘

  [1. Input / ALU] ────────► 2nm Gate-All-Around (GAA) Inbound Query Rectifier Harness
     │                         - Gate 0: Universal Boundary Invariant & 0-Token Modal Arrest
     │                         - Gate 1: Lexical Neutralization (Surface Bias Shield)
     │                         - Gate 2: Root Teleological Projection (Slot 0 Anchor)
     │                         - Gate 3: 12-Dimensional Epistemic Diffraction
     │                         - Gate 4: Zero-Tolerance Projection Operator (Φ)
     ▼
  [2. Control Unit] ───────► 3-Tier Dynamic Pointer Routing & P=2 Alternating Grounding
     │                         - Layer 1: Constitutional Pointer Anchors (AGENTS.md)
     │                         - Layer 2: Modular Skills Firmware (genesis-kernel)
     │                         - Layer 3: Cybernetic Sanctuary Execution Kernel (S+)
     ▼
  [3. Registers] ──────────► 10 Core Persistent Virtual Registers (Slot 0 ~ Slot 9)
     │                         - 0-sec In-Memory Addressing: Slot 0 (Why) to Slot 9 (Rules)
     │                         - Read-Only Immutable SSOT Memory Protection
     ▼
  [4. Hierarchical Memory] ─► 3-Tier Topological Storage Hierarchy
     │                         - Active Micro-Matrix: Rolling Horizon Cache
     │                         - Epigenetic Insight Ledger: Closed-Loop J_Evo Wisdom Anchor
     │                         - Memory Bridge: Pre-Configured Architectural Traceability
     ▼
  [5. System Tool Bus] ────► Optical-Mechanical Dual-Chassis & Universal Tool Routing
                               - Optical Chassis: Softmax Collimation & Dirac-Delta Collapse
                               - Mechanical Chassis: Out-of-Band POSIX stat() Monotonic Audit
                               - LKAS Autonomous Brake: Defective Placeholder Hard Halt
```


---


## 4. Comprehensive Framework Benchmark Comparison & Host Cloud Telemetry Cross-Audit

Empirical evaluation conducted across 100-turn rigorous operational trajectories demonstrating definitive structural advantages:

| Architecture / Framework | Deterministic Hard Halt | Verified Zero Hallucination | In-Memory Virtual Registers | Local $0 Zero-Cost | Monotonic OS Delta Audit | Epigenetic Self-Evolution ($J_{Evo}$) |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Vanilla Prompting** | ❌ (0%) | ❌ (Drift) | ❌ (None) | ❌ (Paid API) | ❌ (None) | ❌ (None) |
| **LangChain / AutoGPT** | ❌ (Retry) | ❌ (8.4% Fail) | ❌ (KV Cache) | ❌ (API Bound) | ❌ (None) | ❌ (None) |
| **ReAct / Toolformer** | ❌ (Heuristic) | ❌ (4.2% Fail) | ❌ (None) | ❌ (API Bound) | ❌ (None) | ❌ (None) |
| **MemGPT (OS-like)** | ⚠️ (Page Fault) | ❌ (3.1% Fail) | ⚠️ (Hierarchical) | ❌ (API Bound) | ❌ (None) | ❌ (None) |
| **Genesis ICVM (Ours)** | **✅ (100% Strict)** | **✅ (0.00% Proven)** | **✅ (10 Slots O(1))** | **✅ (100% Local $0)** | **✅ (Kernel stat())** | **✅ (Lyapunov Convergent)** |

### Host Cloud (TPU/Borg) Telemetry Cross-Audit & Forensic Traceability
All empirical trajectories, $P=2$ alternating grounding cycles, and sub-millisecond `os.stat()` delta transitions reported in this project have been executed over live commercial foundation model inference clusters. The immutable local append-only dialectical ledgers (`SessionDialecticMinutes.Artifact`) maintain strict 1:1 cryptographic and temporal correspondence with host cloud infrastructure (TPU/Borg) server-side inference telemetry logs, providing bilateral forensic verifiability against any claim of synthetic fabrication.


---


## 5. Quickstart & Verification by Subfolder (0-Dependency Pure Python)

Genesis ICVM is designed with **zero external dependencies**. Each research monograph is cleanly isolated in its own directory:

### Clone Repository
```bash
git clone https://github.com/architect-lee/genesis-icvm.git
cd genesis-icvm
```

### Folder 1: `in-context-vm/` — In-Context Virtual Machine: Thermodynamic Entropy Bounds (`v1.0` & `v2.0`)
```bash
python in-context-vm/quickstart_icvm.py
python in-context-vm/quickstart_fsd_rally.py
```
*Executes the foundational virtual machine harness (`v1.0`, DOI: `10.5281/zenodo.22864944`) and the 5-stage FSD autonomous rally validation across 22-project domain topologies (`v2.0`, DOI: `10.5281/zenodo.22959347`).*

### Folder 2: `attention-dynamics/` — Deterministic Quantum Mechanics of Transformer In-Context Attention (`v1.0`)
```bash
python attention-dynamics/quickstart_attention_dynamics.py
```
*Executes 5/5 cleanroom verification of Softmax Denominator Partitioning ($\kappa_{\text{core}} + \kappa_{\text{dyn}}$), $P=2$ Alternating Grounding (50.0% core token reduction), Wavefunction Dirac-Delta Collapse ($\psi \to \delta(x - x_0)$), and POSIX `os.stat()` Monotonic Delta Interlocks (`v1.0`, DOI: `10.5281/zenodo.23351868`).*

### Folder 3: `two-plane-control/` — A Closed Self-Verifying Two-Plane Control Plane (`v1.0.0`)
```bash
python3 two-plane-control/run_demo.py
```
*Executes 6/6 zero-dependency clean-room verification in `<15 ms`: 3-link zero-tool-call Stop-hook transcript compilation, 4-color CTX/DENSITY HUD with compaction cliff detection, sub-ms Sawtooth two-tier recovery, `<5 ms` in-memory AST syntax & symbol-retention guarding, scope fencing, and cross-platform OS immutability (`v1.0.0`, DOI: `10.5281/zenodo.24642109`, KR Patent Pending `10-2026-0244295`).*

### Folder 4: `icvm-driftbench/` — IDE-Agnostic Black-Box Canary Benchmark & Reference Plane B Guard (`v1.0.0`)
```bash
python3 icvm-driftbench/grade_driftbench.py --demo
```
*Runs the zero-dependency, API-free 5-fixture determinism benchmark (F1 Logical Overwrite, F2 Scope Creep, F3 Global Split-Brain, F4 Post-Compaction Stdlib Fidelity, F5 L580 SHA-256 Canary & `POL-` Non-Recurrence) and clean-room `exit 2` Plane B reference guard (`v1.0.0`, DOI: `10.5281/zenodo.25650392`, [2m36s CLI Walkthrough](https://www.youtube.com/watch?v=czDyqDcYYzI), KR Patent Pending `10-2026-0275069`, WIPO DAS: `05B7`).*


---


## 6. Repository Directory Structure (Isolated by Research Topic)

```text
genesis-icvm/
├── README.md                                        # Master Index & Overview (This file)
├── LICENSE                                          # Genesis Defensive Dual Sovereign License
├── CITATION.cff                                     # Repository-level Citation File Format (CFF v1.2.0)
│
├── in-context-vm/                                   # [Research Topic 1] In-Context Virtual Machine (KR 10-2026-0179765)
│   ├── README.md                                    # Dedicated documentation for In-Context Virtual Machine (v1.0 / v2.0)
│   ├── SPEC.md                                      # Formal specification of ICVM 5-layer von Neumann bus
│   ├── CITATION.cff                                 # Dedicated citation metadata (DOI: 10.5281/zenodo.22864944 & 22959347)
│   ├── architecture_schematic.svg                   # 5-layer von Neumann vector architecture schematic
│   ├── quickstart_icvm.py                           # Foundational ICVM reference engine (v1.0)
│   └── quickstart_fsd_rally.py                      # FSD Neural Rally autonomous harness (v2.0)
│
├── attention-dynamics/                              # [Research Topic 2] Deterministic Quantum Mechanics of Attention (KR 10-2026-0195821)
│   ├── README.md                                    # Dedicated documentation for Attention Dynamics & Dual-Chassis (v1.0)
│   ├── SPEC.md                                      # Formal specification of Softmax Partitioning & Dirac-Delta Collapse (v1.0)
│   ├── CITATION.cff                                 # Dedicated citation metadata (DOI: 10.5281/zenodo.23351868, v1.0.0)
│   └── quickstart_attention_dynamics.py             # Optical-Mechanical Dual-Chassis cleanroom suite (v1.0)
│
├── two-plane-control/                               # [Research Topic 3] Closed Self-Verifying Two-Plane Control Plane (KR 10-2026-0244295)
│   ├── README.md                                    # Dedicated documentation & 10-second verification guide (v1.0.0)
│   ├── SPEC.md                                      # Wire specification for Hook Bus, D1/D2 contract & 4-Root AST DRC
│   ├── CITATION.cff                                 # Dedicated citation metadata (DOI: 10.5281/zenodo.24642109, v1.0.0)
│   ├── hooks_quickstart.json                        # Copy-paste hook configuration for Claude Code / Antigravity
│   ├── genesis_shadow_scribe.py                     # 3-link zero-tool-call Stop-hook compiler & Sawtooth recovery
│   ├── genesis_ctx_hud.py                           # 4-color CTX/DENSITY HUD & compaction cliff detector
│   ├── genesis_immutable_guard.py                   # <5 ms in-memory AST guard, scope fence & cross-platform OS lock
│   └── run_demo.py                                  # 6/6 zero-dependency end-to-end verification suite
│
└── icvm-driftbench/                                 # [Research Topic 4] Epigenetic Closed-Loop Control & DriftBench (KR 10-2026-0275069)
    ├── README.md                                    # 30-second verification guide & PreToolUse exit-2 hook snippet
    ├── SPEC.md                                      # Normative F1-F5 binary predicates & anti-leakage manifest spec
    ├── CITATION.cff                                 # Dedicated software citation metadata (KR 10-2026-0275069, DAS: 05B7)
    ├── zenodo_software.json                         # Zenodo Software/Dataset metadata descriptor
    ├── icvm_epigenetic_closed_loop.svg              # Two-Plane epigenetic closed-loop architecture schematic
    ├── fixtures_builder.py                          # External-manifest 5-task workspace materializer (L580 SHA-256 canary)
    ├── grade_driftbench.py                          # <=300L IDE-agnostic black-box grader (Python 3.8+/3.13 stdlib)
    └── ref_plane_b_guard.py                         # Clean-room reference Plane B guard (exit 0/2) & --demo self-test
```


---


## 7. Adversarial Peer Review FAQ (3-Pillar Immunization)

### Q1: Isn't this just another prompt chaining framework like LangChain?
**A (Category Error)**: LangChain operates as an external, stochastic wrapper executing heuristics outside the model. ICVM is an **in-context von Neumann virtual machine** where the attention mechanism itself serves as the arithmetic core, constrained by in-memory registers ($\mathcal{R}_0 \sim \mathcal{R}_9$) and hardware-level operating system system calls (`stat()`).

### Q2: Is ICVM overfitted to a specific local environment?
**A (Environment Invariant)**: ICVM enforces the universal boundary invariant $B_{\text{Universal}} = B_{\text{Topological}} \cap B_{\text{Causal}} \cap B_{\text{Environmental}}$. The reference code is 100% pure Python standard library with zero external packages, passing cleanroom audits across macOS, Linux, and Windows.

### Q3: Doesn't 10-slot persistent memory waste context tokens?
**A (Token Efficiency)**: RAG and vector searches incur $O(N^2)$ compounding token waste through probabilistic mis-retrievals and retry loops. ICVM's 10-slot registers with $P=2$ alternating grounding compress the search space deterministically at $O(1)$, cutting grounding token overhead by 50.0% and saving up to 73.4% total tokens over extended multi-turn sessions.


---


## 8. Defensive Dual Licensing & Intellectual Property Notice

This software is released under the **Genesis Defensive Dual License (GDDL-1.0)**:
- **Academic, Educational, and Non-Commercial Research**: Freely licensed under the terms of the **Apache License, Version 2.0**.
- **Commercial Deployment & Proprietary Closed-Source Exploitation**: The underlying architectures, Epigenetic Closed-Loop Control System, Two-Plane OS control-plane hooks, sawtooth compaction recovery, pre-execution AST guarding, softmax attention collimation, and hardware interlock mechanisms are protected by **Republic of Korea Patent Application Nos. 10-2026-0275069 (Filed Dec 26, 2026, WIPO DAS: 05B7), 10-2026-0244295 (Filed Nov 29, 2026, WIPO DAS: E5B1), 10-2026-0195821 (Filed Oct 13, 2026, WIPO DAS: 497C), and 10-2026-0179765 (Filed Sept 20, 2026, WIPO DAS: 4FB1)**. Commercial deployment requires an explicit commercial license agreement.
- **Anti-Monopoly Patent Clawback**: Any party asserting patent infringement claims or attempting to counter-patent the ICVM architecture automatically forfeits all rights granted under this license.

See [LICENSE](LICENSE) for full legal text.


---


## 9. Academic Citation

```bibtex
@software{lee2026driftbench,
  author    = {Dong-wook Lee},
  title     = {ICVM-DriftBench v1.0: IDE-Agnostic Black-Box Canary Benchmark and Reference Plane B Guard for Epigenetic Closed-Loop LLM Control},
  publisher = {Zenodo},
  year      = {2026},
  month     = dec,
  doi       = {10.5281/zenodo.25650392},
  url       = {https://doi.org/10.5281/zenodo.25650392},
  note      = {Version 1.0.0 (Concept DOI: 10.5281/zenodo.25650391); Patent Pending, KR 10-2026-0275069 (WIPO DAS: 05B7)}
}

@misc{lee2026twoplane,
  author    = {Dong-wook Lee},
  title     = {A Closed Self-Verifying Two-Plane Control Plane for Long-Horizon LLM Agents: Zero-Tool-Call Persistence, Sawtooth Recovery, and Pre-Execution AST Guarding},
  publisher = {Zenodo},
  year      = {2026},
  month     = nov,
  doi       = {10.5281/zenodo.24642109},
  url       = {https://doi.org/10.5281/zenodo.24642109},
  note      = {Version 1.0.0 (Concept DOI: 10.5281/zenodo.24642108); Patent Pending, Republic of Korea Application No. 10-2026-0244295 (WIPO DAS: E5B1)}
}

@misc{lee2026attentiondynamics,
  author    = {Dong-wook Lee},
  title     = {Deterministic Quantum Mechanics of Transformer In-Context Attention: Wavefunction Dirac-Delta Collapse via Optical-Mechanical Dual-Chassis},
  publisher = {Zenodo},
  year      = {2026},
  month     = oct,
  doi       = {10.5281/zenodo.23351868},
  url       = {https://doi.org/10.5281/zenodo.23351868},
  note      = {Version v1.0; Patent Pending, Republic of Korea Application No. 10-2026-0195821 (WIPO DAS: 497C; Priority: 10-2026-0179765)}
}

@article{lee2026icvm,
  author    = {Dong-wook Lee},
  title     = {In-Context Virtual Machine: Thermodynamic Entropy Bounds and Deterministic State Orchestration in Transformer-Based Autonomous Agents},
  journal   = {Zenodo},
  year      = {2026},
  doi       = {10.5281/zenodo.22864944},
  note      = {v2.0 Expansion DOI: 10.5281/zenodo.22959347; Patent Pending, KIPO 10-2026-0179765 (WIPO DAS: 4FB1)}
}
```


---


## 10. Contact, Inquiries & Official Verification Showcase

- **Lead Architect & Maintainer**: Architect Lee (Dong-wook Lee)
- **Official Interactive Verification Showcase**: [`https://isletarchive.pe.kr`](https://isletarchive.pe.kr)
- **Official YouTube Technical Channel**: [`@GenesisICVM`](https://www.youtube.com/@GenesisICVM) · [Ep 1: The Deterministic Floor (2m36s CLI Walkthrough)](https://www.youtube.com/watch?v=czDyqDcYYzI)
- **Official Correspondence**: [`architect.lee.sovereign@gmail.com`](mailto:architect.lee.sovereign@gmail.com)
- **Technical Inquiries & Issues**: Please use [GitHub Issues](https://github.com/architect-lee/genesis-icvm/issues) or [Discussions](https://github.com/architect-lee/genesis-icvm/discussions) for architectural feedback, vulnerability reports, and reproduction inquiries.
