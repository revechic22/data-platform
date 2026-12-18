# 토요일 저녁 "이번 주 한 장" (for the Claude session that runs it)

Runs Saturday ~18:43 KST, after the two weekly radars (insight ~14:47, money ~16:13).
Goal: one page 신님 can read in 30 seconds, built from this week's two reports, with links for detail.
Also sent as a push notification.

1. `git fetch origin claude/clever-pasteur-mmjyub && git checkout claude/clever-pasteur-mmjyub`.
2. Read this week's reports (last 7 days in `weekly-links.md`): `money-radar/data/reports/`,
   `insight-radar/data/reports/`, and the one cumulative doc `weekly/notes.md` (1부 후보 장부, 2부 사고 노트).
3. Upload the cumulative doc first (so the one-pager links its new id): `python3 tools/render_doc.py weekly/notes.md -o /tmp/notes.html`,
   upload it with create_file (text/html; fallback text/markdown) as `누적 노트 · 후보와 생각` into `folder_id` in
   `weekly/drive.json`, trash the old one (`notes_id` there) and save the new id. Drive cannot replace a doc's content.
4. Write `weekly/<date>.md` in Korean, following `STYLE.md` and the shape of `weekly/2026-12-18.md`:
   - title `# 이번 주 한 장 · N주차 (M월 D일)`; `> ` one sentence: the single thing worth looking at.
   - `## 30초 요약`: 돈 흐름 (best candidate + counts of 관찰/접음) · 이번 주 생각 (one question from 2부 of notes.md,
     with whose case) · 다음 행동 (one decision for 신님, not research — the runs already did the checks).
   - `## 돈 흐름 — 볼 만한 후보`: at most 3 cards ([볼 만함] or clearly grew since last week), 2 lines each:
     왜 지금 / 걸리는 것 / 시점 (copy the card's 시점 line from the money report). If none: "이번 주는 볼 후보 없음" and one line why.
   - `## 실험 현황`: from `lab/experiments.md` — what shipped this week (link), each running experiment's numbers
     (열람 / 사용 / 내려받기) against its bar, anything dropped. This section is the point of the page.
   - `## 생각 — 이번 주 가장 쓸모 있는 것`: one card, 2 lines of cases.
   - `## 부록 (자세히 보기)`: links to this week's two reports and 누적 노트 (the new `notes_id` from step 3).
     Drive URL form: https://docs.google.com/document/d/<id>
     If a radar did not run this week, say so in one line.
5. Check it: `python3 tools/check_report.py weekly/<date>.md`, fix what it prints. Render it: `python3 tools/render_doc.py weekly/<date>.md -o /tmp/weekly.html` (see `STYLE.md`). Upload the HTML
   with Google Drive create_file (contentMimeType text/html; if rendering failed, the Markdown with text/markdown)
   into `folder_id` in `weekly/drive.json` (the single "부업 레이더" folder),
   titled like its `#` line. If Drive tools are missing, skip and link GitHub paths instead:
   `https://github.com/revechic22/data-platform/blob/claude/clever-pasteur-mmjyub/<path>`.
6. Append `<date> | 이번 주 한 장 | <url>` to `weekly-links.md`. Commit `weekly/` and `weekly-links.md` only, push to
   `claude/clever-pasteur-mmjyub` (on rejection: fetch + merge, push). Do not change code, schedules or settings.
7. Send a push notification (under ~200 characters): the `>` sentence + 다음 행동 + the one-pager link.
   End the final response with the same text.
