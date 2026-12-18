#!/usr/bin/env python3
"""Check a report against the written standard before it is uploaded (STYLE.md + RUN.md).

  python3 tools/check_report.py <report.md> [...]

Prints one line per problem and exits 1 if any. Fix them, then upload. Counting how often a
report fails here, and how often 신님 changes a verdict afterwards (log it in weekly/notes.md 부록),
tells whether the weekly runs can be given bigger jobs.
"""
import re, sys

STATUS = re.compile(r"\[(볼 만함|관찰|테스트 중|접음)\]")
EMOJI = re.compile("[\U00010000-\U0010FFFF]")


def check(path):
    s = open(path, encoding="utf-8").read()
    p = []
    lines = s.splitlines()
    if not lines or not lines[0].startswith("# "):
        p.append("첫 줄이 '# 제목'이 아님")
    if not any(l.startswith("> ") for l in lines[:5]):
        p.append("맨 위 결론 한 줄(> ) 없음")
    if "## 30초 요약" not in s:
        p.append("'## 30초 요약' 없음")
    if "**" in s:
        p.append("굵게(**) 사용 — Google 문서에서 깨짐")
    if EMOJI.search(s):
        p.append("이모지(4바이트 문자) 사용 — Google 문서에서 깨짐")
    is_report = "/reports/" in path
    if is_report and "## 기준" not in s:
        p.append("'## 기준' 없음")
    money = "money-radar" in path
    for card in re.split(r"\n(?=### )", s)[1:]:
        head = card.splitlines()[0]
        if "## 부록" in card.split("\n## ")[0] or not STATUS.search(head):
            continue
        body = card.split("\n## ")[0]
        name = head[4:40]
        if is_report and "- 시점:" not in body:
            p.append(f"{name}: '시점:' 줄 없음")
        if money and is_report:
            if "- 지금 검색:" not in body:
                p.append(f"{name}: '지금 검색:' 줄 없음 (demand.py)")
            if "- 1주 테스트" not in body:
                p.append(f"{name}: '1주 테스트' 줄 없음 (sells.py 결과)")
            if "[볼 만함]" in head:
                when = re.search(r"- 시점:(.*)", body)
                if when and not re.search(r"20\d\d", when.group(1)):
                    p.append(f"{name}: [볼 만함]인데 날짜가 확인된 근거가 없음 — [관찰]로")
                if when and "오래됨" in when.group(1) and not re.search(r"2026|2025", when.group(1)):
                    p.append(f"{name}: [볼 만함]인데 근거가 오래됨 — [관찰]로")
        n_lines = sum(1 for l in body.splitlines()[1:] if l.startswith("- "))
        if n_lines > 9:
            p.append(f"{name}: 카드가 {n_lines}줄 — 너무 김")
    return p


def main():
    bad = 0
    for f in sys.argv[1:]:
        for msg in check(f):
            print(f"{f}: {msg}"); bad += 1
    print("통과" if not bad else f"문제 {bad}개")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
