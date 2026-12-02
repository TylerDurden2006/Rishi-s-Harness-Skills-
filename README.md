# Rishi's Harness Skills

A curated, zero-lag library of **25 high-signal agent skills** designed to stay useful as frontier models and coding harnesses improve. Every skill in this repository provides something a capable model cannot reliably derive from scratch — real scraped design systems, deterministic rendering engines, reverse-engineered capture scripts, curated databases, or strict editorial/verification protocols.

Compatible with **Antigravity**, **Claude Code**, **OpenAI Codex**, **OpenCode**, **Hermes Agent** (Windows, Linux, macOS, WSL), **Factory Droid**, and **Pi**.

---

## Quick Install (Any Device)

### Option 1 — Universal Python Installer (Recommended, Zero Dependencies)

```bash
git clone https://github.com/TylerDurden2006/Rishi-s-Harness-Skills-.git
cd Rishi-s-Harness-Skills-
python install.py
```

By default, `install.py` installs all 25 skills into `~/.agents/skills` (read natively by Antigravity and OpenCode) and syncs any detected local harnesses (`~/.claude/skills`, `~/.codex/skills`, Hermes Agent on Windows/Linux/macOS, `~/.factory/skills`, `~/.pi/agent/skills`).

Useful flags:

```bash
python install.py --dry-run                                 # Preview destinations without writing
python install.py --only design-taste-frontend grill-me     # Install specific skills only
python install.py --target /custom/path/skills              # Install to one custom directory
python install.py --master-only                             # Install only into ~/.agents/skills
```

### Option 2 — `npx skills` CLI

```bash
npx skills add TylerDurden2006/Rishi-s-Harness-Skills-
```

---

## Skill Catalog (25 Skills)

### 1. Frontend, UI & Visual Architecture (7)

| # | Skill | Purpose |
|---|---|---|
| 1 | [design-taste-frontend](skills/design-taste-frontend/SKILL.md) | Anti-slop frontend website design system, taste rules, and browser finish gate. |
| 2 | [huashu-design](skills/huashu-design/SKILL.md) | High-fidelity HTML prototypes, slide decks, animations, and 3-direction choice workflow. |
| 3 | [anatomy](skills/anatomy/SKILL.md) | Interactive isometric CAD-style machine diagrams with visual audit kit. |
| 4 | [ui-ux-pro-max](skills/ui-ux-pro-max/SKILL.md) | Searchable local UI/UX intelligence database (styles, palettes, font pairings, UX guidelines, charts). |
| 5 | [popular-web-designs](skills/popular-web-designs/SKILL.md) | 54 real company HTML/CSS design systems (Stripe, Linear, Vercel, etc.). |
| 6 | [scrollcraft](skills/scrollcraft/SKILL.md) | Scroll-driven landing page timeline engine and GOP `-g 8` video scrubbing pipeline. |
| 7 | [system-atlas](skills/system-atlas/SKILL.md) | Explorable isometric HTML architecture atlases + generated `SYSTEM.md` text twin. |

### 2. Visual Media, Creative Coding & Layout (6)

| # | Skill | Purpose |
|---|---|---|
| 8 | [baoyu-infographic](skills/baoyu-infographic/SKILL.md) | Structured 21 layouts x 21 styles infographic generation matrix. |
| 9 | [ascii-art](skills/ascii-art/SKILL.md) | Dot-lattice ASCII/pixel art engine turning photos/sculptures into looping HTML/MP4 animations (`0xSero/ascii-art`). |
| 10 | [ascii-video](skills/ascii-video/SKILL.md) | Video/audio to colored ASCII MP4/GIF rendering pipeline. |
| 11 | [manim-video](skills/manim-video/SKILL.md) | Manim CE 3Blue1Brown-style math and algorithm animations. |
| 12 | [p5js](skills/p5js/SKILL.md) | Generative art, shaders, interactive visuals, and 3D p5.js sketches. |
| 13 | [pretext](skills/pretext/SKILL.md) | DOM-free text layout engine for creative browser demos. |

### 3. Browser, Scraping & Reverse-Engineered Web Capture (6)

| # | Skill | Purpose |
|---|---|---|
| 14 | [browser-harness](skills/browser-harness/SKILL.md) | Real browser control via CDP (clicks, typing, logged-in sessions, JS/bot-protected pages). |
| 15 | [browser-automation](skills/browser-automation/SKILL.md) | Windows `cmd`-safe CDP invocation and no-consent Chrome launch recipe for `browser-use` / `browser-harness`. |
| 16 | [blocked-page-recovery](skills/blocked-page-recovery/SKILL.md) | Automated fallback recovery (`recover_page.py`) for 403/429, paywalls, and WAF walls. |
| 17 | [har-derived-api-client](skills/har-derived-api-client/SKILL.md) | Record site XHR traffic to HAR and synthesize a standalone HTTP client. |
| 18 | [x-twitter-without-login](skills/x-twitter-without-login/SKILL.md) | Fetch X/Twitter posts and threads without login via syndication token math and CDX archive. |
| 19 | [x-account-capture](skills/x-account-capture/SKILL.md) | CDP GraphQL capture of full X timelines, threads, articles, and filtered bookmarks. |

### 4. Writing, Verification, Experimentation & Offer Strategy (6)

| # | Skill | Purpose |
|---|---|---|
| 20 | [grounded-citations](skills/grounded-citations/SKILL.md) | Verifiable source ledger (`sources.py`) grounding every claim to checked URLs and local files. |
| 21 | [simple-english](skills/simple-english/SKILL.md) | ASD-STE100 Issue 9 Simplified Technical English for clear, direct technical and prose writing. |
| 22 | [autoresearch](skills/autoresearch/SKILL.md) | Autonomous experiment loop with MAD-based statistical confidence and git branch isolation. |
| 23 | [grill-me](skills/grill-me/SKILL.md) | Adversarial plan interview to stress-test assumptions and uncover gaps before implementation. |
| 24 | [bleeding-neck-qualifier](skills/bleeding-neck-qualifier/SKILL.md) | Pain-severity qualification filter to test whether a market problem is a true bleeding-neck need. |
| 25 | [cold-offer-validation](skills/cold-offer-validation/SKILL.md) | Empirical cold-offer red-team and short-window full-payment sale validation framework. |

---

## Repository Layout

```text
.
├── README.md        # Categorized catalog & setup guide
├── install.py       # Cross-platform Python 3 stdlib installer
└── skills/          # Flat Agent Skills root (each skill has SKILL.md + bundled scripts/references/assets)
```
