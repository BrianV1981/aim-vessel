> ⚠️ **DEPRECATED & ARCHIVED (2027-01-01)**: `aim-vessel` has been unified natively into **[J.O.S.H.U.A. (`aim-joshua` v1.11.1+ `--mode vessel`)](https://github.com/BrianV1981/aim-joshua)**.
>
> All Autopilot seat features — Option-1A `300k/500k` SQLite WAL Baton-Relay (`conversations.db`), `profile.md` & `memory-wiki/` auto-compounding, Two-Tier `ToolRegistry` & Inbound Email Firewall, `bwrap` sandbox isolation, starter templates (`personal`, `concierge`, `analyst`), and fail-closed `rclone crypt` backups (`./aim seat-backup`) — now ship directly inside **`aim-joshua`** (`install-vessel.sh`, `install-vessel.ps1`, `pip install aim-joshua`, `aim-vessel`). Please direct all installations, issues, and contributions to **[BrianV1981/aim-joshua](https://github.com/BrianV1981/aim-joshua)**.

---

# J.O.S.H.U.A. Vessel (`aim-vessel`)

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-00FFA3.svg?style=flat-square&labelColor=050505)](LICENSE)
[![Version](https://img.shields.io/badge/Release-v0.1.0-00FFA3.svg?style=flat-square&labelColor=050505)](CHANGELOG.md)
[![Flagship OS](https://img.shields.io/badge/Flagship_OS-aim--joshua-00B8FF?style=flat-square&labelColor=050505)](https://github.com/BrianV1981/aim-joshua)
[![A.I.M. Ecosystem](https://img.shields.io/badge/Ecosystem-aim--ecosystem-00B8FF?style=flat-square&labelColor=050505)](https://github.com/BrianV1981/aim-ecosystem)

> **The Autopilot ("Training-Wheels") Edition of J.O.S.H.U.A.** — A lightweight, harness-agnostic autonomous agent runtime and seat framework built for novice users, business teams, and SaaS product bots who choose **simplicity and automatic memory** over manual GitOps and developer controls.

---

## 🧠 What Is J.O.S.H.U.A. — and Why `aim-vessel`?

**[J.O.S.H.U.A.](https://github.com/BrianV1981/aim-joshua)** (*Joint Operational Systems for Heuristic User Automation*) is an open-source, external memory and operating system for autonomous AI agents. Instead of trapping your knowledge inside one vendor's chat history, J.O.S.H.U.A. stores everything as plain local files, SQLite FTS5 ledgers, and hybrid LanceDB vector indexes that **you** own.

**Flagship `aim-joshua`** is built for software engineers and power operators who want full manual control: Git worktrees (`./aim fix` / `./aim promote`), GitHub Kanban boards, `tmux` swarms, encrypted Blackbox vaults, and explicit `/aim-handoff` and `/aim-memory-wiki` checkpoints.

**`aim-vessel`** is the **stripped-down, autopilot edition** distilled from production customer deployments:
- **Zero GitOps, zero worktrees, zero `tmux` babysitting.**
- **Automatic context continuity:** One continuous conversation stream (`GEN 1 → GEN 2 → ...`) that warns at **300,000 tokens**, rolls over cleanly at a **500,000-token** hard cliff, writes `HANDOFF.md` automatically, and keeps every prior generation searchable via SQLite FTS5.
- **Automatic compounding memory:** Learns who you are in `profile.md`, builds durable knowledge in `memory-wiki/` automatically, and hooks into `aim-joshua`'s local LanceDB hybrid RAG engine when installed.
- **Safety guardrails by default:** Two-Tier Autonomy (autonomous internal work vs. human approval for external actions), an Inbound Email Firewall, read-only upstream data mirrors, and an optional Linux `bubblewrap` (`bwrap`) filesystem jail.

> **Upgrade Path:** Start on **`aim-vessel`** for effortless autopilot memory and simple bot buildouts. Whenever you want full developer GitOps, worktrees, and manual handoff orchestration, graduate directly to Flagship **[BrianV1981/aim-joshua](https://github.com/BrianV1981/aim-joshua)** — both share the same underlying A.I.M. memory philosophy and RAG engine.

---

## 🔌 Truly Harness-Agnostic by Design

Most AI agent frameworks lock you into one provider, one proprietary cloud database, or one CLI wrapper. **J.O.S.H.U.A. Vessel is 100% harness-agnostic and model-agnostic** because the agent's brain lives in a clean, human-readable **Seat Workspace** on your local disk — completely decoupled from whichever LLM or interface drives it:

| How You Run It | Supported Models & Harnesses | How It Connects to the Seat |
|---|---|---|
| **Direct Native API Loop (Option 1A — Zero `tmux`)** | DeepSeek, Gemini, OpenAI, Anthropic-compatible gateways, local Ollama | Calls `vessel` Python tools directly (`CoreMemoryToolpack` + your Domain Toolpack) over JSON/SSE with `<65ms` boot and `0 MB` idle RAM. |
| **CLI & IDE Agent Harnesses** | Antigravity (`agy`), Grok CLI (`grok`), OpenCode (`opencode`), Codex CLI (`codex`), Claude Code, Cursor | Point any harness at the seat directory — it reads `AGENTS.md`, `VESSEL.md`, `profile.md`, `HANDOFF.md`, and `memory-wiki/` natively (plus `search_lancedb` MCP via `aim-joshua`). |
| **Sandboxed Headless / Email / Cron Workers** | Linux `bwrap` (`scripts/launch_bwrap.sh`) or locked OS user (`ProtectSystem=strict`) | Runs deterministic zero-LLM background feeders (Rule 17) and allowlisted inbound-email turns without ever exposing host `.env` or `~/.ssh` secrets. |

Switch from Gemini to DeepSeek, from OpenCode to a native FastAPI/SSE web chat, or from cloud APIs to local Ollama — **your seat's `profile.md`, `memory-wiki/`, `HANDOFF.md`, `conversations.db`, and LanceDB index move with you untouched.**

---

## 🏗️ Architecture Overview

```mermaid
flowchart TD
    CORE["aim-joshua (Shared Engine / PyPI)<br/>LanceDB Hybrid RAG · Embeddings · MCP Server"]

    FLAGSHIP["Flagship J.O.S.H.U.A. (Developer OS)<br/>Manual Control · GitOps Worktrees · tmux · Kanban"]
    VESSEL["J.O.S.H.U.A. Vessel (aim-vessel · Autopilot Edition)<br/>Zero tmux · Auto 300k/500k Baton · Auto Wiki · Two-Tier Safety"]

    PERSONAL["Personal Assistant Seat<br/>profile.md · memory-wiki · Local Notes"]
    CONCIERGE["Business Concierge Seat<br/>Scoped aim-calendar API · Reminders · Drafts"]
    ANALYST["Territory / Data Analyst Seat<br/>Read-Only SQLite Mirror · Briefings · Exports"]

    CORE --> FLAGSHIP
    CORE --> VESSEL
    VESSEL --> PERSONAL
    VESSEL --> CONCIERGE
    VESSEL --> ANALYST
```

### Flagship `aim-joshua` vs. `aim-vessel`

| Capability | Flagship `aim-joshua` (Developer OS) | `aim-vessel` (Autopilot Edition) |
|---|---|---|
| **Best For** | Engineers, builders, multi-repo coding agents | Novice users, non-coders, business assistants, SaaS customer seats |
| **Handoffs** | Manual `/aim-handoff` + Blackbox vault | **Automatic Baton-Relay (`GEN 1..N`)** — 300k warn / 500k hard cliff + FTS5 |
| **Memory Wiki** | Manual/checkpoint `/aim-memory-wiki` | **Automatic** `profile.md` + `memory-wiki/` maintenance via native tools |
| **Git & Code** | Full GitOps worktrees (`fix` / `promote` / `push`) | **Disabled by design** (local-only audit ledger with `pre-push` block) |
| **Background Sync** | Agentic or scripted | **Rule 17 Deterministic Feeders** (100% zero-LLM Python cron) |
| **Safety Model** | Operator-trusted shell + worktree isolation | **Training Wheels:** Two-Tier Autonomy + Inbound Email Firewall + `bwrap` jail |

---

## 📁 Standard Seat Workspace Layout

Every Vessel seat — whether a personal assistant, a business concierge over `aim-calendar`, or a read-only territory analyst — follows the exact same portable directory contract:

```text
my-vessel-seat/
├── AGENTS.md              # Friendly persona + stripped Vessel OS rules (zero dev jargon)
├── VESSEL.md              # Capability card: what this seat CAN and CANNOT touch
├── profile.md             # Auto-maintained user preferences, focus, and boundaries
├── HANDOFF.md             # Short-term working state (auto-written on 300k/500k rollover)
├── conversations.db       # Single-stream Baton-Relay ledger (GEN 1..N) + SQLite FTS5 search
├── memory-wiki/           # Long-term compounding knowledge (pages/, index.md, log.md)
├── config/vessel.json     # Seat thresholds (300k/500k), allowed sources, allowed senders
├── data/                  # Read-only domain mirrors or sandboxed home
├── exports/               # Safe generated .csv / .xlsx / .md deliverables
└── memory_lance/          # Optional local LanceDB hybrid vector index (via aim-joshua)
```

---

## 🚀 5-Minute Quickstart

`aim-vessel` has **zero required third-party dependencies** for its core seat scaffolder, SQLite FTS5 Baton-Relay engine, memory manager, and Toolpack security layer (Python 3.10+ stdlib only). Add `aim-joshua` anytime to enable local LanceDB vector + BM25 hybrid RAG.

### 1. Clone & Install
```bash
git clone https://github.com/BrianV1981/aim-vessel.git
cd aim-vessel

# Editable install (core stdlib runtime + `aim-vessel` CLI)
pip install -e .

# Optional: add shared LanceDB hybrid RAG engine from aim-joshua
pip install -e ".[rag]"
```

### 2. Scaffold Your First Autopilot Seat
Choose a starter template: `personal`, `concierge`, or `analyst`.

```bash
# Scaffold a personal autopilot seat
python3 -m vessel init ~/my-assistant --name "Nova" --template personal

# Or a business executive concierge seat
python3 -m vessel init ~/my-concierge --name "Concierge" --template concierge

# Or a read-only data/territory analyst seat
python3 -m vessel init ~/my-analyst --name "Analyst" --template analyst
```

### 3. Inspect Health, Token Budget & Search Memory
```bash
# Validate seat contract files, Linux bwrap, and optional LanceDB/aim-joshua availability
python3 -m vessel doctor ~/my-assistant

# Check active generation (GEN #1..#N), 300k/500k token budget, and wiki page count
python3 -m vessel status ~/my-assistant

# Full-text search across memory-wiki/ and all sealed Baton-Relay generations
python3 -m vessel search ~/my-assistant "scheduling preferences"
```

### 4. Run Inside a Linux `bubblewrap` (`bwrap`) Sandbox (Optional)
```bash
# Mounts host OS read-only, hides host ~/.ssh & .env, allows writes strictly inside /work
./scripts/launch_bwrap.sh ~/my-assistant -- python3 -c "import os; print('Sandboxed cwd:', os.getcwd())"
```

### 5. Run the Verification Test Suite
```bash
python3 -u -m unittest discover -s tests -p "test_*.py"
```

---

## 🧩 Pluggable Domain Toolpacks & Two-Tier Autonomy

Every Vessel loads `CoreMemoryToolpack` (`read_profile`, `save_profile`, `search_memory_wiki`, `update_memory_wiki`, `search_conversation_history`, `prepare_baton_handoff`) and plugs in a domain-specific Toolpack:

- **Tier 1 (`tier1_autonomous`):** Safe internal actions — searching memories, summarizing briefings, updating `profile.md` / `memory-wiki/`, exporting reports to `exports/`, creating internal reminders or drafts.
- **Tier 2 (`tier2_approval`):** External or irreversible actions — sending an email/SMS to a third-party customer, modifying booked external appointments, or deleting records. `ToolRegistry.invoke()` automatically blocks execution and returns a structured approval request until `operator_approved=True`.
- **Inbound Email Firewall (`channel="inbound_email"`):** Only tools explicitly marked `inbound_email_allowed=True` can execute on incoming emails (blocking memory-wiki poisoning, profile edits, and external sends by default, with `max_hops=1`).

See **[docs/TOOLPACK_CONTRACT.md](docs/TOOLPACK_CONTRACT.md)** and **[docs/VESSEL_OS.md](docs/VESSEL_OS.md)** for complete specifications.

---

## 📖 Documentation

- **[Vessel OS Handbook (`docs/VESSEL_OS.md`)](docs/VESSEL_OS.md)** — Stripped-down autopilot operating manual for Vessel seats (no engineering bloat).
- **[Pluggable Toolpack Contract (`docs/TOOLPACK_CONTRACT.md`)](docs/TOOLPACK_CONTRACT.md)** — Building domain toolpacks (Personal, Concierge / `aim-calendar`, Territory Analyst) with Two-Tier Autonomy and Inbound Email defense.
- **[Changelog (`CHANGELOG.md`)](CHANGELOG.md)** — Release history.
- **[Contributing (`CONTRIBUTING.md`)](CONTRIBUTING.md)** — Local setup and TDD rules.

---

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

---

<!-- AIM_COFFEE_START -->
## ☕ Built by One Person — Not a SaaS

> **Own your stack. Don’t rent a seat.**

I’m a solo developer — no corporate budget, no VC runway, no product team. I build and ship the **A.I.M. Ecosystem** in the open so more of us can own our stack instead of renting every layer until the terms change.

| Principle | What It Means Here |
| :--- | :--- |
| **Own your stack. Don’t rent a seat.** | Local, open-source infrastructure beats another meter, seat fee, or feature gate. |
| **Ask, don’t thrash.** | Agents should consult the Operator, their tools, and shared memory instead of blindly thrashing a repo until something sticks. |

**Why this stays open source:**

- **Paywall fatigue & rug-pulls are real.** Too many of us have built a daily workflow only to watch the good parts get metered, gated, or deprecated because someone else’s roadmap shifted. When a tool you rely on stops being *yours*, you rebuild — locally and portably.
- **“Just $X/seat/month” adds up fast.** Multiply that across every CLI, model host, browser, and dashboard, and independence dies by a thousand subscriptions.
- **Hope, not hype.** Share the wrenches. Keep the soul of the stack on your own machine.

**Apache-2.0** means you can self-host, audit, fork, and walk away with the code — with clear patent and brand boundaries (see [LICENSE](LICENSE) and [NOTICE](NOTICE)). If these tools save you time or seat fees, a coffee is optional gratitude — never required access:

<p align="center">
  <a href="https://buymeacoffee.com/brianv1981" target="_blank" rel="noopener noreferrer">
    <img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" height="44" />
  </a>
  &nbsp;&nbsp;
  <a href="https://github.com/BrianV1981/aim-connect" target="_blank" rel="noopener noreferrer">
    <img src="https://img.shields.io/badge/FLAGSHIP_COCKPIT-AIM--Connect-00FFA3?style=for-the-badge&logo=github&logoColor=050505&labelColor=050505" alt="AIM-Connect on GitHub" height="44" />
  </a>
</p>
<p align="center">
  <sub>Explore the flagship browser/mobile AI fleet cockpit: <a href="https://github.com/BrianV1981/aim-connect"><strong>AIM-Connect</strong></a> · <a href="https://brianv1981.github.io/aim-connect/"><strong>Live Interactive Demo</strong></a> · <a href="https://github.com/BrianV1981/aim-ecosystem"><strong>Full A.I.M. Ecosystem</strong></a></sub>
</p>
<!-- AIM_COFFEE_END -->

---

<!-- AIM_ECOSYSTEM_START -->
### 🧬 The A.I.M. Ecosystem

J.O.S.H.U.A. Vessel (`aim-vessel`) is the autopilot, novice-friendly agent runtime in the larger A.I.M. (Actual Intelligent Memory) architecture — paired with Flagship **[J.O.S.H.U.A. (`aim-joshua`)](https://github.com/BrianV1981/aim-joshua)** for full developer GitOps control.

To see how the sovereign OS, AI agents, MCP servers, and terminal multiplexers all connect, please visit the central ecosystem repository:

👉 **[The A.I.M. Ecosystem Directory](https://github.com/BrianV1981/aim-ecosystem)**
<!-- AIM_ECOSYSTEM_END -->
