"""펜 글씨와 펜 자국을 SVG로 그린다 (글꼴 파일 없이, 어디서 그려도 똑같이 나온다).

- write("글자", size=60, color="#1f3fae")  : 손글씨 한 줄 또는 여러 줄(\n)
- circle / check / underline / arrow / jeong(정자 표시) / marker(형광펜)
seed 가 같으면 결과가 항상 같다. 미리보기와 실제 게시 카드가 달라지지 않게 하려는 것.
"""
import math
import random

CHO = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
JUNG = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
JONG = ["", "ㄱ", "ㄲ", "ㄳ", "ㄴ", "ㄵ", "ㄶ", "ㄷ", "ㄹ", "ㄺ", "ㄻ", "ㄼ", "ㄽ", "ㄾ", "ㄿ", "ㅀ", "ㅁ", "ㅂ", "ㅄ",
        "ㅅ", "ㅆ", "ㅇ", "ㅈ", "ㅊ", "ㅋ", "ㅌ", "ㅍ", "ㅎ"]
PAIR = {"ㄲ": "ㄱㄱ", "ㄸ": "ㄷㄷ", "ㅃ": "ㅂㅂ", "ㅆ": "ㅅㅅ", "ㅉ": "ㅈㅈ", "ㄳ": "ㄱㅅ", "ㄵ": "ㄴㅈ", "ㄶ": "ㄴㅎ", "ㄺ": "ㄹㄱ",
        "ㄻ": "ㄹㅁ", "ㄼ": "ㄹㅂ", "ㄽ": "ㄹㅅ", "ㄾ": "ㄹㅌ", "ㄿ": "ㄹㅍ", "ㅀ": "ㄹㅎ", "ㅄ": "ㅂㅅ"}


def _loop(cx, cy, rx, ry, start=-115, turn=-378, n=13):
    pts = []
    for i in range(n):
        a = math.radians(start + turn * i / (n - 1))
        k = 1 + 0.05 * i / (n - 1)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return pts


# 자음: 상자(0~1) 안의 획들. V=세로모음 옆, H=가로모음 위, F=받침
def jamo(c, where):
    if c == "ㄱ":
        if where == "V":
            return [[(.08, .17), (.45, .12), (.80, .08), (.85, .14), (.76, .42), (.54, .74), (.24, 1.0)]]
        return [[(.05, .16), (.45, .11), (.86, .07), (.92, .13), (.90, .5), (.84, 1.0)]]
    if c == "ㄴ":
        if where == "V":
            return [[(.13, .02), (.10, .42), (.11, .80), (.19, .91), (.55, .85), (1.0, .68)]]
        return [[(.08, .02), (.06, .5), (.08, .84), (.17, .94), (.6, .90), (1.02, .82)]]
    if c == "ㄷ":
        return [[(.10, .12), (.5, .08), (.88, .04)],
                [(.13, .13), (.09, .5), (.10, .85), (.19, .95), (.6, .91), (1.0, .80)]]
    if c == "ㄹ":
        return [[(.08, .10), (.45, .06), (.80, .03), (.86, .08), (.81, .40), (.74, .46), (.42, .49), (.15, .52),
                 (.10, .58), (.08, .85), (.17, .96), (.6, .92), (1.02, .81)]]
    if c == "ㅁ":
        return [[(.13, .05), (.12, .5), (.17, .96)],
                [(.11, .09), (.5, .06), (.86, .03), (.92, .09), (.89, .5), (.83, .95)],
                [(.17, .93), (.5, .91), (.86, .87)]]
    if c == "ㅂ":
        return [[(.13, .0), (.12, .5), (.17, .93)], [(.87, -.04), (.86, .45), (.83, .93)],
                [(.16, .48), (.5, .46), (.83, .43)], [(.17, .92), (.5, .91), (.85, .88)]]
    if c == "ㅅ":
        return [[(.56, .0), (.49, .30), (.31, .63), (.03, .96)], [(.46, .40), (.66, .66), (1.0, .90)]]
    if c == "ㅇ":
        return [_loop(.5, .5, .41, .43)]
    if c == "ㅈ":
        return [[(.06, .12), (.45, .08), (.82, .04), (.87, .09), (.70, .38), (.42, .69), (.03, .97)],
                [(.52, .50), (.72, .73), (1.0, .92)]]
    if c == "ㅊ":
        return [[(.40, -.12), (.60, -.04)],
                [(.06, .22), (.45, .18), (.82, .14), (.87, .19), (.70, .45), (.42, .72), (.03, .98)],
                [(.52, .56), (.72, .76), (1.0, .94)]]
    if c == "ㅋ":
        return jamo("ㄱ", where) + [[(.10, .54), (.45, .50), (.74, .45)]]
    if c == "ㅌ":
        return [[(.10, .08), (.5, .05), (.90, .01)], [(.12, .49), (.5, .46), (.82, .42)],
                [(.12, .09), (.08, .5), (.10, .87), (.19, .96), (.6, .92), (1.0, .82)]]
    if c == "ㅍ":
        return [[(.06, .10), (.5, .07), (.95, .03)], [(.32, .12), (.34, .5), (.38, .88)],
                [(.70, .10), (.67, .5), (.62, .87)], [(.0, .96), (.5, .92), (1.02, .86)]]
    if c == "ㅎ":
        return [[(.40, -.06), (.62, .01)], [(.06, .25), (.5, .21), (.96, .16)], _loop(.5, .68, .30, .28)]
    return []


