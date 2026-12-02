---
name: x-twitter-without-login
description: "Fetch X/Twitter posts without login: syndication, profile, archive routes."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Twitter, X, Scraping, Fallback, Research]
    related_skills: [blocked-page-recovery, grounded-citations]
---

# Reading X/Twitter without login

Verified working 2026-09-14 from this machine. The real browser gets HTTP 403
("Access to x.com was denied") and nitter-style mirrors (xcancel, lightbrd)
serve captcha walls — do not spend attempts on either.

## Route A — syndication API (token derived from the tweet id; fetch any known post)

The endpoint returns `{}` without a valid token — a bare call is NOT evidence
the post is gone.

```bash
# token = base36( (int(id)/1e15) * pi ), with every '0' and '.' stripped
python3 -c "
import math
d='0123456789abcdefghijklmnopqrstuvwxyz'
tid='TWEET_ID'
n=int(tid)/1e15*math.pi
ip=int(n); s=''
while ip: ip,r=divmod(ip,36); s=d[r]+s
f=n-int(n); o=''
for _ in range(24):
    f*=36; k=int(f); o+=d[k]; f-=k
print((s+o).replace('0','').replace('.',''))"
curl -s "https://cdn.syndication.twimg.com/tweet-result?id=TWEET_ID&lang=en&token=TOKEN"
```

Returns JSON: `text`, `created_at`, `favorite_count`, `user.screen_name`,
media URLs. Good for verifying a specific post's text + date.

**Pulling the attached image.** For a photo post, `mediaDetails[].media_url_https`
is the canonical image and `t.co` in `entities.media[].url` only redirects to the
post. `curl -L -o local.jpg "<media_url_https>"` gets the bytes. `photos[]` and
`mediaDetails[].sizes` duplicate the same asset — `original_info` carries the true
upload dimensions, which is worth reading: a 720x1280 portrait with no EXIF is a
re-encoded platform grab, not camera output. Hand the local path to any OCR or
vision step; do not pass the remote URL to a vision tool.

## Threads / profile slices — keyless Jina reader (last resort)

`curl -s "https://r.jina.ai/https://x.com/USER/status/ID"` returns a tweet's text, and on
`https://x.com/USER` the pinned post plus a slice of the recent timeline — the only keyless
way to see a thread or a profile glimpse. It is shared and rate-limited domain-wide, and can
be hard-blocked with a **dated** error:
`403 AbuseAlleviationError 40305 … blocked until <timestamp>`.
Read the timestamp and do not retry before it — and for a single tweet with a known ID,
switch to the syndication route above rather than waiting (it kept working in a session where
Jina was blocked outright for the whole domain).

## Route B — guest-token GraphQL (profile record + a capped timeline)

A guest token unlocks `UserByScreenName` and `UserTweets` for any public account:

```bash
curl -s -X POST "https://api.x.com/1.1/guest/activate.json" \
  -H "Authorization: Bearer <public web bearer>" -H "User-Agent: Mozilla/5.0"
# -> {"guest_token":"..."}   then send it as the `x-guest-token` header
```

