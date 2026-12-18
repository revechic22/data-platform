#!/usr/bin/env python3
"""Money Radar: weekly collection of pain + willingness-to-pay signals.

Collects from 8 official/public sources, keeps only items not seen in
earlier runs, and writes data/runs/<date>/candidates.json for a Claude
session to score and report. Standard library only.

Usage: python3 radar.py [--only net1,net2] [--dry]
"""
import argparse, datetime as dt, gzip, hashlib, html, json, os, re, shutil, sys, time
import urllib.parse, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
DATA = os.path.join(ROOT, "data")
NOW = dt.datetime.now(dt.timezone.utc)
SINCE = NOW - dt.timedelta(days=int(os.environ.get("RADAR_WINDOW_DAYS", CFG["window_days"])))
TAG = re.compile(r"<[^>]+>")
ERRORS = []


def get(url, headers=None, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "money-radar/1.0", **(headers or {})})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and i < tries - 1:
                time.sleep(5 * (i + 1)); continue
            raise
        except urllib.error.URLError:
            if i < tries - 1:
                time.sleep(3); continue
            raise


def clean(s, n=500):
    s = html.unescape(TAG.sub("", s or "")).replace("\n", " ").strip()
    return re.sub(r"\s+", " ", s)[:n]


def item(net, region, axis, title, text, url, date=None, **metrics):
    return {"net": net, "region": region, "axis": axis, "title": clean(title, 200),
            "text": clean(text), "url": url, "date": date, "metrics": metrics}


def has_phrase(q, *texts):
    """Search APIs match words loosely; keep only items whose text holds the phrase itself."""
    blob = re.sub(r"\s+", "", clean(" ".join(texts), 5000))
    return re.sub(r"\s+", "", q) in blob


def recent(date_str):
    if not date_str:
        return True
    try:
        d = dt.datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        if d.tzinfo is None:
            d = d.replace(tzinfo=dt.timezone.utc)
        return d >= SINCE
    except ValueError:
        return True


# ① App Store top grossing (non-game) + their low-rated recent reviews
def net_appstore(snap):
    c = CFG["appstore"]; out = []; ranks = {}
    for cc in c["storefronts"]:
        feed = get(f"https://itunes.apple.com/{cc}/rss/topgrossingapplications/limit=100/json")
        apps = []
        for pos, e in enumerate(feed["feed"].get("entry", []), 1):
            genre = e.get("category", {}).get("attributes", {})
            if genre.get("im:id") == "6014":  # Games
                continue
            apps.append((pos, e["id"]["attributes"]["im:id"], e["im:name"]["label"], genre.get("label")))
        ranks[cc] = [{"rank": p, "id": i, "name": n, "genre": g} for p, i, n, g in apps]
        # skip the giants (YouTube, ChatGPT...): their complaints are not fixable by a solo builder
        skip = c.get("skip_top", 0)
        for pos, app_id, name, genre in apps[skip: skip + c["top_n_nongame"]]:
            time.sleep(1.5)
            try:
                rv = get(f"https://itunes.apple.com/{cc}/rss/customerreviews/id={app_id}/sortby=mostrecent/json")
            except Exception as e:  # rate limit etc.: skip this app
                ERRORS.append(f"appstore {cc}/{app_id}: {e}"); continue
            for r in rv["feed"].get("entry", []):
                if "im:rating" not in r:
                    continue
                rating = int(r["im:rating"]["label"]); date = r["updated"]["label"]
                if rating > c["max_rating"] or not recent(date):
                    continue
                out.append(item("appstore", cc, "pay+pain", f"[{name} · {genre} · 매출 {pos}위] {r['title']['label']}",
                                r["content"]["label"], f"https://apps.apple.com/{cc}/app/id{app_id}#review-{r['id']['label']}",
                                date, rating=rating, grossing_rank=pos))
    snap["appstore_ranks"] = ranks
    return out