VERT = {
    "ㅣ": [[(.50, .0), (.49, .5), (.45, 1.0)]],
    "ㅏ": [[(.32, .0), (.31, .5), (.27, 1.0)], [(.33, .47), (.65, .45), (1.0, .41)]],
    "ㅑ": [[(.32, .0), (.31, .5), (.27, 1.0)], [(.33, .35), (.65, .33), (.98, .30)], [(.33, .60), (.65, .58), (1.0, .54)]],
    "ㅓ": [[(.0, .47), (.3, .45), (.64, .42)], [(.70, .0), (.69, .5), (.65, 1.0)]],
    "ㅕ": [[(.02, .33), (.3, .31), (.66, .29)], [(.0, .58), (.3, .56), (.66, .53)], [(.70, .0), (.69, .5), (.65, 1.0)]],
    "ㅐ": [[(.18, .06), (.17, .5), (.15, .92)], [(.18, .48), (.45, .46), (.74, .43)], [(.79, .0), (.78, .5), (.75, 1.0)]],
    "ㅒ": [[(.18, .06), (.17, .5), (.15, .92)], [(.18, .36), (.45, .34), (.74, .32)], [(.18, .60), (.45, .58), (.74, .55)],
           [(.79, .0), (.78, .5), (.75, 1.0)]],
    "ㅔ": [[(.0, .46), (.2, .44), (.40, .42)], [(.44, .07), (.43, .5), (.41, .92)], [(.88, .0), (.87, .5), (.84, 1.0)]],
    "ㅖ": [[(.0, .34), (.2, .32), (.40, .30)], [(.0, .58), (.2, .56), (.40, .54)], [(.44, .07), (.43, .5), (.41, .92)],
           [(.88, .0), (.87, .5), (.84, 1.0)]],
}
HORI = {
    "ㅗ": [[(.50, .0), (.49, .35), (.48, .70)], [(.0, .80), (.5, .76), (1.0, .68)]],
    "ㅛ": [[(.34, .04), (.34, .4), (.35, .74)], [(.66, .0), (.65, .4), (.63, .72)], [(.0, .80), (.5, .76), (1.0, .68)]],
    "ㅜ": [[(.0, .20), (.5, .15), (1.0, .08)], [(.54, .16), (.53, .6), (.48, 1.0)]],
    "ㅠ": [[(.0, .20), (.5, .15), (1.0, .08)], [(.36, .18), (.34, .55), (.26, .95)], [(.68, .15), (.67, .55), (.64, .98)]],
    "ㅡ": [[(.0, .54), (.5, .49), (1.0, .42)]],
}
COMP = {"ㅘ": ("ㅗ", "ㅏ"), "ㅙ": ("ㅗ", "ㅐ"), "ㅚ": ("ㅗ", "ㅣ"), "ㅝ": ("ㅜ", "ㅓ"), "ㅞ": ("ㅜ", "ㅔ"), "ㅟ": ("ㅜ", "ㅣ"),
        "ㅢ": ("ㅡ", "ㅣ")}

