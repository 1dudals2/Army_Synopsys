#!/usr/bin/env python3
"""v4 도안(SVG) 생성기 — 부문별 제출 자료 4종용.

  python3 design/src/gen_assets_v4.py   → design/v4/*.svg 생성

v3 생성기(gen_assets.py)의 도형 함수(계급장·마크)를 그대로 쓰고, 색과 구성만 v4 결정에 맞춘다.
- 정복 색: 검은빛이 도는 깊은 흑녹색(화면 근사 #1E2823, 예시값)
- 셔츠: 현행 연회색 유지(소색 폐기)
- 수장: 현행 '위관급 장교 이하' 수장(무궁화잎과 꽃 1줄, 폭 2.8cm, 소매 끝 7cm, 군인복제령 별도4)과
        같은 폭·위치에서 문양만 갈매기로 바꾼 부사관 수장. 근속수장은 넣지 않는다.
"""
import math
import os
import random

from gen_assets import (GOLD, GOLD_D, GOLD_L, SANS, SERIF, chevron, gold_grad, insignia_center_y,
                        mark_group, mugung_leaf, nco_insignia, shield_path, star, svg)

OUT = os.path.join(os.path.dirname(__file__), "..", "v4")
os.makedirs(OUT, exist_ok=True)

DEEP, DEEP2, DEEP3, DEEP_D = "#1E2823", "#2A3730", "#44554B", "#121914"
SHIRT, SHIRT_D, SHIRT_DD = "#D3D6D2", "#A7ADA6", "#7E857D"
WINE = "#6B2230"
PAPER = "#FFFFFF"   # 슬라이드에서 흰 카드로 놓이도록 흰 바탕
INK, MUTED, LINE = "#1A201C", "#5E655F", "#B9BEB8"
RED_K = "#B3262B"      # 대한제국 하사관 홍색 가로줄
YELLOW_K = "#D9B648"   # 광복군 사병 수장 황색 바탕


def save(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)
    print("saved v4/" + name, len(content), "bytes")


def text(x, y, s, size=22, w=600, c=INK, anchor="start", fam=SANS, ls=0):
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{w}" fill="{c}" '
            f'text-anchor="{anchor}" letter-spacing="{ls}">{s}</text>')


def fabric_defs(uid="fab", base=DEEP, light=DEEP2, dark=DEEP_D):
    """모직 능직 느낌: 가로 그라데이션 + 아주 옅은 사선 결."""
    return (f'<linearGradient id="{uid}G" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{dark}"/><stop offset=".45" stop-color="{light}"/>'
            f'<stop offset=".7" stop-color="{base}"/><stop offset="1" stop-color="{dark}"/></linearGradient>'
            f'<pattern id="{uid}T" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(-35)">'
            f'<line x1="0" y1="0" x2="0" y2="6" stroke="#FFFFFF" stroke-opacity=".035" stroke-width="2"/></pattern>')


# ───────────────────────── 수장 문양(띠 한 줄) ─────────────────────────
def band_mugung(x0, x1, yc, h, fill, stroke, sw=0.5):
    """현행 '무궁화잎과 꽃 1줄'(위관급 장교 이하) 개념도: 잎이 위아래로 엇갈려 촘촘히 이어지고(청어뼈 꼴) 사이사이 꽃."""
    g = []
    L, W = h * 0.5, h * 0.16
    step = L * 0.36
    x = x0 + L * 0.05
    i = 0
    while x < x1 - L * 0.95:
        if i % 8 == 4:  # 꽃 한 송이
            r = h * 0.2
            cx = x + r * 1.1
            for k in range(5):
                a = math.radians(-90 + k * 72)
                px, py = cx + r * 0.85 * math.cos(a), yc + r * 0.85 * math.sin(a)
                g.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{r * 0.6:.1f}" ry="{r * 0.4:.1f}" '
                         f'transform="rotate({-90 + k * 72} {px:.1f} {py:.1f})"/>')
            g.append(f'<circle cx="{cx:.1f}" cy="{yc:.1f}" r="{r * 0.3:.1f}" fill="{stroke}"/>')
            x += r * 2.4
        else:
            ang = -36 if i % 2 == 0 else 36
            g.append(f'<g transform="translate({x:.1f},{yc:.1f}) rotate({ang})"><path d="{mugung_leaf(L, W, 4)}"/></g>')
            x += step
        i += 1
    return f'<g fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round">{"".join(g)}</g>'