# ② Apify Store: paid actors with rising use (7-day vs 30-day pace, plus week-over-week)
def net_apify(snap, prev):
    c = CFG["apify"]; out = []; stats = {}
    prev_stats = (prev or {}).get("apify_stats", {})
    for page in range(c["pages"]):
        d = get(f"https://api.apify.com/v2/store?limit=1000&offset={page*1000}&sortBy=popularity")["data"]
        for a in d["items"]:
            s = a.get("stats") or {}; model = (a.get("currentPricingInfo") or {}).get("pricingModel", "FREE")
            key = f"{a['username']}/{a['name']}"
            u7, u30 = s.get("totalUsers7Days", 0), s.get("totalUsers30Days", 0)
            stats[key] = u30
            if model == "FREE" or u30 < c["min_users30"]:
                continue
            pace = (u7 * 30 / 7) / u30 if u30 else 0
            wow = (u30 / prev_stats[key]) if prev_stats.get(key) else None
            new = key not in prev_stats and bool(prev_stats)
            if pace >= c["momentum"] or (wow and wow >= 1.3) or new:
                out.append(item("apify", "global", "pay", a["title"], a.get("description", ""),
                                f"https://apify.com/{key}", None, pricing=model, users7=u7, users30=u30,
                                pace=round(pace, 2), wow=round(wow, 2) if wow else None, new_in_top=new))
    snap["apify_stats"] = stats
    out.sort(key=lambda x: -x["metrics"]["pace"])
    return out


# ③ Kakao blog / ⑤ Kakao(Daum) cafe
def net_kakao(kind):
    out = []
    for axis, qs in CFG["kr_queries"].items():
        for q in qs:
            for page in range(1, CFG.get("kakao_pages", 1) + 1):
                d = get(f"https://dapi.kakao.com/v2/search/{kind}?" + urllib.parse.urlencode({"query": f'"{q}"', "sort": "recency", "size": 50, "page": page}))
                docs = d.get("documents", [])
                for doc in docs:
                    if recent(doc.get("datetime")) and has_phrase(q, doc["title"], doc["contents"]):
                        out.append(item(f"kakao_{kind}", "kr", axis, doc["title"], doc["contents"], doc["url"],
                                        doc.get("datetime"), query=q, source=doc.get("blogname") or doc.get("cafename")))
                # stop paging once results are older than the window or exhausted
                if not docs or d["meta"].get("is_end") or not recent(docs[-1].get("datetime")):
                    break
    return out


# ⑥ Naver blog + cafe (NAVER API HUB)
def net_naver():
    h = {"X-NCP-APIGW-API-KEY-ID": os.environ.get("NAVER_APIHUB_CLIENT_ID", ""),
         "X-NCP-APIGW-API-KEY": os.environ.get("NAVER_APIHUB_CLIENT_SECRET", "")}
    if not h["X-NCP-APIGW-API-KEY-ID"]:
        ERRORS.append("naver: NAVER_APIHUB_CLIENT_ID not set"); return []
    out = []
    for kind in ("blog", "cafearticle"):
        for axis, qs in CFG["kr_queries"].items():
            # cafe results carry no date, so only take the newest ones (sort=date); "sim" pulled in posts from years ago
            sorts = ("sim", "date") if kind == "blog" else ("date",)
            for q, sort in ((q, so) for q in qs for so in sorts):
                d = get(f"https://naverapihub.apigw.ntruss.com/search/v1/{kind}?" + urllib.parse.urlencode({"query": q, "display": 100, "sort": sort}), h)
                for it in d.get("items", []):
                    date = None
                    if it.get("postdate"):
                        p = it["postdate"]; date = f"{p[:4]}-{p[4:6]}-{p[6:]}"
                    if recent(date) and has_phrase(q, it["title"], it["description"]):
                        out.append(item(f"naver_{'cafe' if kind != 'blog' else 'blog'}", "kr", axis, it["title"],
                                        it["description"], it["link"], date, query=q,
                                        source=it.get("bloggername") or it.get("cafename")))
    return out


