#!/usr/bin/env python3
"""v5 개선 옵션 도식(SVG) 부품 — 토론용 옵션 보고서에 쓰는 벡터 그림.

  python3 design/src/gen_options_v5.py preview   → design/v5/_preview_*.svg (부품 점검용)

부품은 모두 색·개수·단위를 인자로 받는다(옵션이 정해지기 전이라 고정하지 않음).
- jacket_front(): 정복 상의 앞판 도식(바탕색·포인트색·수장·견장·가슴/허리 주머니·앞판 절개선 변형)
- board(): 어깨 견장 클로즈업(계급 또는 근속 표시)
- service_*(): 근속 표시 방식(막대·점·숫자 월계관·소매 사선)
- swatch(): 색 견본(바탕 + 포인트 + 금색 단추)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from gen_assets import (GOLD, GOLD_D, GOLD_L, SANS, chevron, gold_grad, insignia_center_y,  # noqa: E402
                        mugung_leaf, nco_insignia, star, svg)
from gen_assets_v4 import band_chevron, band_mugung  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "v5")
os.makedirs(OUT, exist_ok=True)

INK, MUTED, LINE, PAPER = "#1A201C", "#5E655F", "#C9CDC7", "#FFFFFF"
SHIRT, SHIRT_D = "#D3D6D2", "#9EA59D"
TIE = "#141618"

# 후보 색(화면 근사, 예시값). 실제 원단색은 색견본으로 따로 정한다.
COLORS = {
    "black": ("흑색", "#15171A"),
    "navy": ("짙은 감색", "#161D2B"),
    "charcoal": ("차콜", "#2B2D30"),
    "deepgreen": ("현행 흑녹", "#1E2823"),
    "amrok": ("암록", "#2A5034"),   # 육군 공식 상징색 암록색(RGB 42/80/52)
}


def save(name, content):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("saved v5/" + name, len(content), "bytes")
    return path


def text(x, y, s, size=22, w=600, c=INK, anchor="start", ls=0):
    return (f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="{size}" font-weight="{w}" fill="{c}" '
            f'text-anchor="{anchor}" letter-spacing="{ls}">{s}</text>')


# ───────────────────────── 색 도우미 ─────────────────────────
def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    """a와 b를 t(0~1) 비율로 섞은 색."""
    ra, rb = _rgb(a), _rgb(b)
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(ra, rb))


def path(pts, close=True):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + (" Z" if close else "")


def mirror(pts, cx=500):
    return [(2 * cx - x, y) for x, y in pts]


def lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


# ───────────────────────── 정복 상의 앞판 도식 ─────────────────────────
# 좌표계 1000×1000, 가운데 x=500. 화면 왼쪽 = 착용자 오른쪽.
NP = (448, 118)                    # 목옆점
SP = (296, 170)                    # 어깨끝점
UA = (352, 322)                    # 겨드랑이
SL_CO, SL_CI = (232, 648), (316, 668)   # 소매 끝 바깥·안쪽
BREAK = (500, 428)                 # 라펠이 꺾이는 점(첫 단추 위)
TIP, GORGE, COLL = (364, 240), (414, 232), (400, 204)   # 피크 끝, 고지선 안쪽, 칼라 끝
ROLL = (454, 140)                  # 라펠 접힘선 위 끝
BUTTONS = (456, 544, 632, 720)
HEM_Y = 792


def _sleeve_quad(t0, t1):
    """소매 끝에서부터 t0~t1(0=소매 끝, 1=어깨) 구간의 사각형(왼쪽 소매)."""
    top_out, top_in = SP, UA
    a = lerp(SL_CO, top_out, t0)
    b = lerp(SL_CI, top_in, t0)
    c = lerp(SL_CI, top_in, t1)
    d = lerp(SL_CO, top_out, t1)
    return [a, b, c, d]


def jacket_front(base, accent=None, cuff="mugung", strap="plain", piping=(), collar_badge=None,
                 buttons=GOLD, shirt=SHIRT, tie=TIE, uid="j", strap_left=None, strap_right=None,
                 shade=0.0, line=None, collar_fill=None, strap_edge=None, chest="pocket", lower="flap",
                 seams=False):
    """정복 상의 앞판 도식. 반환: (defs, body).

    cuff: 'mugung'(현행 무궁화 1줄) | 'chevron'(갈매기 1줄) | 'accent'(포인트색 띠+금 테) | 'none'
    strap: 'plain'(현행 견장대) | 'accent'(포인트색 견장대)
    piping: 포인트색 가는 선을 넣을 자리 — 'lapel', 'collar', 'flap', 'cuff', 'front'
    collar_badge: 칼라에 다는 작은 휘장 SVG(가운데 0,0 기준, 지름 약 40) 또는 None
    strap_left/right: 견장 위 내용 SVG(0,0 기준, 세로 방향, 길이 약 90) — 화면 왼쪽/오른쪽
    chest: 'pocket'(기본, 현행 남군 겉붙임 가슴 주머니 + 뚜껑) | 'none'(가슴 주머니·뚜껑 없음, 현행 여군)
           | 'flap'(주머니 몸판 없이 뚜껑만 84×34px ≈ 110×45mm + 단추 1개, 1E 여군 제안)
    lower: 'flap'(기본, 허리 뚜껑 주머니) | 'slant'(바깥쪽으로 20° 내려가는 사선 입술선, 현행 여군)
    seams: True면 앞판 세로 절개선 2줄(현행 여군 상의의 허리 줄임 재단, 견장대 밑 → 밑단). 뚜껑보다 먼저 그린다.
    기본값(chest='pocket', lower='flap', seams=False)은 인자를 더하기 전과 똑같은 SVG를 낸다.
    """
    accent = accent or "#2F6B45"
    ln = line or mix(base, "#FFFFFF", 0.30)        # 바느질·외곽선(어두운 바탕에서 보이도록 밝게)
    fill = mix(base, "#FFFFFF", shade) if shade else base
    over = mix(fill, "#FFFFFF", 0.06)              # 라펠·칼라처럼 겹친 면은 아주 조금 밝게
    sw = 2.2
    st = f'stroke="{ln}" stroke-width="{sw}" stroke-linejoin="round"'
    d = gold_grad(f"{uid}Gold")
    g = []

    # 소매(몸판 뒤)
    sleeve = [SP, SL_CO, SL_CI, UA]
    for pts in (sleeve, mirror(sleeve)):
        g.append(f'<path d="{path(pts)}" fill="{fill}" {st}/>')
    # 소매 끝 단 접힘 표시
    for pts in (_sleeve_quad(0.0, 0.035), mirror(_sleeve_quad(0.0, 0.035))):
        g.append(f'<path d="{path(pts)}" fill="none" stroke="{ln}" stroke-width="1.2" stroke-dasharray="5 4"/>')

    # 몸판
    body = (f"M{NP[0]},{NP[1]} L{SP[0]},{SP[1]} L{UA[0]},{UA[1]} Q372,540 354,{HEM_Y - 12} "
            f"Q430,{HEM_Y + 4} 500,{HEM_Y} Q570,{HEM_Y + 4} 646,{HEM_Y - 12} Q628,540 {1000 - UA[0]},{UA[1]} "
            f"L{1000 - SP[0]},{SP[1]} L{1000 - NP[0]},{NP[1]} Q500,132 {NP[0]},{NP[1]} Z")
    g.append(f'<path d="{body}" fill="{fill}" {st}/>')
    # 셔츠·넥타이(V 안)
    g.append(f'<path d="{path([NP, (500, 108), mirror([NP])[0], BREAK])}" fill="{shirt}" stroke="{mix(shirt, "#000000", .25)}" stroke-width="1.6"/>')
    g.append(f'<path d="M488,124 L512,124 L507,152 L493,152 Z" fill="{tie}"/>'
             f'<path d="M493,152 L507,152 L516,{BREAK[1] - 40} L500,{BREAK[1] - 18} L484,{BREAK[1] - 40} Z" fill="{tie}"/>')
    # 뒤 칼라(목 뒤)
    g.append(f'<path d="M432,108 Q500,86 568,108 L560,122 Q500,104 440,122 Z" fill="{over}" {st}/>')

    # 앞여밈선과 아랫단 컷어웨이
    g.append(f'<path d="M{BREAK[0]},{BREAK[1]} L500,{HEM_Y - 44} Q503,{HEM_Y - 14} 540,{HEM_Y + 1}" fill="none" {st}/>'
             f'<path d="M500,{HEM_Y - 44} Q497,{HEM_Y - 14} 462,{HEM_Y + 1}" fill="none" stroke="{ln}" stroke-width="1.4"/>')
    if "front" in piping:
        g.append(f'<path d="M{BREAK[0] + 3},{BREAK[1]} L503,{HEM_Y - 44} Q506,{HEM_Y - 16} 540,{HEM_Y - 2}" fill="none" stroke="{accent}" stroke-width="5"/>')

    # 앞판 세로 절개선(seams): 뚜껑보다 먼저 그려 가슴 뚜껑·라펠이 그 위를 덮는다.
    # 몸통 곡선은 M395,196 Q376,430 392,712. 위는 견장대 밑(396,150)에서 시작해 어깨에서 끊겨 보이지 않게,
    # 아래는 밑단(396,787)까지 이어 밑단이 보이는 그림에서도 중간에 끝나지 않게 한다.
    if seams:
        for d_seam in ("M396,150 L395,196 Q376,430 392,712 L396,787", "M604,150 L605,196 Q624,430 608,712 L604,787"):
            g.append(f'<path d="{d_seam}" fill="none" stroke="{ln}" stroke-width="1.6"/>')

    # 가슴 주머니(겉붙임, 박스 주름) + 뚜껑 + 단추
    if chest == "pocket":
        for sgn in (-1, 1):
            x0 = 362 if sgn < 0 else 562
            pk = [(x0, 356), (x0 + 76, 356), (x0 + 76, 462), (x0 + 70, 468), (x0 + 6, 468), (x0, 462)]
            g.append(f'<path d="{path(pk)}" fill="{fill}" {st}/>')
            g.append(f'<path d="M{x0 + 30},360 L{x0 + 30},466 M{x0 + 46},360 L{x0 + 46},466" stroke="{ln}" stroke-width="1.3"/>')
            fl = [(x0 - 5, 340), (x0 + 81, 340), (x0 + 81, 368), (x0 + 38, 384), (x0 - 5, 368)]
            g.append(f'<path d="{path(fl)}" fill="{over}" {st}/>')
            if "flap" in piping:
                g.append(f'<path d="{path(fl[1:] + fl[:1], False)}" fill="none" stroke="{accent}" stroke-width="3.4" '
                         f'transform="translate(0,0)"/>')
            g.append(f'<circle cx="{x0 + 38}" cy="368" r="7.5" fill="url(#{uid}Gold)" stroke="{GOLD_D}" stroke-width="1"/>')
    elif chest == "flap":
        # 뚜껑만: 화면 왼쪽 x0−2~x0+82(x0=362), y 340~374, 남군 뚜껑처럼 아래 가운데가 뾰족. 화면 오른쪽은 좌우 대칭
        x0 = 362
        fl = [(x0 - 2, 340), (x0 + 82, 340), (x0 + 82, 362), (x0 + 40, 374), (x0 - 2, 362)]
        for pts in (fl, mirror(fl)):
            g.append(f'<path d="{path(pts)}" fill="{over}" {st}/>')
            if "flap" in piping:
                g.append(f'<path d="{path(pts[1:] + pts[:1], False)}" fill="none" stroke="{accent}" stroke-width="3.4"/>')
            g.append(f'<circle cx="{pts[3][0]}" cy="360" r="7.5" fill="url(#{uid}Gold)" stroke="{GOLD_D}" stroke-width="1"/>')
    elif chest != "none":
        raise ValueError(f"chest must be 'pocket', 'none' or 'flap': {chest!r}")
    # 허리 뚜껑 주머니 + 단추
    if lower == "flap":
        for sgn in (-1, 1):
            x0 = 360 if sgn < 0 else 532
            fl = [(x0, 600), (x0 + 108, 600), (x0 + 108, 640), (x0 + 54, 654), (x0, 640)]
            g.append(f'<path d="{path(fl)}" fill="{over}" {st}/>')
            if "flap" in piping:
                g.append(f'<path d="{path(fl[1:] + fl[:1], False)}" fill="none" stroke="{accent}" stroke-width="3.4"/>')
            g.append(f'<circle cx="{x0 + 54}" cy="634" r="7.5" fill="url(#{uid}Gold)" stroke="{GOLD_D}" stroke-width="1"/>')
    elif lower == "slant":
        # 허리 사선 입술선: 앞쪽 (480,606)에서 바깥쪽으로 20° 내려가 (367,647)까지, 길이 120px. 화면 오른쪽은 좌우 대칭
        for (ax, ay), (bx, by) in (((480, 606), (367, 647)), ((520, 606), (633, 647))):
            g.append(f'<path d="M{ax},{ay} L{bx},{by}" fill="none" stroke="{ln}" stroke-width="2.4" stroke-linecap="round"/>')
    else:
        raise ValueError(f"lower must be 'flap' or 'slant': {lower!r}")

    # 칼라 잎과 라펠(좌우)
    collar = [GORGE, COLL, (432, 106), (462, 116), ROLL]
    lapel = [BREAK, TIP, GORGE, ROLL]
    for side in (-1, 1):
        c = collar if side < 0 else mirror(collar)
        lp = lapel if side < 0 else mirror(lapel)
        g.append(f'<path d="{path(c)}" fill="{collar_fill or over}" {st}/>')
        g.append(f'<path d="{path(lp)}" fill="{over}" {st}/>')
        if "lapel" in piping:
            g.append(f'<path d="{path([lp[0], lp[1], lp[2]], False)}" fill="none" stroke="{accent}" stroke-width="5.5" stroke-linejoin="round"/>')
        if "collar" in piping:
            g.append(f'<path d="{path([c[0], c[1], c[2]], False)}" fill="none" stroke="{accent}" stroke-width="5.5" stroke-linejoin="round"/>')
        if collar_badge:
            bx, by = (420, 160) if side < 0 else (580, 160)
            g.append(f'<g transform="translate({bx},{by}) scale(.62)">{collar_badge}</g>')

    # 단추 4개
    for y in BUTTONS:
        col = f"url(#{uid}Gold)" if buttons == GOLD else buttons
        g.append(f'<circle cx="500" cy="{y}" r="11" fill="{col}" stroke="{GOLD_D if buttons == GOLD else ln}" stroke-width="1.2"/>')

    # 견장대(어깨) + 단추 + 견장 위 내용
    for side in (-1, 1):
        p0 = (440, 136) if side < 0 else (560, 136)       # 칼라 쪽 끝
        p1 = (314, 178) if side < 0 else (686, 178)       # 어깨끝 쪽
        ux, uy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(ux, uy)
        ux, uy = ux / L, uy / L
        nx, ny = uy, -ux
        h = 15
        pts = [(p0[0] - ux * 14, p0[1] - uy * 14), (p0[0] + nx * h, p0[1] + ny * h), (p1[0] + nx * h, p1[1] + ny * h),
               (p1[0] - nx * h, p1[1] - ny * h), (p0[0] - nx * h, p0[1] - ny * h)]
        sfill = accent if strap == "accent" else over
        g.append(f'<path d="{path(pts)}" fill="{sfill}" {st}/>')
        if strap_edge:
            g.append(f'<path d="{path(pts)}" fill="none" stroke="{strap_edge}" stroke-width="2.6" stroke-linejoin="round"/>')
        g.append(f'<circle cx="{p0[0] + ux * 4:.1f}" cy="{p0[1] + uy * 4:.1f}" r="6.5" fill="url(#{uid}Gold)" stroke="{GOLD_D}" stroke-width="1"/>')
        content = strap_left if side < 0 else strap_right
        if content:
            mx, my = p0[0] + ux * L * 0.58, p0[1] + uy * L * 0.58
            rot = math.degrees(math.atan2(-ux, uy))     # 내용의 '위'가 목 쪽을 향하게
            g.append(f'<g transform="translate({mx:.1f},{my:.1f}) rotate({rot:.1f})">{content}</g>')

    # 수장(소매 끝에서 약 7cm, 폭 약 2.8cm: 이 도식에서 1cm ≈ 7.6px)
    if cuff != "none":
        t0, t1 = 0.112, 0.158
        for side in (-1, 1):
            q = _sleeve_quad(t0, t1)
            q = q if side < 0 else mirror(q)
            cid = f"{uid}Cuff{'L' if side < 0 else 'R'}"
            d += f'<clipPath id="{cid}"><path d="{path(q)}"/></clipPath>'
            (ax, ay), (bx, by), (cx_, cy_), (dx, dy) = q
            ang = math.degrees(math.atan2(by - ay, bx - ax))
            midx, midy = (ax + bx + cx_ + dx) / 4, (ay + by + cy_ + dy) / 4
            wlen = math.hypot(bx - ax, by - ay) + 20
            hh = math.hypot(dx - ax, dy - ay)
            if cuff == "mugung":
                band = band_mugung(-wlen / 2, wlen / 2, 0, hh, f"url(#{uid}Gold)", GOLD_D, 0.4)
            elif cuff == "chevron":
                band = band_chevron(-wlen / 2, wlen / 2, 0, hh, f"url(#{uid}Gold)", GOLD_D, 0.4)
            else:  # 포인트색 띠 + 금 테
                band = (f'<rect x="{-wlen / 2}" y="{-hh / 2}" width="{wlen}" height="{hh}" fill="{accent}"/>'
                        f'<rect x="{-wlen / 2}" y="{-hh / 2}" width="{wlen}" height="{hh * .16:.1f}" fill="url(#{uid}Gold)"/>'
                        f'<rect x="{-wlen / 2}" y="{hh / 2 - hh * .16:.1f}" width="{wlen}" height="{hh * .16:.1f}" fill="url(#{uid}Gold)"/>')
            g.append(f'<g clip-path="url(#{cid})"><g transform="translate({midx:.1f},{midy:.1f}) rotate({ang:.1f})">{band}</g></g>')
    if "cuff" in piping:
        for side in (-1, 1):
            q = _sleeve_quad(0.05, 0.05)
            q = q if side < 0 else mirror(q)
            g.append(f'<path d="M{q[0][0]:.1f},{q[0][1]:.1f} L{q[1][0]:.1f},{q[1][1]:.1f}" stroke="{accent}" stroke-width="4"/>')
    return d, "".join(g)


# ───────────────────────── 견장(어깨) 클로즈업 ─────────────────────────
def board(x, y, w=120, L=300, base="#15171A", edge=None, content="", button=True, uid="b", piping_w=7):
    """어깨 견장 클로즈업(위 = 목 쪽). content는 (0,0)이 견장 가운데인 SVG."""
    ln = mix(base, "#FFFFFF", 0.28)
    tip = w * 0.42
    pts = [(x, y + tip), (x + w / 2, y), (x + w, y + tip), (x + w, y + L), (x, y + L)]
    g = [f'<path d="{path(pts)}" fill="{base}" stroke="{ln}" stroke-width="2"/>']
    if edge:
        inset = piping_w / 2 + 1
        ip = [(x + inset, y + tip + 2), (x + w / 2, y + inset + 1), (x + w - inset, y + tip + 2), (x + w - inset, y + L - inset),
              (x + inset, y + L - inset)]
        g.append(f'<path d="{path(ip)}" fill="none" stroke="{edge}" stroke-width="{piping_w}" stroke-linejoin="round"/>')
    g.append(f'<path d="{path([(x + 9, y + tip + 6), (x + w / 2, y + 12), (x + w - 9, y + tip + 6), (x + w - 9, y + L - 9), (x + 9, y + L - 9)])}" '
             f'fill="none" stroke="{ln}" stroke-width="1.2" stroke-dasharray="5 4"/>')
    if button:
        g.append(f'<circle cx="{x + w / 2}" cy="{y + tip + 4}" r="{w * 0.12:.1f}" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width="1"/>')
    if content:
        cy = y + tip + (L - tip) * 0.56
        g.append(f'<g transform="translate({x + w / 2},{cy:.1f})">{content}</g>')
    return "".join(g)


def rank_mark(n, with_star, scale=0.62):
    """부사관 계급장(갈매기 + 무궁화잎 받침), (0,0) 기준 가운데."""
    return (f'<g transform="scale({scale}) translate(-60,{-insignia_center_y(n):.1f})">'
            f'{nco_insignia(n, with_star, "url(#gGold)", GOLD_D, 0.8)}</g>')


# ───────────────────────── 근속 표시 방식 ─────────────────────────
def service_bars_dots(years, big=5, w=78, bar_h=11, gap=7, dot_r=5.2, fill="url(#gGold)", stroke=GOLD_D):
    """big년마다 가로 막대 1개, 나머지 1년마다 점 1개. (0,0) 기준 가운데 정렬, 막대는 위에서 아래로 쌓는다."""
    nb, nd = years // big, years % big
    rows_h = nb * bar_h + max(0, nb - 1) * gap + (gap + dot_r * 2 if nd else 0)
    y = -rows_h / 2
    g = []
    for i in range(nb):
        g.append(f'<rect x="{-w / 2}" y="{y:.1f}" width="{w}" height="{bar_h}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width=".8"/>')
        y += bar_h + gap
    if nd:
        y += 0 if nb == 0 else 0
        span = (nd - 1) * dot_r * 3
        for k in range(nd):
            g.append(f'<circle cx="{-span / 2 + k * dot_r * 3:.1f}" cy="{y + dot_r:.1f}" r="{dot_r}" fill="{fill}" stroke="{stroke}" stroke-width=".8"/>')
    return "".join(g)


def service_combo(years, w=78, bar_h=10, gap=6, dot_r=5, big_r=14, fill="url(#gGold)", stroke=GOLD_D):
    """로마 숫자처럼 큰 표지(마름모)=10년, 막대=5년, 점=1년. 26년 = 마름모 2 + 막대 1 + 점 1. (0,0) 기준."""
    nt, rest = divmod(years, 10)
    nb, nd = divmod(rest, 5)
    rows = []
    if nt:
        rows.append(("big", nt, big_r * 2))
    rows += [("bar", 1, bar_h)] * nb
    if nd:
        rows.append(("dot", nd, dot_r * 2))
    total = sum(r[2] for r in rows) + gap * max(0, len(rows) - 1)
    y = -total / 2
    g = []
    for kind, n, h in rows:
        if kind == "big":
            span = (n - 1) * big_r * 2.4
            for k in range(n):
                cx, cy = -span / 2 + k * big_r * 2.4, y + big_r
                g.append(f'<path d="M{cx},{cy - big_r} L{cx + big_r * .78:.1f},{cy} L{cx},{cy + big_r} L{cx - big_r * .78:.1f},{cy} Z" '
                         f'fill="{fill}" stroke="{stroke}" stroke-width=".8"/>')
        elif kind == "bar":
            g.append(f'<rect x="{-w / 2}" y="{y:.1f}" width="{w}" height="{bar_h}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width=".8"/>')
        else:
            span = (n - 1) * dot_r * 3
            for k in range(n):
                g.append(f'<circle cx="{-span / 2 + k * dot_r * 3:.1f}" cy="{y + dot_r:.1f}" r="{dot_r}" fill="{fill}" stroke="{stroke}" stroke-width=".8"/>')
        y += h + gap
    return "".join(g)


def service_chevrons(years, unit=5, half_w=34, depth=18, t=8, step=15, fill="url(#gGold)", stroke=GOLD_D):
    """unit년마다 위로 향한 작은 갈매기(∧) 1개를 쌓는다. (0,0) 기준."""
    n = years // unit
    g = []
    total = (n - 1) * step + depth + t
    base_y = total / 2
    for i in range(n):
        apex = base_y - depth - t - i * step
        # 위로 향한 ∧: chevron()은 아래 V이므로 직접 그린다
        x0, x1 = -half_w, half_w
        g.append(f'<path d="M{x0},{apex + depth:.1f} L0,{apex:.1f} L{x1},{apex + depth:.1f} L{x1},{apex + depth + t:.1f} '
                 f'L0,{apex + t:.1f} L{x0},{apex + depth + t:.1f} Z" fill="{fill}" stroke="{stroke}" stroke-width=".8"/>')
    return "".join(g)


def service_stars(years, unit=5, R=11, fill="url(#gGold)", stroke=GOLD_D, per_row=3):
    n = years // unit
    g = []
    rows = math.ceil(n / per_row) if n else 0
    for i in range(n):
        r, c = divmod(i, per_row)
        in_row = min(per_row, n - r * per_row)
        cx = (c - (in_row - 1) / 2) * R * 2.6
        cy = (r - (rows - 1) / 2) * R * 2.5
        g.append(f'<path d="{star(cx, cy, R, R * 0.42)}" fill="{fill}" stroke="{stroke}" stroke-width=".8"/>')
    return "".join(g)


def laurel_number(years, r=46, num_size=None, fill="url(#gGold)", stroke=GOLD_D, ink=None, leaves=7):
    """잎 관(아래에서 위로 벌어지는 두 가지, 가지마다 잎이 짝지어 붙음) 안에 근속 연수 숫자. (0,0) 기준."""
    g = []
    L, W = r * 0.36, r * 0.13
    for side in (-1, 1):
        degs = [258 - k / (leaves - 1) * 136 for k in range(leaves)] if side < 0 else \
               [-78 + k / (leaves - 1) * 136 for k in range(leaves)]
        # 가지(가는 호)
        a0, a1 = math.radians(degs[0]), math.radians(degs[-1])
        sweep = 1 if side < 0 else 0
        g.append(f'<path d="M{r * math.cos(a0):.1f},{-r * math.sin(a0):.1f} A{r},{r} 0 0 {sweep} '
                 f'{r * math.cos(a1):.1f},{-r * math.sin(a1):.1f}" fill="none" stroke="{stroke}" stroke-width="{r * .035:.2f}"/>')
        for k, deg in enumerate(degs):
            a = math.radians(deg)
            px, py = r * math.cos(a), -r * math.sin(a)
            if side < 0:
                tang = math.degrees(math.atan2(math.cos(a), math.sin(a)))
            else:
                tang = math.degrees(math.atan2(-math.cos(a), -math.sin(a)))
            out = -1 if side < 0 else 1           # 바깥쪽으로 기우는 방향
            sc = 0.75 + 0.25 * (k / (leaves - 1))   # 위로 갈수록 조금 커짐
            for tilt in (34 * out, -30 * out):
                g.append(f'<g transform="translate({px:.1f},{py:.1f}) rotate({tang + tilt:.1f}) scale({sc:.2f})">'
                         f'<path d="{mugung_leaf(L, W, 3)}" fill="{fill}" stroke="{stroke}" stroke-width=".6"/></g>')
    # 아래 매듭
    g.append(f'<path d="M{-r * .2:.1f},{r * .99:.1f} Q0,{r * 1.1:.1f} {r * .2:.1f},{r * .99:.1f}" fill="none" stroke="{stroke}" stroke-width="{r * .07:.1f}" stroke-linecap="round"/>')
    ns = num_size or r * 0.9
    g.append(f'<text x="0" y="{ns * 0.36:.1f}" text-anchor="middle" font-family="{SANS}" font-size="{ns:.1f}" font-weight="800" '
             f'fill="{ink or fill}" stroke="{stroke}" stroke-width=".6">{years}</text>')
    return "".join(g)


def sleeve_stripes(n, half_len=34, t=9, step=16, fill="url(#gGold)", stroke=GOLD_D):
    """소매 아래쪽 사선 근속 줄(해군·해병 정근장처럼). (0,0) 기준 가운데, 아래 줄부터 위로 쌓는다."""
    g = []
    total = (n - 1) * step
    for k in range(n):
        cy = total / 2 - k * step
        g.append(f'<path d="M{-half_len},{cy + 18:.1f} L{half_len},{cy - 18:.1f} L{half_len},{cy - 18 + t:.1f} '
                 f'L{-half_len},{cy + 18 + t:.1f} Z" fill="{fill}" stroke="{stroke}" stroke-width=".8"/>')
    return "".join(g)


# ───────────────────────── 소매(옆 모습) ─────────────────────────
def sleeve_side(x, y, base, band="mugung", stripes=None, accent=None, uid="s", w_top=200, w_bot=180, h=420):
    """소매 아랫부분 옆 모습. stripes: SVG(0,0 기준) — 수장 위에 놓인다. 1px ≈ 0.6mm."""
    cx = x + w_top / 2
    xl1, xr1 = x + (w_top - w_bot) / 2, x + (w_top + w_bot) / 2
    p = f"M{x},{y} L{x + w_top},{y} L{xr1},{y + h} Q{cx},{y + h + 10} {xl1},{y + h} Z"
    ln = mix(base, "#FFFFFF", 0.28)
    g = [f'<path d="{p}" fill="{base}" stroke="{ln}" stroke-width="2"/>']
    band_h, band_bottom = 46, y + h - 116     # 폭 2.8cm, 소매 끝에서 7cm(1cm ≈ 16.6px 가정)
    yc = band_bottom - band_h / 2
    clip = f'<clipPath id="{uid}C"><path d="{p}"/></clipPath>'
    if band == "mugung":
        b = band_mugung(x - 10, x + w_top + 10, yc, band_h, "url(#gGold)", GOLD_D, 0.5)
    elif band == "chevron":
        b = band_chevron(x - 10, x + w_top + 10, yc, band_h, "url(#gGold)", GOLD_D, 0.5)
    elif band == "accent":
        b = (f'<rect x="{x - 10}" y="{yc - band_h / 2}" width="{w_top + 20}" height="{band_h}" fill="{accent}"/>'
             f'<rect x="{x - 10}" y="{yc - band_h / 2}" width="{w_top + 20}" height="7" fill="url(#gGold)"/>'
             f'<rect x="{x - 10}" y="{yc + band_h / 2 - 7}" width="{w_top + 20}" height="7" fill="url(#gGold)"/>')
    else:
        b = ""
    g.append(f'<g clip-path="url(#{uid}C)">{b}</g>')
    if stripes:
        g.append(f'<g transform="translate({cx},{yc - band_h / 2 - 70})">{stripes}</g>')
    return clip, "".join(g), (yc, band_h)


# ───────────────────────── 색 견본 ─────────────────────────
def swatch(x, y, base, accent=None, w=220, h=150, name="", sub="", uid="w"):
    """원단 사각형 + (선택) 포인트색 파이핑 + 금색 단추."""
    ln = mix(base, "#FFFFFF", 0.25)
    g = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{base}" stroke="{ln}" stroke-width="1.5"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="url(#twill)" opacity=".9"/>']
    if accent:
        g.append(f'<path d="M{x + w * .58},{y} L{x + w * .30},{y + h}" stroke="{accent}" stroke-width="9"/>')
    g.append(f'<circle cx="{x + w * .80}" cy="{y + h * .5}" r="17" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width="1.2"/>')
    if name:
        g.append(text(x + w / 2, y + h + 34, name, 24, 800, INK, "middle"))
    if sub:
        g.append(text(x + w / 2, y + h + 62, sub, 18, 500, MUTED, "middle"))
    return "".join(g)


TWILL = ('<pattern id="twill" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(-35)">'
         '<line x1="0" y1="0" x2="0" y2="6" stroke="#FFFFFF" stroke-opacity=".05" stroke-width="2"/></pattern>')


# ───────────────────────── 근속 표시: 별·갈매기 계열(사용자 제안 검토용) ─────────────────────────
def wreathed_star(R=13, fill="url(#gGold)", stroke=GOLD_D):
    """작은 잎 관으로 감싼 별(장성 계급장의 맨 별과 구분). (0,0) 기준, 지름 약 R*3.4."""
    ring = laurel_number("", r=R * 1.45, fill=fill, stroke=stroke, leaves=6)
    return ring + f'<path d="{star(0, 0, R, R * 0.42)}" fill="{fill}" stroke="{stroke}" stroke-width=".8"/>'


def wreath_branch_mark(r=40, fill="url(#gGold)", stroke=GOLD_D):
    """2B '연륜 잎 관' 마크: 무궁화 잎 관(쌓인 시간) 안에 곧게 선 무궁화 가지(자라는 전문성). (0,0) 기준, 지름 약 r*2.3.
    ③ 근속 표지(잎 관 별)·근속기장 메달과 같은 잎 관 가족. 칼라 휘장(약 22mm)에서도 읽히게 잎과 줄기를 굵게 둔다."""
    g = [laurel_number("", r=r, fill=fill, stroke=stroke, leaves=7)]
    sw = max(1.2, r * 0.07)
    top, bot = -r * 0.62, r * 0.66
    # 줄기(아래가 조금 굵은 사다리꼴)
    g.append(f'<path d="M{-sw * .55:.1f},{top + r * .1:.1f} L{sw * .55:.1f},{top + r * .1:.1f} L{sw * .8:.1f},{bot:.1f} '
             f'L{-sw * .8:.1f},{bot:.1f} Z" fill="{fill}" stroke="{stroke}" stroke-width=".6"/>')
    # 잎 3장(왼·오른·왼 번갈아, 위로 비스듬히)
    L, W = r * 0.40, r * 0.15
    for (yy, ang, sc) in ((r * 0.30, -150, 1.0), (r * 0.02, -32, 1.0), (-r * 0.24, -146, 0.86)):
        g.append(f'<g transform="translate(0,{yy:.1f}) rotate({ang}) scale({sc})">'
                 f'<path d="{mugung_leaf(L, W, 3)}" fill="{fill}" stroke="{stroke}" stroke-width=".6"/>'
                 f'<path d="M1,0 L{L * .8:.1f},0" stroke="{stroke}" stroke-width="{max(.5, r * .012):.2f}"/></g>')
    # 맨 위 꽃봉오리
    g.append(f'<ellipse cx="0" cy="{top:.1f}" rx="{r * .11:.1f}" ry="{r * .17:.1f}" fill="{fill}" stroke="{stroke}" stroke-width=".7"/>')
    g.append(f'<path d="M{-r * .1:.1f},{top + r * .1:.1f} Q0,{top + r * .02:.1f} {r * .1:.1f},{top + r * .1:.1f}" fill="none" '
             f'stroke="{stroke}" stroke-width="{max(.6, r * .02):.2f}"/>')
    return "".join(g)


def _chev(cx, cy, half_w, depth, t, up=False, fill="url(#gGold)", stroke=GOLD_D, outline=False):
    """cy = 갈매기 꼭짓점. up=False면 아래로 향한 V(부사관 계급장과 같은 방향), True면 ∧."""
    s = -1 if up else 1
    top = cy - s * depth
    d = (f"M{cx - half_w:.1f},{top:.1f} L{cx:.1f},{cy:.1f} L{cx + half_w:.1f},{top:.1f} "
         f"L{cx + half_w:.1f},{top + s * t:.1f} L{cx:.1f},{cy + s * t:.1f} L{cx - half_w:.1f},{top + s * t:.1f} Z")
    if outline:
        return f'<path d="{d}" fill="none" stroke="{GOLD}" stroke-width="2.4" stroke-linejoin="miter"/>'
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width=".8" stroke-linejoin="miter"/>'


def svc_stars_chevrons(years, star_unit=10, chev_unit=3, up=False, wreath=False, s=1.0, slim=False):
    """별(또는 잎 관 별) = star_unit년, 갈매기 = chev_unit년. 별 줄이 위, 갈매기는 그 아래에 쌓는다. (0,0) 기준."""
    ns, rest = divmod(years, star_unit)
    nc = rest // chev_unit
    R = 13 * s
    star_h = (R * 3.4 if wreath else R * 2.1) if ns else 0
    hw, dep, t, step = (30 * s, 16 * s, 6 * s, 12 * s) if slim else (40 * s, 26 * s, 10 * s, 17 * s)
    chev_h = (dep + t + (nc - 1) * step) if nc else 0
    gap = 12 * s if ns and nc else 0
    total = star_h + gap + chev_h
    y = -total / 2
    g = []
    if ns:
        sp = (R * 3.6 if wreath else R * 2.5)
        for k in range(ns):
            cx = (k - (ns - 1) / 2) * sp
            cy = y + star_h / 2
            if wreath:
                g.append(f'<g transform="translate({cx:.1f},{cy:.1f})">{wreathed_star(R)}</g>')
            else:
                g.append(f'<path d="{star(cx, cy, R, R * 0.42)}" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width=".8"/>')
        y += star_h + gap
    for k in range(nc):
        if up:      # ∧: 꼭짓점이 위. 아래 것부터 위로 쌓지 않고 위에서 아래로 나란히
            apex = y + k * step
        else:       # V: 꼭짓점이 아래
            apex = y + dep + k * step
        g.append(_chev(0, apex, hw, dep, t, up=up))
    return "".join(g)


def svc_stars_bars_ticks(years, s=1.0, wreath=False):
    """별(10년) + 굵은 막대(5년) + 짧은 세로 막대(1년). (0,0) 기준."""
    ns, rest = divmod(years, 10)
    nb, nt = divmod(rest, 5)
    R = 13 * s
    rows = []
    if ns:
        rows.append(("star", ns, R * 3.4 if wreath else R * 2.1))
    if nb:
        rows.append(("bar", nb, 12 * s))
    if nt:
        rows.append(("tick", nt, 24 * s))
    gap = 10 * s
    total = sum(h for _, _, h in rows) + gap * max(0, len(rows) - 1)
    y = -total / 2
    g = []
    for kind, n, h in rows:
        if kind == "star":
            sp = R * 3.6 if wreath else R * 2.5
            for k in range(n):
                cx = (k - (n - 1) / 2) * sp
                if wreath:
                    g.append(f'<g transform="translate({cx:.1f},{y + h / 2:.1f})">{wreathed_star(R)}</g>')
                else:
                    g.append(f'<path d="{star(cx, y + h / 2, R, R * 0.42)}" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width=".8"/>')
        elif kind == "bar":
            g.append(f'<rect x="{-40 * s:.1f}" y="{y:.1f}" width="{80 * s:.1f}" height="{h:.1f}" rx="2" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width=".8"/>')
        else:
            w, sp = 8 * s, 16 * s
            span = (n - 1) * sp
            for k in range(n):
                g.append(f'<rect x="{-span / 2 + k * sp - w / 2:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="1.5" '
                         f'fill="url(#gGold)" stroke="{GOLD_D}" stroke-width=".8"/>')
        y += h + gap
    return "".join(g)


DIAG_ANGLE = 45                        # 3년 사선 막대 기울기(세로에서). 정면도에서 견장이 가로로 누워도 사선으로 읽히게 45°
DIAG_L, DIAG_T, DIAG_SP = 32, 8, 22     # 막대 길이·굵기·간격(s=1 기준)


def diag_bar_h(s=1.0):
    """사선 막대 줄의 보이는 높이."""
    a = math.radians(DIAG_ANGLE)
    return (DIAG_L * math.cos(a) + DIAG_T * math.sin(a)) * s


def diag_bars(nd, y, s=1.0, fill="url(#gGold)", stroke=GOLD_D):
    """3년 사선 막대(／) nd개를 가로로 나란히. y = 막대 줄 윗선, x 가운데 0. 끝은 막대에 수직으로 자른다."""
    L, t, sp = DIAG_L * s, DIAG_T * s, DIAG_SP * s
    cy = y + diag_bar_h(s) / 2
    span = (nd - 1) * sp
    g = []
    for k in range(nd):
        cx = -span / 2 + k * sp
        g.append(f'<rect x="{cx - t / 2:.1f}" y="{cy - L / 2:.1f}" width="{t:.1f}" height="{L:.1f}" rx="{t * .12:.1f}" '
                 f'transform="rotate({DIAG_ANGLE} {cx:.1f} {cy:.1f})" fill="{fill}" stroke="{stroke}" stroke-width=".8"/>')
    return "".join(g)


def svc_star_diag_h(years, star_unit=10, diag_unit=3, s=1.0, wreath=True):
    """svc_star_diag(years, ...) 그림의 전체 높이(별 칸 + 사이 + 막대 줄)."""
    ns, rest = divmod(years, star_unit)
    nd = rest // diag_unit
    R = 13 * s
    star_h = (R * 3.4 if wreath else R * 2.1) if ns else 0
    gap = 12 * s if ns and nd else 0
    return star_h + gap + (diag_bar_h(s) if nd else 0)


def svc_star_diag(years, star_unit=10, diag_unit=3, s=1.0, wreath=True, star_sp=3.9):
    """잎 관 별 = star_unit년, 사선 막대(／, 45°) = diag_unit년. 별 줄 위, 사선 막대 줄 아래(가로로 나란히). (0,0) 기준.
    star_sp: 별 사이(R 배수). 3.9면 20·26년의 잎 관 두 개가 붙지 않는다."""
    ns, rest = divmod(years, star_unit)
    nd = rest // diag_unit
    R = 13 * s
    star_h = (R * 3.4 if wreath else R * 2.1) if ns else 0
    gap = 12 * s if ns and nd else 0
    y = -svc_star_diag_h(years, star_unit, diag_unit, s, wreath) / 2
    g = []
    if ns:
        sp = R * star_sp if wreath else R * 2.5
        for k in range(ns):
            cx = (k - (ns - 1) / 2) * sp
            if wreath:
                g.append(f'<g transform="translate({cx:.1f},{y + star_h / 2:.1f})">{wreathed_star(R)}</g>')
            else:
                g.append(f'<path d="{star(cx, y + star_h / 2, R, R * 0.42)}" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width=".8"/>')
        y += star_h + gap
    if nd:
        g.append(diag_bars(nd, y, s))
    return "".join(g)


def officer_board_content(kind, n, s=1.0):
    """비교용 장교 계급장(개념): 위관 다이아몬드, 장성 별 — 은색."""
    g = []
    SIL, SIL_D = "#D9DDE0", "#8D949A"
    for k in range(n):
        cy = (k - (n - 1) / 2) * 34 * s
        if kind == "star":
            g.append(f'<path d="{star(0, cy, 15 * s, 6.3 * s)}" fill="{SIL}" stroke="{SIL_D}" stroke-width="1"/>')
        else:
            g.append(f'<path d="M0,{cy - 15 * s:.1f} L{11 * s:.1f},{cy:.1f} L0,{cy + 15 * s:.1f} L{-11 * s:.1f},{cy:.1f} Z" fill="{SIL}" stroke="{SIL_D}" stroke-width="1"/>')
    return "".join(g)


# ───────────────────────── 근속 표시 방식 비교표 ─────────────────────────
def encoding_grid(methods, years=(3, 8, 13, 19, 26), cell_w=150, cell_h=170, label_w=250, base="#15171A",
                  head_h=70, title=None):
    """methods: [(이름, 부제, fn(years)->SVG(0,0 기준, 약 110×120 안), cell_fill)]. 반환: (w, h, body)."""
    g = []
    y0 = 0
    if title:
        g.append(text(0, 34, title, 30, 800))
        y0 = 54
    # 머리줄(연수)
    for j, yr in enumerate(years):
        cx = label_w + j * cell_w + cell_w / 2
        g.append(text(cx, y0 + head_h - 22, f"{yr}년", 28, 800, INK, "middle"))
    for i, (name, sub, fn, fill) in enumerate(methods):
        top = y0 + head_h + i * (cell_h + 14)
        g.append(text(0, top + cell_h / 2 - 4, name, 24, 800))
        if sub:
            g.append(text(0, top + cell_h / 2 + 26, sub, 18, 500, MUTED))
        for j, yr in enumerate(years):
            x = label_w + j * cell_w
            g.append(f'<rect x="{x + 6}" y="{top}" width="{cell_w - 12}" height="{cell_h}" rx="10" fill="{fill or base}"/>')
            g.append(f'<g transform="translate({x + cell_w / 2},{top + cell_h / 2})">{fn(yr)}</g>')
    w = label_w + len(years) * cell_w
    h = y0 + head_h + len(methods) * (cell_h + 14)
    return w, h, "".join(g)


# ───────────────────────── 설명선 ─────────────────────────
def callout(x0, y0, x1, y1, tx, ty, title, sub="", anchor="start", size=24, c=INK, dot=GOLD_D):
    g = (f'<circle cx="{x0}" cy="{y0}" r="5" fill="{dot}"/>'
         f'<path d="M{x0},{y0} L{x1},{y1}" stroke="{MUTED}" stroke-width="1.6" fill="none"/>'
         + text(tx, ty, title, size, 800, c, anchor))
    if sub:
        g += text(tx, ty + size * 1.15, sub, size * 0.75, 500, MUTED, anchor)
    return g


def jacket_crop(base, accent, uid, scale=1.0, y_cut=520, **kw):
    """재킷 앞판 도식의 윗부분만(y_cut 위). 반환 (defs, body, (w, h))."""
    d, b = jacket_front(base, accent, uid=uid, **kw)
    d += f'<clipPath id="{uid}Crop"><rect x="150" y="70" width="700" height="{y_cut - 70}"/></clipPath>'
    body = f'<g transform="scale({scale}) translate(-150,-70)"><g clip-path="url(#{uid}Crop)">{b}</g></g>'
    return d, body, (700 * scale, (y_cut - 70) * scale)


# ───────────────────────── 완성 도식: 어깨 좌우 분리(계급 / 근속) ─────────────────────────
ENCODERS = {
    "bars_dots": (lambda y, s=1.0: service_bars_dots(y, w=78 * s, bar_h=11 * s, gap=7 * s, dot_r=5.2 * s),
                  lambda y: f"5년 막대 {y // 5} + 1년 점 {y % 5}"),
    "combo": (lambda y, s=1.0: service_combo(y, w=78 * s, bar_h=10 * s, gap=6 * s, dot_r=5 * s, big_r=14 * s),
              lambda y: f"10년 마름모 {y // 10} + 5년 막대 {(y % 10) // 5} + 1년 점 {y % 5}"),
    "number": (lambda y, s=1.0: laurel_number(y, r=44 * s), lambda y: f"숫자 {y}"),
    "star_diag": (lambda y, s=1.0: svc_star_diag(y, s=s),
                  lambda y: f"잎 관 별 {y // 10}(10년) + 사선 막대 {(y % 10) // 3}(3년)"),
}


def fig_shoulder_pair(base=COLORS["black"][1], edge=None, rank=(2, False, "중사"), years=17, enc="bars_dots",
                      accent=COLORS["amrok"][1], strap="plain", title=None):
    """왼쪽: 상의 윗부분(어깨 두 곳 표시), 오른쪽: 견장 두 장 확대. 화면 왼쪽 = 착용자 오른쪽."""
    n, st, rname = rank
    fn, desc = ENCODERS[enc]
    defs = gold_grad() + TWILL
    d, body, (cw, ch) = jacket_crop(base, accent, "sp", scale=1.0, y_cut=470, strap=strap, strap_edge=edge,
                                    cuff="none", strap_left=rank_mark(n, st, .17),
                                    strap_right=f'<g transform="scale(.26)">{fn(years)}</g>')
    defs += d
    OX, OY = 110, 70                       # 재킷 도식 원점(150,70)을 화면 (OX,OY)에 둔다
    g = [f'<g transform="translate({OX},{OY})">{body}</g>']

    def jx(x): return OX + (x - 150)
    def jy(y): return OY + (y - 70)
    # 견장 위 내용 위치(재킷 좌표): 왼쪽 (367,160), 오른쪽 (633,160)
    g.append(callout(jx(367), jy(160), 200, 70, 40, 50, "착용자 오른쪽 어깨 = 계급", "", "start", 22))
    g.append(callout(jx(633), jy(160), 720, 70, 860, 50, "착용자 왼쪽 어깨 = 근속", "", "end", 22))
    # 확대 견장 두 장
    bx0, by0, bw, bl = 960, 70, 150, 400
    g.append(board(bx0, by0, w=bw, L=bl, base=base, edge=edge, content=rank_mark(n, st, .78)))
    g.append(board(bx0 + 300, by0, w=bw, L=bl, base=base, edge=edge, content=fn(years, 1.35)))
    g.append(text(bx0 + bw / 2, by0 + bl + 48, "계급", 30, 800, INK, "middle"))
    g.append(text(bx0 + bw / 2, by0 + bl + 82, rname, 22, 600, MUTED, "middle"))
    g.append(text(bx0 + 300 + bw / 2, by0 + bl + 48, f"근속 {years}년", 30, 800, INK, "middle"))
    g.append(text(bx0 + 300 + bw / 2, by0 + bl + 82, desc(years), 20, 600, MUTED, "middle"))
    g.append(f'<path d="M{bx0 - 70},{by0 + 40} L{bx0 - 70},{by0 + bl + 90}" stroke="{LINE}" stroke-width="2"/>')
    if title:
        g.append(text(20, 30, title, 28, 800))
    return svg(1560, 600, "".join(g), defs, bg=PAPER)


# ───────────────────────── 완성 도식: 별·갈매기 근속 표시의 헷갈림 점검 ─────────────────────────
def fig_star_chevron_check(base=COLORS["black"][1]):
    rows = [("하사 6년차", 6, ("중사 계급장", rank_mark(2, False, .6))),
            ("상사 19년차", 19, ("원사 계급장", rank_mark(3, True, .6))),
            ("원사 20년차", 20, ("소장 계급장(개념)", officer_board_content("star", 2, 1.0)))]
    cols = [("① 제안 그대로", "별 10년 + 갈매기 3년", lambda y: svc_stars_chevrons(y, s=.8)),
            ("헷갈릴 수 있는 것", "실제 계급장", None),
            ("② 구분 장치", "잎 관 별 + 위로 향한 가는 갈매기", lambda y: svc_stars_chevrons(y, s=.8, up=True, wreath=True, slim=True)),
            ("③ 막대형", "잎 관 별 10 · 막대 5 · 짧은 막대 1", lambda y: svc_stars_bars_ticks(y, s=.8, wreath=True))]
    lw, cw, rh, top = 190, 230, 330, 110
    bw, bl = 104, 260
    g = []
    for j, (h1, h2, _) in enumerate(cols):
        cx = lw + j * cw + cw / 2
        col = "#9B2C27" if j == 1 else INK
        g.append(text(cx, 44, h1, 26, 800, col, "middle"))
        g.append(text(cx, 76, h2, 17, 600, MUTED, "middle"))
    g.append(f'<rect x="{lw + cw + 8}" y="16" width="{cw - 16}" height="{top - 24 + len(rows) * rh}" rx="14" fill="#FBF1F0"/>')
    # 덮어 그리기 순서 때문에 머리글을 다시 올린다
    g.append(text(lw + cw + cw / 2, 44, cols[1][0], 26, 800, "#9B2C27", "middle"))
    g.append(text(lw + cw + cw / 2, 76, cols[1][1], 17, 600, MUTED, "middle"))
    for i, (lab, yrs, (rlab, rsvg)) in enumerate(rows):
        y0 = top + i * rh
        g.append(text(10, y0 + bl / 2 - 6, lab, 26, 800))
        g.append(text(10, y0 + bl / 2 + 24, "오른쪽 어깨 근속 견장", 16, 500, MUTED))
        for j, (_, _, fn) in enumerate(cols):
            x = lw + j * cw + (cw - bw) / 2
            content = rsvg if fn is None else fn(yrs)
            g.append(board(x, y0, w=bw, L=bl, base=base, content=content))
            if fn is None:
                g.append(text(x + bw / 2, y0 + bl + 34, rlab, 18, 700, "#9B2C27", "middle"))
    return svg(lw + len(cols) * cw + 10, top + len(rows) * rh, "".join(g), gold_grad() + TWILL, bg=PAPER)


# ───────────────────────── 완성 도식: 헷갈리지 않는 근속 체계 후보 ─────────────────────────
def fig_safe_encodings(base=COLORS["black"][1], years=(3, 6, 10, 13, 19, 26)):
    methods = [
        ("가. 잎 관 별 10년", "+ 사선 막대 3년", lambda y: svc_star_diag(y, s=.85), None),
        ("나. 잎 관 별 10년", "+ 위로 향한 가는 갈매기 3년", lambda y: svc_stars_chevrons(y, s=.78, up=True, wreath=True, slim=True), None),
        ("다. 숫자 잎 관", "1년 단위", lambda y: laurel_number(y, r=42), None),
    ]
    w, h, body = encoding_grid(methods, years=years, cell_w=140, cell_h=190, label_w=260, base=base)
    return svg(w + 20, h + 20, f'<g transform="translate(10,10)">{body}</g>', gold_grad(), bg=PAPER)


# ───────────────────────── 점검용 미리보기 ─────────────────────────
def preview():
    cells, defs = [], gold_grad() + TWILL
    variants = [("black", ["lapel", "flap"], "mugung", "plain"), ("navy", ["lapel"], "chevron", "accent"),
                ("charcoal", ["collar", "cuff"], "accent", "plain"), ("deepgreen", [], "mugung", "plain")]
    for i, (key, pip, cuff, strap) in enumerate(variants):
        name, hexv = COLORS[key]
        d, b = jacket_front(hexv, accent=COLORS["amrok"][1] if key != "deepgreen" else None, cuff=cuff, strap=strap,
                            piping=pip, uid=f"j{i}", strap_left=rank_mark(2, False, .16),
                            strap_right=service_bars_dots(17, w=20, bar_h=3.2, gap=2.2, dot_r=1.6))
        defs += d
        cells.append(f'<g transform="translate({i * 520},0) scale(.52)">{b}</g>')
        cells.append(text(i * 520 + 260, 540, f"{name} + 암록 {'/'.join(pip) or '없음'} · 수장 {cuff}", 20, 700, INK, "middle"))
    save("_preview_jackets.svg", svg(2080, 560, "".join(cells), defs, bg=PAPER))

    # 견장 쌍 + 근속 방식
    g = []
    g.append(board(40, 30, base=COLORS["black"][1], content=rank_mark(2, False, .62)))
    g.append(board(200, 30, base=COLORS["black"][1], content=service_bars_dots(17)))
    g.append(board(360, 30, base=COLORS["black"][1], edge=COLORS["amrok"][1], content=service_chevrons(15, 5)))
    g.append(board(520, 30, base=COLORS["black"][1], edge=COLORS["amrok"][1], content=service_stars(15, 5)))
    g.append(f'<g transform="translate(760,170)">{laurel_number(17)}</g>')
    clip, sl, _ = sleeve_side(880, 20, COLORS["black"][1], "chevron", sleeve_stripes(5), uid="sv")
    defs2 = gold_grad() + TWILL + clip
    g.append(sl)
    for k, key in enumerate(["black", "navy", "charcoal", "deepgreen"]):
        nm, hv = COLORS[key]
        g.append(swatch(1140 + (k % 2) * 250, 30 + (k // 2) * 230, hv, COLORS["amrok"][1], name=nm))
    save("_preview_parts.svg", svg(1660, 480, "".join(g), defs2, bg=PAPER))

    methods = [
        ("3년 = 소매 사선 1줄", "해군·해병 정근장 방식", lambda y: sleeve_stripes(y // 3, half_len=26, t=7, step=13) if y >= 3 else "", None),
        ("5년 = 막대, 1년 = 점", "견장 오른쪽", lambda y: service_bars_dots(y, w=70, bar_h=10, gap=6, dot_r=5), None),
        ("마름모 10년·막대 5년·점 1년", "단위 조합(견장)", lambda y: service_combo(y), None),
        ("숫자 월계관", "1년 단위", lambda y: laurel_number(y, r=44), None),
    ]
    w, h, body = encoding_grid(methods, title="같은 근속 연수를 방식별로 표시하면")
    save("_preview_grid.svg", svg(w + 20, h + 20, f'<g transform="translate(10,10)">{body}</g>', gold_grad(), bg=PAPER))


def build_report_images(outdir):
    """옵션 보고서용 벡터 도식을 SVG로 저장(outdir). PNG 변환은 render_many.js로."""
    os.makedirs(outdir, exist_ok=True)
    items = {
        "3_svc_check": fig_star_chevron_check(),
        "3_svc_safe3": fig_safe_encodings(),
        "3_shoulder_pair": fig_shoulder_pair(rank=(3, False, "상사"), years=19, enc="star_diag"),
    }
    paths = []
    for k, v in items.items():
        pth = os.path.join(outdir, k + ".svg")
        with open(pth, "w", encoding="utf-8") as f:
            f.write(v)
        paths.append(pth)
    return paths


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "report":
        print("\n".join(build_report_images(sys.argv[2])))
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        preview()
        save("_preview_shoulder_pair.svg", fig_shoulder_pair())
        save("_preview_star_chevron.svg", fig_star_chevron_check())
        save("_preview_safe_enc.svg", fig_safe_encodings())
        save("_preview_shoulder_pair_edge.svg", fig_shoulder_pair(edge=COLORS["amrok"][1], enc="combo", years=26,
                                                                  rank=(3, True, "원사")))
