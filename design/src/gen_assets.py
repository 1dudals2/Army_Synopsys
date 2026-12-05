#!/usr/bin/env python3
"""제안서 도안(SVG) 생성기: 부사관 계급장, 슬라이드 견장, 소매 수장, 상징 마크 v3, 헤리티지 라벨.

  python3 design/src/gen_assets.py   → design/*.svg 생성
색: 흑녹 #1B2A24, 금 #C9A13E, 소색 #E9E1CC (제안서 공통 팔레트)
"""
import math
import os

OUT = os.path.join(os.path.dirname(__file__), "..")
GREEN, GREEN2, GREEN3 = "#1B2A24", "#26392F", "#3D5447"
GOLD, GOLD_L, GOLD_D = "#C9A13E", "#EAD27E", "#8A6A1E"
IVORY, IVORY_D = "#E9E1CC", "#CFC4A8"
INK, MUTED = "#1F2320", "#5E655F"
SERIF = "'Noto Serif KR', serif"
SANS = "'Pretendard Variable', Pretendard, sans-serif"


def svg(w, h, body, defs="", bg=None, vb=None):
    vb = vb or f"0 0 {w} {h}"
    bgr = f'<rect width="100%" height="100%" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="{vb}"><defs>{defs}</defs>{bgr}{body}</svg>\n')


def save(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)
    print("saved", name, len(content), "bytes")


def gold_grad(gid="gGold"):
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="#F7E7A8"/><stop offset=".45" stop-color="{GOLD}"/>'
            f'<stop offset="1" stop-color="{GOLD_D}"/></linearGradient>')


# ───────────────────────── 부사관 계급장 (아래로 향한 V 갈매기 + 무궁화잎 받침) ─────────────────────────
def chevron(cx, apex, half_w, depth, t):
    x0, x1, yt = cx - half_w, cx + half_w, apex - depth
    return (f"M{x0:.1f},{yt:.1f} L{cx:.1f},{apex:.1f} L{x1:.1f},{yt:.1f} "
            f"L{x1:.1f},{yt + t:.1f} L{cx:.1f},{apex + t:.1f} L{x0:.1f},{yt + t:.1f} Z")


def qbez(p0, p1, p2, t):
    x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
    y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
    dx = 2 * (1 - t) * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
    dy = 2 * (1 - t) * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
    return x, y, math.degrees(math.atan2(dy, dx))


def star(cx, cy, R, r):
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        rr = R if i % 2 == 0 else r
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return "M" + " L".join(pts) + " Z"


def mugung_leaf(L, W, teeth=6):
    """무궁화잎 한 장: 넓은 달걀꼴, 끝이 뾰족하고 가장자리에 톱니. 잎자루 (0,0) → 잎끝 (L,0)."""
    n = teeth * 2
    up = []
    for k in range(n + 1):
        s = k / n
        w = W * (math.sin(math.pi * s) ** 0.72) * (1 - 0.28 * s)
        if 0 < k < n and k % 2 == 1:
            w *= 1.2  # 톱니 끝
        up.append((s * L, -w))
    pts = up + [(x, -y) for x, y in reversed(up[1:-1])]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


# 왼쪽 잎 묶음: (잎자루 x, y, 각도°, 길이, 반폭). 오른쪽은 좌우 반전.
LEAVES = [(26, 143, -150, 24, 8), (28, 142, -100, 52, 12), (32, 142, -72, 46, 11)]
PETALS = (-166, -128, -90, -52, -14)


def wreath(fill, stroke, sw):
    """무궁화잎 받침(실물 계급장 구조): 좌우에 넓은 톱니 무궁화잎 묶음, 아래 중앙에 반쯤 보이는 무궁화 꽃."""
    lv = []
    for (x, y, a, L, W) in LEAVES:
        lv.append(f'<g transform="translate({x},{y}) rotate({a})"><path d="{mugung_leaf(L, W)}"/>'
                  f'<path d="M2,0 L{L * 0.86:.1f},0" fill="none" stroke="{stroke}" stroke-width="{sw * 1.1:.2f}"/></g>')
    cluster = f'<g fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round">{"".join(lv)}</g>'
    petals, veins = [], []
    for ang in PETALS:
        r = math.radians(ang)
        px, py = 60 + 11.5 * math.cos(r), 141 + 11.5 * math.sin(r)
        petals.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="11.5" ry="7.6" transform="rotate({ang} {px:.1f} {py:.1f})"/>')
        veins.append(f'M60,141 L{60 + 19 * math.cos(r):.1f},{141 + 19 * math.sin(r):.1f}')
    flower = (f'<g fill="{fill}" stroke="{stroke}" stroke-width="{sw}">{"".join(petals)}</g>'
              f'<path d="{" ".join(veins)}" fill="none" stroke="{stroke}" stroke-width="{sw * 0.9:.2f}" opacity=".7"/>'
              f'<path d="M53,141 A7,7 0 0 1 67,141 Z" fill="{stroke}"/>')
    return cluster + f'<g transform="translate(120,0) scale(-1,1)">{cluster}</g>' + flower


