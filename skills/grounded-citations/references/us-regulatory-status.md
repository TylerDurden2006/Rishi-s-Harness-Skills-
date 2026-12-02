# Grounding a claim in a US regulation that is actually in force

A regulation can be published, numbered, and quotable while being suspended, temporary, or
unenforced. Treat "the section exists on eCFR" as the start of verification, not the end of it.

## 1. Fetch the section text directly

The eCFR renderer endpoint returns the section body as HTML and needs no key:

```
https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-{N}?part={PART}&section={SECTION}
```

```python
import re, urllib.request
UA = {"User-Agent": "Mozilla/5.0", "Accept": "text/html"}
url = "https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-49?part=390&section=390.19"
html = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=45).read().decode()
text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()
```

The `/api/versioner/v1/full/{date}/title-{N}.xml` form returns **HTTP 406** to a plain client. If a
versioner call fails, switch to the renderer rather than concluding the section is unavailable.

## 2. Check the section for a `T` suffix and read the editorial note

eCFR publishes some sections as `390.19T` — the `T` marks a **temporary** section — while the
permanent `390.19` carries an editorial note such as *"§ 390.19 was suspended, effective Jan. 14,
2017 … the suspension was lifted, § 390.19 was amended, and the section was again suspended
indefinitely."*

Consequences to check before quoting:

- **Which section is operative.** Fetch both the numbered section and its `T` counterpart. The one
  covering your subject may be the temporary text.
- **Whether your quoted sentence survives.** The most quotable line is often in the *suspended*
  section. Verified instance: *"will have its USDOT Number deactivated and will be prohibited from
  conducting transportation"* appeared only in the suspended 390.19(g)(2); the operative 390.19T
  carried a weaker consequence clause. Quoting the suspended sentence as live law is a fabricated
  claim built on a real citation — the worst kind, because every URL checks out.
- **Subject scope drift.** After amendment a section can be narrowed to one class of regulated party
  (Mexico-domiciled carriers, in that instance). Always read the section *heading*, not just the
  paragraph.

## 3. A rule in force is not a rule enforced

The CFR and the agency's enforcement posture are two different facts. Regulators suspend
enforcement, deactivation, or penalty collection during system migrations for months, usually on a
registration or "resources hub" page rather than in the Federal Register — and often with **no end
date**.

Check the agency's own operational page before assuming the clock runs. Verified instance: the
biennial-update obligation stayed on the books while FMCSA's registration page (last updated
2026-09-10) suspended *enforcement of biennial updates and the inactivation of USDOT Numbers* for
every due date on or after 2026-06-01, indefinitely. The rule was real; the consequence was not.

## 4. Confirm status changes through the Federal Register API

```
https://www.federalregister.gov/api/v1/documents.json?conditions[term]=<phrase>&conditions[publication_date][gte]=YYYY-MM-DD
```

Returns JSON with `title`, `publication_date`, `citation`, `effective_on`. Use it to find stays,
withdrawals, delays, and corrections. An empty result is evidence of absence only for the term you
searched — search the rule name, the docket phrase, and the agency abbreviation separately.

## 5. Report the status chain, not just the quote

For any load-bearing regulatory claim, state all four and cite each:

1. the section as published (with its `T`/suspension status),
2. the operative text for the party in question,
3. any enforcement suspension or stay, with its date and coverage,
4. the penalty schedule, and whether the current year's inflation adjustment actually issued.

A penalty figure is a claim in its own right: agencies sometimes cancel an annual adjustment, so
"the 2026 amount" may be the 2025 figure. Check the penalty page's effective date before quoting a
number, and say which year it belongs to.

## Pitfalls

- **Quoting the first Google result's paraphrase of a CFR section.** Fetch the section text.
- **Citing an NPRM, bill, or proposed rule as an obligation.** Check the instrument type in the
  Federal Register result before treating it as binding.
- **Reading a `T` section as a typo.** It is a real, load-bearing distinction.
- **Concluding "no such rule" from one empty Federal Register query.** Vary the search phrase.
- **Assuming the statutory maximum is the realistic exposure.** Statutory maxima are per violation
  per day; a realistic figure is a published enforcement outcome or a defensible violation count
  multiplied by the per-violation amount. Label a maximum-only claim `[MAX-ONLY]`.
