# Clarity, Plainness & Anti-Clutter

Grounded in William Zinsser (*On Writing Well*), Strunk & White (*The Elements of Style*, 4th ed. & 1918 original), Verlyn Klinkenborg (*Several Short Sentences About Writing*), and H. W. & F. G. Fowler (*The King's English*).

Load this file when a draft feels bloated, foggy, stiff, bureaucratic, or unmistakably AI-generated.

## Contents
1. [Strip Before Polishing](#1-strip-before-polishing)
2. [Unity & Technical Structure](#2-unity--technical-structure-zinsser)
3. [Nouns, Verbs & Structural Precision](#3-nouns-verbs--structural-precision-strunk--white-fowler)
4. [Fowler's Five Vocabulary Rules](#4-fowlers-five-vocabulary-rules)
5. [Kill Qualifier Disease](#5-kill-qualifier-disease)
6. [Volunteer Sentences & Bot Habits](#6-volunteer-sentences--bot-habits)
7. [Worked Clarity Surgeries](#7-worked-clarity-surgeries)

---

## 1. Strip Before Polishing

Clear prose comes from subtraction, not ornament. *"There is no style store"* (Zinsser): style appears once you clear away the clutter hiding your thought.

- **The Brackets Test (Zinsser):** Put imaginary brackets around every word, adverb, qualifier, or sentence that adds no new work, then cut it. Most first drafts shrink 20 to 40% without losing meaning.
- **Cut warmup paragraphs (Zinsser):** Drafts routinely open with two or three stiff paragraphs of throat-clearing before the real thought starts. Delete them and begin at the live point.
- **Delete knots instead of patching them (Klinkenborg):** *"Every word is optional until it proves to be essential."* When a sentence tangles itself, do not shuffle its clauses. Delete it and state what you actually meant from scratch.
- **Watch keyboard bloat (White):** Fast typing encourages loose padding. Read back strictly to cut.

| Bloated phrasing | Direct replacement |
|---|---|
| `at this point in time` | `now` |
| `due to the fact that` / `owing to the fact that` | `because` |
| `in spite of the fact that` | `though` |
| `the question as to whether` / `as to whether` | `whether` |
| `in many cases` | `often` |
| `with the possible exception of` | `except` |
| `in the event that` | `if` |
| `he totally lacked the ability to` | `he couldn't` |
| `a period of unfavorable weather set in` | `it rained every day for a week` |
| `there were a great number of dead leaves lying on the ground` | `dead leaves covered the ground` |

---

## 2. Unity & Technical Structure (Zinsser)

- **Unity is the anchor:** Before drafting, lock four variables and keep them steady so the reader feels safe hands at the helm:
  1. **Pronoun:** first person (`I`/`we`), second person (`you`), or third person. Never drift back and forth mid-section.
  2. **Tense:** stay in one primary tense (Strunk & White #21 applies this strictly to summaries too).
  3. **Mood/attitude:** casual peer, crisp analyst, or brisk instructor. Pick one register.
  4. **Scope:** decide how much ground the piece will cover, then refuse tangents outside that frame.
- **The Lead and the Ending:** Sentence 1 has one job: pull the reader into sentence 2. Give the final line nearly as much care as the first. Never build a "mirage ending" that keeps concluding for three extra paragraphs.
- **The Upside-Down Pyramid (Zinsser's rule for science & complex explainers):** When explaining an unfamiliar scientific or technical concept to a broader audience, do not open with a heavy abstract overview. Start at the narrow point of the pyramid with ONE concrete fact any reader can grasp, broaden it in sentence 2, widen it in sentence 3, and expand upward into implications. *(For operational specs, runbooks, and RFCs read by practitioners, stay answer-first / BLUF instead.)*
- **Drop institutional disguise:** Even in business or engineering memos, write like a real person talking to another person, not a faceless committee hiding behind passive abstractions.

---

## 3. Nouns, Verbs & Structural Precision (Strunk & White, Fowler)

Weak prose leans on abstract nouns, linking verbs (`is/was/are`), and modifier clutter. Strong prose puts concrete actors beside active verbs and places words in clear physical order.

- **Clear away "noun rubbish" (Fowler):** Unpack `-tion`, `-ment`, `-ity`, `-ness` chains and empty frames (`there is`, `the fact that`) into people, objects, and actions.
- **Active voice by default (#14):** Avoid stacked passives (*"Gold was not allowed to be exported"*) and nominalized passive subjects (*"A survey of this region was made"* -> *"We surveyed this region"*). Keep passive only when the actor is irrelevant or **Old before New** flow needs it.
- **Positive form (#15):** State what *is* rather than circling around what is not (*"not very often on time"* -> *"usually late"*; *"did not remember"* -> *"forgot"*).
- **Paragraph as the unit of composition (#13):** Give each distinct topic or beat its own paragraph. Neither scatter isolated one-line fragments nor pack three unrelated arguments into one block.
- **Express coordinate ideas in parallel form (#19):** Match grammatical shapes across lists and comparisons so the reader's eye glides instead of stumbling.
- **Keep related words together (#20):** Place modifiers right next to the word they modify. Bad placement creates comic or subtle ambiguity (*"He noticed a large stain in the rug that was right in the center"* -> *"He noticed a large stain right in the center of the rug"*).
- **Place emphatic words at the end (#22):** Put the newest, heaviest, or sharpest idea at the end of the sentence.
- **Write with nouns and verbs, not adjectives and adverbs (White):** Cut redundant modifiers (`blared loudly`, `clenched tightly`, `completely destroyed`, `unexpected surprise`).

---

## 4. Fowler's Five Vocabulary Rules

Apply in order of priority:

1. **Familiar word** over the far-fetched (`perhaps`, not `perchance`; `happen`, not `transpire`).
2. **Concrete word** over the abstract (`rain`, not `precipitation event`).
3. **Single word** over circumlocution (`received`, not `made the recipient of`).
4. **Short word** over the long (`use`, not `utilize`; `help`, not `assistance`; `many`, not `numerous`; `try`, not `attempt`; `called`, not `referred to as`; `faced`, not `envisaged`).
5. **Saxon over Romance** (weakest rule). Never force clunky fake-old English; let familiarity break ties.

---

## 5. Kill Qualifier Disease

> *"Rather, very, little, pretty — these are the leeches that infest the pond of prose, sucking the blood of words."* — E. B. White
> *"Any one who hopes to write well had better begin by abjuring somewhat altogether."* — H. W. & F. G. Fowler

Cut timid wallpaper qualifiers: `somewhat`, `rather`, `quite`, `very`, `a bit`, `sort of`, `kind of`, `pretty much`, `arguably`, `decidedly`, `distinctly`, `eminently`, `in a sense`.

- Reserve modals (`would`, `should`, `could`, `may`, `might`) for real conditions or genuine uncertainty, never polite hedging.
- Drop attitude-announcers (`surprisingly`, `interestingly`, `predictably`, `obviously`, `of course`). Present the sharp fact and let the reader feel the surprise.

---

## 6. Volunteer Sentences & Bot Habits

Klinkenborg names the exact ancestor of LLM slop **"volunteer sentences"**: perfunctory, statistically average sentences that offer themselves when the writer looks past the sentence toward a vague intention. Treat every first-thought phrasing with suspicion.

- **Logical indicators (Klinkenborg):** Front-loaded connectors (`Moreover,`, `Furthermore,`, `However,`, `Therefore,`, `Thus,`, `Indeed,`, `In fact,`, `On the other hand,`) *"take the reader's head between their hands and force her to look where they want her to."* Delete them first and test whether the contrast or sequence already reads clearly across the silence. When you truly need a turn, prefer `But` over `However` (beginning a sentence with `But` is clean English).
- **Elegant variation / synonym-cycling (Fowler, Zinsser):** Rotating `the founder` -> `the executive` -> `the visionary` -> `the entrepreneur` to avoid repeating a noun sounds juvenile and confuses the reader. Repeat the clearest exact noun.
- **Meaningless `while` (Fowler):** Never glue two unrelated facts together with fake contrast (`Service A runs on Go, while Service B uses Postgres`). Write two clean sentences.
- **Tautologies (Fowler):** Cut double-ups (`continue to remain`, `lonely isolation`, `mutual cooperation`, `if and when`, `unless and until`, `both ... equally`, `very unique`).
- **Fake breeziness (Zinsser, White):** Skip forced chumminess (`you see`, `believe you me`, hype exclamation marks). Clean control reads warmer than folksy filler.

---

## 7. Worked Clarity Surgeries

**1. Noun rubbish + passive + warmup:**
- *Before:* `It should be pointed out that evaluative procedures for the deployment objectives were established in connection with acceptable latency criteria.`
- *After:* `We will check deployment latency against our 120 ms target at the end of each week.`

**2. Broken modifier placement + negative form + qualifiers (Strunk & White #15, #20):**
- *Before:* `The team did not very often remember to update the config file in production that caused rather significant outages.`
- *After:* `The team repeatedly forgot to update the production config file, causing major outages.`

**3. Nervous transitions + synonym-cycling (Klinkenborg, Fowler):**
- *Before:* `Redis caches hot sessions in memory. Moreover, the in-memory store evicts cold keys automatically. However, this caching layer cannot replace durable storage. Therefore, the database remains the source of truth.`
- *After:* `Redis keeps hot sessions in memory and evicts cold keys on its own. It never replaces durable storage; Postgres stays the source of truth.`

**4. One-sentence-per-line diagnostic (Klinkenborg):**
Temporarily put each sentence on its own line during editing. Identical lengths, repeated openers (`The`, `This`, `It`, `There`), passive stacks, and `-tion` clusters jump off the screen immediately.
