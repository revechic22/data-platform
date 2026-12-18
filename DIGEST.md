# Saturday evening summary (push notification to 신님)

Runs Saturday ~19:00 KST, after the two weekly radars (insight ~15:00, money ~16:00).
Goal: one short Korean message with only what is worth 신님's time, plus links for detail.

1. `git fetch origin claude/clever-pasteur-mmjyub && git checkout claude/clever-pasteur-mmjyub`.
2. Read `weekly-links.md` lines from the last 7 days, and the reports they point to
   (`money-radar/data/reports/`, `insight-radar/data/reports/`, newest of this week).
   Also look at `money-radar/data/history.md` to see whether a candidate is new or grew.
3. Write the message (Korean, plain words, under ~600 characters):
   - 돈 흐름: at most 3 candidates that scored ≥8 or clearly grew. One line each:
     누가·무엇이 막히나 · 점수 · 왜 지금 볼 만한지. If none qualify, say "이번 주는 볼 후보 없음".
   - 인사이트: the week's single most useful way of thinking (judgment, method or experience — not an item), as one question 신님 can ask themselves, with the video it came from.
   - 링크: one per report. A Drive URL as is; a GitHub path as
     `https://github.com/revechic22/data-platform/blob/claude/clever-pasteur-mmjyub/<path>`.
   - If a radar did not run or failed (no report this week), say so in one line.
4. Send it with PushNotification, and end the final response with the same message.
Do not change code, schedules or settings, and do not commit anything (read-only run).
