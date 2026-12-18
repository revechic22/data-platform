# Insight Radar — weekly run (for the Claude session that runs it)
Goal: take solo founders' way of thinking, not their items. 신님 wants their judgment criteria (what to
start/drop and why), working methods (what they did first, in what order), and experiences (what happened
at failures and turning points, and how they reacted). Not how much they earned, and not "copy this item".
Korean output, plain words.

1. `git fetch origin claude/clever-pasteur-mmjyub && git checkout claude/clever-pasteur-mmjyub && cd insight-radar`
2. `python3 collect.py --no-fetch` → ranked queue (top 30 printed; full list in data/queue/<date>.json).
3. Choose 4 videos. Prefer: solo or ≤5-person teams; at least half the talk is process (idea, build,
   distribution, pricing, failure); digital products/apps/tools/content; a mix of Korean and overseas;
   include at least one modest or failed outcome when available (survivor bias). Strongly prefer videos
   where the founder explains WHY they decided something (reasons, doubts, what they would do differently),
   not only what happened. Skip: hiring/careers,
   big-company stories, generic "10 ideas" lists, investing advice, courses.
   Then `python3 collect.py --fetch-ids id1,id2,id3,id4` (uses Supadata credits; it stops early when few are left).
4. Read every fetched transcript in full (`data/videos/<id>.json`, field `transcript`).
5. Write `data/reports/<date>.md` in Korean, following ../STYLE.md and the shape of `data/reports/2026-12-18.md`.
   Title `# 1인 창업 인사이트 · N주차 (M월 D일)`. Layout:
   - `> 이번 주 한 문장:` the week's common lesson.
   - `## 30초 요약 — 이번 주 가져갈 생각 3개`: each a short sentence + (whose case). Thinking, not items.
   - `## 영상 카드`: one card per video, title `### ① 누구 · 한 줄 요약 [상태]`
     ([볼 만함] lots to take, [관찰] some, [접음] little or promotional). Lines: 누구 / 결정적 장면 /
     시점 (영상 올린 날 + when the story happened, from the transcript; "영상에 연도 없음" if unknown) /
     가져갈 생각 (1–2 lines, the founder's own reason; your reading marked "(추측)") / 주의.
   - `## 기준 (무엇을, 어디서, 언제 일을)` after the 30초 요약: 모으는 것 / 어디서 / 언제 일 / 빼는 것 (copy last week's, update dates).
   - `## 다음 주 수집 조정`.
   - `## 부록`: video links (channel, length) and scene timestamps [mm:ss] per video; "매출은 본인 주장".
   Leave out investment advice. 신님's constraints: ~1h/day beside a day job, passive income only (no custom
   orders), prefers funnels (free hook → repeat use → monetize later), logs experiments as blog content,
   no gray-area tactics and no money-only plays that give people nothing real.
6. Update 2부 · 사고 노트 in `../weekly/notes.md` (the one cumulative doc) in its current shape: `## 결정 전에 던질 질문 10개` lists one question per
   entry, grouped 시작할까? (A 판단 기준) / 어떻게 할까? (B 일하는 방법) / 안 될 때는? (C 경험). Each entry
   `### A1. one-sentence principle` with lines `누가:` (person — what they did), `왜:` (their stated reason),
   `반대:` (counter-case), optional `주의:` / `함께 볼 것:`. Add an entry only when ≥2 different people show it,
   otherwise add a line under 관찰 중; promote when a second person shows it. Items go to 아이템 메모 only.
   Video links and timestamps go in the 부록 list.
   Do not touch 1부 (후보 장부); you may update the "먼저 물을 것" line of the 30초 요약 at the top.
   Do not upload notes.md: the Saturday evening one-pager (`../DIGEST.md`) uploads it once a week.
7. Check it: `python3 ../tools/check_report.py data/reports/<date>.md` and fix what it prints. Render the report first: `python3 ../tools/render_doc.py data/reports/<date>.md -o /tmp/report.html`
   (colors, cards, thumbnails; see ../STYLE.md). Upload the rendered HTML (contentMimeType text/html; if rendering
   failed, the Markdown with text/markdown) to Google Drive (create_file) into the folder id in
   `../weekly/drive.json` (`folder_id`, the single "부업 레이더" folder), titled like the report's `#` line.
   If Drive tools are missing, put the full report in your final response and say the upload was skipped.
8. Append `<date> | 1인 창업 인사이트 | <Drive doc URL, or the GitHub path data/reports/<date>.md if not uploaded>` to `../weekly-links.md`.
   Commit `insight-radar/`, `weekly/notes.md` and `weekly-links.md` and push to `claude/clever-pasteur-mmjyub` (on rejection: fetch + merge, push).
9. No push notification (the Saturday evening summary in `../DIGEST.md` does that). Final response: report link (or full text) and the week's most useful way of thinking in one line (as a question 신님 can ask themselves).