# ④ YouTube: comments under paid-product review videos
def net_youtube():
    c = CFG["youtube"]; out = []; kw = [k.lower() for k in c["keywords"]]
    after = (NOW - dt.timedelta(days=c["comment_window_days"])).strftime("%Y-%m-%dT%H:%M:%SZ")
    for q in c["queries"]:
        s = get("https://www.googleapis.com/youtube/v3/search?" + urllib.parse.urlencode(
            {"part": "snippet", "q": q, "type": "video", "maxResults": c["videos_per_query"],
             "order": "relevance", "publishedAfter": (NOW - dt.timedelta(days=60)).strftime("%Y-%m-%dT%H:%M:%SZ")}))
        for v in s.get("items", []):
            vid = v["id"]["videoId"]; vtitle = v["snippet"]["title"]
            try:
                ct = get("https://www.googleapis.com/youtube/v3/commentThreads?" + urllib.parse.urlencode(
                    {"part": "snippet", "videoId": vid, "maxResults": c["comments_per_video"], "order": "relevance", "textFormat": "plainText"}))
            except urllib.error.HTTPError as e:  # comments disabled
                ERRORS.append(f"youtube {vid}: {e.code}"); continue
            for t in ct.get("items", []):
                sn = t["snippet"]["topLevelComment"]["snippet"]; txt = sn["textOriginal"]
                if sn["publishedAt"] < after or not any(k in txt.lower() for k in kw):
                    continue
                out.append(item("youtube", "global", "pay+pain", f"[영상] {vtitle}", txt,
                                f"https://www.youtube.com/watch?v={vid}&lc={t['id']}", sn["publishedAt"],
                                likes=sn.get("likeCount", 0), query=q))
    out.sort(key=lambda x: -x["metrics"]["likes"])
    return out


# ⑦ Hacker News (Algolia)
def net_hn():
    out = []; ts = int(SINCE.timestamp())
    for q in CFG["hn_queries"]:
        d = get("https://hn.algolia.com/api/v1/search_by_date?" + urllib.parse.urlencode(
            {"query": q, "tags": "(story,comment)", "numericFilters": f"created_at_i>{ts}", "hitsPerPage": 40}))
        for h in d.get("hits", []):
            text = h.get("comment_text") or h.get("story_text") or ""
            title = h.get("title") or h.get("story_title") or ""
            out.append(item("hackernews", "global", "pay" if "pay" in q or "money" in q else "pain", title, text,
                            f"https://news.ycombinator.com/item?id={h['objectID']}", h.get("created_at"),
                            points=h.get("points"), query=q))
    return out


# ⑧ Stack Exchange: unmet "is there software for..." questions
def net_stackexchange():
    out = []; frm = int(SINCE.timestamp())
    for site in CFG["stackexchange_sites"]:
        d = get("https://api.stackexchange.com/2.3/questions?" + urllib.parse.urlencode(
            {"site": site, "fromdate": frm, "order": "desc", "sort": "votes", "pagesize": 60, "filter": "withbody"}))
        for q in d.get("items", []):
            out.append(item("stackexchange", "global", "pain", q["title"], q.get("body", ""), q["link"],
                            dt.datetime.fromtimestamp(q["creation_date"], dt.timezone.utc).isoformat(),
                            site=site, score=q.get("score"), answers=q.get("answer_count"), answered=q.get("is_answered")))
    return out


NOISE_T = re.compile(CFG["noise"]["title"]); NOISE_X = re.compile(CFG["noise"]["text"])


def is_noise(it):
    """Ads / SEO / service marketing. App Store, Apify, HN, SE items are never dropped here."""
    if it["net"] not in ("kakao_blog", "kakao_cafe", "naver_blog", "naver_cafe"):
        return False
    return bool(NOISE_T.search(it["title"]) or NOISE_X.search(it["text"]))


