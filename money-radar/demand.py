#!/usr/bin/env python3
"""Do people search for this *now*? Monthly Naver searches (last 30 days, PC + mobile).

  python3 demand.py "학원출결관리" "고객관리차트" ...

Uses the Naver Search Ad keyword tool (NAVER_SEARCHAD_API_KEY / _SECRET / _CUSTOMER_ID).
Keywords are compared without spaces, as Naver stores them. Also prints the top related
keywords so a card can name the phrase people actually type. "<10" counts as 5.
"""
import base64, hashlib, hmac, json, os, sys, time, urllib.parse, urllib.request


def n(v):
    return 5 if isinstance(v, str) else int(v)


def lookup(words):
    k, s, c = (os.environ.get(f"NAVER_SEARCHAD_{x}") for x in ("API_KEY", "SECRET", "CUSTOMER_ID"))
    if not (k and s and c):
        sys.exit("NAVER_SEARCHAD_* not set")
    ts, uri = str(int(time.time() * 1000)), "/keywordstool"
    sig = base64.b64encode(hmac.new(s.encode(), f"{ts}.GET.{uri}".encode(), hashlib.sha256).digest()).decode()
    q = urllib.parse.urlencode({"hintKeywords": ",".join(w.replace(" ", "") for w in words[:5]), "showDetail": "1"})
    req = urllib.request.Request(f"https://api.searchad.naver.com{uri}?{q}",
                                 headers={"X-Timestamp": ts, "X-API-KEY": k, "X-Customer": c, "X-Signature": sig})
    return json.load(urllib.request.urlopen(req, timeout=20))["keywordList"]


def main():
    words = sys.argv[1:]
    for w in words:  # one call per phrase, so "비슷한 검색어" belongs to that phrase
        chunk = [w]
        rows = lookup(chunk)
        wanted = {w.replace(" ", "") for w in chunk}
        for r in rows:
            if r["relKeyword"] in wanted:
                print(f"{r['relKeyword']}: 월 {n(r['monthlyPcQcCnt']) + n(r['monthlyMobileQcCnt']):,}회 검색 (최근 30일)")
        rel = sorted((r for r in rows if r["relKeyword"] not in wanted),
                     key=lambda r: -(n(r["monthlyPcQcCnt"]) + n(r["monthlyMobileQcCnt"])))[:5]
        print("  비슷한 검색어: " + " · ".join(f"{r['relKeyword']} {n(r['monthlyPcQcCnt']) + n(r['monthlyMobileQcCnt']):,}" for r in rel))


if __name__ == "__main__":
    main()
