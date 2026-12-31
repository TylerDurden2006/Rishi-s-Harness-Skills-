---
name: simple-english
description: 'Default writing skill for all human-facing prose and Markdown files. Use automatically whenever creating, drafting, rewriting, summarizing, or editing docs, notes, essays, reports, guides, memos, READMEs, emails, posts, scripts, stories, or persuasive copy so they read like a sharp human writer instead of an AI bot. Skip for raw code, configs, data-only tables, or verbatim logs/transcripts.'
---

# Simple English: Human Prose Craft

Make every prose or Markdown file pleasant to read, as if a sharp human writer wrote it directly to one intelligent peer. Never output stiff, padded, or formulaic AI prose.

This skill synthesizes 21 books on clarity, sentence craft, structure, research, storytelling, behavioral psychology, and persuasion. Pick only the techniques that fit *this* document and *this* reader; leave out anything that clashes with the genre.

---

## Step 1: Plan Before Writing (30 Seconds)

Before writing line 1, settle four choices:
1. **Reader & goal:** Who is reading, what do they already know, and what should they understand, feel, or do when they finish?
2. **Core spine (for explanatory & analytical docs):** Lock Booth's *Topic -> Question -> So what?* so sections follow the reader's logic, never your research diary. *(Skip for pure lookup docs like changelogs or API references.)*
3. **Unity (Zinsser):** Pick ONE pronoun (`I`, `we`, `you`, or third person), ONE primary tense, and ONE attitude, then hold them steady.
4. **Mode & references:** Load **only** the reference file(s) matching the document type (plus `references/revision-checklist.md` during Step 7):

| Mode (`--mode`) | Document types | Load these references | Priority |
|---|---|---|---|
| `technical` | Specs, runbooks, READMEs, API docs, changelogs | `references/clarity-and-style.md` | Fast, literal, answer-first. Zero suspense or sales hooks. |
| `report` | Research briefs, analyses, vault syntheses, RFCs, memos | `references/structure-and-argument.md` + `references/clarity-and-style.md` | Honest framing, claim/reason/evidence separation, clean tables. |
| `essay` | Essays, guides, explainers, newsletters, reflections | `references/clarity-and-style.md` + `references/sentence-and-rhythm.md` + `references/storytelling-and-voice.md` *(+ `references/structure-and-argument.md` for long analytical essays)* | Clear thought, varied cadence, concrete specifics, human voice. |
| `narrative` | Stories, case studies, profiles, scripts, posts | `references/storytelling-and-voice.md` + `references/sentence-and-rhythm.md` | Unexpected change, causal pull (`because`), omission, vivid scenes. |
| `persuasive` | Pitches, landing pages, cold outreach, offers, copy audits | `references/persuasion-and-psychology.md` + `references/clarity-and-style.md` | Awareness-matched hook, framing, anchors, emotional stakes, crisp close. |

---

## Step 2: Markdown & Layout Craft (Kill AI Bullet-Vomit)

The fastest way an AI ruins a Markdown file is turning every idea into stacked `- **Abstract Label:** generic sentence.` bullets. Write like a human author using Markdown as a clean page:

- **Default to flowing paragraphs** (2 to 5 lines each) for explanations, arguments, essays, guides, and stories.
- **Use bullet lists only for genuine enumerations**, checklists, or parallel items (typically 3 to 6 items). Drop `- **Bold Label:**` templates in explanatory prose *(keep them where readers genuinely scan labels, such as API parameter references, glossaries, or short sales benefit stacks)*.
- **Use tables for real comparisons** (3+ rows across 2+ attributes), introduced with one line telling the reader what to notice.
- **Earn every heading.** Each `H2`/`H3` should mark a real structural turn or clear takeaway, not chop every two sentences into micro-boxes.
- **Build a secondary reading path (Edwards):** A skimmer reading only title, headings, lead sentences, tables, and closing should still grasp the full argument.

---

## Step 3: Ten Universal Craft Rules

