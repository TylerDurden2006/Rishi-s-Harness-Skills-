---
name: blocked-page-recovery
description: "Use when a fetch fails: 403/429, paywall, WAF, bot wall."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Research, Archives, Wayback, Paywall, WAF, Fallback]
    related_skills: [grounded-citations]
---

# Blocked-Page Recovery

When a page won't fetch — 403/429, Cloudflare "Just a moment...", a paywall,
or a bot-detection interstitial — don't give up and don't loop on the same
URL. Third-party services often hold a **copy** of the page. Work down this
ladder, cheapest first.

## The ladder

```
1. Wayback Machine  — archive.org "available" API  (snapshot + timestamp)
2. archive.today    — domain rotation: archive.ph → .md → .li → .is
3. Jina Reader      — only if JINA_API_KEY is set  (live server-side render)
4. API-first pivot  — look for /api/, /graphql, .json, or RSS on the same host
5. Real browser     — browser tool as the last, most expensive resort
```

Run it in one shot with the bundled script:

```bash
python3 scripts/recover_page.py "https://example.com/blocked-article" --json
```

The script tries each route in order, validates every body (see "Fake
successes" below), and prints the first genuine hit with its provenance.

## Provenance discipline (non-negotiable)

Every recovered copy carries a provenance you MUST preserve when citing:

| Route | Provenance | How to cite |
|-------|-----------|-------------|
| Wayback / archive.today | `snapshot` | Cite WITH the snapshot date: "as archived 2026-08-06". Never present a snapshot as the live page — it may be stale. |
| Jina Reader | `live` | Server-side re-render of the live page; cite normally. |
| Live fetch / browser | `live` | Cite normally. |

If the user needs *current* data (prices, availability, breaking news), a
snapshot is context, not an answer — say so explicitly and note its age.

## Manual routes

### 1. Wayback Machine (best provenance, try first)

```bash
# Discovery: returns closest snapshot URL + timestamp as JSON
curl -sL "https://archive.org/wayback/available?url={URL}"

# Fetch the ORIGINAL BYTES — note the id_ suffix before the URL
curl -sSL "https://web.archive.org/web/<timestamp>id_/<original-url>" -o out.bin
```

**`id_` is mandatory for binaries.** Without it Wayback returns its own HTML
wrapper — a rewriter toolbar around the payload — so a file saved as `.pdf` is
really a few hundred KB of HTML. `file` then reports "HTML document" and
`pdftotext` reports zero words, which reads as a corrupt download. Append `id_`
immediately after the timestamp, before the `/https://…`, to stream the archived
bytes untouched.

**archive.org rate-limits its byte endpoints separately from the JSON API.**
The `available` API can answer 200 with a valid snapshot while the `id_` fetch
answers 429 with a ~600-byte body. That is not a missing snapshot: sleep 40–60 s
and retry the same timestamp. Gate the result with `file <path>` before parsing,
and treat any text/HTML report on a URL ending `.pdf` as the wrapper rather than
the document.

For enumerating many snapshots (or recovering deleted pages), the CDX index:

```bash
curl -sL "https://web.archive.org/cdx/search/cdx?url={URL}&output=json&limit=10"
```

CDX intermittently returns 503 under load — if it does, fall back to the
`available` API; don't retry-hammer it.

Works for: any publicly crawled URL. Fails for: robots-blocked sites,
never-crawled URLs, JS-only SPAs (snapshots don't render).

### 2. archive.today (paywalls, deleted content)

User-submitted archives — often has paywalled news articles Wayback lacks.
Rate-limits aggressively (429) and rotates domains, so iterate:

```bash
for d in archive.ph archive.md archive.li archive.is; do
  curl -sL --max-time 20 "https://$d/newest/{URL}" -o ~/.hermes/cache/scratch/page.html \
    -w "%{http_code}" && break
done
```

**Validate the body, not the status code** — a 429 still ships several KB of
rate-limit HTML that looks like a success to a size check alone.

### 3. Jina Reader (requires JINA_API_KEY)

`r.jina.ai` re-renders the live page in a real browser server-side and
returns markdown. Anonymous access is dead (401 → Turnstile); a key is
required:

```bash
curl -s -H "Authorization: Bearer $JINA_API_KEY" "https://r.jina.ai/{URL}"
```

Handles JS SPAs that archives can't. Skip this route entirely when the env
var is unset.

### 4. API-first pivot

WAFs protect the HTML surface far more aggressively than the data endpoints
behind it. After 2-3 blocked attempts on a site, stop fighting the HTML and
look for:

- `/api/...`, `/graphql`, or `.json` variants of the page URL
- An RSS/Atom feed (`/feed`, `/rss`, `<link rel="alternate">` in any copy
  you did recover)
- A sitemap (`/sitemap.xml`) revealing canonical URLs that may not be gated

## Fake successes — routes that LIE

These return HTTP 200 with a plausible body that is NOT the page. The script
rejects them automatically; reject them manually too:

- **Google Cache is dead** (since mid-2024). `webcache.googleusercontent.com`
  returns 200 + tens of KB, but it's a Google Search interstitial with a JS
  redirect, not a cache. Never use it.
- **AMP caches** (`*.cdn.ampproject.org`) mostly return a ~300-byte
  `<title>Redirecting</title>` meta-refresh stub pointing back at the
  original (blocked) URL. Treating that as success creates a fetch loop.
- **Rate-limit bodies**: archive.today 429 pages are multi-KB HTML. Check for
  the target's actual content (title words, expected strings), not just size.

Detection heuristics the script applies: body under a per-route byte floor;
meta-refresh/JS-redirect stubs whose target is the original host; interstitial
titles ("Just a moment", "Redirecting", "Google Search", "Attention Required").

## Per-IP blocks are not per-page blocks

Before spending retries on a 429, decide which kind of block it is. An
intermittent or challenge-shaped response is per-page: back off, rotate headers,
re-request. A hard, immediate, identical rejection across every route to the
same host — differing only in URL path, headers, or client identity — is the
egress IP being blocked, and no amount of retrying clears it, because every
attempt presents the same IP. Rotate hosts or subdomains, change egress (a hosted
scraper or proxy with its own IP), or ask the user for a network that is not
blocked.

Confirm with a single request before committing to a long retry loop:

```bash
curl -sS -o /dev/null -w '%{http_code}\n' -H 'User-Agent: Mozilla/5.0' "<blocked-url>"
```

If the rejection body names the network ("your computer or network may be
sending automated queries"), treat it as an IP block and stop hammering. Escalate
to a different egress rather than lowering the request rate — rate is the cause
only when the block appeared after a burst from an otherwise-working IP.

## Tool-side false blocks (SSRF / NAT64 networks)

On some networks (notably NAT64), `web_extract` can refuse a public URL with
"Blocked: URL targets a private or internal network address" even though the host
resolves fine. That is a client-side misclassification, not a site block:

- **Confirm with curl first.** `curl -sS -o /dev/null -w '%{http_code}\n' "<url>"` returns the
  real status. A 200 means the page is reachable and the tool's block is spurious.
- **Fetch with curl** (for HTML/PDF) or the `browser` tool (for JS-rendered pages) and parse
  the saved bytes locally (e.g. `pdftotext` for PDFs). Do not retry `web_extract` on the
  same URL — it will keep refusing.
- **Do not treat the refused URL as unreachable** when writing up sources; cite it normally
  and note the fetch route if provenance matters.

## Proxy relays: don't

Generic "web proxy" relays are man-in-the-middle by construction. Never send
cookies or Authorization headers through one, and don't use them for anything
the user will rely on — provenance is unverifiable. Prefer archives, which at
least timestamp their copies.
