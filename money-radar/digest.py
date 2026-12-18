#!/usr/bin/env python3
"""Print a compact, numbered view of a run's candidates for scoring.
Usage: python3 digest.py [run_date] [--net NAME] [--chars N]"""
import json, os, sys
args = sys.argv[1:]
net = args[args.index("--net") + 1] if "--net" in args else None
chars = int(args[args.index("--chars") + 1]) if "--chars" in args else 160
pos = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or not args[i-1].startswith("--"))]
runs = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "runs")
run = pos[0] if pos else sorted(os.listdir(runs))[-1]
d = json.load(open(os.path.join(runs, run, "candidates.json"), encoding="utf-8"))
print(f"# run {d['run_date']} (from {d['window_from']}) previous_run={d['has_previous_run']} errors={len(d['errors'])}")
for i, it in enumerate(d["items"]):
    if net and it["net"] != net:
        continue
    m = {k: v for k, v in it["metrics"].items() if v not in (None, "", False) and k != "source"}
    print(f"{i}|{it['net']}|{it['region']}|{it['axis']}|{m}|{it['title'][:90]}|{it['text'][:chars]}")
