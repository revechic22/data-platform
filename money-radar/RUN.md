# Money Radar — weekly run instructions (for the Claude session that runs it)

Goal: give 신님 the week's top 5 candidates where **pain** and **willingness to pay** overlap,
for a solo builder, low ongoing effort. Report only; never build anything in this run.

## 1. Collect
```bash
git fetch origin claude/clever-pasteur-mmjyub && git checkout claude/clever-pasteur-mmjyub
cd money-radar && python3 radar.py
```
Takes ~3 min. It writes `data/runs/<today>/candidates.json` and appends to `data/seen.txt`.
If a net errors, keep going and list the error in the report.

## 2. Read
`python3 digest.py --net <net>` for each net (appstore, apify, kakao_blog, kakao_cafe,
naver_blog, naver_cafe, youtube, hackernews, stackexchange). Read every line. Expect heavy noise.

## 3. Score (only items that describe a real person's problem)
Drop: ads, SEO/marketing posts, news, politics, rants with no product angle, games.
Group the survivors into problem clusters (a cluster can span nets and countries). For each cluster:

| axis | 0 | 1 | 2 |
|---|---|---|---|
| 돈 증거 | none | paid product mentioned / price complaint | paid and unhappy, or rising paid tool (apify pace/wow), or "would pay" |
| 불편 증거 | one vague mention | one clear mention | ≥2 independent mentions or cross-country |
| 1인 제작 | needs team/licence/hardware | possible but heavy | small web tool/template/automation |
| 입력 단계 | user must extract data from a closed platform | some friction | user types/pastes simple input or public data |
| 운영 부담 | ongoing service/CS/live data | moderate | build once, little upkeep |

Exclude anything tied to 신님's day job (public water/sewer engineering), gray-area scraping
of platforms that forbid it, medical/legal/investment advice, and custom-order services.
Also check `data/history.md` and skip clusters already reported unless they grew.

## 4. Report (Korean, plain words)
Also save the report as `data/reports/<date>.md`. Upload it with Google Drive create_file (contentMimeType text/markdown, converted to a Google Doc) titled `돈 흐름 레이더 <YYYY-MM-DD>` into the Drive folder id in `data/drive.json`. Avoid `**bold**` right next to quotes; it does not convert cleanly.
Sections:
1. 이번 주 요약 — 3 lines; counts per net (collected/new), errors.
2. 상위 5개 후보 — for each: 한 줄 정의, 점수표, 근거 원문 링크 2–5개(net·국가 표시), 아직 모르는 것,
   "파 보려면 첫 단계" one line.
3. 다음 주 그물 조정 제안 — queries that only caught noise, new phrases seen in good items.
Be honest about evidence level: snippet-only vs full text; counts are signals, not market size.
Week 1–3 have little history, so say trends are not yet meaningful.

## 5. Save
Append one line per reported cluster to `data/history.md` (`date | cluster | scores | doc link`).
Commit `money-radar/data` and push to `claude/clever-pasteur-mmjyub`
(retry on network error; if rejected, `git fetch` + merge, then push).
Finally send a push notification: `돈 흐름 레이더: 이번 주 후보 5개 — <top cluster name>`.

## If Google Drive tools are not available
Keep the report in `data/reports/<date>.md` (committed), put the full report text in your final
response, and say at the top that the Drive upload was skipped because the scheduled task has no
Google Drive connector (the user can add it to the scheduled task in claude.ai settings).