def band_chevron(x0, x1, yc, h, fill, stroke, sw=0.5, rows=2):
    """제안 '갈매기 1줄': 아래로 향한 V(부사관 계급장의 갈매기)를 위아래로 겹쳐 반복하고 위·아래 가는 테두리."""
    g = []
    t = h * 0.07  # 테두리 굵기
    g.append(f'<rect x="{x0:.1f}" y="{yc - h / 2:.1f}" width="{x1 - x0:.1f}" height="{t:.1f}"/>')
    g.append(f'<rect x="{x0:.1f}" y="{yc + h / 2 - t:.1f}" width="{x1 - x0:.1f}" height="{t:.1f}"/>')
    inner = h - 2 * t - h * 0.16
    vh = inner / (rows + 0.35)          # V 하나의 높이(겹침 포함)
    half_w = vh * 0.95
    thick = vh * 0.42
    unit = half_w * 2 + h * 0.12
    n = max(1, int((x1 - x0) // unit))
    off = x0 + ((x1 - x0) - n * unit) / 2 + unit / 2
    top = yc - inner / 2
    for i in range(n):
        cx = off + i * unit
        for r in range(rows):
            apex = top + vh * (r + 1) + vh * 0.05
            g.append(f'<path d="{chevron(cx, apex, half_w, vh * 0.92, thick)}"/>')
    return f'<g fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="miter">{"".join(g)}</g>'


# ───────────────────────── 소매(바깥쪽 측면 뷰, 1px ≈ 0.5mm) ─────────────────────────
SLV_W_TOP, SLV_W_BOT, SLV_H = 230, 206, 520   # 상단 폭 115mm, 소매 끝 103mm, 높이 260mm
MM = 2.0                                      # px/mm


def sleeve_shape(x, y, uid):
    xl0, xr0 = x, x + SLV_W_TOP
    xl1, xr1 = x + (SLV_W_TOP - SLV_W_BOT) / 2, x + (SLV_W_TOP + SLV_W_BOT) / 2
    cx = x + SLV_W_TOP / 2
    path = f"M{xl0},{y} L{xr0},{y} L{xr1},{y + SLV_H} Q{cx},{y + SLV_H + 12} {xl1},{y + SLV_H} Z"
    body = (f'<path d="{path}" fill="url(#{uid}G)"/><path d="{path}" fill="url(#{uid}T)"/>'
            f'<path d="M{xl1},{y + SLV_H} Q{cx},{y + SLV_H + 12} {xr1},{y + SLV_H}" fill="none" stroke="{DEEP_D}" stroke-width="2.5"/>'
            # 소매 끝 단 접힘선(안감 쪽 박음질 느낌)
            f'<path d="M{xl1 + 1},{y + SLV_H - 18} Q{cx},{y + SLV_H - 7} {xr1 - 1},{y + SLV_H - 18}" fill="none" '
            f'stroke="#FFFFFF" stroke-opacity=".06" stroke-width="1.4" stroke-dasharray="4 4"/>')
    return body, (xl0, xr0, xl1, xr1)


def edge_x(y, y0, edges):
    xl0, xr0, xl1, xr1 = edges
    f = (y - y0) / SLV_H
    return xl0 + (xl1 - xl0) * f, xr0 + (xr1 - xr0) * f


def sleeve_with_band(x, y, kind, uid, service=0):
    """kind: 'mugung'(현행) | 'chevron'(제안). service: 근속수장 줄 수(비교용)."""
    body, edges = sleeve_shape(x, y, uid)
    h = 28 * MM
    yb = y + SLV_H - 70 * MM / 1.0 * 0.5 * 2 + 0  # 소매 끝에서 7cm = 140px
    yb = y + SLV_H - 70 * MM               # 띠 아래 끝 = 소매 끝에서 70mm
    yc = yb - h / 2
    bl, br = edge_x(yc, y, edges)
    clip = (f'<clipPath id="{uid}C"><path d="M{bl - 2:.1f},{yc - h / 2:.1f} L{br + 2:.1f},{yc - h / 2:.1f} '
            f'L{br + 2:.1f},{yc + h / 2:.1f} L{bl - 2:.1f},{yc + h / 2:.1f} Z"/></clipPath>')
    if kind == "mugung":
        band = band_mugung(bl + 4, br - 4, yc, h, "url(#gGold)", GOLD_D, 0.6)
    else:
        band = band_chevron(bl + 2, br - 2, yc, h, "url(#gGold)", GOLD_D, 0.5)
    parts = [body, f'<g clip-path="url(#{uid}C)">{band}</g>']
    if service:
        cx = x + SLV_W_TOP / 2
        for k in range(service):
            sy = yc - h / 2 - 22 - k * 20
            parts.append(f'<path d="M{cx - 30:.1f},{sy + 26:.1f} L{cx + 30:.1f},{sy - 26:.1f} L{cx + 30:.1f},{sy - 14:.1f} '
                         f'L{cx - 30:.1f},{sy + 38:.1f} Z" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width=".8"/>')
    return "".join(parts), clip, (yc, h, bl, br, y + SLV_H)


def dim_v(x, y0, y1, label, side="left", c=MUTED, size=22):
    """세로 치수선."""
    tick = 8
    s = (f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" stroke="{c}" stroke-width="1.6"/>'
         f'<line x1="{x - tick}" y1="{y0}" x2="{x + tick}" y2="{y0}" stroke="{c}" stroke-width="1.6"/>'
         f'<line x1="{x - tick}" y1="{y1}" x2="{x + tick}" y2="{y1}" stroke="{c}" stroke-width="1.6"/>')
    tx = x - 14 if side == "left" else x + 14
    anchor = "end" if side == "left" else "start"
    return s + text(tx, (y0 + y1) / 2 + size * 0.36, label, size, 600, c, anchor)


def cropped_sleeve(x, y, kind, uid, service=0, cut=180, fade=56):
    """소매 윗부분(cut px)을 잘라 아랫부분만 보이게 하고, 자른 자리는 바탕색으로 흐리게 처리한다."""
    sl, clip, info = sleeve_with_band(x, y, kind, uid, service)
    top = y + cut
    defs = (clip + f'<clipPath id="{uid}K"><rect x="{x - 80}" y="{top}" width="{SLV_W_TOP + 160}" height="{SLV_H - cut + 40}"/></clipPath>'
            f'<linearGradient id="{uid}F" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PAPER}" stop-opacity="1"/>'
            f'<stop offset="1" stop-color="{PAPER}" stop-opacity="0"/></linearGradient>')
    body = (f'<g clip-path="url(#{uid}K)">{sl}</g>'
            f'<rect x="{x - 4}" y="{top - 1}" width="{SLV_W_TOP + 8}" height="{fade}" fill="url(#{uid}F)"/>')
    return body, defs, info


def gen_sleeve_compare():
    """V1: 현행(무궁화잎·꽃 1줄) vs 제안(갈매기 1줄) — 같은 폭 2.8cm, 같은 위치 7cm.
    슬라이드에서 글자가 24px 이상 보이도록 소매 아랫부분만 그리고 확대 띠를 옆에 둔다(가로형)."""
    defs = gold_grad() + fabric_defs("sa") + fabric_defs("sb")
    cut = 190
    y0 = 120 - cut                      # 보이는 소매 윗선 = y 120
    body = []
    for i, (kind, uid, title, cap) in enumerate([
            ("mugung", "sa", "현행 · 위관급 장교와 같은 수장", "무궁화잎과 꽃 1줄"),
            ("chevron", "sb", "제안 · 부사관 수장", "갈매기(V) 연속 문양")]):
        gx = 20 + i * 740
        sx = gx + 150                   # 소매 왼쪽 위
        sl, sd, (yc, h, bl, br, end) = cropped_sleeve(sx, y0, kind, uid, cut=cut)
        defs += sd
        body.append(sl)
        body.append(dim_v(sx - 26, yc - h / 2, yc + h / 2, "2.8cm", size=40))
        body.append(dim_v(sx - 26, yc + h / 2, end, "7cm", size=40))
        # 확대 띠(소매 오른쪽)
        zx, zw, zh = sx + SLV_W_TOP + 60, 260, 96
        zy = yc - zh / 2 - 56
        body.append(f'<path d="M{br + 4:.1f},{yc:.1f} L{zx:.1f},{yc:.1f}" stroke="{GOLD_D}" stroke-width="2.5" stroke-dasharray="6 5"/>')
        body.append(f'<rect x="{zx}" y="{zy}" width="{zw}" height="{zh + 112}" rx="16" fill="{DEEP}"/>')
        band = band_mugung if kind == "mugung" else band_chevron
        body.append(band(zx + 18, zx + zw - 18, zy + 56 + zh / 2, zh, "url(#gGold)", GOLD_D, 1.0))
        body.append(text(zx + zw / 2, zy + zh + 112 + 54, cap, 38, 700, INK, "middle"))
        body.append(text(gx + 350, 66, title, 46, 800, INK if i else MUTED, "middle"))
    save("v1_sleeve_compare.svg", svg(1480, 540, "".join(body), defs, bg=PAPER))
    # 사진 편집 참조용: 제안 띠 확대(어두운 원단 위)
    ref = (f'<rect width="1200" height="400" fill="{DEEP}"/><rect width="1200" height="400" fill="url(#rT)"/>'
           + band_chevron(40, 1160, 200, 140, "url(#gGold)", GOLD_D, 1.2))
    save("ref_band_chevron.svg", svg(1200, 400, ref, gold_grad() + fabric_defs("r")))
    ref2 = (f'<rect width="1200" height="400" fill="{DEEP}"/><rect width="1200" height="400" fill="url(#rT)"/>'
            + band_mugung(40, 1160, 200, 140, "url(#gGold)", GOLD_D, 1.2))
    save("ref_band_mugung.svg", svg(1200, 400, ref2, gold_grad() + fabric_defs("r")))


def gen_service_compare():
    """V2: 근속수장을 더한 소매 vs 수장만 단 소매(제안). 소매 아랫부분만, 큰 글씨."""
    defs = gold_grad() + fabric_defs("ka") + fabric_defs("kb")
    cut = 160
    y0 = 110 - cut
    a, da, _ = cropped_sleeve(205, y0, "chevron", "ka", service=4, cut=cut, fade=50)
    b, db, _ = cropped_sleeve(845, y0, "chevron", "kb", cut=cut, fade=50)
    body = [a, b,
            text(320, 62, "근속수장을 더하면(예: 4줄)", 44, 800, MUTED, "middle"),
            text(960, 62, "제안 · 수장만", 44, 800, INK, "middle"),
            text(320, 538, "띠와 사선이 겹쳐 복잡해집니다", 40, 600, MUTED, "middle"),
            text(960, 538, "근속의 의미는 안주머니 라벨로", 40, 700, INK, "middle")]
    save("v2_service_compare.svg", svg(1280, 566, "".join(body), defs + da + db, bg=PAPER))


# ───────────────────────── 셔츠용 천 계급 슬라이드 ─────────────────────────
def slide_v4(x, y, n, st, name=None, scale=1.0):
    s = scale
    g = [
        # 셔츠 견장대 끝(연회색)과 단추
        f'<path d="M{x + 14 * s},{y + 58 * s} L{x + 14 * s},{y + 26 * s} L{x + 65 * s},{y} L{x + 116 * s},{y + 26 * s} '
        f'L{x + 116 * s},{y + 58 * s} Z" fill="{SHIRT}" stroke="{SHIRT_D}" stroke-width="1.5"/>',
        f'<circle cx="{x + 65 * s}" cy="{y + 28 * s}" r="{9 * s}" fill="#E4E6E3" stroke="{SHIRT_DD}" stroke-width="1.4"/>',
        f'<circle cx="{x + 62 * s}" cy="{y + 26 * s}" r="{1.4 * s}" fill="{SHIRT_DD}"/><circle cx="{x + 68 * s}" cy="{y + 30 * s}" r="{1.4 * s}" fill="{SHIRT_DD}"/>',
        # 천 슬라이드(깊은 흑녹 + 스티치)
        f'<rect x="{x}" y="{y + 48 * s}" width="{130 * s}" height="{280 * s}" rx="{8 * s}" fill="url(#slG)"/>',
        f'<rect x="{x + 7 * s}" y="{y + 55 * s}" width="{116 * s}" height="{266 * s}" rx="{5 * s}" fill="none" stroke="{DEEP3}" '
        f'stroke-width="1.6" stroke-dasharray="5 4"/>',
        f'<g transform="translate({x + 9.2 * s:.1f},{y + (188 - insignia_center_y(n) * 0.93) * s:.1f}) scale({0.93 * s:.3f})">'
        f'{nco_insignia(n, st, "url(#gGold)", GOLD_D, 0.6)}</g>',
    ]
    if name:
        g.append(text(x + 65 * s, y + 386 * s, name, 44, 800, INK, "middle"))
    return "".join(g)


RANKS = [("하사", 1, False), ("중사", 2, False), ("상사", 3, False), ("원사", 3, True)]


def gen_rank_slides():
    defs = gold_grad() + (f'<linearGradient id="slG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{DEEP_D}"/>'
                          f'<stop offset=".5" stop-color="{DEEP2}"/><stop offset="1" stop-color="{DEEP_D}"/></linearGradient>')
    cells = [slide_v4(50 + i * 210, 30, n, st, name) for i, (name, n, st) in enumerate(RANKS)]
    save("v3_rank_slides.svg", svg(880, 450, "".join(cells), defs, bg=PAPER))
    # 사진 합성·편집 참조용: 중사 슬라이드 단독(투명 배경)
    save("ref_slide_jungsa.svg", svg(150, 340, slide_v4(10, 4, 2, False), defs))


# ───────────────────────── 헤리티지 라벨 v4(약 70×35mm) ─────────────────────────
def pseudo_qr(x, y, size, seed=7, fg=DEEP, bg="#F1EEE4"):
    """QR 자리 표시용 무늬(실제 정보를 담지 않음)."""
    n = 21
    cell = size / n
    rnd = random.Random(seed)
    grid = [[rnd.random() < 0.46 for _ in range(n)] for _ in range(n)]

    def finder(r0, c0):
        for r in range(7):
            for c in range(7):
                on = r in (0, 6) or c in (0, 6) or (2 <= r <= 4 and 2 <= c <= 4)
                grid[r0 + r][c0 + c] = on
        for k in range(-1, 8):
            for (rr, cc) in ((r0 - 1, c0 + k), (r0 + 7, c0 + k), (r0 + k, c0 - 1), (r0 + k, c0 + 7)):
                if 0 <= rr < n and 0 <= cc < n:
                    grid[rr][cc] = False
    finder(0, 0), finder(0, n - 7), finder(n - 7, 0)
    out = [f'<rect x="{x - cell * 1.2:.1f}" y="{y - cell * 1.2:.1f}" width="{size + cell * 2.4:.1f}" height="{size + cell * 2.4:.1f}" rx="4" fill="{bg}"/>']
    for r in range(n):
        for c in range(n):
            if grid[r][c]:
                out.append(f'<rect x="{x + c * cell:.2f}" y="{y + r * cell:.2f}" width="{cell + .3:.2f}" height="{cell + .3:.2f}" fill="{fg}"/>')
    return "".join(out)


def label_v4(uid="l"):
    m, g = mark_group("url(#gGold)", None, uid)
    weave = "".join(f'<line x1="0" y1="{y}" x2="700" y2="{y}" stroke="#2C3A32" stroke-width="1"/>' for y in range(3, 350, 4))
    body = (f'<rect x="0" y="0" width="700" height="350" rx="12" fill="{DEEP}"/>{weave}'
            f'<rect x="13" y="13" width="674" height="324" rx="7" fill="none" stroke="{GOLD}" stroke-width="2.2" stroke-dasharray="8 5"/>'
            f'<g transform="translate(112 175) scale(.56) translate(-200 -242)">{g}</g>'
            f'<line x1="214" y1="58" x2="214" y2="292" stroke="{GOLD}" stroke-width="1.6" opacity=".7"/>'
            + text(240, 104, "대한민국 육군 부사관", 34, 900, GOLD_L, "start", SERIF, 1)
            + text(242, 150, "정교 · 정사 · 하사관 · 부사관", 22, 600, "#C9CCC5", "start", SANS, 1)
            + f'<rect x="238" y="196" width="300" height="92" rx="7" fill="#EDEAE0"/>'
            + text(256, 236, "임관", 22, 700, DEEP)
            + text(256, 272, "_____년  ____월", 26, 700, DEEP)
            + pseudo_qr(566, 196, 92)
            + text(612, 318, "계보관", 16, 600, "#C9CCC5", "middle"))
    return gold_grad() + m, body


def gen_label():
    d, b = label_v4()
    save("v4_heritage_label.svg", svg(700, 350, b, d))


# ───────────────────────── 중추 마크 v4(색만 변경) ─────────────────────────
def full_emblem_v4(uid="f"):
    m, g = mark_group("url(#gGold)", None, uid)
    sp = shield_path()
    defs = gold_grad() + m + (f'<linearGradient id="{uid}Field" x1="0" y1="0" x2="0" y2="1">'
                              f'<stop offset="0" stop-color="#2A3730"/><stop offset="1" stop-color="{DEEP_D}"/></linearGradient>')
    body = (f'<path d="{sp}" fill="url(#gGold)"/>'
            f'<path d="{sp}" transform="translate(200 255) scale(.92) translate(-200 -255)" fill="url(#{uid}Field)"/>'
            f'<g transform="translate(200 262) scale(.74) translate(-200 -242)">{g}</g>')
    return defs, body


def gen_marks():
    d, b = full_emblem_v4("f")
    save("v5_mark_full.svg", svg(400, 500, b, d, vb="0 10 400 480"))
    for nm, col in (("gold", GOLD), ("deep", DEEP), ("white", "#FBFBF9")):
        mm, gg = mark_group(col, None, "x" + nm)
        save(f"v5_mark_minimal_{nm}.svg", svg(400, 470, gg, mm))

    # V6: 3종(정식·약식·소형 전용형)
    d1, b1 = full_emblem_v4("v6a")
    m2, g2 = mark_group(DEEP, None, "v6b")
    m3, g3 = mark_group(DEEP, None, "v6c", small=True)
    body = (f'<g transform="translate(40,20) scale(.78)">{b1}</g>'
            f'<g transform="translate(400,40) scale(.72)">{g2}</g>'
            f'<g transform="translate(760,40) scale(.72)">{g3}</g>'
            # 실제 크기 비교(작게)
            f'<g transform="translate(930,300) scale(.09)">{g3.replace("v6c", "v6c")}</g>'
            + text(196, 432, "정식형", 38, 800, INK, "middle")
            + text(196, 480, "방패 · 2색", 30, 600, MUTED, "middle")
            + text(544, 432, "약식형", 38, 800, INK, "middle")
            + text(544, 480, "단색 · 문서·각인", 30, 600, MUTED, "middle")
            + text(904, 432, "소형 전용형", 38, 800, INK, "middle")
            + text(904, 480, "15mm 이하 · 굵은 선", 30, 600, MUTED, "middle"))
    save("v6_mark_versions.svg", svg(1080, 510, body, d1 + m2 + m3, bg=PAPER))

    # V7: 워드마크 가로형·세로형 + 최소 여백
    d4, b4 = full_emblem_v4("v7a")
    d5, b5 = full_emblem_v4("v7b")
    x0 = 60
    hor = (f'<g transform="translate({x0},70) scale(.5)">{b4}</g>'
           f'<line x1="{x0 + 232}" y1="96" x2="{x0 + 232}" y2="276" stroke="{GOLD}" stroke-width="2"/>'
           + text(x0 + 258, 176, "대한민국 육군 부사관", 48, 900, DEEP, "start", SERIF, 3)
           + text(x0 + 261, 228, "ROK ARMY NCO CORPS", 26, 700, GOLD_D, "start", SANS, 7)
           + text(x0 + 261, 272, "군의 중추 · 中樞", 28, 600, MUTED, "start", SANS, 2))
    # 최소 여백 표시(점선 상자, x = 방패 폭의 1/4)
    hor += (f'<rect x="{x0 - 30}" y="40" width="790" height="300" fill="none" stroke="{GOLD_D}" stroke-width="1.5" stroke-dasharray="7 6"/>'
            + text(x0 - 30, 392, "점선 = 최소 여백(마크 폭의 1/4)", 32, 700, MUTED))
    ver = (f'<g transform="translate(1000,40) scale(.46)">{b5}</g>'
           + text(1092, 300, "대한민국 육군 부사관", 30, 900, DEEP, "middle", SERIF, 2)
           + text(1092, 336, "ROK ARMY NCO CORPS", 17, 700, GOLD_D, "middle", SANS, 5))
    save("v7_mark_lockup.svg", svg(1280, 420, hor + ver, d4 + d5, bg=PAPER))

    # V8: 조형 분해(검 + 갈매기 3 → 마크)
    from gen_assets import mark_geometry
    blade, fuller, chevs, grip, pommel = mark_geometry()
    sword = f'<path d="{blade}" fill="{GOLD}"/><path d="{grip}" fill="{GOLD}"/><path d="{pommel}" fill="{GOLD}"/>'
    chev = "".join(f'<path d="{c}" fill="{GOLD}"/>' for c in chevs)
    m6, g6 = mark_group(GOLD, None, "v8")
    body = (f'<rect width="1240" height="600" rx="0" fill="{DEEP}"/>'
            f'<g transform="translate(40,40) scale(.92)">{sword}</g>'
            + text(224, 516, "곧게 선 검", 38, 800, "#E8E6DF", "middle")
            + text(224, 562, "= 중심축", 30, 600, "#B9C2B8", "middle")
            + text(400, 280, "+", 64, 300, GOLD_L, "middle")
            + f'<g transform="translate(420,40) scale(.92)">{chev}</g>'
            + text(604, 516, "갈매기 3개", 38, 800, "#E8E6DF", "middle")
            + text(604, 562, "= 부사관 계급장", 30, 600, "#B9C2B8", "middle")
            + text(810, 280, "=", 64, 300, GOLD_L, "middle")
            + f'<g transform="translate(830,40) scale(.92)">{g6}</g>'
            + text(1014, 516, "중추(中樞) 마크", 38, 800, GOLD_L, "middle"))
    save("v8_mark_construction.svg", svg(1240, 600, body, m6))

    # V11: 활용 목업(안주머니 라벨 · 임관식 배너 · 공문서 머리)
    dl, bl = label_v4("v11l")
    d9, b9 = full_emblem_v4("v11b")
    m10, g10 = mark_group(DEEP, None, "v11c")
    banner = (f'<rect x="470" y="40" width="300" height="480" fill="{DEEP}"/>'
              f'<path d="M470,520 L620,560 L770,520 Z" fill="{DEEP}"/>'
              f'<g transform="translate(530,80) scale(.45)">{b9}</g>'
              + text(620, 370, "제○○기", 26, 700, "#E8E6DF", "middle")
              + text(620, 410, "부사관 임관식", 34, 900, GOLD_L, "middle", SERIF, 2))
    doc = (f'<rect x="840" y="40" width="360" height="480" fill="#FFFFFF" stroke="{LINE}" stroke-width="2"/>'
           f'<g transform="translate(866,62) scale(.13)">{g10}</g>'
           + text(930, 102, "대한민국 육군 부사관단", 22, 800, DEEP, "start", SERIF, 1)
           + f'<line x1="866" y1="134" x2="1174" y2="134" stroke="{GOLD}" stroke-width="2"/>'
           + "".join(f'<rect x="866" y="{170 + i * 34}" width="{300 - (i % 3) * 46}" height="10" rx="5" fill="#E3E5E1"/>' for i in range(9)))
    body = (f'<g transform="translate(40,170) scale(.52)">{bl}</g>' + banner + doc
            + text(222, 432, "안주머니 헤리티지 라벨", 38, 800, INK, "middle")
            + text(620, 616, "임관식 배너", 38, 800, INK, "middle")
            + text(1020, 576, "공문서 머리", 38, 800, INK, "middle"))
    save("v11_mark_applications.svg", svg(1240, 640, body, dl + d9 + m10, bg=PAPER))


# ───────────────────────── 소매 접기 도식 ─────────────────────────
def gen_sleeve_roll():
    """V9: 약 7.5cm 폭으로 접어, 접은 단 아래 끝이 팔꿈치 위 약 2.5cm에 오게 한 긴소매(옆 모습, 8px = 1cm)."""
    x, y = 200, 50
    band_top, band_bot = y + 200, y + 260          # 접은 단 60px = 7.5cm
    elbow_y = band_bot + 20                          # 2.5cm 아래가 팔꿈치
    body = []
    upper = f"M{x},{y} L{x + 150},{y} L{x + 146},{band_top} L{x + 4},{band_top} Z"
    body.append(f'<path d="{upper}" fill="{SHIRT}" stroke="{SHIRT_DD}" stroke-width="2"/>')
    body.append(f'<path d="M{x + 1},{band_top} L{x + 149},{band_top} L{x + 147},{band_bot} L{x + 3},{band_bot} Z" '
                f'fill="#C3C8C2" stroke="{SHIRT_DD}" stroke-width="2"/>')
    body.append(f'<line x1="{x + 3}" y1="{band_top + 30}" x2="{x + 147}" y2="{band_top + 30}" stroke="{SHIRT_DD}" '
                f'stroke-width="1.4" stroke-dasharray="5 4"/>')
    # 아래팔: 점선 윤곽만(맨팔)
    body.append(f'<path d="M{x + 14},{band_bot} L{x + 30},{y + 480} M{x + 136},{band_bot} L{x + 122},{y + 480}" '
                f'fill="none" stroke="{MUTED}" stroke-width="2" stroke-dasharray="6 5"/>')
    body.append(text(x + 75, y + 430, "아래팔", 30, 600, MUTED, "middle"))
    body.append(f'<line x1="{x - 20}" y1="{elbow_y}" x2="{x + 170}" y2="{elbow_y}" stroke="{WINE}" stroke-width="2" stroke-dasharray="8 6"/>')
    body.append(text(x - 28, elbow_y + 11, "팔꿈치", 30, 800, WINE, "end"))
    body.append(dim_v(x - 40, band_top, band_bot, "약 7.5cm", size=30))
    body.append(dim_v(x + 186, band_bot, elbow_y, "약 2.5cm", "right", size=30))
    body.append(text(x + 75, y + 34, "셔츠 소매", 30, 700, SHIRT_DD, "middle"))
    save("v9_sleeve_roll.svg", svg(560, 560, "".join(body), bg=PAPER))


# ───────────────────────── 소매 위 부사관 표지 변천 ─────────────────────────
def gen_lineage_sleeves():
    """V10: 대한제국 홍색 가로줄 → 광복군 '∧' 수장 → 현행 무궁화 1줄 → 제안 갈매기 1줄(개념도)."""
    defs = gold_grad()
    W, H = 220, 300
    cells = []
    labels = [("대한제국 하사관", "검은 상의 소매", "홍색 가로줄(정교)"),
              ("광복군 사병 수장", "황색 바탕", "'∧' 수(정사 3)"),
              ("현행(2017~)", "위관급 장교 이하와", "같은 1줄"),
              ("제안", "같은 폭·위치,", "갈매기 문양")]
    for i in range(4):
        x0 = 40 + i * 300
        y0 = 40
        cx = x0 + W / 2
        sl = f"M{x0},{y0} L{x0 + W},{y0} L{x0 + W - 12},{y0 + H} Q{cx},{y0 + H + 10} {x0 + 12},{y0 + H} Z"
        if i == 0:
            cells.append(f'<path d="{sl}" fill="#1B1B1D"/>')
            # 수구 쪽 5푼(약 15mm) 1조 + 그 위 2푼(약 6mm) 3조
            yb = y0 + H - 40
            cells.append(f'<rect x="{x0 + 10}" y="{yb - 22}" width="{W - 20}" height="22" fill="{RED_K}"/>')
            for k in range(3):
                yy = yb - 22 - 16 - k * 18
                cells.append(f'<rect x="{x0 + 8}" y="{yy}" width="{W - 16}" height="9" fill="{RED_K}"/>')
        elif i == 1:
            cells.append(f'<path d="{sl}" fill="#6B6A55"/>')  # 광복군 군복(회갈색 계열 개념)
            px, py, pw, ph = cx - 55, y0 + 70, 110, 120
            cells.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="6" fill="{YELLOW_K}" stroke="#9C7F25" stroke-width="2"/>')
            cells.append(f'<path d="{star(cx, py + 24, 13, 5.4)}" fill="{RED_K}"/>')
            for k in range(3):
                ap = py + 56 + k * 22
                cells.append(f'<path d="M{cx - 34},{ap + 14} L{cx},{ap - 8} L{cx + 34},{ap + 14} L{cx + 34},{ap + 23} L{cx},{ap + 1} L{cx - 34},{ap + 23} Z" fill="{RED_K}"/>')
        else:
            cells.append(f'<path d="{sl}" fill="{DEEP}"/>')
            h = 34
            yc = y0 + H - 70
            fn = band_mugung if i == 2 else band_chevron
            cells.append(fn(x0 + 12, x0 + W - 12, yc, h, "url(#gGold)", GOLD_D, 0.5))
        name, sub1, sub2 = labels[i]
        cells.append(text(cx, y0 + H + 58, name, 36, 800, INK, "middle"))
        cells.append(text(cx, y0 + H + 100, sub1, 28, 600, MUTED, "middle"))
        cells.append(text(cx, y0 + H + 136, sub2, 28, 600, MUTED, "middle"))
        if i < 3:
            cells.append(f'<path d="M{x0 + W + 22},{y0 + H / 2} L{x0 + W + 58},{y0 + H / 2}" stroke="{GOLD_D}" stroke-width="3" marker-end="url(#ar2)"/>')
    defs += (f'<marker id="ar2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
             f'<path d="M0,0 L10,5 L0,10 Z" fill="{GOLD_D}"/></marker>')
    save("v10_lineage_sleeves.svg", svg(1220, 500, "".join(cells), defs, bg=PAPER))


# ───────────────────────── 의복 아이콘(상의 품목 비교용) ─────────────────────────
def gen_icons():
    """긴소매 정면 실루엣 아이콘(재킷·셔츠). 반팔로 읽히지 않도록 소매를 손목까지 내린다."""
    jacket = (f'<path d="M50,12 L30,18 L20,24 L10,100 L24,102 L30,52 L30,112 L90,112 L90,52 L96,102 L110,100 L100,24 L90,18 L70,12 L60,34 Z" '
              f'fill="{DEEP}" stroke="{DEEP_D}" stroke-width="2" stroke-linejoin="round"/>'
              f'<path d="M50,12 L70,12 L60,34 Z" fill="{SHIRT}"/>'
              f'<path d="M57.5,16 L62.5,16 L61.5,32 L60,34 L58.5,32 Z" fill="{WINE}"/>'
              f'<path d="M50,12 L60,46 L70,12" fill="none" stroke="{DEEP3}" stroke-width="2" stroke-linejoin="round"/>'
              f'<path d="M11.4,91 L24.8,93" stroke="{GOLD}" stroke-width="3"/><path d="M95.2,93 L108.6,91" stroke="{GOLD}" stroke-width="3"/>'
              + "".join(f'<circle cx="60" cy="{56 + k * 14}" r="3.2" fill="{GOLD}"/>' for k in range(4)))
    shirt = (f'<path d="M48,12 L30,18 L20,24 L12,100 L25,102 L31,52 L31,112 L89,112 L89,52 L95,102 L108,100 L100,24 L90,18 L72,12 L60,22 Z" '
             f'fill="{SHIRT}" stroke="{SHIRT_DD}" stroke-width="2" stroke-linejoin="round"/>'
             f'<path d="M48,12 L60,22 L51,28 Z M72,12 L60,22 L69,28 Z" fill="{SHIRT_D}" stroke="{SHIRT_DD}" stroke-width="1.4" stroke-linejoin="round"/>'
             f'<path d="M60,22 L60,112" stroke="{SHIRT_DD}" stroke-width="1.6"/>'
             f'<rect x="38" y="44" width="14" height="13" rx="2" fill="none" stroke="{SHIRT_DD}" stroke-width="1.6"/>'
             f'<rect x="68" y="44" width="14" height="13" rx="2" fill="none" stroke="{SHIRT_DD}" stroke-width="1.6"/>'
             f'<path d="M38,48 L52,48 M68,48 L82,48" stroke="{SHIRT_DD}" stroke-width="1.4"/>'
             f'<path d="M12.6,93 L25.6,95 M94.4,95 L107.4,93" stroke="{SHIRT_DD}" stroke-width="1.6"/>'
             f'<path d="M30,18 L22,22 M90,18 L98,22" stroke="{DEEP}" stroke-width="3" stroke-linecap="round"/>')
    save("icon_jacket.svg", svg(120, 120, jacket))
    save("icon_shirt.svg", svg(120, 120, shirt))


if __name__ == "__main__":
    gen_sleeve_compare()
    gen_service_compare()
    gen_rank_slides()
    gen_label()
    gen_marks()
    gen_sleeve_roll()
    gen_lineage_sleeves()
    gen_icons()
