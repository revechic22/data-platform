#!/usr/bin/env python3
"""Markdown (STYLE.md format) -> styled HTML for Google Docs upload.

Usage:
  python3 tools/render_doc.py IN.md -o OUT.html [--nets RUN.json.gz] [--trend DIR]

Upload the output with Drive create_file, contentMimeType "text/html".
Google converts it to a Doc and keeps the colors, shaded boxes and tables.
If this script fails, upload the Markdown itself (text/markdown) as before.

What it does (no content is changed, only how it looks):
  # 제목            -> dark title banner (part before " · " becomes the small kicker)
  > 결론            -> blue callout box
  ## 30초 요약      -> gray box
  ### 카드 제목     -> card box; border color from the status tag; "— N점" -> 10-cell score bar
  [볼 만함] etc.    -> colored chips (text stays, so color is never the only signal)
  "라벨: 값" lines  -> gray label + value ("시점" in blue: when the evidence was written / the story happened)
  ## 기준 ...       -> small box: what is collected, where, and from what time
  "이름: 2 · 1 · 2" -> score table with shaded cells (부록 점수)
  "이름: URL"       -> the name becomes the link
  ---               -> divider
  ## 부록 ...        -> everything from here on is smaller and gray
Charts (bars made of colored blocks, native text, sharp on a phone):
  money report: candidate scores; items per net (--nets or auto from runs/<date>);
                candidates per week when >= 2 reports exist (--trend or auto)
  ledger:       count per status
  card docs:    count per status (when there is no score chart)
Video cards get a small YouTube thumbnail when the 부록 lists the link.
Standard library only.
"""
import argparse, glob, gzip, html, json, os, re, sys

# ---- theme -------------------------------------------------------------------
FONT = "'Noto Sans KR', Arial"
INK, INK2, MUTED = "#191919", "#555555", "#8A8A8A"
BLUE, BLUE_D, BLUE_L, BLUE_BG = "#257de0", "#0e3d7e", "#84b9f3", "#EEF5FE"
TRACK = "#E6E6E6"
BOX_BG = "#F6F7F9"
STATUS = {  # chip bg, chip text, card border, bar color
    "볼 만함": ("#DDF5E0", "#006c10", "#0aac23", "#0aac23"),
    "관찰": ("#FFF1CC", "#7A5200", "#f2a600", "#f2a600"),
    "테스트 중": ("#DCEBFC", "#1757ac", "#257de0", "#257de0"),
    "접음": ("#ECECEC", "#555555", "#B5B5B5", "#9C9C9C"),
}
SECTION_ACCENT = {"A": ("#257de0", "#EEF5FE"), "B": ("#00a888", "#E6F7F3"), "C": ("#f47230", "#FEF0E8")}
NET_NAMES = {"naver_cafe": "네이버 카페", "naver_blog": "네이버 블로그", "appstore": "앱스토어 리뷰",
             "apify": "Apify 도구", "kakao_blog": "다음 블로그", "kakao_cafe": "다음 카페",
             "stackexchange": "스택익스체인지", "hackernews": "해커뉴스", "youtube": "유튜브"}
SHORT_HEAD = {"돈 증거": "돈", "혼자 만들 수 있나": "제작", "입력이 쉬운가": "입력", "운영 부담": "운영"}
STATUS_RE = re.compile(r"\[(볼 만함|관찰|테스트 중|접음)\]")
URL_RE = re.compile(r"https?://[^\s<>()]+[^\s<>().,·]")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

esc = lambda s: html.escape(s, quote=False)


def chip(status, size="9pt"):
    bg, fg, _, _ = STATUS[status]
    return (f'<span style="background-color:{bg};color:{fg};font-size:{size};font-weight:bold">'
            f'&nbsp;{status}&nbsp;</span>')


def short_url(u):
    s = re.sub(r"^https?://(www\.)?", "", u)
    return s if len(s) <= 42 else s[:40] + "…"


def inline(text, chips=True):
    """Escape, then add links and status chips."""
    out, pos = [], 0
    for m in URL_RE.finditer(text):
        out.append(_inline_plain(text[pos:m.start()], chips))
        u = m.group(0)
        out.append(f'<a href="{html.escape(u)}" style="color:{BLUE}">{esc(short_url(u))}</a>')
        pos = m.end()
    out.append(_inline_plain(text[pos:], chips))
    return "".join(out)


