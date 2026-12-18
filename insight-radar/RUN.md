# Insight Radar — weekly run (for the Claude session that runs it)
Goal: 신님 learns how successful solo founders planned, built, sold, and handled failure (not how much
they earned), and turns that into reusable recipes. Korean output, plain words.

1. `git fetch origin claude/clever-pasteur-mmjyub && git checkout claude/clever-pasteur-mmjyub && cd insight-radar`
2. `python3 collect.py --no-fetch` → ranked queue (top 30 printed; full list in data/queue/<date>.json).
3. Choose 4 videos. Prefer: solo or ≤5-person teams; at least half the talk is process (idea, build,
   distribution, pricing, failure); digital products/apps/tools/content; a mix of Korean and overseas;
   include at least one modest or failed outcome when available (survivor bias). Skip: hiring/careers,
   big-company stories, generic "10 ideas" lists, investing advice, courses.
   Then `python3 collect.py --fetch-ids id1,id2,id3,id4` (uses Supadata credits; it stops early when few are left).
4. Read every fetched transcript in full (`data/videos/<id>.json`, field `transcript`).
5. Write `data/reports/<date>.md` in the format of `data/reports/2026-12-18.md`: per video 기획 / 구축 / 판매 /
   실패와 대응 / 신님에게 적용 (✅ fits, ⚠️ caution, 📏 reality check), every claim with [mm:ss]; then
   "이번 주에 보인 공통 레시피" and "다음 주 수집 조정". Revenue figures are the speaker's claim. Leave out
   investment advice. 신님's constraints: ~1h/day beside a day job, passive income only (no custom orders),
   prefers funnels (free hook → repeat use → monetize later), logs experiments as blog content.
6. Update `data/playbook.md`: add cases to existing recipes; add a recipe only with ≥2 independent cases;
   add counter-cases too.
7. Upload the report to Google Drive (create_file, contentMimeType text/markdown) into the folder id in
   `data/drive.json`, title `1인 창업 인사이트 <date>`. Also upload playbook.md as `1인 창업 레시피북 (누적)`:
   update the existing file if `data/drive.json` has `playbook_id`, otherwise create it and save the id there.
   If Drive tools are missing, put the full report in your final response and say the upload was skipped.
8. Append `<date> | 1인 창업 인사이트 | <Drive doc URL, or the GitHub path data/reports/<date>.md if not uploaded>` to `../weekly-links.md`.
   Commit `insight-radar/` and `weekly-links.md` and push to `claude/clever-pasteur-mmjyub` (on rejection: fetch + merge, push).
9. No push notification (the Saturday evening summary in `../DIGEST.md` does that). Final response: report link (or full text) and the week's most useful recipe in one line.
