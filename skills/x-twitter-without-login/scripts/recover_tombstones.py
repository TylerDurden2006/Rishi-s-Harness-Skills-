"""Bulk-recover tombstoned/deleted X posts from Wayback archived payloads.

Phase 2 of the two-pass profile sweep (see SKILL.md 'Bulk sweeps'):
  pass 1: syndication live-fetch script -> results JSON + fails JSON
  pass 2: this script -> recovered JSON (merge by id on final assembly)

Usage:
  python3 recover_tombstones.py <fails.json> <ids.json> <out.json> [username]

    fails.json : {"fails": [[id, reason], ...]} written by the sweep script
    ids.json   : {id: capture_timestamp} from the CDX enumeration
    out.json   : checkpoint file; reruns resume (ids already present are skipped)
    username   : the profile handle (default: USER placeholder)

Expect 30-50% of some era-windows to be author-deleted; report coverage as
'N live + M recovered', never as a failure count. ~1.5-2 s per record keeps
web.archive.org happy; a "Temporarily Offline" body (sometimes served with
HTTP 200) is throttling, not a tombstone - back off ~15-20 s and retry.
"""
import json, urllib.request, re, time, sys, os

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}


def longest_text_from_payload(raw: str) -> str:
    """Keep the LONGEST text/full_text found anywhere in the archived payload.
    Long-form posts are clipped at ~280 chars in plain text fields; note_tweet
    carries the full body - never take the first text field you find."""
    acc = []
    try:
        data = json.loads(raw)

        def walk(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k in ("text", "full_text") and isinstance(v, str):
                        acc.append(v)
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)

        walk(data)
    except Exception:
        acc = re.findall(r'"full_text"\s*:\s*"(.+?)"', raw)
    return max(acc, key=len) if acc else ""


def main():
    fails_file, ids_file, out_file = sys.argv[1], sys.argv[2], sys.argv[3]
    username = sys.argv[4] if len(sys.argv) > 4 else "USER"
    fails = json.load(open(fails_file, encoding="utf-8"))["fails"]
    ids = json.load(open(ids_file, encoding="utf-8"))
    recovered = {}
    if os.path.exists(out_file):
        recovered = json.load(open(out_file, encoding="utf-8"))
    todo = [tid for tid, _ in fails if tid not in recovered]
    print(f"to recover: {len(todo)} (already: {len(recovered)})", flush=True)

    n_ok = n_no = 0
    for i, tid in enumerate(todo):
        ts = ids.get(tid)
        if not ts:
            n_no += 1
            continue
        url = f"http://web.archive.org/web/{ts}id_/https://twitter.com/{username}/status/{tid}"
        best = ""
        for attempt in (1, 2):
            try:
                req = urllib.request.Request(url, headers=UA)
                raw = urllib.request.urlopen(req, timeout=30).read().decode(errors="ignore")
                if "Temporarily Offline" in raw[:2000]:
                    time.sleep(16)
                    continue
                best = longest_text_from_payload(raw)
                break
            except Exception:
                if attempt == 2:
                    best = ""
                time.sleep(3)
        if best:
            recovered[tid] = best
            n_ok += 1
        else:
            n_no += 1
        if i % 20 == 0:
            json.dump(recovered, open(out_file, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"progress {i}/{len(todo)} ok={n_ok} no_text={n_no}", flush=True)
        time.sleep(1.6 + (i % 5) * 0.2)

    json.dump(recovered, open(out_file, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"DONE ok={n_ok} no_text={n_no} total={len(recovered)}", flush=True)


if __name__ == "__main__":
    main()