`UserByScreenName` returns the real profile record — `rest_id`, followers, **`statuses_count`**
(the true lifetime post count: use it to sanity-check any archive's coverage), bio, join date.

**`UserTweets` is capped at ~100 posts for guests.** The response ends with
`TimelineTerminateTimeline` and carries **no cursor** — that is the cap, not a parse bug; a
larger `count` or a `maxPosition`/`position` parameter does not extend it. Other operations
(`SearchTimeline`, `TweetDetail`, `UserMedia`) answer **404** for a guest token even with a
correct query id — read 404 as access denial, not as a missing operation.

Query ids rotate, so never hardcode one: `pip install twscrape` and grep the package's
`api.py` for `OP_<Operation> = "<id>/<Name>"` (its `GQL_FEATURES` dict is the features payload
to send). Full headers, variable shapes and parsing: `references/profile-history-recovery.md`.

## Full profile history — enumerate from Wayback, fetch content by ID

For a whole year of a profile, split the job: **the archive enumerates ids, the syndication
endpoint (Route A) fetches content.**

1. Enumerate every captured status URL, **one month at a time** — a single wide CDX query
   silently truncates at ~5000 rows and its `resumeKey` paging is unreliable:
   `http://web.archive.org/cdx/search/cdx?url=twitter.com/USER/status*&fl=original,timestamp&collapse=urlkey&limit=8000&from=YYYYMMDD&to=YYYYMMDD`
2. Fetch each id's live content with the Route 2 token endpoint.
3. For ids that come back tombstoned, fetch
   `http://web.archive.org/web/<capture_ts>id_/https://twitter.com/USER/status/<ID>` — the
   archived payload for a status URL is the **X API v2 JSON**. Never take the first text field
   you find: collect `data.text`, `data.note_tweet.text`, `includes.tweets[*].text` and
   `includes.tweets[*].note_tweet.text`, then keep the **longest** — long-form posts are served
   clipped at ~280 chars in every plain `text` field, and the complete body usually survives only
   under a `note_tweet` (a real case: `includes.tweets[].text` = 276 chars while
   `includes.tweets[].note_tweet.text` = 734).

Use the `twitter.com/USER/status*` pattern — the `x.com/` form returns nothing. This is the
only complete route for an active account: logged-out timelines cap at ~100 posts, and a heavy
poster deletes a large share of their own output, so tombstones are normal and the archive
holds the only surviving copy. Report coverage numerically (days with >=1 post, total
reconstructed, how many exist only as archive copies) instead of implying you have everything.

### Finding a thread's replies in an enumerated id set — snowflake proximity

A thread's replies are separate status ids, so an enumeration alone does not say which ids
belong to one thread. Use id arithmetic instead of text search: snowflake ids increment by
~4.2e9 per second, so replies posted within minutes of the opener sit within ~6e10 of it.
Filter the enumerated set with `abs(int(id) - int(opener_id)) < 6e10` to pull a whole thread
(a ±5e5 window catches ~nothing — 1 id, not the 20-post thread).

The CDX `timestamp` column is the **crawl** time, not the post's creation time: a chain of
ids captured within the same handful of seconds is one crawl following a thread, not
rapid-fire posting. Get real `created_at` from the fetch step.

### Bulk sweeps — checkpointed background jobs, never foreground

Hundreds-to-thousands of ids will not fetch inside one foreground call (a ~400 s command
timeout kills the run mid-way, and nothing is saved unless the script checkpoints). Working
pattern:

1. Fetcher script: read the enumerated id list, append results to a JSON checkpoint,
   `save()` every ~25 records, skip ids already in the checkpoint (so a restart resumes),
   and print `progress N/total ok= fail=` lines with `flush=True`.
2. Launch with `terminal(background=true, notify=true)`. Two or three sweeps over different
   date windows can run concurrently against the syndication endpoint without tripping it.
3. Order newest-first (sort by capture timestamp desc) so the freshest content lands in the
   first minutes — never block on a full sweep before starting to use the corpus.
4. Classify failures by type before reacting: an `empty` response is a tombstone/deleted post
   (content verdict — do not retry; route to the archived payload), while exceptions/429/403
   are transient — keep a fails file and run a retry pass at the end. A run of early failures
   is not proof the route broke — check which class they are, and sample the successes.
5. Run the tombstone set as its own bulk RECOVERY pass as soon as a sweep drains: iterate the
   fails list, fetch `web.archive.org/web/<capture_ts>id_/…/status/<id>` per id, keep the
   LONGEST `text`/`full_text`/`note_tweet` string found anywhere in the payload, and checkpoint
   to its own JSON as a background job (~1.5–2 s/record paces cleanly at hundreds of records).
   Heavy-pruning accounts run 30–50% deleted in some era-windows — budget the recovery pass
   from the start and report coverage as 'N live + M recovered', never as a failure count.
   Dump the fails list at each checkpoint, not only at completion, so the recovery pass can
   start on drained windows while other sweeps still fetch. Ready-made:
   `scripts/recover_tombstones.py <fails.json> <ids.json> <out.json> [username]`.

## Logged-in personal-session route (parent-only)

When the user explicitly asks to audit their own X activity, use the user's chosen local Chrome through Browser Use remote debugging. Do not substitute Comet, another browser profile, or a new unauthenticated session unless the user requests it. The parent alone owns the logged-in session; sub-agents are terminal-only and must record any logged-in dependency as `NEEDS-SESSION` rather than opening the account themselves.

Capture only visibly public activity in the authorized surface: posts, public searches, public bookmarks, visible history, and timeline/following posts. Never inspect DMs, passwords, private messages, private account data, or unrelated personal information. Store raw captures and coverage notes in the research lab outside the vault until the user approves writing to the vault.

For each captured status, record the author, status URL/ID, visible text, date, source surface, and whether it is a post, bookmark, search result, or interaction. Pagination is required for any completeness claim: visible history is a sample, not the user's entire X history. X posts are idea seeds, not market evidence; independently test each thesis before it enters an opportunity or forecast ranking.

Verify route identity before harvesting: inspect the loaded URL, account/handle, and page title after navigation. A requested route such as `/history` or `/i/following` can resolve to an unrelated profile, an error page, or an empty shell. If the page identity or account does not match the intended surface, do not harvest or claim coverage; retry the canonical route once, then record the route as blocked or incomplete.

### Surface and attribution gates

A correct URL can still load a shell with no article nodes. Record `NO-ARTICLES-ON-SURFACE`; never translate that state into “inactive,” “no posts,” or a completed harvest. Search pages for a handle can return replies, quotes, or posts by other users. Attribute a result to the target only when the post URL and author both match; label mentions, replies, and quoted-post results separately and exclude them from the target's post count. Use canonical `x.com/<handle>/status/<id>` URLs for direct re-fetches and verify the rendered author, body, and article node. A successful syndication JSON fetch verifies a specific ID's metadata/body but not the user's following denominator or account-wide coverage. Count target statuses, quoted statuses, and replies as separate fields; UI counters and media links in a saved snapshot are not post-body evidence. If the canonical page renders a shell while syndication succeeds, record route-render failure separately from source-content verification.

Lazy-loaded following and history lists remain partial until scroll/pagination state and the denominator are recorded. A visible sample can be used for discovery, but it cannot be presented as a complete followed-account inventory. Keep logged-in-only surfaces parent-owned; children record `NEEDS-SESSION` with the exact route instead of opening a parallel browser session.

## Adjacent fallbacks (same session, verified)

- **Search pivot for tweet TEXT, not for IDs:** `curl -s "https://www.bing.com/search?q=ENCODED&format=rss"` returns clean XML, but `site:x.com` and quoted-handle queries come back as locale-noise junk (unrelated local-language pages) — do not rely on it to recover a tweet ID or a quote. Use the account's own site/newsletter, a podcast/YouTube transcript, or a keyed reader instead. DuckDuckGo (`html.duckduckgo.com`, `lite.duckduckgo.com`) and Mojeek serve captcha walls to curl — skip them.
- **YouTube transcripts:** `uv tool install yt-dlp` (lands at `~/.local/bin/yt-dlp`,
  add to PATH), then
  `yt-dlp --skip-download --write-auto-sub --sub-lang en --convert-subs srt -o "%(id)s.%(ext)s" URL`.
  Metadata only: `yt-dlp --skip-download --print "%(title)s|%(upload_date)s|%(description)s" URL`.

## Pitfalls

- **Use the correct X route for the task.** Do not use a logged-out browser to scrape public single posts when the syndication or approved public routes can verify the specific post. Conversely, when the user explicitly authorizes their own logged-in X history, bookmarks, or timeline, the parent may use local Chrome via Browser Use remote debugging; this is a separate, scoped route and must not be generalized to logged-out scraping. A 403 from a logged-out browser is not a reason to abandon an authorized personal-session audit.
- **A `{"__typename":"TweetTombstone"}` body means the author deleted the post** — it is a
  content verdict, not a rate limit, so retrying is pure waste. Route those ids to the Wayback
  snapshot (above) and mark them as archive-only in the deliverable, because the live link
  will render as unavailable.
- **A capped timeline is not evidence of inactivity.** The guest timeline can end months before
  the account's newest post, so never read "no recent posts" off it — cross-check the archive
  or the account's own site before claiming someone stopped posting.
- **Long posts are silently clipped at ~280 chars in every `text` field.** A premium account's
  long-form post is stored as a "note tweet"; the syndication endpoint, `publish.twitter.com/oembed`
  (returns the same clip — not a route to full text) and a plain `includes.tweets[].text` all give
  only the first ~280 characters, sometimes ending in `…` and sometimes cut mid-word with no
  ellipsis at all. Detect before delivering: length `>=260` with a non-terminal ending is the flag.
  Then re-read that id's archived payload and keep the LONGEST candidate field (`note_tweet` at both
  the `data` and `includes` levels). **Run this repair over EVERY post, not just the tombstoned
  set** — live-fetched posts are clipped too, so a repair pass scoped to deleted ids reports
  "nothing to fix" and proves nothing.
- **Archive throttling is a response-SHAPE check, not an HTTP-code check.** `web.archive.org`
  returns 503 *and* sometimes HTTP 200 whose body is an "Internet Archive: Temporarily
  Offline" page; test the body prefix, then back off ~15-20s per attempt. For snapshot
  fetches, ~10 concurrent workers sustains roughly 50 records/minute with retries absorbing
  the throttling.
- A reader block is not evidence about the post. "I could not fetch it" and "it does not
  exist" are different claims — never let a domain-wide 403 turn into an absence claim in
  the deliverable.
- Podcast/transcript pages (e.g. cognitiverevolution.ai) fetch fine with the
  normal `web_extract` tool — try that before any scraping route.
- When quoting a tweet in a deliverable, record the tweet ID so the token
  route can re-verify it later.