OTHER = {  # (획들, 글자 폭)
    "0": ([_loop(.5, .52, .36, .48, -80, -372)], .56),
    "1": ([[(.36, .14), (.55, .02), (.54, .5), (.50, 1.0)]], .42),
    "2": ([[(.12, .24), (.30, .05), (.62, .03), (.78, .24), (.62, .54), (.28, .84), (.08, .97), (.14, .98), (.5, .95), (.95, .91)]], .58),
    "3": ([[(.14, .11), (.45, .0), (.76, .13), (.67, .37), (.36, .47), (.70, .54), (.83, .79), (.52, 1.0), (.08, .90)]], .56),
    "4": ([[(.56, .0), (.32, .34), (.04, .66), (.10, .68), (.5, .65), (.98, .60)], [(.70, .32), (.68, .66), (.65, 1.04)]], .60),
    "5": ([[(.25, .05), (.20, .28), (.16, .47), (.45, .39), (.82, .52), (.82, .82), (.48, 1.0), (.06, .91)],
           [(.24, .05), (.55, .03), (.92, -.02)]], .58),
    "6": ([[(.70, .0), (.36, .24), (.12, .62), (.22, .93), (.58, .98), (.82, .76), (.63, .53), (.32, .58), (.15, .74)]], .56),
    "7": ([[(.08, .10), (.45, .06), (.84, .02), (.88, .06), (.66, .44), (.44, 1.0)]], .54),
    "8": ([[(.74, .15), (.45, .0), (.18, .17), (.42, .44), (.78, .67), (.66, .94), (.32, .98), (.14, .78), (.40, .50), (.74, .28),
            (.71, .10)]], .56),
    "9": ([[(.80, .22), (.48, .02), (.18, .24), (.34, .48), (.66, .42), (.80, .20), (.79, .55), (.68, 1.0)]], .56),
    ".": ([[(.30, .95), (.34, .97)]], .30),
    ",": ([[(.40, .88), (.38, 1.0), (.24, 1.14)]], .30),
    "?": ([[(.14, .22), (.40, .02), (.78, .16), (.70, .42), (.46, .56), (.44, .74)], [(.42, .96), (.45, .97)]], .56),
    "!": ([[(.44, .02), (.40, .4), (.36, .72)], [(.33, .96), (.36, .97)]], .34),
    "…": ([[(.12, .95), (.15, .96)], [(.46, .94), (.49, .95)], [(.80, .93), (.83, .94)]], .72),
    "~": ([[(.0, .58), (.2, .44), (.45, .54), (.7, .62), (1.0, .46)]], .62),
    "-": ([[(.1, .54), (.5, .52), (.9, .50)]], .50),
    "/": ([[(.80, .02), (.45, .5), (.14, 1.04)]], .46),
    "·": ([[(.42, .51), (.52, .53)]], .36),
    ":": ([[(.40, .32), (.50, .34)], [(.36, .80), (.46, .82)]], .36),
    "(": ([[(.72, -.02), (.38, .3), (.36, .72), (.68, 1.06)]], .40),
    ")": ([[(.28, -.02), (.62, .3), (.64, .72), (.30, 1.06)]], .40),
    "+": ([[(.08, .56), (.5, .54), (.94, .52)], [(.52, .22), (.51, .55), (.50, .88)]], .56),
    "ㅋ": ([[(.10, .30), (.5, .27), (.86, .24), (.90, .30), (.82, .58), (.68, .92)], [(.14, .60), (.45, .57), (.80, .53)]], .62),
}


def _fit(strokes, x0, y0, x1, y1):
    return [[(x0 + px * (x1 - x0), y0 + py * (y1 - y0)) for px, py in s] for s in strokes]


def _cons(c, where, box):
    x0, y0, x1, y1 = box
    if c in PAIR:
        a, b = PAIR[c]
        m = (x0 + x1) / 2
        g = (x1 - x0) * .05
        return _fit(jamo(a, where), x0 - g, y0, m - g, y1) + _fit(jamo(b, where), m + g, y0, x1 + g, y1)
    return _fit(jamo(c, where), *box)


