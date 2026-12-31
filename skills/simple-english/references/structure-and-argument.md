# Structure, Argument & Intellectual Honesty

Grounded in Booth, Colomb & Williams (*The Craft of Research*, 4th ed.), Thomas S. Kane (*The New Oxford Guide to Writing*), Arthur Schopenhauer (*The Art of Literature*), Arthur Quiller-Couch (*On the Art of Writing*), and Longinus (*On the Sublime*).

Load this file for reports, briefs, research notes, RFCs, memos, and long analytical essays that explain, compare, or argue.

## Contents
1. [Architect Before Drafting](#1-architect-before-drafting-schopenhauer-booth-et-al)
2. [Reader-Centered Architecture](#2-reader-centered-architecture-kane-booth-et-al)
3. [The 5-Part Argument Core](#3-the-5-part-argument-core-booth-et-al)
4. [Chapter 17 Two-Pass Sentence Surgery](#4-chapter-17-two-pass-sentence-surgery-booth-colomb--williams)
5. [Honest Visuals & Tables](#5-honest-visuals--tables-booth-et-al)
6. [Purging Jargon & False Elevation](#6-purging-jargon--false-elevation-quiller-couch-schopenhauer-longinus)

---

## 1. Architect Before Drafting (Schopenhauer, Booth et al.)

Schopenhauer divides writers into three kinds: those who write without thinking, those who think *while* writing, and those who **think before writing**. Plan the architecture first so you do not stick sentences together blindly like a coral reef.

Before drafting any analytical or instructional document, lock the **Topic -> Question -> *So What?*** triangle (Booth et al.):
- **Topic:** Narrow and concrete (prefer action-nouns like *conflict, trade-off, bottleneck, shift*).
- **Question:** A genuine *how*, *why*, or *whether*, not a trivial factual lookup.
- **Significance (*So what?*):** Two parts: the **condition** (what is unknown or broken) plus the **cost** (what the reader loses if it stays unresolved).

**Title last (Booth et al., Schopenhauer):** Treat the title like an address on a letter: exact, laconic, carrying core terms (`Core Subject: Specific Angle`), never a cute mystery label on a reference doc.

---

## 2. Reader-Centered Architecture (Kane, Booth et al.)

- **Never write a diary of your research** or copy the order of your source tabs. Arrange sections for the reader: simple -> complex, familiar -> unfamiliar, prerequisite first, least -> most contestable, or decision-first.
- **Openings (`Context -> Problem -> Response`):**
  1. Brief shared ground (`Context`).
  2. What breaks, costs, or surprises (`Problem`).
  3. Your claim, answer, or roadmap (`Response`) at the **end** of the opening.
  - Delete dictionary definitions, *"Since the dawn of time..."*, *"In this document we will discuss..."*, and prompt echoes.
- **Paragraph movement (Kane):**
  - Place each paragraph's main claim at the **start or end**, never buried in the middle.
  - Pick a deliberate movement per paragraph: **illustration** (claim -> concrete examples), **comparison/contrast** (point-by-point or block), **cause/effect**, or **concession -> refutation**.
  - Thread consistent core terms from thesis through headings and body sections.
- **Graceful transitions & dismantling scaffolding (Kane):**
  - Link paragraphs by echoing a key concept word or `this + noun` (`These limits`, `That delay`), never ambiguous bare `this` or stiff `Moreover/Furthermore`.
  - Delete draft scaffolding (`"Let me explain..."`, `"The section that follows will examine..."`) once the structure carries itself.
- **Closings (Kane, Booth et al.):**
  - Never paste the intro back in as `"In summary, we covered..."`.
  - Restate the conclusion more sharply, state the *next* implication (new *So what?*), or name what remains open. Snap shut on a short firm line or circle back to your opening image.

---

## 3. The 5-Part Argument Core (Booth et al.)

1. **Claim:** Specific, falsifiable, and properly scoped (fact, definition, cause, evaluation, or action). Flip it negative: if the opposite sounds absurd or trivial, sharpen the claim.
2. **Reasons:** Conceptual `because` assertions that form your section outline.
3. **Evidence:** Shared bedrock data, primary sources, measurements, or exact quotes. Never confuse reasons with evidence, or secondary retellings (*"a plaster cast of a cast"*, Schopenhauer) with primary facts. **Frame every quote, table, or chart** with one sentence telling the reader what to notice.
4. **Acknowledgment & response:** Surface the strongest counterexample, rival cause, or scope limit proactively. Answer with reasoned trade-offs rather than sneers. Hiding known flaws ruins trust.
5. **Warrants:** State the bridging rule (`When X holds, Y follows`) whenever readers come from another field, the link is novel, or skepticism is high.

---

## 4. Chapter 17 Two-Pass Sentence Surgery (Booth, Colomb & Williams)

Do **not** run these rules while drafting first thoughts (they tie drafts in knots). Apply them during **revision** on every dense or clunky paragraph. Almost all sentence clarity lives in just two zones: the **first 6 to 7 words** and the **last 4 to 5 words** of every clause.

### Pass A: Opening 6 to 7 Words (Subjects, Verbs, Old Info)
1. Underline the first 6 to 7 words of every main and subordinate clause.
2. Check three tests:
   - **Characters as subjects:** Is the grammatical subject a real actor or central concept, not an abstract nominalization?
   - **Actions as verbs:** Does the main verb name a specific action instead of empty `have`, `make`, `do`, `be`, or `occur`?
   - **Old before New:** Does the clause start with information the reader already knows from the previous sentence? *(This rule beats active voice when they conflict: use passive deliberately to keep familiar info in the subject slot.)*

### Pass B: Closing 4 to 5 Words (New Info & Complexity Last)
3. Underline the final 4 to 5 words of each clause.
4. Push **three things to the end**: new technical terms, long complex phrases, and the concept you plan to develop in the next sentence.

### Worked Chapter 17 Surgery
- *Before (abstract subject, nominalized action, new info dumped early):*
  `The implementation of strict rate-limiting policies by gateway operators resulted in a reduction of downstream cascade failures during traffic spikes.`
- *After (real character first, action as verb, complexity/impact last):*
  `When gateway operators enforced strict rate limits, they stopped traffic spikes from triggering downstream cascade failures.`

- **One thought at a time (Schopenhauer):** Break apart sentences stuffed with nested parentheses and cross-clauses *"like a box of boxes."* They tax working memory instead of judgment.
- **True brevity, not riddle-compression (Schopenhauer):** Cut redundant words, yet keep the logical links that prevent misreading.

---

## 5. Honest Visuals & Tables (Booth et al.)

- Put descriptive, spin-free titles above tables and captions below figures.
- Sort rows by meaning (rank, sequence, or delta), never blind alphabetical order.
- Round off meaningless decimal precision; place totals at bottom or right.
- Avoid pie charts for exact comparisons, 3D bars, truncated y-axes, and dual-axis fake correlations.

---

## 6. Purging Jargon & False Elevation (Quiller-Couch, Schopenhauer, Longinus)

### Quiller-Couch's Jargon Blacklist (rewrite woolly usage on sight)
- **Abstract sponge nouns:** `case`, `instance`, `character`, `nature`, `condition`, `degree`, `order`, `quality`, `persuasion`, `such` *(when used as vague padding like `in the case of` or `of a complex nature`; keep exact technical terms like `edge case` or `race condition`)*.
- **Evasive prepositional dodges:** `with regard to`, `as regards`, `in respect of`, `in connection with`, `relative to`, `as to whether`, `according as to whether`.
- **Cowardly abstract verbs (Schopenhauer):** Replace evasive verbs (`to condition`, `to impact`, `to relate to`, `to involve`) with honest causal verbs (`causes`, `blocks`, `raises`, `cuts`, `forces`).
- **Common words for uncommon thoughts (Schopenhauer):** Never put ordinary points on stilts.
- **Murder your darlings (Quiller-Couch):** Cut any paragraph you kept only because you admired your own phrasing.

### Elevation Without Bombast (Longinus)
- **Hide the craft:** Visible rhetorical tricks trigger skepticism; a figure works best *"when it appears in disguise."*
- **Fuse only the vital details:** Reject patch-and-gap filler that pads weak points.
- **Avoid the four failures of false height:** *bombast* (swelling past the subject), *puerility* (cute over-polish), *false sentiment* (unearned drama), and *frigidity* (forced cleverness).
- **Prefer homely exact words** whenever they hit harder than lofty ones, and never announce in advance how persuasive or insightful your argument will be.
