---
name: simple-english
description: 'Write, rewrite, or edit prose and Markdown files so they read like a sharp, pleasant human writer instead of an AI bot. Use whenever creating, rewriting, or polishing docs, notes, essays, reports, guides, emails, posts, stories, or persuasive copy.'
---

# Simple English — Human Prose Craft

Write every Markdown file, note, report, guide, essay, story, or pitch so it feels **pleasant to read — like a competent human writer wrote it**, never like a stiff AI bot.

This skill synthesizes 21 books on clarity, sentence craft, structure, research, storytelling, behavioral psychology, and persuasion. It is **not** a one-size-fits-all formula. Think first: pick the lessons that fit *this* document and *this* reader, and leave out the ones that would clash.

---

## Step 1 — Classify the File & Pick Your References

Before writing a line, identify who is reading, what they already know, and what the file must do. Then load **only** the reference file(s) you need:

| If you are writing or editing... | Load these references | Tone & priority |
|---|---|---|
| Technical docs, runbooks, READMEs, specs, changelogs | `clarity-and-style.md` + `revision-checklist.md` | Fast, unambiguous, literal. Zero suspense or sales craft. |
| Research reports, briefs, analyses, vault syntheses, RFCs | `structure-and-argument.md` + `clarity-and-style.md` + `revision-checklist.md` | Honest framing, claim/reason/evidence separation, steelmanning, clean tables. |
| Essays, reflections, guides, newsletters, explainers | `clarity-and-style.md` + `sentence-and-rhythm.md` + `storytelling-and-voice.md` | Clear thinking, varied cadence, vivid specifics, natural human voice. |
| Narratives, case studies, posts, scripts | `storytelling-and-voice.md` + `sentence-and-rhythm.md` | Unexpected change, causal momentum (`because`), omission, rhythm, concrete scenes. |
| Pitches, landing pages, outreach, persuasive memos, ad copy, or copy audits | `persuasion-and-psychology.md` + `clarity-and-style.md` + `revision-checklist.md` | Awareness-matched opening, framing, anchors, emotional stakes, clean close (neutral analytical mechanics). |

When creating a brand-new Markdown file from scratch, load the matching reference(s) *and* run `revision-checklist.md` before saving.

---

## Step 2 — Universal Rules (Every Human-Written File)

These hold across genres, regardless of tone:

1. **Start at the real content.** Cut warmup generalities and prompt echoes. Open with the answer, the problem, a sharp fact, or a live change.
2. **Think before writing (Schopenhauer, Booth et al.).** Fix *Topic -> Question -> So what?* first. Structure sections for the reader, never as a diary of your research or a patchwork of sources.
3. **Concrete nouns + active verbs carry the load.** Swap `-ion/-ment/-ity` noun chains, `there is/was`, and passive evasions for real actors doing physical work. *(Exception: use passive intentionally when **Old before New** flow or repeatable methods need it.)*
4. **Pick the familiar, short, exact word (Fowler, Zinsser, King).** `use`, not `utilize`. `help`, not `assistance`. `because`, not `due to the fact that`. `now`, not `at this point in time`. Never dress ordinary thoughts on stilts.
5. **Show specifics, cut filler.** Replace vague labels (`robust`, `effective`, `significant`, `comprehensive`) with numbers, names, mechanisms, or 2–3 observable details. Assume a first draft can lose 10–30% without losing meaning (`2nd Draft = 1st Draft - 10%`, King).
6. **Vary rhythm on two scales (Landon, Stevenson).** Mix short crisp lines with longer, controlled cumulative sentences built on free modifiers. Prose should flow in *steps*, never trot into singsong meter or wooden uniformity.
7. **Earn the next sentence (Saunders, Halbert).** Link ideas with `"because"` and natural pivots — not `"and then"` or robotic transition stacking. Put the strongest word or turn at the end of sentences and paragraphs.
8. **Design for skimmers *and* readers (Edwards, King).** Meaningful headings, short airy paragraphs (2–5 lines by default), crisp tables/bullets where comparison helps. If someone reads only title, headings, bold lines, and closing, the main argument should still stand.
9. **Respect the reader's intelligence (Klinkenborg, Chekhov).** Do not over-explain, lecture, or flag your own jokes/irony. Leave clean gaps; let readers connect dots they can see.
10. **Stop when done (Zinsser).** No pasted-back `"In conclusion, we discussed..."` summary paragraph. End on a sharper restatement, a next implication, or a clean full stop.