def _inline_plain(t, chips):
    t = esc(t)
    if chips:
        t = STATUS_RE.sub(lambda m: chip(m.group(1)), t)
    t = re.sub(r"\[(\d\d:\d\d)\]", rf'<span style="color:{BLUE_D}">[\1]</span>', t)
    t = re.sub(r"\((본인 주장|추측)\)", rf'<span style="color:{MUTED}">(\1)</span>', t)
    return t


def box(inner, bg, border, pad="10pt", width="1pt"):
    return (f'<table style="width:100%;border-collapse:collapse;margin:6pt 0"><tr>'
            f'<td style="background-color:{bg};border:{width} solid {border};padding:{pad}">{inner}</td>'
            f'</tr></table>')


def p(inner, size="11pt", color=INK, extra=""):
    return f'<p style="font-size:{size};color:{color};margin:3pt 0;line-height:1.35;{extra}">{inner}</p>'


def bar_chart(rows, title, note="", max_val=None, cells=10):
    """rows: (label_html, value, color, value_text). Bars are block characters."""
    if not rows:
        return ""
    mx = max_val or max(r[1] for r in rows) or 1
    trs = []
    for label, val, color, vtxt in rows:
        n = round(val / mx * cells)
        if val > 0:
            n = max(n, 1)
        bar = (f'<span style="color:{color}">{"█" * n}</span>'
               f'<span style="color:{TRACK}">{"█" * (cells - n)}</span>')
        td = "border:none;padding:2pt 4pt;vertical-align:middle"
        trs.append(f'<tr><td style="{td};width:38%;font-size:10pt;color:{INK}">{label}</td>'
                   f'<td style="{td};width:47%;font-size:10pt;white-space:nowrap">{bar}</td>'
                   f'<td style="{td};width:15%;font-size:10pt;color:{INK2};text-align:right;white-space:nowrap">{esc(vtxt)}</td></tr>')
    head = p(f'<b>{esc(title)}</b>', "11pt", BLUE_D)
    tbl = f'<table style="width:100%;border-collapse:collapse;border:none">{"".join(trs)}</table>'
    foot = p(esc(note), "9pt", MUTED) if note else ""
    return box(head + tbl + foot, "#FFFFFF", "#DDDDDD", "8pt")


def score_table(header, rows):
    """header: list of names; rows: (label, [ints 0..2])."""
    shade = {0: ("#FFFFFF", MUTED), 1: (BLUE_L, INK), 2: (BLUE, "#FFFFFF")}
    td = "border:1pt solid #FFFFFF;padding:3pt 4pt;text-align:center;font-size:10pt"
    hs = "".join(f'<td style="{td};color:{INK2};background-color:{BOX_BG}">{esc(h)}</td>' for h in header)
    trs = [f'<tr><td style="{td};background-color:{BOX_BG}"></td>{hs}'
           f'<td style="{td};color:{INK2};background-color:{BOX_BG}">합</td></tr>']
    for label, vals in rows:
        cells = "".join(f'<td style="{td};background-color:{shade[min(v,2)][0]};color:{shade[min(v,2)][1]}">{v}</td>'
                        for v in vals)
        trs.append(f'<tr><td style="{td};text-align:left;color:{INK}">{inline(label)}</td>{cells}'
                   f'<td style="{td};color:{BLUE_D}"><b>{sum(vals)}</b></td></tr>')
    legend = p(f'칸 색: <span style="background-color:{BLUE};color:#fff">&nbsp;2&nbsp;</span> '
               f'<span style="background-color:{BLUE_L}">&nbsp;1&nbsp;</span> '
               f'<span style="border:1pt solid #ccc">&nbsp;0&nbsp;</span>', "9pt", MUTED)
    return f'<table style="width:100%;border-collapse:collapse">{"".join(trs)}</table>' + legend


# ---- parsing -----------------------------------------------------------------
def parse(md):
    """Return list of blocks: (kind, data)."""
    lines = md.splitlines()
    blocks, i = [], 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1; continue
        if ln.startswith("# "):  # first one is the title; later ones divide the doc into parts
            blocks.append(("part" if any(b[0] == "title" for b in blocks) else "title", ln[2:].strip()))
        elif ln.startswith("## "):
            blocks.append(("h2", ln[3:].strip()))
        elif ln.startswith("### "):
            blocks.append(("h3", ln[4:].strip()))
        elif ln.startswith("> "):
            blocks.append(("quote", ln[2:].strip()))
        elif ln.strip() == "---":
            blocks.append(("hr", None))
        elif re.match(r"^(- |\d+\. )", ln):
            ordered = bool(re.match(r"^\d+\. ", ln))
            items = []
            while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i].rstrip())); i += 1
            blocks.append(("ol" if ordered else "ul", items)); continue
        else:
            blocks.append(("p", ln.strip()))
        i += 1
    return blocks


