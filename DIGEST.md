# 토요일 저녁 "이번 주 한 장" (for the Claude session that runs it)

Runs Saturday ~18:43 KST, after the two weekly radars (insight ~14:47, money ~16:13).
Goal: one page 신님 can read in 30 seconds, built from this week's two reports, with links for detail.
Also sent as a push notification.

1. `git fetch origin claude/clever-pasteur-mmjyub && git checkout claude/clever-pasteur-mmjyub`.
2. Read this week's reports (last 7 days in `weekly-links.md`): `money-radar/data/reports/`, `money-radar/data/ledger.md`,
   `insight-radar/data/reports/`, `insight-radar/data/playbook.md`.
3. Write `weekly/<date>.md` in Korean, following `STYLE.md` and the shape of `weekly/2026-12-18.md`:
   - title `# 이번 주 한 장 · N주차 (M월 D일)`; `> ` one sentence: the single thing worth looking at.
   - `## 30초 요약`: 돈 흐름 (best candidate + counts of 관찰/접음) · 이번 주 생각 (one question from the playbook,
     with whose case) · 다음 행동 (one small step, ≤30 min).
   - `## 돈 흐름 — 볼 만한 후보`: at most 3 cards ([볼 만함] or clearly grew since last week), 2 lines each:
     왜 지금 / 걸리는 것 / 시점 (copy the card's 시점 line from the money report). If none: "이번 주는 볼 후보 없음" and one line why.
   - `## 생각 — 이번 주 가장 쓸모 있는 것`: one card, 2 lines of cases.
   - `## 부록 (자세히 보기)`: links to this week's two reports, 후보 장부 (`ledger_id` in money-radar/data/drive.json),
     사고 노트 (`playbook_id` in insight-radar/data/drive.json). Drive URL form: https://docs.google.com/document/d/<id>
     If a radar did not run this week, say so in one line.
4. Render it: `python3 tools/render_doc.py weekly/<date>.md -o /tmp/weekly.html` (see `STYLE.md`). Upload the HTML
   with Google Drive create_file (contentMimeType text/html; if rendering failed, the Markdown with text/markdown)
   into the folder id in `weekly/drive.json`,
   titled like its `#` line. If Drive tools are missing, skip and link GitHub paths instead:
   `https://github.com/revechic22/data-platform/blob/claude/clever-pasteur-mmjyub/<path>`.
5. Append `<date> | 이번 주 한 장 | <url>` to `weekly-links.md`. Commit `weekly/` and `weekly-links.md` only, push to
   `claude/clever-pasteur-mmjyub` (on rejection: fetch + merge, push). Do not change code, schedules or settings.
6. Send a push notification (under ~200 characters): the `>` sentence + 다음 행동 + the one-pager link.
   End the final response with the same text.
