# Rishi's Harness Skills

A lean library of **12 high-signal agent skills** built for cross-harness reuse. Each skill encodes something raw model ability cannot replace: **human prose craft, local tool integration, deterministic scripts/ledgers, upstream browser control, or explicit review and quality contracts**.

Compatible with **Antigravity**, **T3 Code**, **OpenAI Codex**, **OpenCode**, **Pi**, **Factory**, and **Hermes Agent** (`default` + custom profiles on Windows, Linux, macOS) — all wired to **one live source of truth** with zero duplicate copies.

---

## Quick Setup on Any New Device

```bash
git clone https://github.com/TylerDurden2006/Rishi-s-Harness-Skills-.git
cd Rishi-s-Harness-Skills-
python install.py
```

### How `install.py` Wires Every Harness (Single Source of Truth)

By default (`--link` mode, Python 3 stdlib only, zero dependencies), `install.py` eliminates drift across harnesses instead of copying duplicate folders everywhere:

| Harness | Wiring | Result |
|---|---|---|
| **Canonical Root** (`~/.agents/skills`) | NTFS directory junction (Windows) or symlink (macOS/Linux) → `<repo>/skills` | `git pull` updates every harness at once |
| **Codex** (CLI + Desktop + T3) | Native `~/.agents/skills` discovery (no copies into `~/.codex/skills`) | Zero double-loading; warns if old duplicates exist |
| **Antigravity & T3 Code** | Links `~/.gemini/config/skills` → `~/.agents/skills` | Both standalone Antigravity and T3 Code read live |
| **Pi** | Links `~/.pi/agent/skills` → `~/.agents/skills` | Live sync with zero copies |
| **Factory** | Links `~/.factory/skills` → `~/.agents/skills` | Live sync with zero copies |
| **OpenCode** (CLI + Desktop + T3) | Configures `skills.paths: ["~/.agents/skills"]` in `~/.config/opencode/opencode.jsonc` | Native live discovery |
| **Hermes Agent** (`default` + profiles) | Adds `~/.agents/skills` to `skills.external_dirs` and sets `skills.create_dir` to `<hermes>/personal-skills` | Shared skills stay shielded from Hermes's auto-curator; Hermes-native skills stay isolated in `personal-skills` |

Useful flags:

```bash
python install.py --dry-run                             # Preview every change without modifying disk
python install.py --copy                                # Copy into ~/.agents/skills instead of linking to the repo
python install.py --only grill-me simple-english        # Copy specific skills only into ~/.agents/skills
python install.py --target /custom/path/skills          # Copy skills to one custom directory
python install.py --master-only                         # Only set up ~/.agents/skills (skip harness wiring)
```

### Automatic Skill Triggering

Add this block to each harness's global instruction file (`~/.gemini/GEMINI.md`, `~/.gemini/config/AGENTS.md`, `~/.codex/AGENTS.md`, `~/.config/opencode/AGENTS.md`, `~/.pi/agent/AGENTS.md`, `~/.factory/AGENTS.md`, Hermes `SOUL.md`, and project `AGENTS.md`) so agents load relevant skills at the start of every run without waiting to be asked:

```markdown
## Autonomous Skill, MCP & Tool Selection
- At the start of every run, automatically inspect the available shared skills (in `~/.agents/skills`), MCP servers, and tools, and load and apply every relevant skill without waiting for the user to ask or name it (respecting manual-only skills such as `decisions`).
- **Default writing rule (`simple-english`, always on):** Automatically load and apply `simple-english` (including its `scripts/prose_audit.py` audit pass before saving) whenever creating, drafting, rewriting, or editing any prose or Markdown file (skip only for raw code, configs, data-only tables, or verbatim logs/transcripts).
- Automatically use `browser-harness` for interactive browser work, `grill-me` for software/system planning, `grounded-citations` for source-grounded research, and any other matching shared skill (`doubt-driven-development`, `effective-agent-skills`, `risky-changes`, `constraint-driven-development`, `notebookLM`, `hex`, `catch-up`).
- Do not ask the user to choose which skill, MCP server, or tool to use for a task.
- Before executing, briefly tell the user which skill(s), MCP server(s), and key tool(s) you are going to use (one concise line each).
```