def sections(blocks):
    """Group blocks by h2. Returns list of (h2_title or None, [blocks], in_appendix)."""
    out, cur, appendix = [], [None, [], False], False
    for b in blocks:
        if b[0] == "hr":
            out.append(cur); cur = [None, [], appendix]; out.append(("hr", [], appendix)); continue
        if b[0] == "part":
            out.append(cur); out.append(("part:" + b[1], [], appendix)); cur = [None, [], appendix]; continue
        if b[0] == "h2":
            appendix = appendix or b[1].startswith("부록")  # only "## 부록" starts the appendix
            out.append(cur); cur = [b[1], [], appendix]; continue
        cur[1].append(b)
    out.append(cur)
    return [tuple(s) for s in out if s[0] or s[1]]


# ---- doc-kind helpers --------------------------------------------------------
def doc_kind(path, title):
    if "notes" in os.path.basename(path) or title.startswith("누적 노트"):
        return "notes"  # ledger + playbook in one doc
    if "ledger" in path or title.startswith("후보 장부"):
        return "ledger"
    if "playbook" in path or "사고 노트" in title:
        return "playbook"
    if "money-radar" in path or title.startswith("돈 흐름"):
        return "money"
    if "insight-radar" in path or title.startswith("1인 창업 인사이트"):
        return "insight"
    return "weekly"


def card_title_parts(t):
    status = None
    m = STATUS_RE.search(t)
    if m:
        status = m.group(1); t = STATUS_RE.sub("", t).strip()
    score = None
    m = re.search(r"—\s*(\d+)점\s*$", t)
    if m:
        score = int(m.group(1)); t = t[:m.start()].strip()
    return t, status, score


def all_cards(blocks):
    return [card_title_parts(b[1]) for b in blocks if b[0] == "h3"
            and (STATUS_RE.search(b[1]) or re.search(r"—\s*\d+점", b[1]))]


def youtube_map(blocks):
    """'① https://www.youtube.com/watch?v=ID' lines in the 부록 -> {'①': ID}."""
    m = {}
    for kind, data in blocks:
        if kind == "ul":
            for it in data:
                g = re.match(r"^([①-⑳])\s+https?://(?:www\.)?youtube\.com/watch\?v=([\w-]{11})", it)
                if g:
                    m[g.group(1)] = g.group(2)
    return m


def nets_chart(path):
    try:
        d = json.load(gzip.open(path))
    except Exception:
        return ""
    cnt = {}
    for it in d.get("items", []):
        cnt[it.get("net", "?")] = cnt.get(it.get("net", "?"), 0) + 1
    rows = [(esc(NET_NAMES.get(k, k)), v, BLUE, f"{v:,}건")
            for k, v in sorted(cnt.items(), key=lambda kv: -kv[1])]
    total = sum(cnt.values())
    return bar_chart(rows, "그물별 이번 주 읽을거리",
                     f"중복·잡음을 뺀 뒤 남은 글 {total:,}건 기준 ({d.get('run_date', '')} 수집)")


def trend_chart(report_dir):
    files = sorted(glob.glob(os.path.join(report_dir, "*.md")))
    if len(files) < 2:
        return ""
    rows = []
    for f in files[-8:]:
        bl = parse(open(f, encoding="utf-8").read())
        n = len(all_cards(bl))
        date = os.path.basename(f)[:-3]
        rows.append((esc(date[5:].replace("-", "/")), n, BLUE, f"{n}개"))
    return bar_chart(rows, "주차별 후보 수", "최근 8주까지")


# ---- rendering ---------------------------------------------------------------
def render_title(t, kind):
    parts = t.split(" · ", 1)
    kicker, main = (parts[0], parts[1]) if len(parts) == 2 else ("부업 레이더", t)
    inner = (p(esc(kicker), "10pt", "#B6D5F8") +
             p(f'<b>{esc(main)}</b>', "20pt", "#FFFFFF", "line-height:1.15"))
    return box(inner, BLUE_D, BLUE_D, "12pt")


