# Money Radar — daily collection (collect only, no report)
```bash
git fetch origin claude/clever-pasteur-mmjyub && git checkout claude/clever-pasteur-mmjyub
cd money-radar && RADAR_WINDOW_DAYS=2 python3 radar.py
git add data && git commit -m "radar: daily collection $(date +%F)" && git push origin claude/clever-pasteur-mmjyub
```
If push is rejected: `git fetch origin claude/clever-pasteur-mmjyub && git merge --no-edit FETCH_HEAD`, then push.
If a net fails, still commit what was collected. Do not score, report or change code.
End with one line: counts per net (from the script output) and any errors.