def balanced(items, cap):
    """Round-robin across groups (storefront+app, query, site) so one source can't fill the cap."""
    groups = {}
    for it in items:
        m = it["metrics"]
        key = (it["region"], m.get("query") or m.get("site") or m.get("grossing_rank") or "", it["net"])
        groups.setdefault(key, []).append(it)
    out, lists = [], list(groups.values())
    while len(out) < cap and any(lists):
        for l in lists:
            if l and len(out) < cap:
                out.append(l.pop(0))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--only"); ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()
    runs = os.path.join(DATA, "runs"); os.makedirs(runs, exist_ok=True)
    prev_snap = None
    # keep 35 days of raw runs in git; reports and history.md are kept forever
    cutoff = (NOW - dt.timedelta(days=35)).strftime("%Y-%m-%d")
    for f in os.listdir(runs):
        if f < cutoff:
            shutil.rmtree(os.path.join(runs, f), ignore_errors=True)
    snaps = sorted(f for f in os.listdir(runs) if os.path.exists(os.path.join(runs, f, "snapshot.json.gz")))
    today = NOW.strftime("%Y-%m-%d")
    week_ago = (NOW - dt.timedelta(days=6)).strftime("%Y-%m-%d")
    snaps = [s for s in snaps if s <= week_ago]  # week-over-week, not day-over-day
    if snaps:
        prev_snap = json.load(gzip.open(os.path.join(runs, snaps[-1], "snapshot.json.gz"), "rt", encoding="utf-8"))
    seen_path = os.path.join(DATA, "seen.txt")
    seen = set(open(seen_path).read().split()) if os.path.exists(seen_path) else set()

    snap = {}
    nets = {
        "appstore": lambda: net_appstore(snap),
        "apify": lambda: net_apify(snap, prev_snap),
        "kakao_blog": lambda: net_kakao("blog"),
        "youtube": net_youtube,
        "kakao_cafe": lambda: net_kakao("cafe"),
        "naver": net_naver,
        "hackernews": net_hn,
        "stackexchange": net_stackexchange,
    }
    only = set(args.only.split(",")) if args.only else None
    all_items, counts, seen_new = [], {}, []
    for name, fn in nets.items():
        if only and name not in only:
            continue
        try:
            got = fn()
        except Exception as e:
            ERRORS.append(f"{name}: {type(e).__name__}: {e}"); got = []
        fresh, dup, noise, hs = [], 0, 0, set()
        for it in got:
            h = hashlib.sha1(it["url"].encode()).hexdigest()[:16]
            if h in seen or h in hs:
                dup += 1; continue
            hs.add(h); seen_new.append(h)
            if is_noise(it):
                noise += 1; continue
            it["_h"] = h; fresh.append(it)
        counts[name] = {"collected": len(got), "already_seen": dup, "noise_dropped": noise, "kept": len(fresh)}
        all_items += fresh
        print(f"{name:14s} collected={len(got):4d} seen={dup:4d} noise={noise:4d} kept={len(fresh):4d}", file=sys.stderr)

    out = {"run_date": today, "window_from": SINCE.strftime("%Y-%m-%d"), "has_previous_run": bool(prev_snap),
           "counts": counts, "errors": ERRORS, "items": all_items}
    if args.dry:
        print(json.dumps(counts, ensure_ascii=False, indent=1)); return
    d = os.path.join(runs, today); os.makedirs(d, exist_ok=True)
    old = os.path.join(d, "candidates.json.gz")
    if os.path.exists(old):  # second run on the same day: keep earlier items
        prev = json.load(gzip.open(old, "rt", encoding="utf-8"))
        out["items"] = prev["items"] + out["items"]
        out["errors"] = prev.get("errors", []) + out["errors"]
    json.dump(out, gzip.open(os.path.join(d, "candidates.json.gz"), "wt", encoding="utf-8"), ensure_ascii=False)
    json.dump(snap, gzip.open(os.path.join(d, "snapshot.json.gz"), "wt", encoding="utf-8"), ensure_ascii=False)
    with open(seen_path, "a") as f:
        for h in seen_new:
            f.write(h + "\n")
    print(f"wrote {d}/candidates.json.gz items={len(all_items)} errors={len(ERRORS)}", file=sys.stderr)
    for e in ERRORS:
        print("  ERR", e, file=sys.stderr)


if __name__ == "__main__":
    main()