def render_card(title, body_blocks, ytmap, accent=None):
    text, status, score = card_title_parts(title)
    border, bg = (STATUS[status][2], "#FFFFFF") if status else (accent or ("#CCCCCC", "#FFFFFF"))
    head = f'<h3 style="font-size:13pt;color:{INK};margin:0 0 4pt 0">{inline(text)}</h3>'
    meta = []
    if status:
        meta.append(chip(status, "10pt"))
    if score is not None:
        n = max(0, min(10, score))
        meta.append(f'<span style="color:{BLUE}">{"█" * n}</span><span style="color:{TRACK}">{"█" * (10 - n)}</span>'
                    f'&nbsp;<span style="color:{BLUE_D};font-size:10pt"><b>{score}점</b></span>'
                    f'<span style="color:{MUTED};font-size:9pt"> / 10</span>')
    out = head + (p("&nbsp;&nbsp;".join(meta), "10pt") if meta else "")
    num = text[:1]
    if num in ytmap:
        out += (f'<p style="margin:4pt 0"><img src="https://i.ytimg.com/vi/{ytmap[num]}/mqdefault.jpg" '
                f'width="160" height="90"></p>')
    for kind, data in body_blocks:
        if kind in ("ul", "ol"):
            for it in data:
                m = re.match(r"^([^:：]{1,12}):\s+(.+)$", it)
                if m:
                    lab = m.group(1)
                    warn = lab in ("주의", "약점", "걸리는 것", "모르는 것", "반대")
                    lc = "#B4532A" if warn else (BLUE_D if lab == "시점" else MUTED)
                    out += p(f'<span style="color:{lc};font-size:9.5pt"><b>{esc(lab)}</b></span>&nbsp; {inline(m.group(2))}')
                else:
                    out += p("· " + inline(it))
        elif kind == "p":
            out += p(inline(data))
    return box(out, bg, border, "9pt", "1.5pt")


def render_list(items, ordered, small=False):
    size, color = ("10pt", INK2) if small else ("11pt", INK)
    # "이름: 2 · 1 · 2 · 2 · 1" rows -> score table (handled by caller)
    lis = []
    for it in items:
        m = re.match(r"^([^:]{1,40}):\s+(https?://\S+)$", it)
        if m:
            lis.append(f'<a href="{html.escape(m.group(2))}" style="color:{BLUE}">{esc(m.group(1))}</a>')
        else:
            lis.append(inline(it))
    tag = "ol" if ordered else "ul"
    body = "".join(f'<li style="font-size:{size};color:{color};margin:2pt 0">{x}</li>' for x in lis)
    return f'<{tag} style="margin:2pt 0">{body}</{tag}>'


def render_summary(title, blocks, kind):
    inner = f'<h2 style="font-size:14pt;color:{BLUE_D};margin:0 0 4pt 0">{esc(title)}</h2>'
    for k, d in blocks:
        if k in ("ul", "ol"):
            if k == "ol":  # big numbered thoughts
                for n, it in enumerate(d, 1):
                    inner += p(f'<span style="color:{BLUE};font-size:13pt"><b>{n}</b></span>&nbsp; {inline(it)}', "11pt")
            else:
                for it in d:
                    m = re.match(r"^([^:]{1,10}):\s+(.+)$", it)
                    g = re.match(r"^([ABC])(\d)\.\s+(.+)$", it)
                    if g:
                        col = SECTION_ACCENT[g.group(1)][0]
                        inner += p(f'<span style="color:{col}"><b>{g.group(1)}{g.group(2)}</b></span>&nbsp; {inline(g.group(3))}')
                    elif m:
                        inner += p(f'<span style="color:{BLUE_D}"><b>{esc(m.group(1))}</b></span>&nbsp; {inline(m.group(2))}')
                    else:
                        inner += p("· " + inline(it))
        elif k == "p":
            if data_is_group_label(d):
                inner += p(f'<b>{esc(d)}</b>', "10.5pt", INK2, "margin-top:8pt")
            else:
                inner += p(inline(d), "10.5pt", INK2)
    return box(inner, BOX_BG, BOX_BG, "10pt")


def data_is_group_label(s):
    return len(s) <= 12 and s.endswith("?")


