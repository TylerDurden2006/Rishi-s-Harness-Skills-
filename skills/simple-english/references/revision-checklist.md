# Revision & De-Bot Checklist

Run this 4-pass audit before saving any prose or Markdown file. Pair the deterministic script with human judgment: the script catches mechanical slop, while your ear catches dead prose.

---

## Pass 0: Deterministic Audit Script (5 Seconds)

Run the bundled auditor using the full quoted path to `<skill-dir>/scripts/prose_audit.py` and the matching `--mode` (`technical`, `report`, `essay`, `narrative`, or `persuasive`; use `python3` if `python` is unavailable):

```bash
python "<skill-dir>/scripts/prose_audit.py" "path/to/file.md" --mode report
```

- **Fix every genuine `ERROR`** (`ai-slop`, `weak-opening`, `summary-closing`, repeated `bot-syntax`, severe `bullet-vomit`, severe `emdash-spam`).
- **Inspect every `WARNING` with judgment** (`crutch`, `front-transition`, `qualifier-leech`, `emdash-cluster`, `exclamation-hype`, `wall-of-text`, `tangled-sentence`, `flat-rhythm`, `uniform-run`, `repeated-opener`, `nominalization-bloat`, `expletive-openers`, `list-overload`). Fix real clutter; leave deliberate craft or literal domain terms untouched.
- **Note on callouts:** The script skips `>` blockquotes and Obsidian callouts (`> [!note]`, `> [!tip]`). Audit any prose you authored inside callouts manually.

---

## Pass 1: Purpose, Spine & Markdown Layout (20 Seconds)

- Does the register match **this** reader and mode (no sales hooks in specs; no sterile bullet-walls in essays)?
- Does the title clearly name the subject or argument?
- Does sentence 1 start at the real content, answer, or change (zero throat-clearing warmup)?
- **Kill bullet-vomit:** Are explanations written as real, airy paragraphs (2 to 5 lines) instead of stacked `- **Bold Label:** ...` bullets? *(Exceptions: API parameter lists, glossaries, or short sales benefit stacks.)*
- **Secondary reading path (Edwards):** If someone scans only title, headings, lead lines, tables, and the final line, does the full argument hold?
- **Stop when done (Zinsser):** Delete any pasted-back `"In conclusion, we discussed..."` recap.

---

## Pass 2: Cut 10 to 30% & Purge Bot Habits (Zinsser, King, Fowler, Klinkenborg)

- Cut every word, qualifier (`somewhat`, `rather`, `very`, `quite`, `a bit`, `arguably`), and clause that adds no new work (`2nd Draft = 1st Draft - 10%`).
- Delete Tier-1 AI clichés (`delve`, `tapestry`, `testament to`, `game-changer`, `paradigm shift`, `ever-evolving`, `navigate the complexities`, `serves as a reminder`).
- Trim AI-overused fillers (`pivotal`, `underscore`, `seamless`, `unlock`, `elevate`, `realm`, `nuanced`, `crucially`, `meticulous`, `foster`, `holistic`, `myriad`, `streamline`, `bolster`, metaphorical `landscape`), corporate verbs (`utilize`, `leverage`, `facilitate`, `finalize`), and woolly Quiller-Couch phrases (`in the case of`, `with regard to`, `of a ... nature`).
- Trim nervous front transitions (`Moreover,`, `Furthermore,`, `Additionally,`, `Indeed,`, `In fact,`, `However,`). Delete first; if a real contrast stays needed, prefer `But`, `Yet`, or `Still`.
- Kill mechanical bot syntax: repeated `"It's not just X — it's Y"` or `"It's not X. It's Y."` contrasts, forced rule-of-three padding, synonym-cycling (`elegant variation`), meaningless `while`, and em-dash overuse (`<= 1` per paragraph; `<= 1.0/100w` in technical/report/essay, `<= 1.2/100w` in narrative/persuasive).

---

## Pass 3: Concrete, Active & Honest (Booth/Williams Ch. 17, Strunk & White)

- **First 6 to 7 words of key clauses:** Concrete character as subject? Specific action as verb (not `-tion/-ment/-ity` nominalizations)? Familiar (**Old**) info first?
- **Last 4 to 5 words of key clauses:** New info, technical terms, and heavy **Complexity Last**?
- **Modifier hygiene:** Parallel items in parallel form (#19), related words kept together (#20), consistent pronoun and tense (Zinsser Unity).
- Every quote, table, or figure framed with one line telling the reader what to notice?
- Counterarguments, limits, or uncertainties stated plainly without timid wallpaper?

---

## Pass 4: Inner Ear, P/N Meter & Untouchables (Saunders, Landon, Stevenson)

1. **One-sentence-per-line scan (Klinkenborg):** Break metronomic sentence runs; mix crisp short hits with flowing cumulative sentences built on a tight base clause plus free modifiers.
2. **Read aloud / inner ear (Halbert, Stevenson):** Smooth every jaw-breaker, awkward echo, or singsong meter.
3. **P/N attention meter (Saunders):** Read fresh as a stranger, watching where attention leans Positive (**P**) vs. dips Negative (**N**); cut, tighten, or sharpen every **N** line with concrete detail.
4. **Untouchables check:** Verify byte-exact preservation of code blocks, inline code, identifiers, CLI flags, file paths, quoted errors, YAML frontmatter keys, Obsidian `[[wikilinks]]`, table delimiters, and verbatim quotes.
5. **Re-run `prose_audit.py`** to confirm zero genuine errors before finishing.