def glyph(ch):
    """글자 하나 → (획 목록, 폭). 단위는 글자 크기 1."""
    o = ord(ch)
    if 0xAC00 <= o <= 0xD7A3:
        o -= 0xAC00
        c, v, f = CHO[o // 588], JUNG[o % 588 // 28], JONG[o % 28]
        s, adv = [], .90
        if v in VERT:
            vx = {"ㅣ": (.50, .84), "ㅏ": (.55, .90), "ㅑ": (.55, .90), "ㅓ": (.42, .84), "ㅕ": (.42, .84),
                  "ㅐ": (.55, .92), "ㅒ": (.55, .92), "ㅔ": (.45, .92), "ㅖ": (.45, .92)}[v]
            adv = {"ㅣ": .82, "ㅓ": .84, "ㅕ": .84}.get(v, .92)
            if f:
                s += _cons(c, "V", (.06, .10, .48, .47)) + _fit(VERT[v], vx[0], .0, vx[1], .56)
                s += _cons(f, "F", (.20, .64, .78, .98))
            else:
                s += _cons(c, "V", (.05, .22, .49, .74)) + _fit(VERT[v], vx[0], .02, vx[1], .98)
        elif v in HORI:
            adv = .92
            if f:
                y = {"ㅗ": (.31, .56), "ㅛ": (.31, .56), "ㅜ": (.40, .66), "ㅠ": (.40, .66), "ㅡ": (.40, .56)}[v]
                s += _cons(c, "H", (.24, .01, .70, .32)) + _fit(HORI[v], .02, y[0], .90, y[1])
                s += _cons(f, "F", (.22, .68, .74, 1.0))
            else:
                y = {"ㅗ": (.48, .90), "ㅛ": (.48, .90), "ㅜ": (.56, 1.02), "ㅠ": (.56, 1.02), "ㅡ": (.58, .88)}[v]
                s += _cons(c, "H", (.20, .08, .72, .50)) + _fit(HORI[v], .0, y[0], .92, y[1])
        else:
            h, w = COMP[v]
            adv = .94
            vx = {"ㅏ": (.60, .94), "ㅐ": (.60, .94), "ㅣ": (.56, .92), "ㅓ": (.52, .90), "ㅔ": (.52, .95)}[w]
            if f:
                y = {"ㅗ": (.32, .56), "ㅜ": (.40, .64), "ㅡ": (.40, .56)}[h]
                s += _cons(c, "H", (.10, .03, .48, .32)) + _fit(HORI[h], .02, y[0], .58, y[1])
                s += _fit(VERT[w], vx[0], .0, vx[1], .62) + _cons(f, "F", (.24, .70, .80, 1.0))
            else:
                y = {"ㅗ": (.48, .84), "ㅜ": (.56, .96), "ㅡ": (.60, .86)}[h]
                s += _cons(c, "H", (.08, .12, .50, .47)) + _fit(HORI[h], .0, y[0], .60, y[1])
                s += _fit(VERT[w], vx[0], .0, vx[1], .98)
        return s, adv
    if ch in OTHER:
        st, adv = OTHER[ch]
        w = max(adv - .10, .16)
        top, bot = (.16, .92) if ch.isdigit() else (.10, .92)
        return _fit(st, .04, top, .04 + w, bot), adv
    if ch == " ":
        return [], .33
    raise ValueError(f"손글씨에 없는 글자: {ch!r} (hand.py OTHER 에 추가)")


# ── 획 → 굵기가 살아 있는 면 ───────────────────────────────
def _smooth(p, step):
    if len(p) == 2:
        p = [p[0], ((p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2), p[1]]
    q = [(2 * p[0][0] - p[1][0], 2 * p[0][1] - p[1][1])] + list(p) + [(2 * p[-1][0] - p[-2][0], 2 * p[-1][1] - p[-2][1])]
    out = []
    for i in range(1, len(q) - 2):
        p0, p1, p2, p3 = q[i - 1], q[i], q[i + 1], q[i + 2]
        d = [max(math.dist(a, b), 1e-6) ** .5 for a, b in ((p0, p1), (p1, p2), (p2, p3))]
        t0, t1 = 0, d[0]
        t2, t3 = t1 + d[1], t1 + d[1] + d[2]
        n = max(2, int(math.dist(p1, p2) / step))
        for k in range(n):
            t = t1 + (t2 - t1) * k / n
            def L(a, b, ta, tb):
                return tuple(((tb - t) * a[j] + (t - ta) * b[j]) / (tb - ta) for j in (0, 1))
            a1, a2, a3 = L(p0, p1, t0, t1), L(p1, p2, t1, t2), L(p2, p3, t2, t3)
            b1, b2 = L(a1, a2, t0, t2), L(a2, a3, t1, t3)
            out.append(L(b1, b2, t1, t2))
    out.append(p[-1])
    return out


def _ribbon(pts, w, rnd, taper=.5, press=.16):
    """점 목록 → 굵기가 조금씩 변하는 획(면). 끝은 살짝 가늘어진다."""
    n = len(pts)
    ph, fr = rnd.uniform(0, 6.28), rnd.uniform(1.2, 2.6)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        m = math.hypot(dx, dy) or 1
        t = i / max(n - 1, 1)
        ww = w * (1 + press * math.sin(ph + fr * 6.28 * t * .5))
        ww *= min(1, .78 + t * 3.2)
        if t > .82:
            ww *= 1 - taper * ((t - .82) / .18) ** 1.4
        nx, ny = -dy / m * ww / 2, dx / m * ww / 2
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in left + right[::-1]) + "Z"
    r0 = math.dist(left[0], right[0]) / 2
    r1 = math.dist(left[-1], right[-1]) / 2
    for (x, y), r in ((pts[0], r0), (pts[-1], r1)):
        d += f"M{x - r:.1f} {y:.1f}a{r:.1f} {r:.1f} 0 1 0 {2 * r:.1f} 0a{r:.1f} {r:.1f} 0 1 0 {-2 * r:.1f} 0Z"
    return d


def _wobble(pts, amp, rnd):
    a, b, f1, f2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(.5, 1.1), rnd.uniform(.5, 1.1)
    n = max(len(pts) - 1, 1)
    return [(x + amp * math.sin(a + f1 * 6.28 * i / n), y + amp * math.sin(b + f2 * 6.28 * i / n)) for i, (x, y) in enumerate(pts)]


def _svg(paths, w, h, color, style="", stretch=False):
    d = "".join(paths)
    par = ' preserveAspectRatio="none"' if stretch else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}"{par} '
            f'style="overflow:visible;display:block;{style}"><path d="{d}" fill="{color}" fill-rule="nonzero"/></svg>')