def render(md_path, nets=None, trend=None):
    md = open(md_path, encoding="utf-8").read()
    blocks = parse(md)
    title = next((d for k, d in blocks if k == "title"), os.path.basename(md_path))
    kind = doc_kind(os.path.abspath(md_path), title)
    ytmap = youtube_map(blocks)
    cards = all_cards(blocks)
    date = re.search(r"(\d{4}-\d{2}-\d{2})", os.path.basename(md_path))
    if kind == "money" and nets is None and date:
        cand = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(md_path))), "runs", date.group(1), "candidates.json.gz")
        nets = cand if os.path.exists(cand) else None
    if kind == "money" and trend is None:
        trend = os.path.dirname(os.path.abspath(md_path))

    out = []
    for sec_title, sblocks, appendix in sections(blocks):
        if sec_title.startswith("part:") if sec_title else False:
            out.append(f'<h1 style="font-size:18pt;color:#FFFFFF;background-color:{BLUE};margin:22pt 0 6pt 0;padding:6pt">'
                       f'&nbsp;{esc(sec_title[5:])}&nbsp;</h1>')
            continue
        if sec_title == "hr":
            out.append(f'<hr style="border:none;border-top:1pt solid #DDDDDD;margin:14pt 0">'); continue
        if sec_title and sec_title.startswith("기준"):  # what / where / when: small boxed note
            inner = f'<h3 style="font-size:11pt;color:{INK2};margin:0 0 3pt 0">{esc(sec_title)}</h3>'
            for k, d in sblocks:
                for it in (d if k in ("ul", "ol") else [d] if k == "p" else []):
                    m = re.match(r"^([^:]{1,10}):\s+(.+)$", it)
                    inner += (p(f'<span style="color:{BLUE_D}"><b>{esc(m.group(1))}</b></span>&nbsp; {inline(m.group(2))}', "9.5pt", INK2)
                              if m else p(inline(it), "9.5pt", INK2))
            out.append(box(inner, "#FFFFFF", "#DDDDDD", "8pt"))
            continue
        if sec_title and sec_title.startswith("결정 전"):
            out.append(render_summary(sec_title, sblocks, kind))
            continue
        if sec_title and sec_title.startswith("30초 요약"):
            out.append(render_summary(sec_title, sblocks, kind))
            out.append(charts_after_summary(kind, cards, blocks, trend))
            continue
        if sec_title:
            color = MUTED if appendix else BLUE_D
            st = sec_title
            for s in STATUS:  # ledger section headings get the chip
                if st == s:
                    st = chip(s, "12pt")
                    break
            else:
                st = esc(st)
            out.append(f'<h2 style="font-size:{"13pt" if appendix else "15pt"};color:{color};margin:16pt 0 4pt 0">{st}</h2>')
        accent = None
        i = 0
        while i < len(sblocks):
            k, d = sblocks[i]
            if k == "title":
                out.append(render_title(d, kind))
            elif k == "quote":
                out.append(box(p(f'<b>{inline(d)}</b>', "13pt", BLUE_D, "line-height:1.4"), BLUE_BG, BLUE_L, "10pt"))
            elif k == "h3" and not appendix:
                body = []
                j = i + 1
                while j < len(sblocks) and sblocks[j][0] not in ("h3",):
                    body.append(sblocks[j]); j += 1
                letter = re.match(r"^([ABC])\d\.", d)
                if kind in ("playbook", "notes") and letter:
                    accent = (SECTION_ACCENT[letter.group(1)][0], "#FFFFFF")
                out.append(render_card(d, body, ytmap, accent))
                i = j; continue
            elif k == "h3":
                out.append(f'<h3 style="font-size:11.5pt;color:{INK2};margin:10pt 0 2pt 0">{inline(d)}</h3>')
                if "그물 상태" in d and nets:
                    out.append(nets_chart(nets))
            elif k in ("ul", "ol"):
                sc = [re.match(r"^(.+?):\s+(\d(?:\s*·\s*\d){2,})$", x) for x in d]
                if all(sc) and len(sc) >= 2:
                    crit = next((pd for pk, pd in sblocks if pk == "p" and pd.startswith("기준:")), "")
                    heads = [h.strip() for h in crit[3:].split("·")] if crit else []
                    heads = [SHORT_HEAD.get(re.sub(r"\(.*\)", "", h).strip(), re.sub(r"\(.*\)", "", h).strip()) for h in heads]
                    rows = [(m.group(1), [int(x) for x in re.split(r"\s*·\s*", m.group(2))]) for m in sc]
                    if len(heads) != len(rows[0][1]):
                        heads = [str(n + 1) for n in range(len(rows[0][1]))]
                    out.append(score_table(heads, rows))
                elif kind in ("ledger", "notes") and sec_title in STATUS:
                    out.append(ledger_rows(d, sec_title))
                elif sec_title == "접은 것":
                    out.append(ledger_rows(d, "접음", sep=":"))
                else:
                    out.append(render_list(d, k == "ol", appendix))
            elif k == "p":
                if kind in ("ledger", "notes") and d.startswith("상태:"):
                    out.append(p(inline(d), "9.5pt", MUTED))
                else:
                    out.append(p(inline(d), "10pt" if appendix else "11pt", INK2 if appendix else INK))
            i += 1
    body = "".join(x for x in out if x)
    # Google sometimes ignores the body font (seen on a doc with images): put it on every text element.
    body = re.sub(r'<(p|h1|h2|h3|li|td|span) style="', lambda m: f'<{m.group(1)} style="font-family:{FONT};', body)
    return compact(f'<html><head><meta charset="utf-8"></head>'
                   f'<body style="font-family:{FONT};color:{INK}">{body}</body></html>')


