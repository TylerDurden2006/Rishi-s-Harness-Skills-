#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Capture every post by one or more X accounts, including thread parts and
long-form Articles.

How it works, and why:

  * X query ids rotate per deployment. A hardcoded id returns HTTP 404 and a
    naive pager reads that as "end of timeline" - a silent truncation. So a
    dedicated tab is navigated to each profile, the page's OWN GraphQL
    timeline request is observed (url, features, variables), and that exact
    request is replayed with only variables.cursor swapped.
  * The originals timeline groups a self-thread into a conversation module and
    the module carries every post in it, replies included. Parsing module
    items therefore yields thread continuations without a second pass over
    the with-replies timeline (which only repeats items and burns rate limit).
  * X returns 200 with zero entries for pages past the end while still handing
    back a fresh cursor, so termination keys on empty pages, never on a
    missing cursor.
  * A 180s backoff that does not read the socket trips the websocket keepalive
    (1011 ping timeout). Every sleep pumps frames.

Usage:
  python x_posts.py --handles alice bob --outdir raw/
  python x_posts.py --handles alice --max-pages 40 --port 9222

Output: <outdir>/<handle>.jsonl, one JSON object per post, append-only and
deduplicated by id, so a re-run resumes instead of refetching.
"""
import argparse, asyncio, json, os, random, re, sys, time, urllib.parse
import requests, websockets

HERE = os.path.dirname(os.path.abspath(__file__))


def creds_path():
    p = os.environ.get("X_CREDS")
    if p:
        return p
    return os.path.join(os.environ.get("LOCALAPPDATA", ""), "Temp", "x_creds.json")


def log(*a):
    print(*a, flush=True)


def new_tab(base, url):
    for i in (0, 1):
        try:
            r = (requests.put if i == 0 else requests.get)(base + "/json/new?" + url, timeout=20)
            if r.status_code < 400:
                return r.json()
        except Exception:
            pass
        time.sleep(1)
    raise RuntimeError("cannot open a CDP tab on " + base)


def url_vars(u):
    q = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)
    v = {}
    if "variables" in q:
        try:
            v = json.loads(q["variables"][0])
        except Exception:
            pass
    return q, v


def rebuild(u, cursor):
    p = urllib.parse.urlparse(u)
    q = urllib.parse.parse_qs(p.query, keep_blank_values=True)
    v = json.loads(q["variables"][0])
    v["cursor"] = cursor
    parts = ["variables=" + urllib.parse.quote(json.dumps(v, separators=(",", ":")))]
    for k in ("features", "fieldToggles"):
        if k in q:
            parts.append(k + "=" + urllib.parse.quote(q[k][0], safe=""))
    return p.scheme + "://" + p.netloc + p.path + "?" + "&".join(parts)


def tweet_row(ic):
    tr = (ic or {}).get("tweet_results") or {}
    res = tr.get("result")
    if not res:
        return None
    if res.get("__typename") == "TweetWithVisibilityResults" and res.get("tweet"):
        res = res["tweet"]
    leg = res.get("legacy") or {}
    tcore = res.get("core") or {}
    # The author moved between two shapes: legacy.screen_name on older
    # deployments, core.screen_name on newer ones. Both are checked; a row
    # with no handle is unusable for grouping, so the fallback matters.
    u = ((tcore.get("user_results") or {}).get("result")) or {}
    ul = u.get("legacy") or {}
    uc = u.get("core") or {}
    author = (ul.get("screen_name") or uc.get("screen_name")
              or u.get("screen_name") or tcore.get("screen_name"))
    art = None
    a = res.get("article") or leg.get("article")
    if isinstance(a, dict):
        ar = ((a.get("article_results") or {}).get("result")) or a
        art = {"id": ar.get("rest_id") or ar.get("id_str"),
               "title": ar.get("title"),
               "preview": (ar.get("preview_text") or "")[:500]}
    return {"id": res.get("rest_id") or leg.get("id_str"),
            "handle": author,
            "created_at": leg.get("created_at"),
            "reply_to": leg.get("in_reply_to_status_id_str"),
            "conversation": leg.get("conversation_id_str"),
            "retweet": 1 if leg.get("retweeted_status_result") else 0,
            "quote": 1 if res.get("quoted_status_result") else 0,
            "article": art,
            "text": leg.get("full_text")}


def parse(body):
    rows, cursor = [], None
    holder = (((body.get("data") or {}).get("user") or {}).get("result") or {})
    tl = holder.get("timeline") or {}
    inner = tl.get("timeline") if isinstance(tl.get("timeline"), dict) else tl
    for ins in ((inner or {}).get("instructions") or []):
        for e in (ins.get("entries") or []):
            c = e.get("content") or {}
            eid = e.get("entryId") or ""
            if c.get("entryType") == "TimelineTimelineCursor" and c.get("value"):
                if "bottom" in eid:
                    cursor = c["value"]
                continue
            if c.get("itemContent"):
                r = tweet_row(c["itemContent"])
                if r:
                    rows.append(r)
            for it in (c.get("items") or []):
                n = it
                for _ in range(3):
                    n = (n.get("item") or {})
                    if n.get("itemContent"):
                        r = tweet_row(n["itemContent"])
                        if r:
                            rows.append(r)
                        break
    return rows, cursor


async def run(args):
    base = "http://127.0.0.1:%d" % args.port
    bearer = json.load(open(creds_path(), encoding="utf-8")).get("bearer", "")
    os.makedirs(args.outdir, exist_ok=True)
    tgt = new_tab(base, "https://x.com/home")
    log("tab", tgt["id"])
    try:
        async with websockets.connect(tgt["webSocketDebuggerUrl"], max_size=256 * 1024 * 1024,
                                      open_timeout=25, ping_interval=20) as ws:
            cid = [0]
            captured = {}

            async def nap(secs):
                end = time.time() + secs
                while time.time() < end:
                    try:
                        m = json.loads(await asyncio.wait_for(ws.recv(), timeout=3))
                        if m.get("method") == "Network.requestWillBeSent":
                            u = m["params"]["request"]["url"]
                            if "/i/api/graphql/" in u and "features=" in u:
                                seg = u.split("/i/api/graphql/")[1].split("?")[0].split("/")
                                if len(seg) >= 2 and re.search("Timeline", seg[1]):
                                    captured.setdefault(seg[1], u)
                    except Exception:
                        continue

            async def ev(expr, timeout=120000):
                cid[0] += 1
                my = cid[0]
                await ws.send(json.dumps({"id": my, "method": "Runtime.evaluate", "params": {
                    "expression": expr, "awaitPromise": True, "returnByValue": True,
                    "timeout": timeout}}))
                while True:
                    m = json.loads(await asyncio.wait_for(ws.recv(), timeout=timeout / 1000 + 45))
                    if m.get("id") == my:
                        res = m.get("result", {})
                        if "exceptionDetails" in res:
                            return {"exc": json.dumps(res["exceptionDetails"])[:300]}
                        return {"value": (res.get("result", {}) or {}).get("value")}

            async def fetch(url):
                js = r"""(async()=>{
                  const m=document.cookie.match(/(?:^|;\s*)ct0=([^;]+)/);
                  if(!m) return JSON.stringify({s:-2});
                  let r,t;
                  try {
                    r=await fetch(__U__,{credentials:'include',headers:{
                      authorization:'Bearer '+__B__,
                      'x-csrf-token':m[1],
                      'x-twitter-active-user':'yes',
                      'x-twitter-auth-type':'OAuth2Session',
                      'x-twitter-client-language':'en',
                      accept:'application/json'}});
                    t=await r.text();
                  } catch(e) { return JSON.stringify({s:-1,err:String(e)}); }
                  return JSON.stringify({s:r.status, body:t});
                })()"""
                expr = js.replace("__U__", json.dumps(url)).replace("__B__", json.dumps(bearer))
                r = await ev(expr)
                v = r.get("value")
                if not isinstance(v, str):
                    return {"s": -3, "raw": str(r)[:300]}
                d = json.loads(v)
                try:
                    d["j"] = json.loads(d.pop("body"))
                except Exception:
                    d["j"] = None
                return d

            await ws.send(json.dumps({"id": 999999, "method": "Network.enable"}))
            await ws.send(json.dumps({"id": 999998, "method": "Page.enable"}))
            await asyncio.sleep(3)

            for hi, handle in enumerate(args.handles, 1):
                handle = handle.lstrip("@")
                out = os.path.join(args.outdir, handle.lower() + ".jsonl")
                seen = set()
                if os.path.exists(out):
                    with open(out, encoding="utf-8") as fh:
                        for line in fh:
                            try:
                                seen.add(json.loads(line)["id"])
                            except Exception:
                                pass
                log("[%d/%d] %s resume=%d" % (hi, len(args.handles), handle, len(seen)))
                captured.clear()
                await ev("location.href='https://x.com/%s'; 'ok'" % handle, 30000)
                await nap(15)
                if not captured:
                    log("  no timeline request observed for %s" % handle)
                    continue
                base_url = sorted([u for k, u in captured.items() if re.search("Timeline", k)], key=len)[0]
                op_name = base_url.split("/graphql/")[1].split("/")[1]
                _, v0 = url_vars(base_url)
                log("  op=%s uid=%s page_size=%s" % (op_name, v0.get("userId"), v0.get("count")))

                fh = open(out, "a", encoding="utf-8")
                cursor, pages, added, empty, backoff = None, 0, 0, 0, 0
                while pages < args.max_pages:
                    pages += 1
                    r = await fetch(base_url if not cursor else rebuild(base_url, cursor))
                    st = r.get("s")
                    if st == 429:
                        backoff += 1
                        log("  page %d RATE LIMITED (backoff %d)" % (pages, backoff))
                        if backoff > 4:
                            log("  giving up on %s" % handle)
                            break
                        await nap(180)
                        pages -= 1
                        continue
                    if st != 200:
                        log("  page %d http %s" % (pages, st))
                        break
                    rows, nxt = parse(r.get("j") or {})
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
                    if pages % 10 == 0 or len(rows) == 0:
                        log("  page %d rows=%d new=%d total=%d cur=%s" %
                            (pages, len(rows), new, len(seen), "y" if nxt else "N"))
                    if len(rows) == 0:
                        empty += 1
                        if empty >= args.empty_limit:
                            log("  end (empty pages)")
                            break
                    else:
                        empty = 0
                    if not nxt:
                        log("  end (no cursor)")
                        break
                    cursor = nxt
                    await nap(random.uniform(args.sleep_min, args.sleep_max))
                fh.close()
                log("  DONE %s pages=%d added=%d total=%d" % (handle, pages, added, len(seen)))
    finally:
        try:
            requests.get(base + "/json/close/" + tgt["id"], timeout=10)
        except Exception:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--handles", nargs="+", required=True, help="handles, with or without @")
    ap.add_argument("--outdir", required=True, help="directory for <handle>.jsonl")
    ap.add_argument("--max-pages", type=int, default=400)
    ap.add_argument("--empty-limit", type=int, default=3,
                    help="consecutive zero-entry pages before stopping (3 is enough)")
    ap.add_argument("--port", type=int, default=int(os.environ.get("X_CDP_PORT", "9225")))
    ap.add_argument("--sleep-min", type=float, default=0.9)
    ap.add_argument("--sleep-max", type=float, default=1.5)
    sys.exit(asyncio.run(run(ap.parse_args())))


if __name__ == "__main__":
    main()