CHEV_APEX, CHEV_STEP = 96, 20


def nco_insignia(n, with_star, fill, stroke, sw=1.0):
    """하사 n=1, 중사 2, 상사 3, 원사 3+별. 좌표계 120×150. 받침은 고정, 갈매기는 위로 쌓인다."""
    parts = [wreath(fill, stroke, sw)]
    for i in range(n):
        parts.append(f'<path d="{chevron(60, CHEV_APEX - i * CHEV_STEP, 46, 31, 12)}" fill="{fill}" stroke="{stroke}" '
                     f'stroke-width="{sw}" stroke-linejoin="miter"/>')
    if with_star:
        top_apex = CHEV_APEX - (n - 1) * CHEV_STEP
        parts.append(f'<path d="{star(60, top_apex - 17, 11, 4.6)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    return "".join(parts)


def insignia_center_y(n):
    """계급장의 세로 시각 중심. 갈매기가 적을수록 아래로 치우치므로 견장 배치 때 보정한다."""
    return (CHEV_APEX - (n - 1) * CHEV_STEP - 31 + 147) / 2


RANKS = [("하사", 1, False), ("중사", 2, False), ("상사", 3, False), ("원사", 3, True)]


def gen_rank_sheet():
    defs = gold_grad()
    cells = []
    for i, (name, n, st) in enumerate(RANKS):
        x = 40 + i * 190
        cells.append(f'<g transform="translate({x},40) scale(1.2)">{nco_insignia(n, st, "url(#gGold)", GOLD_D, 0.8)}</g>'
                     f'<text x="{x + 72}" y="250" text-anchor="middle" font-family="{SANS}" font-size="22" font-weight="600" fill="{INK}">{name}</text>')
    save("rank_insignia_nco.svg", svg(800, 280, "".join(cells), defs, bg="#F4F1E8"))


# ───────────────────────── 셔츠용 탈착식 슬라이드 견장 ─────────────────────────
def slide(x, y, n, st, label=True, name=""):
    body = [
        # 셔츠 견장대 끝(소색)과 단추
        f'<path d="M{x + 14},{y + 58} L{x + 14},{y + 26} L{x + 65},{y} L{x + 116},{y + 26} L{x + 116},{y + 58} Z" fill="{IVORY}" stroke="{IVORY_D}" stroke-width="1.5"/>',
        f'<circle cx="{x + 65}" cy="{y + 28}" r="9" fill="#F3EEDF" stroke="{IVORY_D}" stroke-width="1.5"/>',
        f'<circle cx="{x + 62}" cy="{y + 26}" r="1.4" fill="{IVORY_D}"/><circle cx="{x + 68}" cy="{y + 30}" r="1.4" fill="{IVORY_D}"/>',
        # 슬라이드(흑녹 원단) + 스티치
        f'<rect x="{x}" y="{y + 48}" width="130" height="280" rx="8" fill="{GREEN}"/>',
        f'<rect x="{x + 7}" y="{y + 55}" width="116" height="266" rx="5" fill="none" stroke="{GREEN3}" stroke-width="1.6" stroke-dasharray="5 4"/>',
        # 슬라이드 중앙(y+188)에 계급장의 시각 중심이 오도록 배치(하사도 위가 비지 않게)
        f'<g transform="translate({x + 9.2:.1f},{y + 188 - insignia_center_y(n) * 0.93:.1f}) scale(0.93)">{nco_insignia(n, st, GOLD, GOLD_D, 0.6)}</g>',
    ]
    if label:
        body.append(f'<text x="{x + 65}" y="{y + 370}" text-anchor="middle" font-family="{SANS}" font-size="24" font-weight="600" fill="{INK}">{name}</text>')
    return "".join(body)


def gen_slides():
    cells = [slide(40 + i * 200, 30, n, st, True, name) for i, (name, n, st) in enumerate(RANKS)]
    save("slide_epaulets.svg", svg(840, 420, "".join(cells), bg="#F4F1E8"))


# ───────────────────────── 소매 수장: 현행 vs 제안 ─────────────────────────
def sleeve(x, y, proposed, stripes=4):
    """왼쪽 소매 아랫부분(바깥쪽 측면 뷰). 1px≈1mm."""
    w_top, w_bot, h = 210, 188, 430
    xl0, xr0 = x, x + w_top
    xl1, xr1 = x + (w_top - w_bot) / 2, x + (w_top + w_bot) / 2
    g = [f'<path d="M{xl0},{y} L{xr0},{y} L{xr1},{y + h} Q{x + w_top / 2},{y + h + 10} {xl1},{y + h} Z" fill="url(#gSleeve)"/>',
         f'<path d="M{xl1},{y + h} Q{x + w_top / 2},{y + h + 10} {xr1},{y + h}" fill="none" stroke="#0E1712" stroke-width="2"/>']
    band_y = y + h - 70  # 소매 끝에서 약 7cm
    bl = xl0 + (xl1 - xl0) * ((band_y - y) / h)
    br = xr0 + (xr1 - xr0) * ((band_y - y) / h)
    bh = 12
    g.append(f'<path d="M{bl:.1f},{band_y} L{br:.1f},{band_y} L{br - 0.6:.1f},{band_y + bh} L{bl + 0.6:.1f},{band_y + bh} Z" fill="url(#gGold)"/>')
    if proposed:
        vs = []
        xx = bl + 4
        while xx < br - 10:
            vs.append(f"M{xx:.1f},{band_y + 3} L{xx + 4:.1f},{band_y + 9} L{xx + 8:.1f},{band_y + 3}")
            xx += 10
        # 갈매기 직조: 금사 띠 안에 흑녹 실로 V 연속 문양(근거리에서 또렷하게 읽히도록 대비를 준다)
        g.append(f'<path d="{" ".join(vs)}" fill="none" stroke="{GREEN}" stroke-width="2" stroke-linejoin="miter"/>')
        # 근속 수장: 45° 사선 금사 띠(폭 6mm, 길이 45mm). 장기복무 확정 시 1줄, 이후 5년마다 1줄, 최대 4줄
        cx = x + w_top / 2
        for k in range(stripes):
            sy = band_y - 22 - k * 13
            g.append(f'<path d="M{cx - 16:.1f},{sy + 16:.1f} L{cx + 16:.1f},{sy - 16:.1f} L{cx + 16:.1f},{sy - 10:.1f} L{cx - 16:.1f},{sy + 22:.1f} Z" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width=".6"/>')
    else:
        g.append(f'<line x1="{bl + 3:.1f}" y1="{band_y + 6}" x2="{br - 3:.1f}" y2="{band_y + 6}" stroke="{GOLD_D}" stroke-width="1" stroke-dasharray="2 3"/>')
    return "".join(g), band_y, bl, br


def gen_sleeve():
    defs = gold_grad() + (f'<linearGradient id="gSleeve" x1="0" y1="0" x2="1" y2="0">'
                          f'<stop offset="0" stop-color="#16231D"/><stop offset=".5" stop-color="{GREEN2}"/>'
                          f'<stop offset="1" stop-color="#121D18"/></linearGradient>')
    a, ay, al, ar = sleeve(120, 60, False)
    b, by, bl, br = sleeve(560, 60, True)
    lab = lambda x, y, s, size=22, w=600, c=INK, anchor="start": (
        f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="{size}" font-weight="{w}" fill="{c}" text-anchor="{anchor}">{s}</text>')
    body = [a, b,
            lab(225, 40, "현행", 26, 700, INK, "middle"), lab(665, 40, "제안", 26, 700, INK, "middle"),
            # 지시선
            f'<path d="M{ar + 6:.0f},{ay + 6} L{ar + 40:.0f},{ay + 6}" stroke="{MUTED}" stroke-width="1.5"/>',
            lab(ar + 46, ay + 2, "'위관급 장교 이하' 수장", 18, 600), lab(ar + 46, ay + 26, "(부사관 공용, 개념도)", 16, 400, MUTED),
            f'<path d="M{br + 6:.0f},{by + 6} L{br + 40:.0f},{by + 6}" stroke="{MUTED}" stroke-width="1.5"/>',
            lab(br + 46, by + 2, "부사관 수장", 18, 700), lab(br + 46, by + 26, "같은 폭·위치 + 갈매기 직조", 16, 400, MUTED),
            f'<path d="M{(bl + br) / 2 + 22:.0f},{by - 50} L{br + 40:.0f},{by - 80}" stroke="{MUTED}" stroke-width="1.5"/>',
            lab(br + 46, by - 84, "근속 수장", 18, 700), lab(br + 46, by - 60, "장기복무 확정 시 1줄", 16, 400, MUTED),
            lab(br + 46, by - 38, "이후 5년마다 1줄(최대 4줄)", 16, 400, MUTED),
            lab(665, 540, "설계 의도: 원거리에서는 간부 일체감, 대면 거리에서는 부사관 수장 식별", 17, 600, INK, "middle")]
    save("sleeve_insignia.svg", svg(1100, 560, "".join(body), defs, bg="#F4F1E8"))


# ───────────────────────── 상징 마크 v3 '중추' (검 + 갈매기 V) ─────────────────────────
MARK_W, MARK_H = 400, 470


def mark_geometry(small=False):
    # 칼날은 맨 위 갈매기에서 솟고, 손잡이는 맨 아래 갈매기 아래로 이어진다(갈매기 3단이 코등이 역할).
    # 2차 검토 반영: 손잡이를 굵고 길게, 끝장식(마름모)을 손잡이에 붙여 축소 시 떨어져 보이지 않게 했다.
    if small:  # 15mm 이하 소형 전용형: 칼날·갈매기를 굵게
        blade = "M200,22 L219,68 L219,262 L181,262 L181,68 Z"
        chevs = [chevron(200, 330 - i * 44, 122, 72, 30) for i in range(3)]
    else:
        blade = "M200,26 L216,70 L216,262 L184,262 L184,70 Z"
        chevs = [chevron(200, 330 - i * 44, 118, 72, 24) for i in range(3)]
    fuller = "M200,56 L200,226"
    grip = "M185,360 L215,360 L215,418 L185,418 Z"
    pommel = "M200,412 L220,432 L200,452 L180,432 Z"
    return blade, fuller, chevs, grip, pommel


def mark_group(fill, detail=None, uid="m", small=False):
    """단색/그라데이션 마크. 검(칼날·손잡이)은 갈매기와 겹치는 곳을 띄워 어떤 배경에서도 형태가 분리되게 한다.
    small=True(15mm 이하): 띄움 간격을 넓히고 선을 굵게 해 자수·각인에서 메워지지 않게 한다."""
    blade, fuller, chevs, grip, pommel = mark_geometry(small)
    gap = 22 if small else 14
    mask = (f'<mask id="{uid}Knock" maskUnits="userSpaceOnUse" x="0" y="0" width="{MARK_W}" height="{MARK_H}">'
            f'<rect width="{MARK_W}" height="{MARK_H}" fill="#fff"/>'
            + "".join(f'<path d="{c}" fill="#000" stroke="#000" stroke-width="{gap}" stroke-linejoin="miter"/>' for c in chevs)
            + "</mask>")
    g = [f'<g mask="url(#{uid}Knock)"><path d="{blade}" fill="{fill}"/>'
         + (f'<path d="{fuller}" stroke="{detail}" stroke-width="3" fill="none"/>' if detail else "") + "</g>"]
    g += [f'<path d="{c}" fill="{fill}"/>' for c in chevs]
    g.append(f'<path d="{grip}" fill="{fill}"/><path d="{pommel}" fill="{fill}"/>')
    if detail:
        g.append("".join(f'<path d="M188,{y} L212,{y - 8}" stroke="{detail}" stroke-width="2.4"/>' for y in range(374, 422, 11)))
    return mask, "".join(g)


def shield_path():
    return "M58,40 L342,40 L342,250 C342,372 264,438 200,470 C136,438 58,372 58,250 Z"


def full_emblem(uid="f"):
    # 2차 검토 반영: 방패 안쪽 가는 테두리와 칼날 홈·손잡이 빗금을 없애 면으로 단순화(축소·자수 대응)
    m, g = mark_group("url(#gGold)", None, uid)
    sp = shield_path()
    defs = gold_grad() + m + (f'<linearGradient id="{uid}Field" x1="0" y1="0" x2="0" y2="1">'
                              f'<stop offset="0" stop-color="#22352C"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>')
    body = (f'<path d="{sp}" fill="url(#gGold)"/>'
            f'<path d="{sp}" transform="translate(200 255) scale(.92) translate(-200 -255)" fill="url(#{uid}Field)"/>'
            f'<g transform="translate(200 262) scale(.74) translate(-200 -242)">{g}</g>')
    return defs, body


def gen_mark_v3():
    # 1) 정식형
    d, b = full_emblem("f")
    save("symbol_mark_v3_full.svg", svg(400, 500, b, d, vb="0 10 400 480"))
    # 2) 약식형(단색 3종: 금/흑녹/백 반전)
    m1, g1 = mark_group(GOLD, None, "a")
    m2, g2 = mark_group(GREEN, None, "b")
    m3, g3 = mark_group("#FFFFFF", None, "c")
    body = (f'<rect x="0" y="0" width="400" height="480" fill="#F4F1E8"/><g transform="translate(0,5)">{g2}</g>'
            f'<rect x="400" y="0" width="400" height="480" fill="{GREEN}"/><g transform="translate(400,5)">{g1}</g>'
            f'<rect x="800" y="0" width="400" height="480" fill="{GOLD}"/><g transform="translate(800,5)">{g3}</g>')
    save("symbol_mark_v3_minimal.svg", svg(1200, 480, body, m1 + m2 + m3))
    # 3) 워드마크 조합(가로형) — 마크와 문구를 분리 운용
    d2, b2 = full_emblem("w")
    lock = (f'<g transform="translate(30,20) scale(.62)">{b2}</g>'
            f'<line x1="300" y1="70" x2="300" y2="270" stroke="{GOLD}" stroke-width="2"/>'
            f'<text x="330" y="150" font-family="{SERIF}" font-size="58" font-weight="900" fill="{GREEN}" letter-spacing="4">대한민국 육군 부사관</text>'
            f'<text x="333" y="212" font-family="{SANS}" font-size="30" font-weight="600" fill="{GOLD_D}" letter-spacing="9">ROK ARMY NCO CORPS</text>'
            f'<text x="333" y="258" font-family="{SANS}" font-size="22" font-weight="500" fill="{MUTED}" letter-spacing="2">군의 중추 · 中樞</text>')
    save("symbol_mark_v3_lockup.svg", svg(1000, 340, lock, d2, bg="#F4F1E8"))
    # 4) 축소 가독성 테스트(16mm 단추 · 넥타이핀 · 자수 라벨 크기 모사) — 15mm 이하는 소형 전용형 사용
    m4, g4 = mark_group(GOLD, None, "s1", small=True)
    m5, g5 = mark_group(GOLD, None, "s2", small=True)
    m6, g6 = mark_group(GOLD, None, "s3")
    test = (f'<circle cx="80" cy="80" r="64" fill="url(#gGold)"/><circle cx="80" cy="80" r="56" fill="none" stroke="{GOLD_D}" stroke-width="2"/>'
            f'<g transform="translate(80 82) scale(.24) translate(-200 -242)">{g4.replace(GOLD, GOLD_D)}</g>'
            f'<rect x="200" y="60" width="140" height="40" rx="6" fill="url(#gGold)"/>'
            f'<g transform="translate(222 80) scale(.075) translate(-200 -242)">{g5.replace(GOLD, GOLD_D)}</g>'
            f'<rect x="390" y="30" width="160" height="100" rx="4" fill="{GREEN}"/>'
            f'<g transform="translate(470 82) scale(.17) translate(-200 -242)">{g6}</g>'
            + "".join(f'<text x="{x}" y="176" font-family="{SANS}" font-size="15" font-weight="600" fill="{INK}" text-anchor="middle">{s_}</text>'
                      for x, s_ in ((80, "16mm 단추(소형 전용형)"), (270, "넥타이핀(소형 전용형)"), (470, "자수 패치(약식형)"))))
    save("symbol_mark_v3_small_test.svg", svg(580, 190, test, gold_grad() + m4 + m5 + m6, bg="#F4F1E8"))
    # 5) 약식형 단독(투명 배경) — 발표 자료·응용용
    for nm, col in (("gold", GOLD), ("green", GREEN), ("white", "#FBF8F0")):
        mm, gg = mark_group(col, None, "x" + nm)
        save(f"symbol_mark_v3_minimal_{nm}.svg", svg(400, 470, gg, mm))
    # 6) 소형 전용형 비교(일반 약식형 vs 15mm 이하 소형 전용형, 같은 크기로 축소)
    ma, ga = mark_group(GREEN, None, "cmpA")
    mb, gb = mark_group(GREEN, None, "cmpB", small=True)
    t = lambda x, y, s_, w=600, c=INK: (f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="17" font-weight="{w}" '
                                         f'fill="{c}" text-anchor="middle">{s_}</text>')
    cmp_ = (f'<g transform="translate(30,10) scale(.5)">{ga}</g><g transform="translate(260,10) scale(.5)">{gb}</g>'
            f'<g transform="translate(520,60) scale(.18)">{ga}</g><g transform="translate(620,60) scale(.18)">{gb}</g>'
            + t(130, 268, "약식형") + t(360, 268, "소형 전용형(15mm 이하)")
            + t(556, 170, "약식형", 500, MUTED) + t(656, 170, "소형 전용형", 500, MUTED) + t(606, 200, "같은 크기로 축소", 500, MUTED))
    save("symbol_mark_v3_small_variant.svg", svg(720, 290, cmp_, ma + mb, bg="#F4F1E8"))



# ───────────────────────── 헤리티지 직조 라벨(약 60×30mm) ─────────────────────────
def gen_label():
    m, g = mark_group(GOLD, None, "l")
    weave = "".join(f'<line x1="0" y1="{y}" x2="600" y2="{y}" stroke="#22352C" stroke-width="1"/>' for y in range(4, 300, 4))
    body = (f'<rect x="0" y="0" width="600" height="300" rx="10" fill="{GREEN}"/>{weave}'
            f'<rect x="12" y="12" width="576" height="276" rx="6" fill="none" stroke="{GOLD}" stroke-width="2" stroke-dasharray="7 5"/>'
            f'<g transform="translate(110 150) scale(.52) translate(-200 -242)">{g}</g>'
            f'<line x1="205" y1="52" x2="205" y2="248" stroke="{GOLD}" stroke-width="1.5" opacity=".7"/>'
            f'<text x="230" y="92" font-family="{SERIF}" font-size="32" font-weight="900" fill="{GOLD_L}" letter-spacing="1">대한민국 육군 부사관</text>'
            f'<text x="233" y="146" font-family="{SERIF}" font-size="28" font-weight="700" fill="{IVORY}">“정통해야 따른다”</text>'
            # 2차 검토 반영: 어두운 바탕에는 펜 글씨가 보이지 않으므로 기입란만 소색 직조 패치로 덧댄다(설명 문구는 라벨 밖 캡션으로)
            f'<rect x="228" y="184" width="344" height="68" rx="6" fill="{IVORY}"/>'
            f'<text x="246" y="228" font-family="{SANS}" font-size="22" font-weight="700" fill="{GREEN}">임관  ______년 ___월  제 _____기</text>')
    save("heritage_label.svg", svg(600, 300, body, m))


# ───────────────────────── 여름철 약식 정복 셔츠 도식(앞판) ─────────────────────────
def mirror_x(pts, cx=600):
    return [(2 * cx - x, y) for x, y in pts]


def poly(pts, **kw):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
    attrs = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items())
    return f'<path d="{d}" {attrs}/>'


def strap(p0, p1, half, tip):
    ux, uy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
    nx, ny = uy, -ux
    a = (p0[0] + nx * half, p0[1] + ny * half); b = (p1[0] + nx * half, p1[1] + ny * half)
    c = (p1[0] - nx * half, p1[1] - ny * half); d = (p0[0] - nx * half, p0[1] - ny * half)
    t = (p0[0] - ux * tip, p0[1] - uy * tip)
    return [t, a, b, c, d], (ux, uy), (nx, ny)


def gen_shirt_flat():
    cx = 600
    st = dict(fill=IVORY, stroke="#7A705A", stroke_width="2.2", stroke_linejoin="round")
    sh = dict(fill="#D9CFB5", stroke="#7A705A", stroke_width="2.2", stroke_linejoin="round")
    g = []
    # 소매
    sl = [(420, 158), (336, 330), (414, 364), (448, 300)]
    g += [poly(sl, **st), poly(mirror_x(sl), **st)]
    g += [f'<path d="M{344},{312} L{420},{345}" stroke="#7A705A" stroke-width="1.6" stroke-dasharray="6 4"/>',
          f'<path d="M{2 * cx - 344},{312} L{2 * cx - 420},{345}" stroke="#7A705A" stroke-width="1.6" stroke-dasharray="6 4"/>']
    # 몸판(옆선·밑단 곡선)
    body = (f'M548,118 L420,158 L448,300 L452,770 Q520,804 {cx},806 Q680,804 748,770 L752,300 L780,158 L652,118 '
            f'Q{cx},140 548,118 Z')
    g.append(f'<path d="{body}" fill="{IVORY}" stroke="#7A705A" stroke-width="2.2" stroke-linejoin="round"/>')
    # 앞 여밈 V(안쪽 그늘)와 뒷 칼라 스탠드
    g.append(poly([(566, 128), (cx, 274), (634, 128), (cx, 112)], **sh))
    g.append(f'<path d="M548,118 Q{cx},92 652,118 L640,126 Q{cx},104 560,126 Z" fill="{IVORY}" stroke="#7A705A" stroke-width="2"/>')
    # 칼라 잎(좌우)
    leaf = [(548, 118), (498, 150), (522, 242), (586, 214), (566, 128)]
    g += [poly(leaf, **st), poly(mirror_x(leaf), **st)]
    g += [f'<path d="M538,128 L512,152 L530,226" fill="none" stroke="#7A705A" stroke-width="1.3" stroke-dasharray="4 3"/>',
          f'<path d="M{2 * cx - 538},128 L{2 * cx - 512},152 L{2 * cx - 530},226" fill="none" stroke="#7A705A" stroke-width="1.3" stroke-dasharray="4 3"/>']
    # 앞단(플래킷)과 단추
    g.append(f'<rect x="{cx - 16}" y="274" width="32" height="528" fill="none" stroke="#7A705A" stroke-width="1.6"/>')
    g += [f'<circle cx="{cx}" cy="{y}" r="6.5" fill="#F3EEDF" stroke="#7A705A" stroke-width="1.6"/>' for y in (300, 378, 456, 534, 612, 690, 768)]
    # 가슴 주머니(박스 플리트) + 뚜껑
    for sgn in (-1, 1):
        x0 = cx - 124 if sgn < 0 else cx + 24
        pk = [(x0, 334), (x0 + 100, 334), (x0 + 100, 456), (x0 + 92, 466), (x0 + 8, 466), (x0, 456)]
        g.append(poly(pk, **st))
        g.append(f'<path d="M{x0 + 40},{340} L{x0 + 40},{464} M{x0 + 60},{340} L{x0 + 60},{464}" stroke="#7A705A" stroke-width="1.4"/>')
        fl = [(x0 - 6, 320), (x0 + 106, 320), (x0 + 106, 354), (x0 + 50, 374), (x0 - 6, 354)]
        g.append(poly(fl, **st))
        g.append(f'<path d="M{x0},{348} L{x0 + 50},{366} L{x0 + 100},{348}" fill="none" stroke="#7A705A" stroke-width="1.2" stroke-dasharray="4 3"/>')
        g.append(f'<circle cx="{x0 + 50}" cy="356" r="5.5" fill="#F3EEDF" stroke="#7A705A" stroke-width="1.5"/>')
    # 명찰(착용자 오른쪽 = 화면 왼쪽)
    g.append(f'<rect x="{cx - 114}" y="292" width="80" height="17" rx="2" fill="#23262A"/>')
    # 견장대 + 탈착식 슬라이드(흑녹·금사 갈매기 2)
    for sgn in (-1, 1):
        p0 = (cx + sgn * 62, 128); p1 = (cx + sgn * 176, 163)
        pts, (ux, uy), (nx, ny) = strap(p0, p1, 12, 12)
        g.append(poly(pts, **st))
        g.append(f'<circle cx="{p0[0] - ux * 2:.1f}" cy="{p0[1] - uy * 2:.1f}" r="5" fill="#F3EEDF" stroke="#7A705A" stroke-width="1.4"/>')
        q0 = (p0[0] + (p1[0] - p0[0]) * 0.22, p0[1] + (p1[1] - p0[1]) * 0.22)
        spts, _, _ = strap(q0, p1, 15, 0)
        g.append(poly(spts[1:], fill=GREEN, stroke="#0E1712", stroke_width="1.5"))
        mx, my = (q0[0] + p1[0]) / 2, (q0[1] + p1[1]) / 2
        # 2차 검토 반영: 슬라이드 위 계급장도 도식 4종과 같은 실물 구조(갈매기 + 무궁화잎 받침).
        # 계급장의 위쪽이 칼라(목) 쪽을 향하도록 견장 방향에 맞춰 회전한다.
        rot = math.degrees(math.atan2(-ux, uy))
        g.append(f'<g transform="translate({mx:.1f},{my:.1f}) rotate({rot:.1f}) scale(.24) translate(-60,{-insignia_center_y(2):.1f})">'
                 f'{nco_insignia(2, False, GOLD, GOLD_D, 1.2)}</g>')

    def call(x0, y0, x1, y1, tx, ty, title, sub, anchor="start"):
        return (f'<circle cx="{x0}" cy="{y0}" r="4.5" fill="{GOLD_D}"/>'
                f'<path d="M{x0},{y0} L{x1},{y1}" stroke="{MUTED}" stroke-width="1.5" fill="none"/>'
                f'<text x="{tx}" y="{ty}" font-family="{SANS}" font-size="22" font-weight="700" fill="{INK}" text-anchor="{anchor}">{title}</text>'
                f'<text x="{tx}" y="{ty + 26}" font-family="{SANS}" font-size="17" font-weight="500" fill="{MUTED}" text-anchor="{anchor}">{sub}</text>')
    c = [call(514, 196, 330, 150, 320, 146, "정복형 입체 오픈 칼라", "심지 보강 · 노타이 착용", "end"),
         call(500, 300, 330, 286, 320, 282, "명찰", "착용자 오른쪽 가슴", "end"),
         call(478, 420, 330, 422, 320, 418, "박스 플리트 뚜껑주머니 ×2", "약장: 착용자 왼쪽 주머니 위", "end"),
         call(520, 620, 330, 600, 320, 596, "소색 기능성 원단", "흡한속건 · 방오·황변 방지 · 물세탁", "end"),
         call(720, 148, 880, 110, 890, 106, "탈착식 슬라이드 견장", "흑녹 바탕 금사 자수 계급장"),
         call(800, 330, 880, 300, 890, 296, "반소매 · 접어박음 커프", "통기성 확보, 단정한 소매선"),
         call(612, 520, 880, 500, 890, 496, "앞단 단추 7개", "여군형은 숨은 단추(오른쪽 도식)"),
         call(700, 790, 880, 760, 890, 756, "하의: 사계절 정복 바지 공용", "2단계: 하계 경량 바지 선택 보급")]
    # 2차 검토 반영: 뒷판과 여군형 앞판 축소 도식 추가
    mini = (f'<g transform="translate(1286,26) scale(.46) translate(-330,-80)">{shirt_back_mini()}</g>'
            f'<text x="1410" y="398" font-family="{SANS}" font-size="22" font-weight="700" fill="{INK}" text-anchor="middle">뒷판</text>'
            f'<text x="1410" y="424" font-family="{SANS}" font-size="17" font-weight="500" fill="{MUTED}" text-anchor="middle">어깨 요크 · 등 중앙 박스 주름(활동 여유)</text>'
            f'<g transform="translate(1286,450) scale(.46) translate(-330,-80)">{shirt_women_mini()}</g>'
            f'<text x="1410" y="808" font-family="{SANS}" font-size="22" font-weight="700" fill="{INK}" text-anchor="middle">여군형 앞판</text>'
            f'<text x="1410" y="834" font-family="{SANS}" font-size="17" font-weight="500" fill="{MUTED}" text-anchor="middle">숨은 단추 여밈 · 프린세스 라인</text>')
    save("summer_shirt_flat.svg", svg(1600, 860, "".join(g) + "".join(c) + mini, bg="#F4F1E8"))


SHIRT_ST = dict(fill=IVORY, stroke="#7A705A", stroke_width="3", stroke_linejoin="round")


def shirt_back_mini():
    """뒷판(앞판과 같은 좌표계, 축소용 굵은 선): 뒷칼라, 어깨 요크, 등 중앙 박스 주름."""
    cx, ln = 600, "#7A705A"
    sl = [(420, 158), (336, 330), (414, 364), (448, 300)]
    g = [poly(sl, **SHIRT_ST), poly(mirror_x(sl), **SHIRT_ST)]
    g.append(f'<path d="M548,118 L420,158 L448,300 L452,770 Q520,804 {cx},806 Q680,804 748,770 L752,300 L780,158 L652,118 '
             f'Q{cx},128 548,118 Z" fill="{IVORY}" stroke="{ln}" stroke-width="3" stroke-linejoin="round"/>')
    g.append(f'<path d="M548,118 Q{cx},94 652,118 L646,152 Q{cx},136 554,152 Z" fill="#E2D9C0" stroke="{ln}" stroke-width="3"/>')
    g.append(f'<path d="M432,222 Q{cx},238 768,222" fill="none" stroke="{ln}" stroke-width="3"/>')
    g.append(f'<path d="M{cx - 26},230 L{cx - 26},350 M{cx + 26},230 L{cx + 26},350 M{cx - 26},350 L{cx},334 L{cx + 26},350" '
             f'fill="none" stroke="{ln}" stroke-width="3"/>')
    return "".join(g)


def shirt_women_mini():
    """여군형 앞판: 허리선이 들어간 옆선, 프린세스 라인, 숨은 단추 여밈(겉 단추 없음), 뚜껑주머니."""
    cx, ln = 600, "#7A705A"
    sl = [(424, 160), (352, 312), (422, 342), (452, 292)]
    g = [poly(sl, **SHIRT_ST), poly(mirror_x(sl), **SHIRT_ST)]
    g.append(f'<path d="M548,118 L424,160 L452,292 Q474,470 464,540 Q454,640 460,744 Q526,772 {cx},774 Q674,772 740,744 '
             f'Q746,640 736,540 Q726,470 748,292 L776,160 L652,118 Q{cx},140 548,118 Z" fill="{IVORY}" stroke="{ln}" stroke-width="3" stroke-linejoin="round"/>')
    g.append(poly([(566, 128), (cx, 262), (634, 128), (cx, 112)], fill="#D9CFB5", stroke=ln, stroke_width="3", stroke_linejoin="round"))
    leaf = [(548, 118), (500, 150), (522, 236), (584, 210), (566, 128)]
    g += [poly(leaf, **SHIRT_ST), poly(mirror_x(leaf), **SHIRT_ST)]
    for sgn in (-1, 1):  # 프린세스 라인
        g.append(f'<path d="M{cx + sgn * 150},{250} Q{cx + sgn * 84},{380} {cx + sgn * 92},{520} L{cx + sgn * 96},{760}" fill="none" stroke="{ln}" stroke-width="2.6" stroke-dasharray="9 6"/>')
        x0 = cx - 118 if sgn < 0 else cx + 28
        g.append(poly([(x0, 318), (x0 + 90, 318), (x0 + 90, 348), (x0 + 45, 364), (x0, 348)], **SHIRT_ST))
    g.append(f'<path d="M{cx},262 L{cx},768" stroke="{ln}" stroke-width="3"/>')  # 숨은 단추 여밈(겉으로 단추가 보이지 않음)
    for sgn in (-1, 1):  # 견장대 + 탈착식 슬라이드 견장
        pts, _, _ = strap((cx + sgn * 62, 128), (cx + sgn * 170, 162), 12, 12)
        g.append(poly(pts, **SHIRT_ST))
        q0 = (cx + sgn * 86, 135.5)
        spts, _, _ = strap(q0, (cx + sgn * 170, 162), 15, 0)
        g.append(poly(spts[1:], fill=GREEN, stroke="#0E1712", stroke_width="2"))
    g.append(f'<rect x="{cx - 108}" y="290" width="74" height="16" rx="2" fill="#23262A"/>')
    return "".join(g)


if __name__ == "__main__":
    gen_rank_sheet()
    gen_slides()
    gen_sleeve()
    gen_mark_v3()
    gen_label()
    gen_shirt_flat()
