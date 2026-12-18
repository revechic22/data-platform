#!/usr/bin/env python3
"""When was each piece of evidence written? (not when we collected it)

  python3 when.py URL [URL ...]      # one line per URL: date (or 날짜 모름) · net · source
  python3 when.py --card URL ...     # one line for a card's 시점: newest~oldest, and how many have no date

Looks the URLs up in every data/runs/*/candidates.json.gz.
Naver cafe search results carry no post date, so those print 날짜 모름: open the link in the
Naver app (logged in) to see it, or treat the post's age as unknown.
"""
import glob, gzip, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = {"naver_cafe": "네이버 카페", "naver_blog": "네이버 블로그", "appstore": "앱스토어 리뷰",
         "apify": "Apify", "kakao_blog": "다음 블로그", "kakao_cafe": "다음 카페",
         "stackexchange": "스택익스체인지", "hackernews": "해커뉴스", "youtube": "유튜브"}


def index():
    idx = {}
    for f in sorted(glob.glob(os.path.join(HERE, "data", "runs", "*", "candidates.json.gz"))):
        for it in json.load(gzip.open(f)).get("items", []):
            idx.setdefault(it["url"], it)
    return idx


def lookup(idx, url):
    if url in idx:
        return idx[url]
    for u, it in idx.items():  # tolerate a trimmed or extended URL
        if url in u or u in url:
            return it
    return None


def main():
    args = sys.argv[1:]
    card = args[:1] == ["--card"]
    urls = args[1:] if card else args
    idx = index()
    dated, unknown, missing = [], [], []
    for u in urls:
        it = lookup(idx, u)
        if not it:
            missing.append(u)
            if not card:
                print(f"? 수집 기록 없음 · {u}")
            continue
        d = (it.get("date") or "")[:10]
        net = NAMES.get(it["net"], it["net"])
        (dated if d else unknown).append((d, net))
        if not card:
            print(f"{d or '날짜 모름'} · {net} · {(it.get('metrics') or {}).get('source', '')} · {u}")
    if card:
        parts = []
        if dated:
            ds = sorted(x[0] for x in dated)
            parts.append(f"근거 글 {ds[0]}" + (f"~{ds[-1]}" if ds[-1] != ds[0] else "") + f" ({len(dated)}건)")
        if unknown:
            nets = sorted({x[1] for x in unknown})
            parts.append(f"{'·'.join(nets)} {len(unknown)}건은 작성일 모름")
        if missing:
            parts.append(f"{len(missing)}건은 수집 기록 없음")
        print("시점: " + ", ".join(parts))


if __name__ == "__main__":
    main()
