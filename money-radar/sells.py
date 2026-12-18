#!/usr/bin/env python3
"""Is something like this already sold? (the candidate's "1주 테스트", done by the weekly run)

  python3 sells.py "학원 출결 엑셀" "출결 관리 양식"

Naver web search (official API, same keys as radar.py). Counts results on sites where templates,
small tools and services are sold, and lists them. Snippets only: it does not open the pages.
Read it as "sellers exist / don't", not as sales numbers (those are not public through any API).
"""
import collections, json, os, re, sys, urllib.parse, urllib.request

SELLERS = {"kmong.com": "크몽", "yesform.com": "예스폼", "excel.yesform.com": "예스폼", "bizforms.co.kr": "비즈폼",
           "worksheets.co.kr": "워크시트", "smartstore.naver.com": "스마트스토어", "idus.com": "아이디어스",
           "taling.me": "탈잉", "class101.net": "클래스101", "oppadu.com": "오빠두(엑셀 강의·양식)",
           "tumblbug.com": "텀블벅", "notion.site": "노션 템플릿", "gumroad.com": "검로드"}


def search(q):
    h = {"X-NCP-APIGW-API-KEY-ID": os.environ.get("NAVER_APIHUB_CLIENT_ID", ""),
         "X-NCP-APIGW-API-KEY": os.environ.get("NAVER_APIHUB_CLIENT_SECRET", "")}
    u = "https://naverapihub.apigw.ntruss.com/search/v1/webkr?" + urllib.parse.urlencode({"query": q, "display": 100})
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=20)).get("items", [])


def seller(link):
    host = urllib.parse.urlparse(link).netloc.removeprefix("www.")
    return next((name for d, name in SELLERS.items() if host == d or host.endswith("." + d)), None)


def main():
    for q in sys.argv[1:]:
        items = search(q)
        hits = [(seller(i["link"]), re.sub("<.*?>", "", i["title"]), i["link"]) for i in items]
        hits = [h for h in hits if h[0]]
        by = collections.Counter(h[0] for h in hits)
        print(f'"{q}": 웹 결과 {len(items)}건 중 판매 사이트 {len(hits)}건 — ' +
              (" · ".join(f"{k} {v}" for k, v in by.most_common()) or "없음"))
        for name, title, link in hits[:5]:
            print(f"  - {name}: {title[:50]} {link}")


if __name__ == "__main__":
    main()