---

## Skill Catalog (12 Skills)

### 1. Engineering Discipline, Alignment & Skill Authoring (6)

| # | Skill | Mode | Purpose |
|---:|---|---|---|
| 1 | [grill-me](skills/grill-me/SKILL.md) | Auto | Adversarial pre-implementation interview in frontier rounds to surface hidden decisions before coding. |
| 2 | [doubt-driven-development](skills/doubt-driven-development/SKILL.md) | Auto | Mid-build fresh-context adversarial review (`CLAIM -> EXTRACT -> DOUBT -> RECONCILE`) to defeat in-session confirmation bias. |
| 3 | [constraint-driven-development](skills/constraint-driven-development/SKILL.md) | Auto | Establishes a written numeric quality contract (`CONSTRAINTS.md`) + executable `scripts/quality-gate.mjs` diff-guard so autonomous agents cannot silently weaken tests or thresholds. |
| 4 | [risky-changes](skills/risky-changes/SKILL.md) | Auto | Live-data measurement and verification gate (10–20+ real eval cases + owner approval) before shipping API, billing, pricing, quota, or default changes. |
| 5 | [decisions](skills/decisions/SKILL.md) | **Manual-only** | Lists *only* the important choices the agent made during the session that it is genuinely unsure about, plus unconsidered alternatives. |
| 6 | [effective-agent-skills](skills/effective-agent-skills/SKILL.md) | Auto | Cross-harness `SKILL.md` authoring guide, YAML parser gotchas, and client invocation specs (`agents/openai.yaml`, progressive disclosure). |

### 2. Browser Automation (1)

| # | Skill | Purpose |
|---:|---|---|
| 7 | [browser-harness](skills/browser-harness/SKILL.md) | Verbatim upstream CDP browser control skill from [`browser-use/browser-harness`](https://github.com/browser-use/browser-harness) (`SKILL.md` + `interaction-skills/`). |

### 3. Research, Writing & Tool Integrations (4)

| # | Skill | Purpose |
|---:|---|---|
| 8 | [grounded-citations](skills/grounded-citations/SKILL.md) | Deterministic `sources.py` citation ledger (`url -> [n]`) + verbatim-quote `--evidence` verification for high-stakes research reports. |
| 9 | [simple-english](skills/simple-english/SKILL.md) | Human-writer prose craft synthesized from 21 writing, rhetoric, storytelling, behavioral psychology, and copywriting books, paired with a zero-dependency `scripts/prose_audit.py` diagnostic (`clarity-and-style`, `sentence-and-rhythm`, `structure-and-argument`, `storytelling-and-voice`, `persuasion-and-psychology`, `revision-checklist`). |
| 10 | [notebookLM](skills/notebookLM/SKILL.md) | Gemini Notebook (`nlm`) CLI and MCP guide: notebooks, sources, audio overviews, reports, quizzes, slides, and research automation. |
| 11 | [hex](skills/hex/SKILL.md) | Local CLI and MCP guide for Hex dictation history, meeting transcripts, vocabulary management, and file transcription. |

### 4. GitHub & PR Workflow (1)

| # | Skill | Purpose |
|---:|---|---|
| 12 | [catch-up](skills/catch-up/SKILL.md) | Triggers on "catch up" / "catch me up": drops and cleans up obsolete work on an old thread, or modernizes the branch and summarizes where it stands. |

---

## Repository Layout

```text
.
├── README.md        # Categorized catalog & single-source-of-truth setup guide
├── install.py       # Cross-platform Python 3 stdlib installer (links + config wiring)
└── skills/          # Flat Agent Skills root (each skill has SKILL.md + bundled scripts/references)
```
