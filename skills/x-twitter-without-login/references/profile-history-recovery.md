# Full profile history without login (X / Twitter)

Two-layer recipe: the archive enumerates post ids, the syndication endpoint fetches content.
Use when the ask is a person's timeline over a window, not a single known post.

## 1. Guest-token GraphQL

```bash
BEARER="<public web bearer from any X client bundle>"
GT=$(curl -s -X POST "https://api.x.com/1.1/guest/activate.json" \
      -H "Authorization: Bearer $BEARER" -H "User-Agent: Mozilla/5.0" \
      | python -c "import sys,json;print(json.load(sys.stdin)['guest_token'])")
```

Send `Authorization: Bearer $BEARER`, `x-guest-token: $GT`, `x-twitter-active-user: yes`,
`content-type: application/json`, `Referer: https://x.com/`.

Call shape (GET, URL-encoded `variables` + `features`):

```
https://x.com/i/api/graphql/<QID>/UserByScreenName?variables={"screen_name":"USER"}&features={...}
https://x.com/i/api/graphql/<QID>/UserTweets?variables={"userId":"<rest_id>","count":40,&hellip;}&features={...}
```

- `UserTweets` variables: `userId`, `count`, `includePromotedContent:false`, `withVoice:false`,
  `withQuickPromoteEligibilityTweetFields:false`.
- Guest tokens expire (~10 min) — refresh on any 401/403/429 or an empty `{}` body and retry once.
- **Cap:** `UserTweets` returns ~100 posts then a `TimelineTerminateTimeline` instruction and no
  cursor. `SearchTimeline` / `TweetDetail` / `UserMedia` return 404 for guests.
- Query ids rotate weekly. Do not hardcode: `pip install twscrape`, then read
  `<site-packages>/twscrape/api.py` for `OP_<Operation> = "<id>/<Name>"` and its `GQL_FEATURES`
  (that dict is the exact `features` payload to send). `UserByScreenName`'s `rest_id` is what
  `UserTweets` needs — never guess it from the handle.

## 2. Enumerate ids from Wayback CDX

```
http://web.archive.org/cdx/search/cdx?url=twitter.com/USER/status*
  &fl=original,timestamp&collapse=urlkey&limit=8000&from=YYYYMMDD&to=YYYYMMDD
```

- Loop **month by month**: one wide query truncates near 5000 rows with no error.
- Use the `twitter.com/...` pattern; the `x.com/...` pattern returns nothing.
- Parse `/status/(\d+)` out of `original`; keep the `timestamp` — it is the login for step 4.
- Throttling shows up as 503 *or* HTTP 200 carrying an "Internet Archive: Temporarily Offline"
  page: check the body prefix, back off ~15-20s per attempt, retry the same window.
- A tweet id encodes its own timestamp in the high bits (snowflake):
  `datetime.fromtimestamp(((int(id) >> 22) + 1288834974657)/1000, tz=timezone.utc)`.
  Use it to bucket ids by month/day and to find coverage gaps without fetching anything.

## 3. Fetch content by id (live first)

`https://cdn.syndication.twimg.com/tweet-result?id=<id>&lang=en&token=<token>` — token =
base36((int(id)/1e15) * pi) with every `0` and `.` stripped. Returns `text` (or `note_tweet.text`
for long posts), `created_at`, `favorite_count`, `conversation_count`, `mediaDetails`, and
`parent` for replies. Absence of a media/card field is not an error.

Run ~5-6 workers; expect roughly a third of an active account's ids to come back tombstoned.

## 4. Recover tombstoned ids from the archive

```
http://web.archive.org/web/<capture_ts>id_/https://twitter.com/USER/status/<ID>
```

The archived body is the **X API v2 JSON** (`{"data":{...},"includes":{...}}`), not HTML:

- `data.text`, `data.created_at`, `data.public_metrics`, `data.referenced_tweets[].type`
  (`retweeted` / `quoted`) — enough to classify the post and drop retweets.
- `data.text` is often clipped with a trailing ellipsis; `includes.tweets[]` carries the
  untruncated original. Keep the longest non-`RT @` candidate as the post text.
- `id_` is required (raw archived bytes). Splitting on `og:description` finds nothing here.
- ~10 concurrent workers, backoff on the body-prefix check: sustained ~50 records/minute; a
  500-id backfill finishes in about ten minutes.

## 5. Assemble and report honestly

- Dedupe by id, preferring the record with the longer `text` (live and archive disagree; live is
  usually the shortened copy).
- Filter to the requested window when the archive margin extends past it, and mark each record
  live-vs-archive so the reader knows which links may 404.
- State coverage as numbers: posts in window, days with >=1 post vs days in span, how many exist
  only as archive copies, what was excluded (retweets) and what was unrecoverable.
