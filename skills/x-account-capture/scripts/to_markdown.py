#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Turn captured JSONL into a markdown file of bare clickable links.

Two modes:

  posts     every captured post per account, retweets dropped (a retweet is
            somebody else's post), newest first. Feed it the directory written
            by x_posts.py.
  bookmarks one captured bookmark file, optionally narrowed to given handles,
            replies and retweets dropped, newest first. Feed it the file
            written by x_bookmarks.py.

Ordering is by snowflake id descending, which is monotonic with time; the
raw created_at strings sort lexicographically and would be wrong.

Usage:
  python to_markdown.py --mode posts --src raw/ --out posts.md --handles alice bob
  python to_markdown.py --mode bookmarks --src raw/bookmarks.jsonl --out bm.md --handles alice bob
"""
import argparse, collections, json, os, sys


def load_file(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception:
                pass
    return rows


def load_src(src):
    """A directory of <handle>.jsonl files, or one jsonl file.

    For a directory the file name is authoritative about the owner: an older
    capture may carry a null handle on rows whose author object used the other
    schema shape, and grouping would silently lose them.
    """
    if os.path.isdir(src):
        rows = []
        for name in sorted(os.listdir(src)):
            if not name.endswith(".jsonl"):
                continue
            stem = name[:-len(".jsonl")]
            for r in load_file(os.path.join(src, name)):
                if not r.get("handle"):
                    r["handle"] = stem
                rows.append(r)
        return rows
    return load_file(src)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["posts", "bookmarks"], required=True)
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--handles", nargs="*", default=None,
                    help="canonical casing and section order")
    args = ap.parse_args()

    rows = load_src(args.src)
    canon = {h.lower(): h for h in (args.handles or [])}
    wanted = set(canon) if canon else None

    # Dedupe is per account section, not global. A conversation module can
    # carry the post this account replied to, written by somebody else; if
    # that row is attributed to the section owner, a global pass would let it
    # evict the real post from another account's section.
    kept, dropped = [], collections.Counter()
    seen_by_handle = collections.defaultdict(set)
    for r in rows:
        h = (r.get("handle") or "").lower()
        if not h:
            dropped["no_handle"] += 1
            continue
        if wanted is not None and h not in wanted:
            dropped["other_author"] += 1
            continue
        if r.get("retweet"):
            dropped["retweet"] += 1
            continue
        if args.mode == "bookmarks" and r.get("reply_to"):
            dropped["reply"] += 1
            continue
        rid = str(r.get("id") or "")
        if not rid:
            dropped["no_id"] += 1
            continue
        seen = seen_by_handle[h]
        if rid in seen:
            dropped["duplicate"] += 1
            continue
        seen.add(rid)
        r["id"] = rid
        r["handle"] = canon.get(h, r.get("handle"))
        kept.append(r)

    kept.sort(key=lambda r: int(r["id"]), reverse=True)
    by = collections.defaultdict(list)
    for r in kept:
        by[r["handle"]].append(r)
    order = args.handles or sorted(by, key=lambda h: (-len(by[h]), h))

    articles = sum(1 for r in kept if r.get("article"))
    replies = sum(1 for r in kept if r.get("reply_to"))
    quotes = sum(1 for r in kept if r.get("quote"))

    out = ["# X posts - " + ("every captured post" if args.mode == "posts" else "bookmarked posts"),
           "", "Accounts: " + ", ".join(order), "", "Total: %d posts" % len(kept), ""]
    for h in order:
        items = by.get(h) or []
        if not items:
            continue
        out.append("## %s (%d)" % (h, len(items)))
        out.append("")
        for r in items:
            out.append("- https://x.com/%s/status/%s" % (h, r["id"]))
        out.append("")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out).rstrip() + "\n")

    for h in order:
        items = by.get(h) or []
        if not items:
            continue
        print("%-18s %5d" % (h, len(items)))
    print("TOTAL %d  articles %d  thread_parts %d  quotes %d" % (len(kept), articles, replies, quotes))
    print("dropped: " + ", ".join("%s=%d" % kv for kv in sorted(dropped.items())))
    bad = 0
    for h in order:
        prev = None
        for r in (by.get(h) or []):
            v = int(r["id"])
            if prev is not None and v > prev:
                bad += 1
            prev = v
    print("ordering violations: %d" % bad)
    print("wrote " + os.path.abspath(args.out))


if __name__ == "__main__":
    main()
