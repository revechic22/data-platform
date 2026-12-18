#!/usr/bin/env python3
"""Quick paid-demand check for a cluster: competing App Store apps, their rating counts and prices.

  python3 check.py "교대 근무표" --country kr
Rating count is a rough proxy for how many people use (and often pay for) that kind of app.
"""
import argparse, json, urllib.parse, urllib.request
ap = argparse.ArgumentParser(); ap.add_argument("term"); ap.add_argument("--country", default="kr"); ap.add_argument("-n", type=int, default=10)
a = ap.parse_args()
u = "https://itunes.apple.com/search?" + urllib.parse.urlencode({"term": a.term, "country": a.country, "entity": "software", "limit": a.n})
r = json.load(urllib.request.urlopen(u, timeout=30))["results"]
print(f"# App Store {a.country} '{a.term}': {len(r)} apps")
for x in sorted(r, key=lambda x: -x.get("userRatingCount", 0)):
    print(f"{x.get('userRatingCount',0):>8} ratings | {x.get('averageUserRating',0):.1f}★ | {x.get('formattedPrice','')} | {x['trackName'][:50]} | {x.get('primaryGenreName')} | updated {x.get('currentVersionReleaseDate','')[:10]}")
