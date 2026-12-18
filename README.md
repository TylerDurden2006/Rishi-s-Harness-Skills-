# Rishi's Harness Skills

A lean, singularity-ready library of **20 high-signal agent skills** designed to stay useful even as frontier models become super-capable. Every skill here encodes something raw model intelligence cannot replace: **local environment ground truth, deterministic scripts/ledgers, undocumented external platform quirks, or explicit human governance contracts** — zero capability crutches, zero outdated design templates.

Compatible with **Antigravity**, **T3 Code**, **OpenAI Codex**, **OpenCode**, **Hermes Agent** (`default` + custom profiles on Windows, Linux, macOS), and **Claude Code** — all wired to **one live source of truth** with zero duplicate copies.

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
| **Claude Code** | Links `~/.claude/skills` → `~/.agents/skills` | Live sync with zero copies |
| **OpenCode** (CLI + Desktop + T3) | Configures `skills.paths: ["~/.agents/skills"]` in `~/.config/opencode/opencode.jsonc` | Native live discovery |
| **Hermes Agent** (`default` + profiles) | Adds `~/.agents/skills` to `skills.external_dirs` and sets `skills.create_dir` to `<hermes>/personal-skills` | Shared skills stay shielded from Hermes's auto-curator; Hermes-native skills stay isolated in `personal-skills` |

Useful flags:

```bash
python install.py --dry-run                             # Preview every change without modifying disk
python install.py --copy                                # Copy into ~/.agents/skills instead of linking to the repo
python install.py --only grill-me handoff               # Copy specific skills only into ~/.agents/skills
python install.py --target /custom/path/skills          # Copy skills to one custom directory
python install.py --master-only                         # Only set up ~/.agents/skills (skip harness wiring)
```

---

## Skill Catalog (20 Skills)

### 1. Engineering Discipline, Alignment & Skill Authoring (7)

| # | Skill | Mode | Purpose |
|---:|---|---|---|
| 1 | [grill-me](skills/grill-me/SKILL.md) | Auto | Adversarial pre-implementation interview in frontier rounds to surface hidden decisions before coding. |
| 2 | [doubt-driven-development](skills/doubt-driven-development/SKILL.md) | Auto | Mid-build fresh-context adversarial review (`CLAIM → EXTRACT → DOUBT → RECONCILE`) to defeat in-session confirmation bias. |
| 3 | [constraint-driven-development](skills/constraint-driven-development/SKILL.md) | Auto | Establishes a written numeric quality contract (`CONSTRAINTS.md`) + executable `scripts/quality-gate.mjs` diff-guard so autonomous agents cannot silently weaken tests or thresholds. |
| 4 | [risky-changes](skills/risky-changes/SKILL.md) | Auto | Live-data measurement & verification gate (10–20+ real eval cases + owner approval) before shipping API, billing, pricing, quota, or default changes. |
| 5 | [decisions](skills/decisions/SKILL.md) | **Manual-only** | Lists *only* the important choices the agent made during the session that it is genuinely unsure about, plus unconsidered alternatives. |
| 6 | [handoff](skills/handoff/SKILL.md) | **Manual-only** | Generates a compact, verified state packet (Goal, DONE/PARTIAL/NOT STARTED, Decisions & Why, Traps/Dead Ends, File Pointers) for seamless transfers across harnesses or fresh sessions. |
| 7 | [effective-agent-skills](skills/effective-agent-skills/SKILL.md) | Auto | Cross-harness `SKILL.md` authoring guide, YAML parser gotchas, and client invocation specs (`agents/openai.yaml`, progressive disclosure). |

### 2. Browser Automation, Scraping & X Capture (6)

| # | Skill | Purpose |
|---:|---|---|
| 8 | [browser-automation](skills/browser-automation/SKILL.md) | Windows-verified `cmd`-safe CDP invocation, PowerShell stderr workaround, and Chrome 136+ no-consent launch recipe for `browser-use` / `browser-harness`. |
| 9 | [browser-harness](skills/browser-harness/SKILL.md) | Upstream CDP browser control reference (`browser-use/browser-harness`) + all 21 `interaction-skills/` guides (`shadow-dom`, `cross-origin-iframes`, `cookies`, `network-requests`, etc.). |
| 10 | [blocked-page-recovery](skills/blocked-page-recovery/SKILL.md) | Recovery ladder + `recover_page.py` for 403/429, paywalls, WAFs, Wayback `id_` binary fetches, archive.today rotation, and NAT64 false blocks. |
| 11 | [har-derived-api-client](skills/har-derived-api-client/SKILL.md) | `har_capture.py`, `har_capture_cdp.py`, and `har_to_client.py` to record browser XHR traffic and derive fast browserless HTTP clients. |
| 12 | [x-account-capture](skills/x-account-capture/SKILL.md) | CDP GraphQL capture (`x_posts.py`, `x_bookmarks.py`, `to_markdown.py`) of full X timelines, threads, articles, and bookmarks with 24-hour Following feed fix. |
| 13 | [x-twitter-without-login](skills/x-twitter-without-login/SKILL.md) | Logged-out X retrieval routes: syndication base36-π token math, guest-token caps, Wayback CDX + `note_tweet` 280-char repair, and `recover_tombstones.py`. |

### 3. Research, Writing & Knowledge Workflows (3)

| # | Skill | Purpose |
|---:|---|---|
| 14 | [grounded-citations](skills/grounded-citations/SKILL.md) | Deterministic `sources.py` citation ledger (`url → [n]`) + verbatim-quote `--evidence` verification for high-stakes research reports. |
| 15 | [simple-english](skills/simple-english/SKILL.md) | ASD-STE100 Issue 9 Simplified Technical English for clear, direct technical documentation and vault prose. |
| 16 | [notebookLM](skills/notebookLM/SKILL.md) | Gemini Notebook (`nlm`) CLI and MCP guide: notebooks, sources, audio overviews, reports, quizzes, slides, and research automation. |

### 4. Offer & Business Strategy (2)

| # | Skill | Purpose |
|---:|---|---|
| 17 | [bleeding-neck-qualifier](skills/bleeding-neck-qualifier/SKILL.md) | Pain-severity qualification filter (14-day rule + instant disqualifiers) to test whether a market problem is a true bleeding-neck need. |
| 18 | [cold-offer-validation](skills/cold-offer-validation/SKILL.md) | Empirical cold-offer red-team, payment-rail hold traps, regulatory payer line, and short-window full-payment sale validation framework. |

### 5. GitHub & PR Workflow (2)

| # | Skill | Purpose |
|---:|---|---|
| 19 | [catch-up](skills/catch-up/SKILL.md) | Triggers on "catch up" / "catch me up": drops and cleans up obsolete work on an old thread, or modernizes the branch and summarizes where it stands. |
| 20 | [leaving-pr-comments](skills/leaving-pr-comments/SKILL.md) | Formats agent-authored GitHub comments with model attribution and a direct, grounded style. Required by `catch-up` for every GitHub comment. |

---

## Repository Layout

```text
.
├── README.md        # Categorized catalog & single-source-of-truth setup guide
├── install.py       # Cross-platform Python 3 stdlib installer (links + config wiring)
└── skills/          # Flat Agent Skills root (each skill has SKILL.md + bundled scripts/references)
```