def write(text, size=60, color="#1f3fae", pen=.052, seed=7, leading=1.42, track=-.045, slope=-.012, loose=1.0, style=""):
    """손글씨. pen 은 글자 크기 대비 굵기, slope 는 줄이 오른쪽으로 올라가는 정도."""
    rnd = random.Random(seed * 1009 + len(text))
    paths, width = [], 0
    lines = text.split("\n")
    for li, line in enumerate(lines):
        x = rnd.uniform(0, .10) * size if li else 0
        base = li * size * leading
        drift = rnd.uniform(-.02, .02)
        for ch in line:
            strokes, adv = glyph(ch)
            sc = 1 + rnd.uniform(-.045, .045) * loose
            ox, oy = rnd.uniform(-.012, .012) * loose, rnd.uniform(-.03, .03) * loose
            rot = math.radians(rnd.uniform(-1.6, 1.6) * loose)
            for s in strokes:
                jx, jy = rnd.uniform(-.012, .012) * loose, rnd.uniform(-.012, .012) * loose
                q = []
                for px, py in s:
                    px += jx + rnd.uniform(-.007, .007) * loose
                    py += jy + rnd.uniform(-.007, .007) * loose
                    px, py = px * sc + ox, py * sc + oy
                    cx, cy = px - .45, py - .5
                    px, py = .45 + cx * math.cos(rot) - cy * math.sin(rot), .5 + cx * math.sin(rot) + cy * math.cos(rot)
                    px += (.5 - py) * .07
                    q.append((x + px * size, base + py * size + (slope + drift * .3) * (x + px * size)))
                pts = _wobble(_smooth(q, size * .022), size * .004 * loose, rnd)
                dot = math.dist(s[0], s[-1]) < .12 and len(s) == 2      # 점은 가늘어지지 않게 조금 굵게 찍는다
                paths.append(_ribbon(pts, size * pen * 1.35, rnd, .1, .05) if dot else _ribbon(pts, size * pen, rnd))
            x += (adv + track + rnd.uniform(-.018, .018) * loose) * size
        width = max(width, x)
    return _svg(paths, width, size * (leading * (len(lines) - 1) + 1.04), color, style)


# ── 펜 자국 ─────────────────────────────────────────────
def _mark(strokes, w, h, pen, color, seed, taper=.6, style="", amp=1.4, press=.16, stretch=False):
    rnd = random.Random(seed * 7919 + 3)
    out = []
    for s in strokes:
        pts = _wobble(_smooth([(x * w, y * h) for x, y in s], 5), amp, rnd)
        out.append(_ribbon(pts, pen, rnd, taper, press))
    return _svg(out, w, h, color, style, stretch)


