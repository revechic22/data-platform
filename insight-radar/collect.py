#!/usr/bin/env python3
"""Insight radar: find recent long-form solo-founder interviews on YouTube, rank them by how much
they talk about process (planning, building, selling, failure), and fetch transcripts for the top few.

  python3 collect.py            # search + rank + fetch transcripts (uses Supadata credits)
  python3 collect.py --no-fetch # search + rank only
Output: data/queue/<date>.json (ranked list), data/videos/<id>.json (metadata + timestamped transcript)
"""
import argparse, datetime as dt, html, json, os, re, sys, time, urllib.parse, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(ROOT, "data")
CFG = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
NOW = dt.datetime.now(dt.timezone.utc)


def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "insight-radar/1.0"}), timeout=90) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and i < 2:
                time.sleep(5 * (i + 1)); continue
            raise


def minutes(iso):  # PT1H2M3S
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0)
    return h * 60 + mi + s / 60


def search():
    after = (NOW - dt.timedelta(days=CFG["lookback_days"])).strftime("%Y-%m-%dT%H:%M:%SZ")
    found = {}
    for lang, qs in CFG["queries"].items():
        for q in qs:
            p = {"part": "snippet", "type": "video", "maxResults": 15, "q": q, "order": "relevance",
                 "publishedAfter": after, "videoDuration": "long" if lang == "en" else "any",
                 "relevanceLanguage": lang}
            for v in get("https://www.googleapis.com/youtube/v3/search?" + urllib.parse.urlencode(p)).get("items", []):
                found.setdefault(v["id"]["videoId"], {"lang": lang, "query": q})
    return meta(list(found), found)


def meta(ids, found=None):
    """videos.list metadata for ids (also used for videos 신님 sends directly)."""
    found = found or {}
    out = []
    for i in range(0, len(ids), 50):
        d = get("https://www.googleapis.com/youtube/v3/videos?" + urllib.parse.urlencode(
            {"part": "snippet,contentDetails,statistics", "id": ",".join(ids[i:i + 50])}))
        for v in d.get("items", []):
            sn, st = v["snippet"], v.get("statistics", {})
            out.append({"id": v["id"], "title": html.unescape(sn["title"]), "channel": sn["channelTitle"],
                        "published": sn["publishedAt"][:10], "minutes": round(minutes(v.get("contentDetails", {}).get("duration"))),
                        "views": int(st.get("viewCount", 0)), "comments": int(st.get("commentCount", 0)),
                        "description": sn.get("description", "")[:600],
                        **found.get(v["id"], {"lang": sn.get("defaultAudioLanguage", "")[:2], "query": "sent by 신님"})})
    return out


def rank(v):
    """Prefer process talk over income hype; long enough to have substance; some audience."""
    text = (v["title"] + " " + v["description"]).lower()
    s = sum(1 for w in CFG["process_words"] if w.lower() in text)
    s -= 3 * sum(1 for w in CFG["hype_words"] if w.lower() in text)
    s += 2 if re.search(r"interview|인터뷰|対談|インタビュー|podcast|팟캐스트", text) else 0
    s += min(3, len(str(v["views"])) - 3) if v["views"] else 0  # 1k→1, 10k→2, 100k+→3
    return s if v["minutes"] >= CFG["min_minutes"] else -99


def transcript(vid):
    d = get("https://api.supadata.ai/v1/youtube/transcript?" + urllib.parse.urlencode({"videoId": vid}))
    lines, last = [], -60
    for seg in d.get("content", []):  # segments with offset (ms)
        t = seg.get("offset", 0) / 1000
        if t - last >= 30 or not lines:
            lines.append(f"\n[{int(t // 60):02d}:{int(t % 60):02d}] "); last = t
        lines[-1] += html.unescape(seg.get("text", "")) + " "
    return d.get("lang"), "".join(lines).strip()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--fetch-ids", help="comma-separated video ids from the queue or sent by 신님 (skips search)")
    a = ap.parse_args()
    os.makedirs(os.path.join(DATA, "videos"), exist_ok=True); os.makedirs(os.path.join(DATA, "queue"), exist_ok=True)
    done = {f[:-5] for f in os.listdir(os.path.join(DATA, "videos"))}
    today = NOW.strftime("%Y-%m-%d")
    if a.fetch_ids:
        qs = sorted(os.listdir(os.path.join(DATA, "queue")))
        queue = {v["id"]: v for v in json.load(open(os.path.join(DATA, "queue", qs[-1]), encoding="utf-8"))}
        want = [i for i in a.fetch_ids.split(",") if i not in done]
        vids = [queue[i] for i in want if i in queue] + meta([i for i in want if i not in queue])
        return fetch(vids, today, len(vids))
    vids = [v for v in search() if v["id"] not in done]
    for v in vids:
        v["score"] = rank(v)
    vids.sort(key=lambda v: -v["score"])
    json.dump(vids, open(os.path.join(DATA, "queue", f"{today}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"candidates={len(vids)} (already processed {len(done)})", file=sys.stderr)
    for v in vids[:30]:
        print(f"  {v['score']:>3} {v['lang']} {v['minutes']:>3}m {v['views']:>8}v {v['channel'][:20]:20s} {v['title'][:70]}", file=sys.stderr)
    if a.no_fetch:
        return
    fetch([v for v in vids if v["score"] >= 0], today, CFG["transcripts_per_week"])


def fetch(vids, today, want):
    try:
        me = get("https://api.supadata.ai/v1/me"); left = me["maxCredits"] - me["usedCredits"]
    except Exception as e:
        left = None; print("supadata usage check failed:", e, file=sys.stderr)
    n = want if left is None else min(want, max(0, left - 5))
    print(f"supadata credits left={left}; fetching {n}", file=sys.stderr)
    got = 0
    for v in vids:
        if got >= n:
            break
        try:
            v["transcript_lang"], v["transcript"] = transcript(v["id"])
        except Exception as e:
            print(f"  transcript failed {v['id']}: {e}", file=sys.stderr); continue
        if len(v["transcript"]) < 2000:
            continue
        v["url"] = f"https://www.youtube.com/watch?v={v['id']}"; v["fetched"] = today
        json.dump(v, open(os.path.join(DATA, "videos", f"{v['id']}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        got += 1
        print(f"  saved {v['id']} {len(v['transcript'])} chars: {v['title'][:60]}", file=sys.stderr)


if __name__ == "__main__":
    main()
