# Money Radar — weekly run instructions (for the Claude session that runs it)

Goal: give 신님 the week's top 5 candidates where **pain** and **willingness to pay** overlap,
for a solo builder, low ongoing effort. Report only; never build anything in this run.

## 1. Collect
```bash
git fetch origin claude/clever-pasteur-mmjyub && git checkout claude/clever-pasteur-mmjyub
cd money-radar && RADAR_WINDOW_DAYS=2 python3 radar.py
```
A separate daily scheduled task runs the same collection every day, so the week is already in
`data/runs/`. This run only adds today. Takes ~5 min.

## 2. Read (two stages; the week has thousands of items, most are noise)
1. `python3 digest.py --week --stats` (counts and errors for the report).
2. `python3 digest.py --week --top 600 --titles` and read every line (no net takes more than 25% of the 600, so cafe posts are not crowded out by app store / Apify). Lines are in collection order;
   the second field is a heuristic "real person with a problem" score.
3. `python3 digest.py --week --net apify --top 40` for rising paid tools.
4. Pick the ~60 most promising ids and read them in full: `python3 digest.py --week --ids 1,2,3`.
5. For each likely cluster, run `python3 check.py "<short keyword>" --country kr` (and `us` or `jp`
   if relevant). This shows competing apps with rating counts and prices, a cheap paid-demand check.

## 3. Score (only items that describe a real person's problem)
Drop: ads, SEO/marketing posts, news, politics, rants with no product angle, games.
Group survivors into **narrow** clusters: "small offices chasing staff for corporate-card receipts",
not "small business admin". A cluster can span nets and countries. For each cluster:

| axis | 0 | 1 | 2 |
|---|---|---|---|
| 돈 증거 | none | paid product mentioned / price complaint | paid and unhappy, rising paid tool, "would pay", or check.py shows paid apps with many ratings |
| 불편 증거 | one vague mention | one clear mention | ≥2 independent mentions or cross-country |
| 1인 제작 | needs team/licence/hardware | possible but heavy | small web tool/template/automation |
| 입력 단계 | user must extract data from a closed platform | some friction | user types/pastes simple input or public data |
| 운영 부담 | ongoing service/CS/live data | moderate | build once, little upkeep |

Exclude anything tied to 신님's day job (public water/sewer engineering), gray-area scraping
of platforms that forbid it, medical/legal/investment advice, and custom-order services.
Check `data/history.md`: skip clusters already reported unless they grew; if they grew, say by how much.

## 4. Report (Korean, plain words)
Also save the report as `data/reports/<date>.md`. Upload it with Google Drive create_file (contentMimeType text/markdown, converted to a Google Doc) titled `돈 흐름 레이더 <YYYY-MM-DD>` into the Drive folder id in `data/drive.json`. Avoid `**bold**` right next to quotes; it does not convert cleanly.
Sections:
1. 이번 주 요약 — 3 lines; counts per net (collected/new), errors.
2. 상위 5개 후보 — for each: 한 줄 정의(누가, 어떤 상황에서, 무엇이 막히나), 점수표,
   이번 주 언급 수(서로 다른 글 기준)와 지난 보고 대비 변화, 근거 원문 링크 2–5개(net·국가·원문 확인 여부),
   check.py 결과 요약(경쟁 앱 수·평가 수·가격), 아직 모르는 것, "1주 안에 해 볼 수 있는 가장 작은 테스트" 한 줄.
   If fewer than 5 clusters deserve it, report fewer. Do not pad.
3. 다음 주 그물 조정 제안 — queries that only caught noise, new phrases seen in good items.
Be honest about evidence level: snippet-only vs full text; counts are signals, not market size.
Week 1–3 have little history, so say trends are not yet meaningful.

## 5. Save
Append one line per reported cluster to `data/history.md` (`date | cluster | scores | doc link`).
Commit `money-radar/data` and push to `claude/clever-pasteur-mmjyub`
(retry on network error; if rejected, `git fetch` + merge, then push).
Also append `<date> | 돈 흐름 레이더 | <Drive doc URL, or the GitHub path data/reports/<date>.md if not uploaded>` to `../weekly-links.md`, and commit it.
Do not send a push notification: the Saturday evening summary (`../DIGEST.md`) tells 신님.

## If Google Drive tools are not available
Keep the report in `data/reports/<date>.md` (committed), put the full report text in your final
response, and say at the top that the Drive upload was skipped because the scheduled task has no
Google Drive connector (the user can add it to the scheduled task in claude.ai settings).
