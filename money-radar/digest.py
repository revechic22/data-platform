#!/usr/bin/env python3
"""Compact, numbered view of candidates for scoring.

  python3 digest.py --week                 # merge the last 7 days of runs (default: latest run only)
  python3 digest.py --week --titles        # stage 1: one short line per item
  python3 digest.py --week --ids 12,40,77  # stage 2: full text of chosen items
  python3 digest.py --week --net naver_cafe --chars 200
  python3 digest.py --week --stats         # counts per net and day
"""
import argparse, datetime as dt, gzip, json, os, re
Q = re.compile(r"\?|？|나요|까요|할까|있을까|ないか|ですか")
ME = re.compile(r"제가|저는|저희|우리 |나는|내가|울 ?아이|남편|\bI\b|\bI'm\b|\bmy\b|\bwe\b|私|僕")
PAIN = re.compile(r"불편|귀찮|번거|힘들|짜증|아깝|후회|안 ?되|없나요|못 ?찾|막막|답답|frustrat|annoy|wish|hate|can't|cannot|broken|useless|不便|面倒", re.I)
PAY = re.compile(r"결제|유료|구독|환불|해지|요금|돈|\$|paid|pay|subscription|refund|price|premium|課金|有料", re.I)
SEO = re.compile(r"[|｜—]|총정리|정리|방법|추천|비교|가이드|체크리스트|202[5-7]|TOP|후기 ?\d|\d+가지|완벽")


def personal_score(it):
    """Heuristic: higher = more likely a real person describing a real problem."""
    t, x = it["title"], it["text"]; s = 0
    s += 2 if Q.search(t) or Q.search(x[:200]) else 0
    s += 1 if ME.search(t + " " + x) else 0
    s += 1 if PAIN.search(t + " " + x) else 0
    s += 1 if PAY.search(t + " " + x) else 0
    if it["net"] in ("naver_blog", "kakao_blog"):
        s -= 2 if SEO.search(t) else 0
        s -= 1 if len(t) > 40 else 0
    s += {"naver_cafe": 1, "kakao_cafe": 1, "appstore": 1, "stackexchange": 1}.get(it["net"], 0)
    if it["net"] == "apify":
        s = 2 + min(3, int(it["metrics"].get("pace") or 0))
    return s
ap = argparse.ArgumentParser()
ap.add_argument("run", nargs="?"); ap.add_argument("--week", action="store_true")
ap.add_argument("--net"); ap.add_argument("--chars", type=int, default=160)
ap.add_argument("--top", type=int, help="only the N items with the highest personal_score")
ap.add_argument("--per-net", type=float, default=0.25, help="with --top: at most this share of N per net (then fill leftovers)")
ap.add_argument("--titles", action="store_true"); ap.add_argument("--ids"); ap.add_argument("--stats", action="store_true")
a = ap.parse_args()
runs = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "runs")
dates = sorted(os.listdir(runs))
if a.week:
    since = (dt.date.fromisoformat(dates[-1]) - dt.timedelta(days=6)).isoformat()
    dates = [x for x in dates if x >= since]
else:
    dates = [a.run or dates[-1]]
items, errors, counts = [], [], {}
for day in dates:
    p = os.path.join(runs, day, "candidates.json.gz")
    if not os.path.exists(p):
        continue
    d = json.load(gzip.open(p, "rt", encoding="utf-8"))
    for it in d["items"]:
        it["_day"] = day; items.append(it)
    errors += [f"{day}: {e}" for e in d.get("errors", [])]
    for n, c in d.get("counts", {}).items():
        counts.setdefault(n, {}); counts[n][day] = c
print(f"# runs {dates[0]}..{dates[-1]} ({len(dates)} days) items={len(items)} errors={len(errors)}")
for e in errors:
    print("# ERR", e)
if a.stats:
    for n, per in counts.items():
        tot = {k: sum(c.get(k, 0) for c in per.values()) for k in ("collected", "already_seen", "noise_dropped", "kept")}
        print(f"{n:14s} {tot}")
    raise SystemExit
ids = set(int(x) for x in a.ids.split(",")) if a.ids else None
for it in items:
    it["_s"] = personal_score(it)
order = [i for i in range(len(items)) if not a.net or items[i]["net"] == a.net]
if a.top:
    ranked = sorted(order, key=lambda i: -items[i]["_s"])
    cap = max(1, int(a.top * a.per_net)) if not a.net else a.top
    got, per, rest = [], {}, []
    for i in ranked:  # cap each net so app store / apify cannot crowd out cafe posts
        n = items[i]["net"]
        if per.get(n, 0) < cap and len(got) < a.top:
            got.append(i); per[n] = per.get(n, 0) + 1
        else:
            rest.append(i)
    order = sorted(got + rest[: a.top - len(got)])
    print("# per net: " + ", ".join(f"{n}={c}" for n, c in sorted(per.items())))
    print(f"# top {a.top} by personal_score (min score shown: {min(items[i]['_s'] for i in order)})")
keep = set(order)
for i, it in enumerate(items):
    if i not in keep:
        continue
    if (a.net and it["net"] != a.net) or (ids is not None and i not in ids):
        continue
    if a.titles:
        print(f"{i}|{it['_s']}|{it['net']}|{it['region']}|{it['title'][:70]}|{it['text'][:60]}")
    elif ids is not None:
        print(f"## {i} {it['net']} {it['region']} {it['_day']} {it['metrics']}\n{it['title']}\n{it['text']}\n{it['url']}\n")
    else:
        m = {k: v for k, v in it["metrics"].items() if v not in (None, "", False) and k != "source"}
        print(f"{i}|{it['net']}|{it['region']}|{it['axis']}|{m}|{it['title'][:90]}|{it['text'][:a.chars]}|{it['url']}")
