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

## 4. Report (Korean, follow ../STYLE.md exactly)
Save as `data/reports/<date>.md`, title `# 돈 흐름 레이더 · N주차 (M월 D일)` (N = weeks since 2026-12-18, first week = 1).
Layout (copy the shape of `data/reports/2026-12-18.md`):
1. `> 이번 주 결론:` one sentence.
2. `## 30초 요약`: 볼 것 / 버린 것 / 다음 행동 (one line each).
   Then `## 기준 (무엇을, 어디서, 언제 쓴 글을)`: 모으는 것 / 어디서 / 언제 쓴 글 / 빼는 것 — copy last week's, update the dates.
3. `## 후보 카드`: up to 5 cards, best first. Title `### ① 누가 · 무엇이 막히나 — N점 [상태]`.
   Lines (one sentence each): 누가 / 막힌 것 / 돈 증거 / 시점 / 지금 검색 / 경쟁 (check.py numbers) / 모르는 것 or 약점 / 1주 테스트.
   1주 테스트 is not a task for 신님 — do it in this run: `python3 sells.py "<what they would buy, e.g. 학원 출결 엑셀>"`
   (who already sells it: 크몽·예스폼·비즈폼…) plus demand.py and check.py, and write the result:
   `1주 테스트: 크몽 24·예스폼 10개 이미 판매 중 → 수요 있음, 차별점 필요`. 신님's 다음 행동 is only a decision.
   For [볼 만함] and [테스트 중] also add `남길 기준:` (one number that keeps it, e.g. "무료 양식 30일 다운로드 30회")
   and `접을 날짜:` (the date it is dropped if the number is not reached).
   시점 = when the evidence posts were written, not when we collected them: run `python3 when.py --card <the card's links>`
   and copy its line. Naver cafe results carry no date in search (they are not filtered to the last 8 days and can be
   years old); when.py looks them up with 신님's Naver login (saved on the proxy for apis.naver.com), but posts in
   members-only boards stay "작성일 모름(회원 전용)". Evidence older than 12 months: say so in 시점 ("오래됨") and do not
   give [볼 만함] on old or undated evidence alone — at least one dated post from the last 12 months is needed.
   Also check that people look for it *now*: `python3 demand.py "<2-3 phrases owners would type>" "<the paid app's name>"`
   (Naver monthly searches, last 30 days) and add one line `지금 검색: "출결버스" 월 9,480회 · "학원출결" 월 60회`.
   A paid app with many searches = live paid demand; near-zero searches for every phrase = weak, say so.
   If a cluster was reported before, add "지난 보고 대비: +N건" to its 돈 증거 or 막힌 것 line. Do not pad to 5.
4. `## 접은 것`: one line each with the reason.
5. `## 다음 주 그물 조정`: queries to drop / add.
6. `## 부록`: scores (one line per candidate: 돈 · 불편 · 제작 · 입력 · 운영), evidence links per card
   (say snippet-only vs full text), net status in two sentences (counts, errors).
Be honest about evidence level; counts are signals, not market size. Weeks 1–3: say trends are not yet meaningful.

Also update 1부 · 후보 장부 in `../weekly/notes.md` (the one cumulative doc, same style): move each candidate to
볼 만함 / 관찰 / 테스트 중 / 접음, keep 처음 (date we found it), update 근거 (when its evidence was written, from when.py),
the latest score and one-line reason; update the 30초 요약 counts at the top of notes.md. Do not touch 2부.
Do not upload notes.md: the Saturday evening one-pager (`../DIGEST.md`) uploads it once a week.

Check it first: `python3 ../tools/check_report.py data/reports/<date>.md` — fix every problem it prints.
If something the run tried was blocked or impossible, add a row to `../IMPOSSIBLE.md`.
Render the report: `python3 ../tools/render_doc.py data/reports/<date>.md -o /tmp/report.html`
(colors, cards, score and per-net charts; see ../STYLE.md). Upload it with Google Drive create_file
(contentMimeType text/html; if rendering failed, the Markdown with text/markdown) into the folder id in
`../weekly/drive.json` (`folder_id`, the single "부업 레이더" folder), titled like its `#` line.

## 4b. Experiment (see ../FACTORY.md — 신님 decided 2026-12-18: ship small, let usage decide)
Read the numbers (`https://tool-lab-six.vercel.app/api/stats`) into `../lab/experiments.md`; drop experiments past their
접을 날짜 that missed their bar. Then pick at most one new candidate by FACTORY.md's rules, build `../lab/<slug>/index.html`,
test it on a phone viewport with playwright, deploy the `lab/` folder to the Vercel project `tool-lab`, and add its row.
If nothing qualifies, ship nothing and say why in one line.

## 5. Save
Append one line per reported cluster to `data/history.md` (`date | cluster | scores | doc link`) — machine log; the readable view is 1부 of ../weekly/notes.md.
Commit `money-radar/data` and `weekly/notes.md` and push to `claude/clever-pasteur-mmjyub`
(retry on network error; if rejected, `git fetch` + merge, then push).
Also append `<date> | 돈 흐름 레이더 | <Drive doc URL, or the GitHub path data/reports/<date>.md if not uploaded>` to `../weekly-links.md`, and commit it.
Do not send a push notification: the Saturday evening summary (`../DIGEST.md`) tells 신님.

## If Google Drive tools are not available
Keep the report in `data/reports/<date>.md` (committed), put the full report text in your final
response, and say at the top that the Drive upload was skipped because the scheduled task has no
Google Drive connector (the user can add it to the scheduled task in claude.ai settings).