def circle(w, h, pen=7, color="#d5322a", seed=1, turns=1.13, style=""):
    """동그라미: 한 바퀴 조금 넘게, 시작과 끝이 안 만난다."""
    rnd = random.Random(seed)
    n, pts, a0 = 26, [], rnd.uniform(195, 225)
    for i in range(n):
        t = i / (n - 1)
        a = math.radians(a0 + 360 * turns * t)
        k = 1 + .055 * math.sin(a * 2 + seed) + .07 * (t - .5)
        pts.append((.5 + .5 * k * math.cos(a), .5 + .5 * k * math.sin(a) * (1 + .03 * math.cos(a))))
    return _mark([pts], w, h, pen, color, seed, .5, style, 1.6)


def check(size, pen=None, color="#1f3fae", seed=1, style=""):
    return _mark([[(-.04, .50), (.06, .56), (.26, .96), (.32, .97), (.60, .42), (1.16, -.24)]], size, size, pen or size * .10, color, seed, .62,
                 style, .8, .22)


def underline(w, pen=7, color="#d5322a", seed=1, twice=False, style=""):
    s = [[(0, .55), (.35, .38), (.7, .46), (1.0, .26)]]
    if twice:
        s.append([(.06, 1.25), (.4, 1.06), (.72, 1.12), (.93, .96)])
    return _mark(s, w, 24, pen, color, seed, .6, style, 1.2, stretch=True)


def arrow(pts, w, h, pen=6, color="#1f3fae", seed=1, head=30, style=""):
    """pts: 0~1 좌표로 준 곡선. 마지막 점에 화살촉."""
    p = [(x * w, y * h) for x, y in pts]
    (x1, y1), (x2, y2) = p[-2], p[-1]
    a = math.atan2(y2 - y1, x2 - x1)
    hs = []
    for da, k in ((2.55, 1.0), (-2.62, .86)):
        hs.append([(x2, y2), (x2 + head * .5 * k * math.cos(a + da * .97), y2 + head * .5 * k * math.sin(a + da * .97)),
                   (x2 + head * k * math.cos(a + da), y2 + head * k * math.sin(a + da))])
    rnd = random.Random(seed * 31 + 5)
    out = [_ribbon(_wobble(_smooth(p, 5), 1.6, rnd), pen, rnd, .1)] + [_ribbon(_smooth(q, 4), pen, rnd, .3) for q in hs]
    return _svg(out, w, h, color, style)


def jeong(n, size=70, gap=.34, pen=None, color="#22242a", seed=1, style=""):
    """정(正)자로 세기. 다섯 개마다 한 글자."""
    five = [[(.08, .10), (.5, .07), (.93, .03)], [(.52, .08), (.51, .5), (.50, .92)], [(.52, .47), (.7, .46), (.90, .43)],
            [(.21, .44), (.20, .7), (.19, .93)], [(-.02, .97), (.5, .94), (1.04, .88)]]
    rnd = random.Random(seed * 97 + n)
    out, x = [], 0
    while n > 0:
        k = min(n, 5)
        ox, oy, sc = rnd.uniform(-.03, .03), rnd.uniform(-.04, .04), rnd.uniform(.95, 1.05)
        for s in five[:k]:
            jx, jy = rnd.uniform(-.02, .02), rnd.uniform(-.02, .02)
            q = [(x + (px * sc + ox + jx + (.5 - py) * .05) * size, (py * sc + oy + jy) * size) for px, py in s]
            out.append(_ribbon(_wobble(_smooth(q, 3), size * .006, rnd), pen or size * .075, rnd, .45))
        x += size * (1 + gap)
        n -= k
    return _svg(out, max(x - size * gap, size), size, color, style)


def marker(w, h, color="#ffe14a", seed=1, style=""):
    """형광펜: 끝이 고르지 않은 넓은 띠. 위아래 선은 손이 흔들린 만큼만 물결친다."""
    rnd = random.Random(seed * 13 + 1)
    top = [(-.010 + rnd.uniform(-.004, .004), .09)] + [(i / 4, .06 + rnd.uniform(-.028, .028)) for i in (1, 2, 3)] + [(1.010, .03)]
    bot = [(1.004 + rnd.uniform(-.004, .004), .93)] + [(i / 4, .95 + rnd.uniform(-.028, .028)) for i in (3, 2, 1)] + [(-.004, .98)]
    pts = _smooth([(x * w, y * h) for x, y in top], 6) + _smooth([(x * w, y * h) for x, y in bot], 6)
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}" '
            f'preserveAspectRatio="none" style="overflow:visible;display:block;{style}"><path d="{d}" fill="{color}"/></svg>')
