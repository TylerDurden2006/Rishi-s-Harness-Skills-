---
name: x-account-capture
description: "Use when extracting posts from any X account (full timeline, threads, articles) or filtering the saved bookmark set by author, and saving the result as clickable links."
version: 2.0.0
author: hermes-agent
license: MIT
metadata:
  hermes:
    tags: [x, twitter, capture, timeline, bookmarks, vault, research]
    category: research
---

# X account capture

Capture every post by one or more X accounts, or filter the bookmark set by
author, then emit bare clickable links. Two jobs, one method: drive the
logged-in page's own GraphQL traffic over CDP.

## When to use

- "get every post by @x", "scrape this account", "pull their timeline".
- "extract the tweets I bookmarked by these accounts", "filter my bookmarks".
- Building a corpus or reading list from accounts, rather than reading one post.

Not for a single tweet lookup: open the URL.

## Non-negotiables

1. **In-page fetch only.** The GraphQL endpoint refuses a server-side request
   with `403` and an empty body. Every request is issued by the page through
   `Runtime.evaluate`.
2. **Never hardcode a query id.** X rotates them per deployment and a stale id
   returns `404`, which a naive pager reads as "end of timeline". Observe the
   request the page itself makes and replay that.
3. **Never scrape bookmarks from the DOM.** `/i/bookmarks` redirects to
   `/i/history` and the tab renders zero articles.
4. Run long captures as a background job. A 4,000-post account takes ~15 min.

## Prerequisites

- A Chromium browser started with `--remote-debugging-port=9222` (or 9225) on
  the **real profile**, already logged in. Copying the profile fails while the
  browser runs; use the live instance.
- `%LOCALAPPDATA%\Temp\x_creds.json` holding at least a `bearer`. Cookies
  (`auth_token`, `ct0`) come from the page, never printed, never stored here.
- Python 3.9+ with `requests` and `websockets`.
- The `LOCALAPPDATA` environment variable (Windows). Set `X_CREDS` to override
  the creds path, `X_CDP_PORT` to override the port.

Check the browser is listening before anything else:

```
curl -s http://127.0.0.1:9222/json/version
```

## Procedure

### 1. Every post by an account

```
python scripts/x_posts.py --handles alice bob --outdir raw/posts
```

Writes `raw/posts/<handle>.jsonl`, one JSON object per post, append-only and
deduplicated by id, so a re-run resumes rather than refetching.

Fields: `id, handle, created_at, reply_to, conversation, retweet, quote,
article, text`.

Key options: `--max-pages` (default 400), `--empty-limit` (3 is right),
`--port`, `--sleep-min/--sleep-max` (default 0.9-1.5s; do not go below 0.6).

### 2. The bookmarked set

```
python scripts/x_bookmarks.py --out raw/bookmarks.jsonl
```

Paginates `Bookmarks` 40 per page. A `404` here means the query id rotated:
copy the live id from the bookmarks request in DevTools and pass `--qid`.

### 3. Markdown of links

```
python scripts/to_markdown.py --mode posts --src raw/posts \
    --out posts.md --handles alice bob

python scripts/to_markdown.py --mode bookmarks --src raw/bookmarks.jsonl \
    --out bm.md --handles alice bob
```

`--handles` sets both the filter and the canonical casing and section order.
Omit it for posts mode to take every account in the capture.

Output is bare links, grouped by account, newest first:

```
## alice (1204)

- https://x.com/alice/status/2117379473872125992
```

## What the data actually contains

| Content | Where it lives | Handled by |
|---|---|---|
| Original posts | `tweet-` entries, `itemContent.tweet_results.result` | yes |
| Thread continuations | conversation module entries, `content.items[].item.itemContent` | yes, without a second pass |
| Long-form Articles | `result.article` or `legacy.article` -> `article_results.result.title` | yes, in the `article` field |
| Quotes | `result.quoted_status_result` | yes, flagged `quote` |
| Retweets | `legacy.retweeted_status_result` | captured, then dropped: it is somebody else's post |

