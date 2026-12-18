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
5. Write `data/reports/<date>.md`. Per video: 기획 / 구축 / 판매 / 실패와 대응, and for each the decision
   plus the reason the founder gave ("왜 그렇게 판단했나", their words with [mm:ss]; mark your own reading
   as 추측). Then 신님에게 적용 as questions 신님 can ask themselves (✅ fits, ⚠️ caution, 📏 reality check).
   Then "이번 주에 보인 공통 생각" (thinking patterns, not items), "아이템 메모" (only if an item itself is
   useful, kept short), and "다음 주 수집 조정". Revenue figures are the speaker's claim. Leave out
   investment advice. 신님's constraints: ~1h/day beside a day job, passive income only (no custom orders),
   prefers funnels (free hook → repeat use → monetize later), logs experiments as blog content.
6. Update `data/playbook.md` (사고 노트, sections A 판단 기준 / B 일하는 방법 / C 경험): add cases to existing
   entries in its 4-line format (판단 / 밑에 깔린 생각 / 반대 사례 / 신님이 쓸 질문); add an entry only when ≥2
   different people show it, otherwise put it under 관찰 중; promote 관찰 중 items once a second person shows
   them. Items go only to 아이템 메모.
7. Upload the report to Google Drive (create_file, contentMimeType text/markdown) into the folder id in
   `data/drive.json`, title `1인 창업 인사이트 <date>`. Also upload playbook.md as `1인 창업자 사고 노트 (누적)`:
   Drive cannot replace a doc's content, so create a new doc, then trash the old one (`playbook_id` in
   `data/drive.json`) and save the new id there.
   If Drive tools are missing, put the full report in your final response and say the upload was skipped.
8. Append `<date> | 1인 창업 인사이트 | <Drive doc URL, or the GitHub path data/reports/<date>.md if not uploaded>` to `../weekly-links.md`.
   Commit `insight-radar/` and `weekly-links.md` and push to `claude/clever-pasteur-mmjyub` (on rejection: fetch + merge, push).
9. No push notification (the Saturday evening summary in `../DIGEST.md` does that). Final response: report link (or full text) and the week's most useful way of thinking in one line (as a question 신님 can ask themselves).
