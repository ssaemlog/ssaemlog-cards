"""새 카드 틀 (slide 에 "layout" 이 있으면 render.py 가 이 파일로 그린다).

원칙
- 게시물마다 강사 책상 위에 실제로 있는 물건 하나로 끌고 간다(상담지, 기구 사진, 약관 종이).
- 색은 사진과 재료에서만 가져온다. 아이콘, 알약 모양 꼬리표, 쪽수, "넘겨보기"는 쓰지 않는다.
- 본문은 Pretendard, 약관 인용만 명조. 펜 글씨와 펜 자국은 hand.py 가 그린다.

문구 안 표시:  {글자} = 펜 밑줄,  [글자] = 형광펜,  \n = 줄바꿈
"""
import html
import re

import hand as H

BLUE, RED, INK, YELLOW = "#1f3fae", "#d3322a", "#15171a", "#ffe45c"

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html{-webkit-font-smoothing:antialiased}
body{width:1080px;height:1350px;position:relative;overflow:hidden;color:#15171a;background:#fff;
 font-family:'Pretendard Variable','Pretendard','Noto Sans CJK KR','Noto Sans KR',sans-serif;font-weight:500;
 word-break:keep-all;overflow-wrap:break-word;font-feature-settings:'ss05' 0}
.abs{position:absolute}
.bg{position:absolute;inset:0;width:1080px;height:1350px;object-fit:cover;display:block}
.print{mix-blend-mode:multiply}
h1{font-weight:800;letter-spacing:-.035em;line-height:1.24;white-space:pre-line}
p{font-size:41px;line-height:1.62;letter-spacing:-.018em;white-space:pre-line}
p+p{margin-top:26px}
.src{font-size:26px;line-height:1.5;letter-spacing:-.01em;color:#4d5359}
.serif{font-family:'Noto Serif CJK KR','Noto Serif KR',serif;font-weight:400;letter-spacing:-.02em}
.form{font-family:'Noto Sans CJK KR','Noto Sans KR',sans-serif;font-weight:400;letter-spacing:-.01em}
.u,.m{position:relative;display:inline-block;white-space:nowrap;text-indent:0}
.u>svg{position:absolute;left:-1%;bottom:-.20em;width:102%;height:24px}
.m>svg{position:absolute;left:-1.5%;top:calc(50% - .53em);width:103%;height:1.12em;mix-blend-mode:multiply;z-index:0}
.m>span{position:relative;z-index:1}
table{border-collapse:collapse}
"""


def esc(t):
    return html.escape(t, quote=False)


def rich(t, pen=RED, seed=1):
    """{밑줄} [형광펜] 표시를 펜 자국으로 바꾼다."""
    n = [seed]

    def u(m):
        n[0] += 1
        return f'<span class="u">{m.group(1)}{H.underline(640, 9, pen, n[0])}</span>'

    def k(m):
        n[0] += 1
        return f'<span class="m">{H.marker(400, 60, YELLOW, n[0])}<span>{m.group(1)}</span></span>'

    return re.sub(r"\[([^\]]+)\]", k, re.sub(r"\{([^}]+)\}", u, esc(t)))


def hang(t, k=.43):
    """따옴표로 시작하는 글은 따옴표를 여백으로 빼서 글자 왼쪽 끝을 맞춘다."""
    return f"text-indent:-{k}em;" if t.startswith("“") else ""


def h1(t, size, seed=1, style=""):
    return f'<h1 style="font-size:{size}px;{hang(t)}{style}">{rich(t, seed=seed)}</h1>'


def ps(lines, style=""):
    return "".join(f'<p style="{style}">{rich(l, seed=i * 5 + 2)}</p>' for i, l in enumerate(lines))


def at(x, y, inner, w=None, cls="", style=""):
    return f'<div class="abs {cls}" style="left:{x}px;top:{y}px;{f"width:{w}px;" if w else ""}{style}">{inner}</div>'


def box(checked, size=32, seed=1, pen=BLUE):
    c = f'<span class="abs" style="left:{-size * .10:.0f}px;top:{-size * .62:.0f}px">{H.check(size * 1.55, size * .20, pen, seed)}</span>' if checked else ""
    return (f'<span style="position:relative;display:inline-block;width:{size}px;height:{size}px;border:2.6px solid #1b1d20;'
            f'margin-right:.34em;vertical-align:-.10em">{c}</span>')


def bg(uri, flt="", color="#cfd5d8"):
    if not uri:
        return f'<div class="abs" style="inset:0;background:{color}"></div>'
    return f'<img class="bg" src="{uri}" style="{f"filter:{flt};" if flt else ""}">'


def heal(uri, flt, spots, r=15, dx=46):
    """사진 속 종이의 티끌이 마침표처럼 보이지 않게, 옆자리 종이로 살짝 덮는다."""
    if not uri:
        return ""
    return "".join(f'<div class="abs" style="left:{x - r}px;top:{y - r}px;width:{2 * r}px;height:{2 * r}px;background:url({uri}) {-(x - r + dx)}px {-(y - r)}px/1080px 1350px;'
                   f'filter:{flt};-webkit-mask:radial-gradient(circle,#000 45%,transparent 72%);mask:radial-gradient(circle,#000 45%,transparent 72%)"></div>' for x, y in spots)


CLIP = "brightness(1.10)"
SPOTS = [(985, 430)]                                      # 클립보드 사진에서 눈에 띄는 티끌 자리
PAPER = "brightness(1.27) saturate(.5) contrast(.97)"     # 사진 속 종이를 창가 밝기로
HANDLE = "@ssaemlog.note"


def form_row(f, w, label_w=196, fs=42, pad=30, seed=3, extra="", cols=2, lh=1.86, vpad=None):
    """상담지의 '운동 목적' 줄. f = {label, options, checked}"""
    b = "2.6px solid #1b1d20"
    one = "" if cols > 2 else f"width:{100 / cols:.2f}%;"      # 한 줄에 넷이면 글자 길이대로 두고 사이를 고르게 벌린다
    cells = "".join(
        f'<span style="display:inline-block;{one}white-space:pre;line-height:{fs * lh:.0f}px">'
        f'{box(o in f.get("checked", []), round(fs * .76), seed + i)}{esc(o)}</span>' for i, o in enumerate(f["options"]))
    if cols > 2:
        cells = f'<div style="display:flex;justify-content:space-between;padding-right:22px">{cells}</div>'
    return (f'<table class="form" style="width:{w}px;font-size:{fs}px;border:4px solid #1b1d20"><tr>'
            f'<td style="width:{label_w}px;border-right:{b};background:rgba(20,24,28,.085);text-align:center;font-weight:700;line-height:1.36;'
            f'white-space:pre-line">{esc(f["label"])}</td><td style="padding:{pad - 10 if vpad is None else vpad}px 10px {pad - 10 if vpad is None else vpad}px {pad}px;font-size:{fs}px">{cells}{extra}</td></tr></table>')


# ── 19번류: 클립보드에 끼운 상담지 ─────────────────────────
def clip_form(s, uri, foot):
    f = s["form"]
    b = "2.6px solid #1b1d20"
    head = (f'<table class="form" style="width:830px;font-size:36px;border:4px solid #1b1d20;border-bottom:0"><tr>'
            f'<td style="width:196px;height:78px;border-right:{b};background:rgba(20,24,28,.085);text-align:center;font-weight:700">{esc(f["date_label"])}</td>'
            f'<td style="padding-left:30px"><div style="position:relative;height:50px"><div class="abs" style="left:0;top:-2px">'
            f'{H.write(f["date"], 52, BLUE, .058, seed=11)}</div></div></td></tr></table>')
    out = bg(uri, CLIP) + heal(uri, CLIP, SPOTS)
    out += at(200, 262, head + form_row(f, 830, seed=5), cls="print")
    out += at(176, 338, H.circle(246, 214, 8, RED, 4))
    out += at(196, 672, h1(s["title"], s.get("size", 94)), cls="print", w=880)
    return out


def clip_question(s, uri, foot):
    out = bg(uri, CLIP) + heal(uri, CLIP, SPOTS)
    out += at(196, 292, h1(s["title"], s.get("size", 88)), cls="print", w=880)
    out += at(196, s.get("y2", 900), ps(s.get("lines", [])), w=820, cls="print")
    if foot:
        out += at(196, 1236, f'<span style="font-size:30px;font-weight:700;color:#24160a;letter-spacing:-.01em">{HANDLE}</span>')
    return out


def form_shift(s, uri, foot):
    out = bg(uri, PAPER)
    out += at(84, 96, h1(s["title"], s.get("size", 92)), w=930, cls="print")
    rows = "".join(f'<div style="margin-top:{0 if i == 0 else -4}px">{form_row(r, 912, 222, 41, 30, 4 + i * 6, cols=4, vpad=38)}</div>'
                   for i, r in enumerate(s["rows"]))
    out += at(84, s.get("y1", 400), f'<div class="form" style="font-size:30px;margin-bottom:16px;color:#33383c">{esc(s.get("form_title", ""))}</div>{rows}', cls="print")
    out += at(84, s.get("y2", 846), ps(s.get("lines", [])), w=912, cls="print")
    return out + at(84, 1262, f'<div class="src">{esc(s.get("source", ""))}</div>', w=912)


def say(s, uri, foot):
    out = bg(uri, PAPER)
    out += at(84, 104, h1(s["title"], s.get("size", 98), 3, "line-height:1.27"), w=940, cls="print")
    return out + at(84, s.get("y2", 1130), ps(s.get("lines", [])), w=880, cls="print")


def notes(s, uri, foot):
    """설명은 위에 짧게, 아래 절반은 공책 줄 위 손글씨."""
    out = bg(uri, PAPER)
    out += at(84, 96, h1(s["title"], s.get("size", 88)), w=930, cls="print")
    out += at(84, s.get("y2", 346), ps(s.get("lines", [])), w=930, cls="print")
    y, gap, hs = s.get("y1", 590), s.get("gap", 158), s.get("hs", 84)
    out += at(84, y - 14, f'<div class="form" style="font-size:28px;color:#33383c">{esc(s.get("form_title", ""))}</div>', cls="print")
    for i, l in enumerate(s["hand"]):
        base, ind = y + 14 + (i + 1) * gap, len(l) - len(l.lstrip(" "))
        out += at(0, base, '<div style="height:2.4px;background:#3a4046;opacity:.7"></div>', w=1080, cls="print")
        out += at(92 + ind * 34, base - hs * 1.12, H.write(l.strip(), hs, s.get("pen", BLUE), .056, seed=21 + i * 4, slope=-.008), cls="print")
    return out


def form_add(s, uri, foot):
    """상담지를 위에 온전히 두고, 작년 체크(파랑) 옆에 올해 목표(빨강)를 적는다."""
    f = s["form"]
    hand = "".join(f'<div style="margin:{22 if i == 0 else 20}px 0 0 {-4 + i * 6}px">{H.write(t, z, RED, .062, seed=41 + i * 3)}</div>'
                   for i, (t, z) in enumerate(zip(f["add"], f.get("add_size", [62, 70]))))
    head = (f'<table class="form" style="width:912px;font-size:40px;border:4px solid #1b1d20;border-bottom:0"><tr>'
            f'<td style="width:186px;height:92px;border-right:2.6px solid #1b1d20;background:rgba(20,24,28,.085);text-align:center;font-weight:700">{esc(f["date_label"])}</td>'
            f'<td style="padding-left:32px"><div style="position:relative;height:58px"><div class="abs" style="left:0;top:-3px">{H.write(f["date"], 60, BLUE, .058, seed=11)}</div></div></td></tr></table>')
    out = bg(uri, PAPER)
    out += at(84, 84, head + form_row(f, 912, 186, 45, 32, 5, extra=f'<div style="padding-bottom:30px">{hand}</div>', vpad=20), cls="print")
    out += at(84, s.get("y1", 700), h1(s["title"], s.get("size", 88)), w=940, cls="print")
    out += at(84, s.get("y2", 954), ps(s.get("lines", [])), w=912, cls="print")
    return out + at(84, 1262, f'<div class="src">{esc(s.get("source", ""))}</div>', w=912)


# ── 20번류: 기구 사진 ──────────────────────────────────────
MARKER = "#1d43d8"


def photo_scribble(s, uri, foot):
    """기구 사진 위에 마커로 적은 속마음. text 가 비어 있으면 물음표를 넣은 빈 동그라미(댓글로 채울 자리)를 그린다."""
    top = s.get("top", 1350 - 992)
    out = '<div class="abs" style="inset:0;background:#f3f4f3"></div>'
    if uri:
        out += f'<img class="abs" src="{uri}" style="left:0;top:{top}px;width:1080px;height:992px;object-fit:cover">'
    else:
        out += f'<div class="abs" style="left:0;top:{top}px;width:1080px;height:992px;background:#d9dcdb"></div>'
    out += at(72, s.get("y1", 70), h1(s["title"], s.get("size", 98)), w=980)
    if s.get("lines"):
        out += at(72, s.get("y2", 290), ps(s["lines"]), w=960)
    for i, k in enumerate(s["scribbles"]):
        rot = f'transform:rotate({k.get("rot", 0)}deg);transform-origin:0 0'
        if k.get("text"):
            g = H.write(k["text"], k.get("size", 66), MARKER, .080, seed=61 + i * 5, leading=1.22)
        else:
            w, h = k.get("w", 300), k.get("h", 170)
            g = (H.circle(w, h, 9, MARKER, i + 5) + f'<div class="abs" style="left:{w / 2 - 34:.0f}px;top:{h / 2 - 54:.0f}px">{H.write("?", 108, MARKER, .085, seed=9)}</div>')
        out += at(k["x"], top + k["y"], g, style=rot)
        a = k.get("arrow")
        if a:
            xs, ys = [p[0] for p in a], [p[1] for p in a]
            x0, y0, w, h = min(xs), min(ys), max(max(xs) - min(xs), 1), max(max(ys) - min(ys), 1)
            out += at(x0, top + y0, H.arrow([((x - x0) / w, (y - y0) / h) for x, y in a], w, h, 6, MARKER, seed=i + 2, head=30))
    if foot and s.get("handle"):
        out += at(36, 1290, f'<span style="font-size:28px;font-weight:600;letter-spacing:-.01em;color:#15171a">{HANDLE}</span>')
    return out


def photo_text(s, uri, foot):
    ph = s.get("photo_h", 760)
    out = '<div class="abs" style="inset:0;background:#f3f4f3"></div>'
    pos = s.get("pos", "50% 30%")
    out += (f'<div class="abs" style="left:0;top:0;width:1080px;height:{ph}px;overflow:hidden;background:#d9dcdb">'
            + (f'<img src="{uri}" style="width:1080px;height:{ph}px;object-fit:cover;object-position:{pos}">' if uri else "") + "</div>")
    out += at(72, ph + 62, h1(s["title"], s.get("size", 76)), w=940)
    return out + at(72, s.get("y2", ph + 284), ps(s.get("lines", [])), w=936)


def coil(w, loop, seed=1, h=46, step=12.4):
    """리포머 스프링: 촘촘한 코일 + 양 끝 고리(색은 사진 속 고리 색)."""
    n = int((w - 150) / step)
    x0, d = 74, ""
    for i in range(n):
        x = x0 + i * step
        d += (f"M{x:.1f} {h - 6}C{x + 1:.1f} {h - 1} {x + 7:.1f} {h - 1} {x + 9:.1f} {h - 9}" if i else f"M{x + 9:.1f} {h - 9}")
        d += f"L{x + 13:.1f} 8" + (f"C{x + 14:.1f} 2 {x + 19:.1f} 1 {x + 20:.1f} 6" if i < n - 1 else "")
    xe = x0 + n * step + 2
    m = h / 2
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="overflow:visible;display:block"><g fill="none" stroke-linecap="round">'
            f'<path d="M{x0 + 6} {m}H48" stroke="#aeb8bd" stroke-width="7"/><ellipse cx="24" cy="{m}" rx="24" ry="15" stroke="{loop}" stroke-width="8"/>'
            f'<path d="{d}" stroke="#c6d0d5" stroke-width="5.4"/>'
            f'<path d="M{xe} {m}h26" stroke="#aeb8bd" stroke-width="7"/><ellipse cx="{xe + 48}" cy="{m}" rx="22" ry="17" stroke="#aeb8bd" stroke-width="6.5"/></g></svg>')


def springs(s, uri, foot):
    """첫마디 하나를 크게, 스프링 한 줄을 사이에 두고 나머지 말은 작게."""
    out = '<div class="abs" style="inset:0;background:#232527"></div>'
    out += at(84, 96, f'<p style="font-size:42px;color:#c9d1d5">{rich(s["title"])}</p>', w=900)
    out += at(84, s.get("y1", 196), h1(s["say"], s.get("size", 116), 1, "color:#fff;line-height:1.22"), w=960)
    out += at(84, s.get("yc", 812), coil(912, "#f0b429", 1, 62))
    rest = "".join(f'<p style="font-size:{s.get("fs", 46)}px;line-height:1.5;color:#fff;letter-spacing:-.022em;{hang(l)}margin-top:{0 if i == 0 else 34}px">{rich(l)}</p>'
                   for i, l in enumerate(s["lines"]))
    return out + at(84, s.get("y2", 948), rest, w=930)


def message(s, uri, foot):
    out = '<div class="abs" style="inset:0;background:#dfe5e8"></div>'
    out += at(84, 96, h1(s["title"], s.get("size", 88)), w=930)
    body = "".join(f'<p style="font-size:44px;line-height:1.56;color:#fff;font-weight:500">{rich(l)}</p>' for l in s["lines"])
    y = s.get("y1", 392)
    out += (f'<div class="abs" style="right:64px;top:{y}px;width:860px;background:#2a56d6;border-radius:44px 44px 12px 44px;padding:50px 56px 54px">{body}'
            f'<div class="abs" style="right:8px;bottom:-54px;font-size:28px;font-weight:500;color:#5a646a">{esc(s.get("time", ""))}</div></div>')
    out += at(84, 1212, f'<p style="font-size:34px;color:#3c4449;line-height:1.5">{rich(s.get("note", ""))}</p>', w=912)
    return out


def memo(s, uri, foot):
    out = bg(uri, PAPER)
    out += at(84, 96, f'<p style="font-size:42px">{rich(s.get("lead", ""))}</p>', w=900, cls="print")
    out += at(84, s.get("y0", 196), h1(s["title"], s.get("size", 116), 1, "line-height:1.22"), w=960, cls="print")
    y, hs, gap = s.get("y1", 560), s.get("hs", 96), s.get("gap", 166)
    for i, l in enumerate(s["hand"]):
        base = y + (i + 1) * gap
        out += at(0, base, '<div style="height:2.4px;background:#3a4046;opacity:.7"></div>', w=1080, cls="print")
        out += at(100 + i * 46, base - hs * 1.12, H.write(l, hs, BLUE, .056, seed=81 + i * 5, slope=-.008), cls="print")
    return out + at(84, s.get("y2", 980), ps(s.get("lines", [])), w=912, cls="print")


# ── 21번류: 약관 종이 ──────────────────────────────────────
def blank(w, fs, ring=False):
    """밑줄 빈칸. ring 이면 빨간 펜 동그라미가 빈칸만 감싼다(옆 글자를 덮지 않게 사이를 벌린다)."""
    c, m = "", .10
    if ring:
        rw, rh, m = w + fs * .62, fs * 1.72, .46
        c = f'<span class="abs" style="left:{(w - rw) / 2:.0f}px;top:{fs * .56 - rh / 2:.0f}px">{H.circle(rw, rh, 9, RED, 6)}</span>'
    return f'<span style="position:relative;display:inline-block;width:{w}px;border-bottom:{max(3, fs * .045):.0f}px solid #1b1d20;height:.92em;vertical-align:-.10em;margin:0 {m}em">{c}</span>'


def law(t, fs, bw=190, wide=560, ring=False):
    return rich(t).replace("________", blank(wide, fs)).replace("____", blank(bw, fs, ring))


def clause_cover(s, uri, foot):
    fs = s.get("fs", 70)
    out = bg(uri, "grayscale(1) brightness(1.42) contrast(.9)", "#fbfbfa")
    out += at(76, 92, f'<div class="serif" style="font-size:{fs}px;line-height:1.72;white-space:pre-line">{law(s["clause"], fs, s.get("blank_w", 200), ring=True)}</div>', w=1000, cls="print")
    out += at(76, s.get("y1", 812), h1(s["title"], s.get("size", 98)), w=960, cls="print")
    return out + at(76, 1262, f'<div class="src">{esc(s.get("source", ""))}</div>', w=930)


def clause_note(s, uri, foot):
    fs = s.get("fs", 56)
    out = bg(uri, "grayscale(1) brightness(1.42) contrast(.9)", "#fbfbfa")
    out += at(84, 96, h1(s["title"], s.get("size", 84)), w=930, cls="print")
    out += at(84, s.get("y1", 470), f'<div class="serif" style="font-size:{fs}px;line-height:1.72;white-space:pre-line;border-top:2.4px solid #1b1d20;border-bottom:2.4px solid #1b1d20;padding:34px 0 40px">{law(s["clause"], fs)}</div>', w=912, cls="print")
    out += at(84, s.get("y2", 860), ps(s.get("lines", [])), w=912, cls="print")
    return out + at(84, 1262, f'<div class="src">{esc(s.get("source", ""))}</div>', w=912)


def tally(s, uri, foot):
    out = bg(uri, "grayscale(1) brightness(1.42) contrast(.9)", "#fbfbfa")
    out += at(84, 96, h1(s["title"], s.get("size", 88)), w=930, cls="print")
    y, rh, xs = s.get("y1", 386), s.get("row_h", 116), [84, 420, 748]
    pen = "#23262b"
    for i, c in enumerate(s["cols"]):
        out += at(xs[i + 1], y - 4, H.write(c, 48, pen, .062, seed=101 + i * 3), cls="print")
    for r, row in enumerate(s["rows"]):
        ty = y + 86 + r * rh
        out += at(84, ty - 16, '<div style="height:2px;background:#777d82;opacity:.6"></div>', w=912, cls="print")
        out += at(xs[0], ty + 18, H.write(row[0], 52, pen, .062, seed=111 + r * 3), cls="print")
        for j in (1, 2):
            if row[j]:
                n = row[j]
                out += at(xs[j], ty + 12, H.jeong(n, 66, .30, 5.6, pen, seed=r * 2 + j), cls="print")
                out += at(xs[j] + 66 * (1.30 * ((n + 4) // 5)) + 18, ty + 28, H.write(str(n), 44, "#6b7278", .062, seed=r + j * 7), cls="print")
    if s.get("mark"):
        m = s["mark"]
        out += at(m[0], m[1], H.circle(m[2], m[3], 8, RED, 9))
    out += at(84, s.get("y2", 980), ps(s.get("lines", [])), w=912, cls="print")
    return out + at(84, 1226, f'<div class="src">{esc(s.get("source", ""))}</div>', w=912)


FACES = ["font-family:'Noto Serif CJK KR','Noto Serif KR',serif;font-weight:400", "font-family:'Noto Sans CJK KR','Noto Sans KR',sans-serif;font-weight:700",
         "font-weight:600;letter-spacing:-.03em", "font-family:'Noto Sans CJK KR','Noto Sans KR',sans-serif;font-weight:400"]


def slips(s, uri, foot):
    out = '<div class="abs" style="inset:0;background:#c9ced1"></div>'
    out += at(84, 96, h1(s["title"], s.get("size", 88)), w=930)
    y = s.get("y1", 372)
    for i, k in enumerate(s["slips"]):
        out += (f'<div class="abs" style="left:{k["x"]}px;top:{y}px;width:{k["w"]}px;background:{k.get("bg", "#fff")};padding:34px 40px 38px;'
                f'transform:rotate({k.get("rot", 0)}deg);box-shadow:0 2px 5px rgba(20,28,34,.22)">'
                f'<div style="{FACES[i % 4]};font-size:{k.get("fs", 45)}px;line-height:1.5;white-space:pre-line">{rich(k["text"], seed=i * 3 + 4)}</div></div>')
        y += k["h"]
    return out + at(84, 1280, f'<div class="src" style="color:#343b40">{esc(s.get("source", ""))}</div>', w=912)


def clause_list(s, uri, foot):
    out = bg(uri, "grayscale(1) brightness(1.42) contrast(.9)", "#fbfbfa")
    out += at(84, 96, h1(s["title"], s.get("size", 88)), w=930, cls="print")
    rows = "".join(
        f'<tr><td class="serif" style="width:222px;vertical-align:top;font-size:38px;line-height:1.5;padding:38px 0 40px;border-top:2.4px solid #1b1d20;white-space:pre-line">{esc(a)}</td>'
        f'<td style="vertical-align:top;font-size:47px;line-height:1.46;letter-spacing:-.025em;font-weight:600;padding:32px 0 38px;border-top:2.4px solid #1b1d20;white-space:pre-line">{rich(b, seed=i * 4 + 3)}</td></tr>'
        for i, (a, b) in enumerate(s["rows"]))
    out += at(84, s.get("y1", 388), f'<table style="width:912px;border-bottom:2.4px solid #1b1d20">{rows}</table>', cls="print")
    out += at(84, s.get("y2", 1080), ps(s.get("lines", [])), w=912, cls="print")
    return out + at(84, 1262, f'<div class="src">{esc(s.get("source", ""))}</div>', w=912)


def tape(x, y, w, rot):
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:58px;transform:rotate({rot}deg);background:rgba(233,222,184,.78);'
            f'box-shadow:0 1px 2px rgba(40,30,10,.18)"></div>')


def notice(s, uri, foot):
    """스튜디오 문에 붙이는 A4 안내문. 빈칸은 선생님이 채운다."""
    fs = s.get("fs", 47)
    out = '<div class="abs" style="inset:0;background:#8f9b98"></div>'
    body = "".join(f'<p style="font-size:{fs}px;line-height:1.62;letter-spacing:-.025em;margin-top:{0 if i == 0 else 34}px">{law(l, fs, 150, 330)}</p>' for i, l in enumerate(s["lines"]))
    sheet = (f'<div style="position:relative;width:880px;height:1120px;background:#fdfdfb;padding:104px 84px 60px;box-shadow:0 3px 10px rgba(15,25,22,.30)" class="form">'
             f'<div style="text-align:center;font-size:64px;font-weight:700;letter-spacing:.02em;margin-bottom:60px">{esc(s["title"])}</div>{body}'
             f'<div class="abs" style="left:0;right:0;bottom:70px;text-align:center;font-size:{fs - 5}px">{law(s.get("sign", ""), fs - 5, 92)}</div></div>')
    out += f'<div class="abs" style="left:100px;top:76px;transform:rotate(-.7deg)">{sheet}{tape(330, -30, 216, 2)}</div>'
    return out + at(100, 1242, f'<p style="font-size:40px;font-weight:600;color:#14201d">{rich(s.get("note", ""))}</p>', w=880)


def photo_question(s, uri, foot):
    out = bg(uri, "", "#0c0806")
    for i, k in enumerate(s.get("hand", [])):
        out += at(k["x"], k["y"], f'<div style="transform:{k.get("tf", "none")};transform-origin:0 0;filter:blur(.6px)">{H.write(k["text"], k.get("size", 60), RED, .062, seed=131 + i)}</div>', cls="print")
    out += at(s.get("x", 430), s.get("y1", 1030), h1(s["title"], s.get("size", 68), 1, "color:#fff"), w=640)
    if foot:
        out += at(76, 1262, f'<span style="font-size:30px;font-weight:600;color:#fff;letter-spacing:-.01em">{HANDLE}</span>')
    return out


LAYOUTS = {f.__name__: f for f in (clip_form, clip_question, form_shift, say, notes, form_add, photo_scribble, photo_text, springs, message, memo,
                                   clause_cover, clause_note, tally, slips, clause_list, notice, photo_question)}


def card_html(s, idx, total, photo_uri=None, foot=True, font_css=""):
    inner = LAYOUTS[s["layout"]](s, photo_uri, foot)
    return (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{font_css}{CSS}</style></head>'
            f'<body>{inner}</body></html>')