A thread is not a special case. X groups a self-thread into one conversation
module and the module carries every post in it, replies included. Parsing
module items therefore yields thread continuations from the originals timeline
alone. A separate with-replies pass re-walks the same items as duplicates and
buys rate limiting, not coverage.

## Pitfalls, each one learned the hard way

- **Search navigation triggers the account wall.** Replaying X's own Home/UserTweets page requests is safe, but rapid navigations to `x.com/search?...&f=live` (one per time bucket) trip Cloudflare and land on `x.com/account/access` — for the whole profile, not just search. Capture the home timeline or profiles; do not drive search in a loop. If `/account/access` appears, stop: further automation deepens the wall.

- **404 is not the end.** A rotated query id returns 404 and truncates the
  capture silently, at a plausible-looking post count. The script replays the
  page's own observed request, which cannot go stale.
- **The author moved shape.** `user_results.result.legacy.screen_name` on
  older deployments, `.core.screen_name` on newer. Read both, or 70% of rows
  arrive with a null handle and vanish from the grouping.
- **Empty page and duplicate page are different.** Termination keys on
  `len(rows) == 0`, never on "no new rows": on a resumed run every page of the
  already-captured frontier has no new rows, and that would stop it at reply 3.
- **X returns empty pages with fresh cursors past the end.** Require 3
  consecutive empty pages, not a missing cursor.
- **Sleeping without reading the socket kills it.** A 180-second backoff with
  no `recv` trips the keepalive (`1011 ping timeout`) and the run dies mid-account.
  Every sleep pumps frames.
- **Dedupe per account section, not globally.** A conversation module can carry
  the post being replied to. A global id pass lets that borrowed row evict the
  real post from another account's section.
- **Order by snowflake id.** `created_at` strings ("Mon Nov 02 ...") sort
  lexicographically and produce a wrong, silent order.
- **The ranked Following feed cannot be walked to 24 hours.** `HomeLatestTimeline`
  with `enableRanking: true` recycles a shallow pool: 80 pages yielded 267 unique
  posts and never passed ~10 hours back, with pages repeating the same timestamps.
  Set `variables.enableRanking = false` and drop `seenTweetIds`; the same request
  then returns ~100 rows per page and walks back chronologically (4,200 posts in
  45 pages). This is the only reliable way to read a full day of the Following tab.
- **Page size is 20, not `count`.** Timelines return 20 per page whatever you
  ask for; bookmarks return 40.
- **Rate limits arrive around 50 requests.** 429 is handled with a 180s backoff
  and cursor resume. Pace at 0.9-1.5s; do not parallelise an account.

## Verification

`to_markdown.py` prints per-section counts, article and thread-part totals, and
an ordering violation count that must be `0`. Then:

- Re-derive counts from the JSONL on disk; never reuse a number from earlier.
- Spot-check 2-3 links return `200` (a deleted post 404s while the URL stays
  structurally valid).
- Compare each account's oldest captured post against the account creation
  date. A gap is either dormancy or an endpoint floor; say which is unknown
  rather than presenting the count as complete.

## Known limits

- The timeline can stop years before an account was created. Probe with
  `--empty-limit 25` on one account to prove the floor is the endpoint, not the
  pager, before reporting it.
- Deleted, protected, or withheld posts are simply absent.
- Retweets are excluded from output by design.
- No engagement counts beyond the flags in `x_posts.py`; extend `tweet_row` if
  a task needs likes or impressions.

## Deliverable conventions (this user)

- Bare clickable links, grouped by account, newest first. No dates, no text
  previews, unless asked.
- Save into the vault as a single markdown file; keep the raw JSONL as
  provenance.
- Run captures in the background so the screen stays usable.
- Do not overwrite vault canon notes; this is a source artifact, not canon.