---

## Step 3 — Anti-AI-Bot Ban List (Zero Tolerance)

Delete or rewrite these on sight in any prose draft:

- **Throat-clearing:** `It is worth noting`, `It should be pointed out`, `In this guide we will`, `Let me explain`, `In sum`, `Overall`.
- **Nervous front transitions:** `In fact,`, `Indeed,`, `Moreover,`, `Furthermore,`, `Additionally,`, `However,`, `Thus,`, `Therefore,`, `On the one hand / On the other hand`.
- **Qualifier leeches:** `somewhat`, `rather`, `very`, `quite`, `a bit`, `sort of`, `kind of`, `pretty much`, `arguably`, `decidedly`, `distinctly`, `simply`, `just`, `easily`.
- **AI/corporate buzzwords:** `delve`, `tapestry`, `underscore`, `pivotal`, `realm`, `nuanced`, `testament`, `landscape`, `game-changer`, `unlock`, `elevate`, `crucially`, `robust`, `seamless`, `comprehensive`, `leverage`, `utilize`, `facilitate`, `implement`, `prioritize`, `finalize`, `and/or`.
- **Woolly jargon (Quiller-Couch):** `case`, `instance`, `character`, `nature`, `condition`, `with regard to`, `in connection with`, `as to whether`.
- **Mechanical bot syntax:** repeated `"It's not just X — it's Y"` contrasts, forced rule-of-three lists, em-dash spam, synonym-cycling (`elegant variation` — just repeat the clearest noun), meaningless `while` gluing unrelated facts, exclamation-point hype, and clichés (`paves the way for`, `goes hand in hand with`, `opens the door to`).

---

## Step 4 — Know When NOT to Mix Genres

- **Do not** bring persuasion hooks, withheld answers, scapegoats, agitation, or mystery into specs, runbooks, error messages, or raw logs. Literal clarity wins there.
- **Do not** flatten essays, narratives, or persuasive pages into sterile aerospace-manual bullets. Use voice, cadence, analogy, and emotional stakes where the reader benefits from them.
- **Analytical neutrality:** `references/persuasion-and-psychology.md` catalogs persuasion and manipulation mechanics neutrally so you can both apply them effectively and diagnose them in third-party text.

---

## Step 5 — Mandatory Pre-Save Revision Pass

Before writing the final file (or finishing an edit), run `references/revision-checklist.md`:

1. Check title, opening line, skimmable spine, and ending.
2. Cut 10–30% of clutter and purge every Anti-AI-Bot hit above.
3. Scan one sentence per line for flat lengths, repeated openers, or nested-parenthesis knots.
4. Read for ear and energy (Saunders's P/N meter): sharpen or cut every line where attention sags.
5. Verify **untouchables** were left exact: code blocks, inline code, identifiers, CLI flags, file paths, quoted errors, YAML frontmatter keys, Obsidian `[[wikilinks]]`, and table delimiters.

---

## Reference Map (All One Level Deep)

- `references/clarity-and-style.md` — Zinsser, Strunk & White (4th & 1918), Klinkenborg, Fowler
- `references/sentence-and-rhythm.md` — Landon, Calvino, King, Stevenson
- `references/structure-and-argument.md` — Kane, Booth/Colomb/Williams, Quiller-Couch, Longinus, Schopenhauer
- `references/storytelling-and-voice.md` — Storr, Saunders, Longinus, King
- `references/persuasion-and-psychology.md` — Schwartz, Halbert, Edwards, Kennedy, Ariely, Blair Warren
- `references/revision-checklist.md` — Fast 4-pass pre-delivery audit