def compact(doc):
    """Move repeated inline styles into one <style> block (class per unique style).
    Keeps the upload small; Google Docs import honors these classes."""
    styles = {}

    def cls(m):
        st = m.group(1)
        if st not in styles:
            styles[st] = f"s{len(styles)}"
        return f'class="{styles[st]}"'
    doc = re.sub(r'style="([^"]*)"', cls, doc)
    css = "".join(f".{c}{{{st}}}" for st, c in styles.items())
    return doc.replace("<head>", f"<head><style>{css}</style>", 1)


def ledger_rows(items, status, sep=None):
    """One row per item with a status-colored left edge; the reason goes on a small gray line."""
    _, _, border, _ = STATUS[status]
    trs = []
    for it in items:
        name, rest = it, ""
        m = (re.match(r"^([^:]+):\s+(.*)$", it) if sep == ":" else
             re.match(r"^(.*?—\s*[^·]+)\s*·\s*(.*)$", it))
        if m:
            name, rest = m.group(1), m.group(2)
        trs.append(f'<tr><td style="border:none;border-left:3pt solid {border};padding:3pt 8pt">'
                   f'{p(inline(name), "11pt", INK)}{p(inline(rest), "9.5pt", MUTED) if rest else ""}</td></tr>')
    return f'<table style="width:100%;border-collapse:collapse;border:none">{"".join(trs)}</table>'


def charts_after_summary(kind, cards, blocks, trend):
    out = ""
    if kind == "money":
        rows = [(inline(t.split(" · ")[0]) + (" " + chip(st) if st else ""), s, BLUE, f"{s}점")
                for t, st, s in cards if s is not None]
        out += bar_chart(rows, "후보 점수 (10점 만점)", max_val=10)
        if trend:
            out += trend_chart(trend)
    elif kind in ("ledger", "notes"):
        counts = {}
        cur = None
        for k, d in blocks:
            if k == "h2":
                cur = d if d in STATUS else None
            elif k == "ul" and cur:
                counts[cur] = counts.get(cur, 0) + len(d)
        rows = [(chip(s), counts.get(s, 0), STATUS[s][3], f"{counts.get(s, 0)}개") for s in STATUS]
        out += bar_chart(rows, "상태별 후보 수")
    elif cards and any(st for _, st, _ in cards):
        counts = {}
        for _, st, _ in cards:
            if st:
                counts[st] = counts.get(st, 0) + 1
        rows = [(chip(s), counts[s], STATUS[s][3], f"{counts[s]}개") for s in STATUS if s in counts]
        if len(rows) >= 2:
            out += bar_chart(rows, "상태별 개수")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("md")
    ap.add_argument("-o", "--out")
    ap.add_argument("--nets", help="runs/<date>/candidates.json.gz for the per-net chart (money report)")
    ap.add_argument("--trend", help="reports dir for the week-over-week chart (money report)")
    a = ap.parse_args()
    out = render(a.md, a.nets, a.trend)
    if not a.out:
        sys.stdout.write(out); return
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(out)
    print(a.out, f"{len(out):,} bytes", file=sys.stderr)


if __name__ == "__main__":
    main()