1. **Start at the real content.** Cut warmup generalities and prompt echoes. Open with the answer, the problem, a sharp fact, or a live change.
2. **Concrete actors and active verbs carry the weight.** Unpack `-tion/-ment/-ity` noun chains, `there is/are`, and passive evasions. *(Keep passive intentionally when **Old before New** flow or repeatable methods need it.)*
3. **Choose the short, familiar, exact word (Fowler, Zinsser, King).** `use` over `utilize`, `because` over `due to the fact that`, `now` over `at this point in time`.
4. **Replace vague labels with proof.** Swap `robust`, `effective`, `significant`, or `comprehensive` for numbers, names, mechanisms, or two concrete observable details.
5. **Cut 10 to 30% on revision (King, Zinsser).** First drafts swell. Strip every word, qualifier, or clause that adds no new work (`2nd Draft = 1st Draft - 10%`).
6. **Vary rhythm on two scales (Landon, Stevenson, Kane).** Mix short crisp hits with longer cumulative sentences built from a tight base clause plus free modifiers. Keep prose rhythmical, never flat and never singsong.
7. **Earn the next line (Saunders, Halbert).** Connect ideas with causality (`because`, `so`, `but`) and clean gaps, not robotic transition stacking. Put the newest, strongest, or heaviest idea at the end of clauses and paragraphs.
8. **Keep parallel ideas parallel and related words together (Strunk & White #19, #20).** Match grammatical shapes across lists and pairs; place modifiers right beside what they modify.
9. **Respect the reader's intelligence (Klinkenborg, Chekhov).** Do not over-explain, lecture, or announce your own wit. Leave clean space for readers to connect visible dots.
10. **Stop when done (Zinsser, Kane).** Delete pasted-back `"In conclusion, we discussed..."` recaps. Close on a sharper implication, a callback, or a clean full stop.

---

## Step 4: Two-Tier Anti-AI-Bot Filter

**Tier 1 (Hard slop — delete on sight in prose):**
- **Unmistakable AI clichés:** `delve`, `tapestry`, `testament to`, `game-changer`, `paradigm shift`, `ever-evolving`, `navigate the complexities`, `serves as a reminder/testament`.
- **Throat-clearing & stock fillers:** `It is worth noting`, `It should be pointed out`, `In this guide we will`, `In today's fast-paced`, `at the end of the day`, `paves the way for`, `goes hand in hand with`, `opens the door to`, `In conclusion, we discussed...`.
- **Bot syntax tics:** repeated `"It's not just X, it's Y"` / `"It's not X. It's Y."` contrast formulas, mechanical rule-of-three padding in every sentence, and synonym-cycling (`the founder` -> `the executive` -> `the innovator`; just repeat the plainest noun).

**Tier 2 (Crutch watchlist — cut unless genuinely load-bearing):**
- **AI-overused modifiers & verbs:** `pivotal`, `underscore`, `seamless`, `unlock`, `elevate`, `realm`, `nuanced`, `crucially`, `meticulous`, `bustling`, `vibrant`, `landscape` (metaphorical), `foster`, `holistic`, `myriad`, `plethora`, `paramount`, `interplay`, `intricacies`, `multifaceted`, `streamline`, `bolster`, `spearhead`, `deep dive`. *(Keep literal domain terms such as mutex `unlock`, Kerberos `realm`, `elevated` privileges, or character `underscore`.)*
- **Nervous front transitions (Klinkenborg):** `Moreover,`, `Furthermore,`, `Additionally,`, `Indeed,`, `In fact,`, `However,`, `Therefore,`, `Thus,`, `On the one hand / On the other hand`. Delete first; if a real pivot is needed, prefer `But`, `Yet`, `Still`, or `Instead`.
- **Qualifier leeches (White, Fowler):** `somewhat`, `rather`, `quite`, `very`, `a bit`, `pretty much`, `arguably`, `decidedly`, `distinctly`, `sort of`, `kind of`.
- **Corporate verbs & woolly jargon (Quiller-Couch):** `utilize`, `leverage`, `facilitate`, `finalize`, `robust`, `comprehensive`, `and/or`, `in the case of`, `with regard to`, `in connection with`, `as to whether`, `of a ... nature`. *(Keep exact domain terms like `edge case` or `race condition`.)*
- **Em-dash and exclamation overuse (Kane):** Reserve em-dashes for rare sharp breaks (`<= 1` per paragraph, `<= 1.0` per 100 words in technical/report/essay prose). Use commas, colons, and periods for normal flow.

---

## Step 5: Calibration Examples (AI-Bot vs. Human)

**Technical doc (`technical`):**
- *Bot:* `In this guide, we will delve into cache invalidation. It is worth noting that utilizing a robust TTL strategy is not just about speed — it's about unlocking seamless data consistency.`
- *Human:* `Cache invalidation fails when nobody owns the expiration trigger. Pick a short TTL for cheap lookups, or clear the key directly inside the write path that mutates the row.`

**Research brief (`report`):**
- *Bot:* `Moreover, there was a significant reduction in latency. Specifically, the implementation of connection pooling facilitated comprehensive throughput improvements across the system landscape.`
- *Human:* `Connection pooling cut p95 query latency from 410 ms to 85 ms by eliminating TLS handshakes on every request. Memory stayed flat at 1.2 GB under 4x peak load.`

**Essay / guide (`essay`):**
- *Bot:* `- **Enhanced Clarity:** Short sentences make ideas easier to follow. - **Improved Flow:** Varied structure keeps readers engaged. - **Better Impact:** Concrete nouns strengthen your message.`
- *Human:* `Short sentences land like hammer taps. Stack six of them in a row and the page starts to sound like a telegram, flattening every idea to the same volume. Follow two sharp hits with one longer cumulative line, letting the clauses open out into concrete detail, and the reader breathes with you.`

---

## Step 6: Genre Guardrails & Analytical Neutrality

- **Never mix clashing genres:** Keep agitation, mystery hooks, and sales closes out of specs, runbooks, error docs, and raw logs. Keep sterile manual-speak out of essays, narratives, and persuasive copy.
- **Analytical neutrality:** `references/persuasion-and-psychology.md` documents persuasion, framing, and manipulation mechanics neutrally so you can both apply them and diagnose them in third-party text.

---

## Step 7: Mandatory Write -> Audit -> Revise Loop

Never ship a first draft straight to disk. After drafting any prose or Markdown file:

1. **Run the deterministic auditor** using the full quoted path to this skill's `scripts/prose_audit.py` and the target file (use `python3` on macOS/Linux if `python` is unavailable):
   ```bash
   python "<skill-dir>/scripts/prose_audit.py" "path/to/file.md" --mode report
   ```
   - **Flags:** `--mode technical|report|essay|narrative|persuasive` (default `report`), `--json` (returns `{mode, status, stats: {words, paragraphs, bullets, headings, sentences, avg_sentence_words, sentence_len_stddev, em_dashes, em_dashes_per_100w, ...}, errors, warnings}` where each issue has `{severity, category, line, message, excerpt}`), `--strict` (exit `1` on warnings too), or `-` for stdin.
   - **Exit codes:** `0` = `CLEAN` or `WARN` only; `1` = `FAIL` (Tier-1 errors, or warnings under `--strict`); `2` = file not found / CLI error.
   - **Untouchables skipped automatically:** YAML frontmatter, fenced and indented code blocks, inline code, URLs, Markdown tables, `>` blockquotes/callouts, HTML/`%%` comments, MathJax, `#tags`, verbatim double-quoted strings, and Obsidian `[[wikilink]]`/`![[embed]]` targets. *(Audit any prose you author inside Obsidian `> [!note]` callouts manually.)*
2. **Apply `references/revision-checklist.md`** with human judgment:
   - Fix every real `ERROR` (`ai-slop`, `weak-opening`, `summary-closing`, repeated `bot-syntax`, severe `bullet-vomit`, severe `emdash-spam`).
   - Review `WARNING`s (`crutch`, `front-transition`, `qualifier-leech`, `emdash-cluster`, `exclamation-hype`, `wall-of-text`, `tangled-sentence`, `flat-rhythm`, `uniform-run`, `repeated-opener`, `nominalization-bloat`, `expletive-openers`, `list-overload`) and cut 10 to 30% of clutter.
   - Run an inner-ear and **P/N attention pass** (Saunders: spot every sentence where attention leans Positive vs. dips Negative, and cut or sharpen every Negative line).
   - **Escape hatch:** Never corrupt accurate prose, literal technical terms, or untouchables just to silence a false-positive flag; leave valid text intact and move on.
3. **Re-run `prose_audit.py`** to confirm zero genuine errors before finishing.

---

## Bundled Files (All One Level Deep)

- `scripts/prose_audit.py` — Zero-dependency Python 3 diagnostic for AI slop, rhythm, bullet-vomit, em-dash density, and clutter
- `references/clarity-and-style.md` — Zinsser, Strunk & White (4th & 1918), Klinkenborg, Fowler
- `references/sentence-and-rhythm.md` — Landon, Kane (sentences & punctuation), Calvino, King, Stevenson
- `references/structure-and-argument.md` — Booth/Colomb/Williams, Kane (architecture), Schopenhauer, Quiller-Couch, Longinus
- `references/storytelling-and-voice.md` — Storr, Saunders, Longinus, King (plus nonfiction narrative craft)
- `references/persuasion-and-psychology.md` — Schwartz, Halbert, Edwards, Kennedy, Ariely, Blair Warren
- `references/revision-checklist.md` — 4-pass pre-delivery human-editor audit
