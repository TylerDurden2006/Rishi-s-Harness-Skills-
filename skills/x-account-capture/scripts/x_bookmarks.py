#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Walk the whole X bookmark set and keep only what matches given accounts.

Bookmarks cannot be scraped from the DOM: /i/bookmarks redirects to /i/history
and the tab renders zero articles. The GraphQL operation below is the only
route, and it must be issued from inside the logged-in page - a server-side
request is refused with 403 and an empty body.

The query id rotates. A 404 here means the id is stale, not that the account
has no bookmarks: open the bookmarks page in DevTools, copy the live id out of
the request URL, and pass it with --qid.

Usage:
  python x_bookmarks.py --out raw/bookmarks.jsonl
  python x_bookmarks.py --out raw/bookmarks.jsonl --qid ABC123
"""
import argparse, asyncio, json, os, random, sys, time
import requests, websockets

DEFAULT_QID = "2neUNDqrrFzbLui8yallcQ"


def creds_path():
    p = os.environ.get("X_CREDS")
    if p:
        return p
    return os.path.join(os.environ.get("LOCALAPPDATA", ""), "Temp", "x_creds.json")


def log(*a):
    print(*a, flush=True)


def page_target(base):
    for _ in range(3):
        try:
            ts = requests.get(base + "/json/list", timeout=10).json()
        except Exception:
            time.sleep(2)
            continue
        p = next((t for t in ts if t.get("type") == "page" and "x.com" in (t.get("url") or "")), None)
        if p:
            return p
        time.sleep(1)
    return None


JS = r"""
(async () => {
  const m = document.cookie.match(/(?:^|;\s*)ct0=([^;]+)/);
  if (!m) return JSON.stringify({status:-2, err:'no ct0 cookie'});
  const url = 'https://x.com/i/api/graphql/' + __QID__ + '/Bookmarks'
    + '?variables=' + encodeURIComponent(JSON.stringify(__VARS__));
  let r, txt;
  try {
    r = await fetch(url, {credentials:'include', headers:{
      authorization: 'Bearer ' + __BEARER__,
      'x-csrf-token': m[1],
      'x-twitter-active-user': 'yes',
      'x-twitter-auth-type': 'OAuth2Session',
      'x-twitter-client-language': 'en',
      accept: 'application/json'
    }});
    txt = await r.text();
  } catch (e) { return JSON.stringify({status:-1, err:String(e)}); }
  let j = null; try { j = JSON.parse(txt); } catch (e) {}
  if (!j) return JSON.stringify({status:r.status, raw: txt.slice(0,200)});
  const inst = ((((j.data||{}).bookmark_timeline_v2||{}).timeline||{}).instructions)||[];
  const rows = []; let cursor = null;
  for (const i of inst) {
    for (const e of (i.entries||[])) {
      const eid = e.entryId || '';
      const c = e.content || {};
      if (eid.includes('cursor-bottom') && c.value) cursor = c.value;
      if (!eid.startsWith('tweet-')) continue;
      let res = (((c.itemContent||{}).tweet_results||{}).result);
      if (!res) continue;
      if (res.__typename === 'TweetWithVisibilityResults' && res.tweet) res = res.tweet;
      const leg = res.legacy || {};
      const core = res.core || {};
      const u = (((core.user_results||{}).result)||{});
      const ul = u.legacy || ((u.core && u.core.user_results && u.core.user_results.result && u.core.user_results.result.legacy) || {});
      rows.push({
        id: res.rest_id || leg.id_str,
        handle: ul.screen_name || core.screen_name || null,
        name: ul.name || core.name || null,
        created_at: leg.created_at || null,
        reply_to: leg.in_reply_to_status_id_str || null,
        retweet: leg.retweeted_status_result ? 1 : 0,
        quote: res.quoted_status_result ? 1 : 0,
        text: leg.full_text || null
      });
    }
  }
  return JSON.stringify({status:r.status, rows:rows, cursor:cursor||null,
                         errs:(j.errors||[]).map(x=>x.message).slice(0,2)});
})()
"""


async def scrape(args):
    base = "http://127.0.0.1:%d" % args.port
    bearer = json.load(open(creds_path(), encoding="utf-8")).get("bearer", "")
    page = page_target(base)
    if not page:
        log("FATAL no x.com page target on port %d - open X in the debug browser" % args.port)
        return 2
    seen = set()
    if os.path.exists(args.out):
        with open(args.out, encoding="utf-8") as fh:
            for line in fh:
                try:
                    seen.add(json.loads(line)["id"])
                except Exception:
                    pass
        log("resume: %d rows on disk" % len(seen))
    fh = open(args.out, "a", encoding="utf-8")
    cursor, pages, added, empty = None, 0, 0, 0
    async with websockets.connect(page["webSocketDebuggerUrl"], max_size=256 * 1024 * 1024,
                                  open_timeout=20, ping_interval=20) as ws:
        mid = [0]

        async def ev(expr):
            mid[0] += 1
            my = mid[0]
            await ws.send(json.dumps({"id": my, "method": "Runtime.evaluate", "params": {
                "expression": expr, "awaitPromise": True, "returnByValue": True, "timeout": 90000}}))
            while True:
                m = json.loads(await asyncio.wait_for(ws.recv(), timeout=120))
                if m.get("id") == my:
                    return m

        await ws.send(json.dumps({"id": 900000, "method": "Runtime.enable"}))
        while pages < args.max_pages:
            pages += 1
            vars_ = {"count": 40, "includePromotedContent": False}
            if cursor:
                vars_["cursor"] = cursor
            expr = (JS.replace("__BEARER__", json.dumps(bearer))
                      .replace("__QID__", json.dumps(args.qid))
                      .replace("__VARS__", json.dumps(vars_)))
            try:
                m = await ev(expr)
            except Exception as e:
                log("page %d transport error %s" % (pages, e))
                break
            res = m.get("result", {})
            if "exceptionDetails" in res:
                log("page %d JS exception %s" % (pages, json.dumps(res["exceptionDetails"])[:200]))
                break
            val = (res.get("result") or {}).get("value")
            if not isinstance(val, str):
                log("page %d empty result" % pages)
                break
            d = json.loads(val)
            st = d.get("status")
            if st == 404:
                log("page %d http 404 - bookmark query id is stale; pass a live one with --qid" % pages)
                break
            if st != 200:
                log("page %d http %s %s" % (pages, st, json.dumps(d)[:200]))
                break
            rows = d.get("rows") or []
            new = 0
            for x in rows:
                rid = x.get("id")
                if not rid or rid in seen:
                    continue
                seen.add(rid)
                fh.write(json.dumps(x, ensure_ascii=False) + "\n")
                new += 1
            fh.flush()
            os.fsync(fh.fileno())
            added += new
            log("page %d rows=%d new=%d total=%d cursor=%s" %
                (pages, len(rows), new, len(seen), "y" if d.get("cursor") else "N"))
            if not rows:
                empty += 1
                if empty >= 2:
                    break
            else:
                empty = 0
            nxt = d.get("cursor")
            if not nxt or nxt == cursor:
                break
            cursor = nxt
            time.sleep(random.uniform(args.sleep_min, args.sleep_max))
    fh.close()
    log("DONE pages=%d added=%d total=%d" % (pages, added, len(seen)))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--qid", default=DEFAULT_QID)
    ap.add_argument("--max-pages", type=int, default=600)
    ap.add_argument("--port", type=int, default=int(os.environ.get("X_CDP_PORT", "9225")))
    ap.add_argument("--sleep-min", type=float, default=0.6)
    ap.add_argument("--sleep-max", type=float, default=1.2)
    args = ap.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    sys.exit(asyncio.run(scrape(args)))


if __name__ == "__main__":
    main()
