import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E402,F403
"""② 상징 마크(2A~2D) 옵션 보고서 도식. 캔버스 1200×750, 흰 바탕, 그림 안 제목 없음.

  python3 design/src/v5figs/cat2.py   → design/v5/<key>.svg
"""
import math  # noqa: E402
from gen_options_v5 import _chev  # noqa: E402  (밑줄 이름은 * 로 안 들어옴)
from gen_assets import mark_group, shield_path  # noqa: E402

W, H = 1200, 750
BLACK, AMROK = "#15171A", "#2A5034"            # 흑색 바탕, 암록 포인트(육군 공식 상징색 RGB 42/80/52)
WARN, WARN_BG = "#9B2C27", "#FBF1F0"          # 3_svc_check 의 '헷갈릴 수 있는 것' 색과 같게
GOLD_TXT = "#F1DE9C"                           # 어두운 리본 위 글자(밝은 금)
FAMILY_BG = "#F1F4F1"                          # 2B 잎 관 가족 묶음 판
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")


def tile(x, y, w, h, fill=BLACK, rx=16):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'


def leader(x0, y0, x1, y1, c=MUTED, w=2.2):
    return f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="{c}" stroke-width="{w}" fill="none"/>'


def seg_cross(p1, p2, q1, q2):
    """선분 p1-p2 와 직선 q1-q2 의 교점(p1→p2 비율 t, 0~1 밖이면 None)."""
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = p1, p2, q1, q2
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(den) < 1e-9:
        return None
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1)) if 0 <= t <= 1 else None


def ring(cx, cy, r, c="#FFFFFF", w=2.6):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{c}" stroke-width="{w}"/>'


# ───────────────────────── 재킷(칼라 휘장 자리 보정) ─────────────────────────
# jacket_front 의 collar_badge 자리(420,160)는 견장대 끝에 걸리고 칼라 밖으로 삐져나와,
# 휘장은 따로 그린다: 견장대 아래로 보이는 칼라 잎의 안쪽 원 중심(약 424.5,174, 반지름 약 13.5).
BADGE_L, BADGE_R = (424.5, 174.0), (575.5, 174.0)
BADGE_TILT = 16          # 칼라 잎 방향(위가 목 쪽)으로 기울임


def jacket_badged(uid, crop, scale, badge_svg, tilt=BADGE_TILT):
    """흑색 몸판 + 암록 칼라·견장대(금 테) 재킷의 윗부분. badge_svg: (0,0) 기준 휘장(재킷 좌표 지름 약 26).
    반환 (defs, body, (w, h), to_screen) — to_screen(x, y)는 재킷 좌표 → 이 그림 안 좌표."""
    d, b = jacket_front(BLACK, AMROK, cuff="none", strap="accent", strap_edge=GOLD, collar_fill=AMROK, uid=uid)
    for (bx, by), rot in ((BADGE_L, tilt), (BADGE_R, -tilt)):
        b += f'<g transform="translate({bx},{by}) rotate({rot})">{badge_svg}</g>'
    x0, y0, x1, y1 = crop
    d += f'<clipPath id="{uid}Crop"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/></clipPath>'
    body = f'<g transform="scale({scale}) translate({-x0},{-y0})"><g clip-path="url(#{uid}Crop)">{b}</g></g>'

    def to_screen(x, y):
        return (x - x0) * scale, (y - y0) * scale
    return d, body, ((x1 - x0) * scale, (y1 - y0) * scale), to_screen


# ───────────────────────── 2A 중추 마크 ─────────────────────────
MARK_CY = 239            # mark_group 의 세로 가운데(칼날 끝 26 ~ 끝장식 452)
MARK_SPAN = 426


def mark_placed(uid, cx, cy, height, small=False, fill="url(#gGold)"):
    m, g = mark_group(fill, None, uid, small=small)
    k = height / MARK_SPAN
    return m, f'<g transform="translate({cx:.1f},{cy:.1f}) scale({k:.4f}) translate(-200,-{MARK_CY})">{g}</g>'


def mark_fix_group(fill, uid, n=2, t=12, half_w=110, depth=60, step=44, top=258, gap=14):
    """수정안: 같은 검 + 위로 향한 가는 갈매기 n개(계급장의 아래 V와 방향·굵기가 다름). mark_group 과 같은 400×470 좌표."""
    blade = "M200,26 L216,70 L216,300 L184,300 L184,70 Z"
    grip = "M186,296 L214,296 L214,418 L186,418 Z"
    pommel = "M200,412 L220,432 L200,452 L180,432 Z"
    chevs = []
    for i in range(n):
        a = top + i * step
        x0, x1 = 200 - half_w, 200 + half_w
        chevs.append(f"M{x0},{a + depth} L200,{a} L{x1},{a + depth} L{x1},{a + depth + t} L200,{a + t} L{x0},{a + depth + t} Z")
    # 갈매기 사이로 보이던 칼날 토막(작은 세 번째 갈매기처럼 읽힘)을 없애려고, 갈매기 사이 띠도 칼 폭만큼 함께 뺀다.
    sl, X = depth / half_w, 30
    between = []
    for i in range(n - 1):
        a0, a1 = top + i * step + t, top + (i + 1) * step
        between.append(f"M{200 - X},{a0 + sl * X:.1f} L200,{a0} L{200 + X},{a0 + sl * X:.1f} "
                       f"L{200 + X},{a1 + sl * X:.1f} L200,{a1} L{200 - X},{a1 + sl * X:.1f} Z")
    mask = (f'<mask id="{uid}Knock" maskUnits="userSpaceOnUse" x="0" y="0" width="400" height="470">'
            f'<rect width="400" height="470" fill="#fff"/>'
            + "".join(f'<path d="{c}" fill="#000" stroke="#000" stroke-width="{gap}" stroke-linejoin="miter"/>' for c in chevs)
            + "".join(f'<path d="{b}" fill="#000"/>' for b in between)
            + "</mask>")
    g = [f'<g mask="url(#{uid}Knock)"><path d="{blade}" fill="{fill}"/><path d="{grip}" fill="{fill}"/></g>']
    g += [f'<path d="{c}" fill="{fill}" stroke="{GOLD_D}" stroke-width="1.2"/>' for c in chevs]
    g.append(f'<path d="{pommel}" fill="{fill}"/>')
    return mask, "".join(g)


def fig_2A():
    defs = gold_grad() + TWILL
    g = []
    # ① 지금 시안: 크게(검은 판 위 금색)
    tx, ty, tw, th = 24, 24, 300, 632
    g.append(tile(tx, ty, tw, th))
    m, mk = mark_placed("a2big", tx + tw / 2, ty + th / 2, 500)
    defs += m
    g.append(mk)
    g.append(text(tx + tw / 2, 710, "지금 시안", 32, 800, INK, "middle"))

    # ② 칼라 휘장(재킷 윗부분, 칼라 쪽을 크게)
    m_s, g_s = mark_group("url(#gGold)", None, "a2col", small=True)
    defs += m_s
    k = 34 / MARK_SPAN
    badge = f'<g transform="scale({k:.4f}) translate(-200,-237)">{g_s}</g>'
    JX, JY = 344, 122
    d, body, (jw, jh), tos = jacket_badged("a2j", (330, 70, 670, 470), 1.38, badge)
    defs += d
    g.append(f'<g transform="translate({JX},{JY})">{body}</g>')
    bx, by = tos(*BADGE_L)
    bx, by = JX + bx, JY + by
    rr = 30
    g.append(ring(bx, by, rr))
    # 설명선: 재킷(견장대) 위에서는 동그라미와 같은 흰 선, 흰 바탕으로 나오면 회색 선(2B와 같은 방식)
    p_ring, p_lab = (bx - 8, by - rr + 1), (420, 92)
    sx = lambda p: (JX + tos(*p)[0], JY + tos(*p)[1])          # noqa: E731  재킷 좌표 → 화면
    cut = seg_cross(p_ring, p_lab, sx((309.3, 163.8)), sx((435.3, 121.8)))   # 왼쪽 견장대 위 테두리
    if cut:
        g.append(leader(*p_ring, *cut, "#FFFFFF", 2.6))
        g.append(leader(*cut, *p_lab))
    else:
        g.append(leader(*p_ring, *p_lab))
    g.append(text(348, 80, "칼라 휘장 약 22mm", 30, 800, INK, "start"))

    # ③ 주의 상자: 갈매기 3 = 상사 계급장
    PX, PW = 832, 344
    g.append(tile(PX, 24, PW, 360, WARN_BG, 16))
    g.append(text(PX + PW / 2, 72, "갈매기 3개 = 상사 계급장", 30, 800, WARN, "middle"))
    t1x, t2x, tty, ttw, tth = PX + 18, PX + PW - 18 - 136, 98, 136, 266
    g.append(tile(t1x, tty, ttw, tth, BLACK, 12))
    g.append(tile(t2x, tty, ttw, tth, BLACK, 12))
    m2, mk2 = mark_placed("a2cmp", t1x + ttw / 2, tty + tth / 2, 220)
    defs += m2
    g.append(mk2)
    g.append(f'<g transform="translate({t2x + ttw / 2},{tty + tth / 2})">{rank_mark(3, False, 1.0)}</g>')
    g.append(text(PX + PW / 2, tty + tth / 2 + 14, "=", 44, 800, WARN, "middle"))

    # ④ 고친 안: 같은 검 + 위로 향한 가는 갈매기 2
    fx, fy, fw, fh = PX, 410, 140, 316
    g.append(tile(fx, fy, fw, fh))
    mf, gf = mark_fix_group("url(#gGold)", "a2fix")
    defs += mf
    kf = 236 / MARK_SPAN
    g.append(f'<g transform="translate({fx + fw / 2},{fy + fh / 2}) scale({kf:.4f}) translate(-200,-{MARK_CY})">{gf}</g>')
    g.append(text(fx + fw + 18, 520, "고친 안", 32, 800, INK, "start"))
    g.append(text(fx + fw + 18, 566, "위로 향한", 28, 600, MUTED, "start"))
    g.append(text(fx + fw + 18, 604, "가는 갈매기 2개", 28, 600, MUTED, "start"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 2B 연륜 잎 관 ─────────────────────────
def medal(r=64):
    """근속기장 메달 단순형: 고리 + 금 테 원판 + 둘레 잎 관 + 가운데 별. (0,0) 기준, 지름 약 2r."""
    g = [f'<circle cx="0" cy="{-r - 10:.1f}" r="{r * .16:.1f}" fill="none" stroke="url(#gGold)" stroke-width="{r * .07:.1f}"/>',
         f'<circle cx="0" cy="0" r="{r:.1f}" fill="#22262A" stroke="url(#gGold)" stroke-width="{r * .085:.1f}"/>',
         f'<circle cx="0" cy="0" r="{r * .9:.1f}" fill="none" stroke="{GOLD_D}" stroke-width="1"/>',
         laurel_number("", r=r * .64, leaves=6),
         f'<path d="{star(0, 0, r * .3, r * .3 * .42)}" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width=".8"/>']
    return "".join(g)


def fig_2B():
    defs = gold_grad() + TWILL
    g = []
    # ① 마크 크게
    tx, ty, ts = 24, 24, 380
    g.append(tile(tx, ty, ts, ts))
    g.append(f'<g transform="translate({tx + ts / 2},{ty + ts / 2 + 4})">{wreath_branch_mark(134)}</g>')

    # ② 칼라 휘장(재킷 윗부분)
    badge = wreath_branch_mark(10.6)
    JX, JY = 432, 24
    d, body, (jw, jh), tos = jacket_badged("b2j", (320, 70, 680, 330), 1.46, badge, tilt=0)
    defs += d
    g.append(f'<g transform="translate({JX},{JY})">{body}</g>')
    bx, by = tos(*BADGE_R)
    bx, by = JX + bx, JY + by
    rr = 27
    g.append(ring(bx, by, rr))
    tlx = JX + jw + 26
    # 설명선: 어두운 재킷 위에서는 동그라미와 같은 흰 선, 흰 바탕으로 나오면 회색 선
    lx0, ly0, lx1, ly1 = bx + rr, by, tlx - 8, by + 4
    ex = JX + jw
    ey = ly0 + (ly1 - ly0) * (ex - lx0) / (lx1 - lx0)
    g.append(leader(lx0, ly0, ex, ey, "#FFFFFF", 2.6))
    g.append(leader(ex, ey, lx1, ly1))
    g.append(text(tlx, by + 15, "칼라 휘장", 32, 800, INK, "start"))

    # ③ 같은 잎 관 가족: 2B 마크 · ③ 10년 근속 표지 · 근속기장 메달 (옅은 판으로 한 묶음)
    PY0, PY1 = 428, 726
    g.append(tile(24, PY0, 1152, PY1 - PY0, FAMILY_BG, 18))
    fy, fw, fh, gap = PY0 + 20, 244, 196, 40
    g.append(text(58, fy + fh / 2 - 8, "같은 잎 관", 34, 800, INK, "start"))
    g.append(text(58, fy + fh / 2 + 40, "= 쌓인 시간", 34, 800, INK, "start"))
    x0 = 1176 - 30 - 3 * fw - 2 * gap
    items = [(wreath_branch_mark(66), "2B 마크", 4), (wreathed_star(45), "③ 근속 10년", 2), (medal(66), "근속기장", 10)]
    for i, (svgc, lab, dy) in enumerate(items):
        x = x0 + i * (fw + gap)
        g.append(tile(x, fy, fw, fh, BLACK, 14))
        g.append(f'<g transform="translate({x + fw / 2},{fy + fh / 2 + dy})">{svgc}</g>')
        g.append(text(x + fw / 2, fy + fh + 40, lab, 28, 700, MUTED, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 2C 부사관 색띠 ─────────────────────────
def code_band(x, y, w, h, rx=6, stripe=None, inset=None):
    """암록 바탕 + 양 가장자리 안쪽 금 줄 2. stripe=줄 굵기, inset=가장자리에서 줄까지."""
    s = stripe or max(2.5, h * .075)
    ins = inset if inset is not None else h * .12
    g = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{AMROK}"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#twill)"/>',
         f'<rect x="{x}" y="{y + ins:.1f}" width="{w}" height="{s:.1f}" fill="url(#gGold)"/>',
         f'<rect x="{x}" y="{y + h - ins - s:.1f}" width="{w}" height="{s:.1f}" fill="url(#gGold)"/>']
    return "".join(g)


def code_band_v(x, y, w, h, stripe=None, inset=None):
    """세로 방향 색띠(테이프)."""
    s = stripe or max(2.5, w * .075)
    ins = inset if inset is not None else w * .12
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{AMROK}"/>'
            f'<rect x="{x + ins:.1f}" y="{y}" width="{s:.1f}" height="{h}" fill="url(#gGold)"/>'
            f'<rect x="{x + w - ins - s:.1f}" y="{y}" width="{s:.1f}" height="{h}" fill="url(#gGold)"/>')


def cap_front(cx, top, w=300):
    """정모 앞모습(단순형): 크라운 + 모테(색띠) + 챙. 반환 (svg, 아래 끝 y)."""
    k = w / 300
    ln = mix(BLACK, "#FFFFFF", .3)
    g = []
    bx0, bx1, by0, bh = cx - 118 * k, cx + 118 * k, top + 104 * k, 62 * k
    crown = (f"M{bx0:.1f},{by0 + 2:.1f} C{bx0 - 22 * k:.1f},{by0 - 26 * k:.1f} {cx - 162 * k:.1f},{top + 40 * k:.1f} {cx - 140 * k:.1f},{top + 18 * k:.1f} "
             f"Q{cx:.1f},{top - 10 * k:.1f} {cx + 140 * k:.1f},{top + 18 * k:.1f} "
             f"C{cx + 162 * k:.1f},{top + 40 * k:.1f} {bx1 + 22 * k:.1f},{by0 - 26 * k:.1f} {bx1:.1f},{by0 + 2:.1f} Z")
    g.append(f'<path d="{crown}" fill="{BLACK}" stroke="{ln}" stroke-width="2"/>')
    g.append(f'<path d="{crown}" fill="url(#twill)"/>')
    g.append(f'<path d="M{cx - 128 * k:.1f},{top + 30 * k:.1f} Q{cx:.1f},{top + 6 * k:.1f} {cx + 128 * k:.1f},{top + 30 * k:.1f}" '
             f'fill="none" stroke="{ln}" stroke-width="1.4" stroke-dasharray="5 4"/>')
    # 모테(색띠)
    g.append(code_band(bx0, by0, bx1 - bx0, bh, rx=3))
    g.append(f'<rect x="{bx0:.1f}" y="{by0:.1f}" width="{bx1 - bx0:.1f}" height="{bh:.1f}" rx="3" fill="none" stroke="{ln}" stroke-width="1.6"/>')
    # 챙
    vy = by0 + bh
    visor = (f"M{bx0 - 6 * k:.1f},{vy:.1f} L{bx1 + 6 * k:.1f},{vy:.1f} Q{cx + 118 * k:.1f},{vy + 50 * k:.1f} {cx:.1f},{vy + 56 * k:.1f} "
             f"Q{cx - 118 * k:.1f},{vy + 50 * k:.1f} {bx0 - 6 * k:.1f},{vy:.1f} Z")
    g.append(f'<path d="{visor}" fill="#0C0D0F" stroke="{ln}" stroke-width="2"/>')
    g.append(f'<path d="M{cx - 84 * k:.1f},{vy + 15 * k:.1f} Q{cx:.1f},{vy + 32 * k:.1f} {cx + 84 * k:.1f},{vy + 15 * k:.1f}" '
             f'fill="none" stroke="#FFFFFF" stroke-opacity=".2" stroke-width="{5 * k:.1f}" stroke-linecap="round"/>')
    return "".join(g), (vy + 56 * k)


def fig_2C():
    defs = gold_grad() + TWILL
    defs += ('<linearGradient id="satin" x1="0" y1="0" x2="1" y2="1">'
             '<stop offset="0" stop-color="#2A2D33"/><stop offset=".5" stop-color="#1A1C20"/><stop offset="1" stop-color="#2C2F35"/></linearGradient>')
    g = []
    # ① 색띠 견본(크게)
    g.append(code_band(24, 30, 760, 132, rx=8))
    g.append(text(816, 90, "암록 바탕", 32, 800, INK, "start"))
    g.append(text(816, 134, "+ 금 줄 2개", 32, 800, INK, "start"))

    FLOOR, LY = 642, 694      # 적용 4곳: 그림 아래 끝을 맞추고 이름은 바로 아래
    # ② 견장 슬라이드(계급장 그대로)
    sw_, sl_ = 150, 410
    g.append(board(139 - sw_ / 2, FLOOR - sl_, w=sw_, L=sl_, base=AMROK, edge=GOLD, content=rank_mark(3, False, 1.0), piping_w=7))
    g.append(text(139, LY, "견장 슬라이드", 30, 800, INK, "middle"))
    # ③ 정모 모테
    cw = 330
    cap, cap_bot = cap_front(0, 0, cw)
    g.append(f'<g transform="translate(432,{FLOOR - cap_bot:.1f})">{cap}</g>')
    g.append(text(432, LY, "정모 모테", 30, 800, INK, "middle"))
    # ④ 안감 테이프: 앞판 안쪽(겉감 안단 | 안감) 이음선을 따라
    lx, lw, lh = 646, 236, 380
    ly = FLOOR - lh
    g.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="10" fill="url(#satin)"/>')
    g.append(f'<path d="M{lx + 10},{ly} L{lx + 72},{ly} L{lx + 72},{ly + lh} L{lx + 10},{ly + lh} Q{lx},{ly + lh} {lx},{ly + lh - 10} '
             f'L{lx},{ly + 10} Q{lx},{ly} {lx + 10},{ly} Z" fill="{BLACK}"/>')
    g.append(f'<rect x="{lx}" y="{ly}" width="72" height="{lh}" fill="url(#twill)"/>')
    g.append(code_band_v(lx + 72, ly, 30, lh, stripe=3.6, inset=4))
    # 안주머니 입구 + 단추 고리
    px0, px1, py0 = lx + 132, lx + 214, ly + 150
    g.append(f'<rect x="{px0}" y="{py0}" width="{px1 - px0}" height="9" rx="2" fill="#0F1012" stroke="#4A4F55" stroke-width="1.5"/>')
    g.append(f'<path d="M{(px0 + px1) / 2 - 12},{py0 + 9} L{(px0 + px1) / 2 + 12},{py0 + 9} L{(px0 + px1) / 2},{py0 + 30} Z" fill="#1E2024" stroke="#4A4F55" stroke-width="1.5"/>')
    g.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="10" fill="none" stroke="#4A4F55" stroke-width="2"/>')
    g.append(text(lx + lw / 2, LY, "안감 테이프", 30, 800, INK, "middle"))
    # ⑤ 약장 받침(가슴 원단 위)
    pw, ph = 250, 250
    px, py = 1176 - pw, FLOOR - ph
    g.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10" fill="{BLACK}"/>'
             f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10" fill="url(#twill)"/>')
    rw, rh, rg, mg = 60, 24, 4, 15
    cols, rows = 3, 2
    bw, bh = cols * rw + (cols - 1) * rg + 2 * mg, rows * rh + (rows - 1) * rg + 2 * mg
    bx, by = px + (pw - bw) / 2, py + (ph - bh) / 2
    g.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw}" height="{bh}" rx="3" fill="{AMROK}"/>')
    g.append(f'<rect x="{bx + 4:.1f}" y="{by + 4:.1f}" width="{bw - 8}" height="{bh - 8}" rx="2" fill="none" stroke="url(#gGold)" stroke-width="3.4"/>')
    shades = ["#A9AEA8", "#C6C9C4", "#B7BBB5"]
    for r_ in range(rows):
        for c_ in range(cols):
            x = bx + mg + c_ * (rw + rg)
            y = by + mg + r_ * (rh + rg)
            g.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{rw}" height="{rh}" fill="{shades[(r_ + c_) % 3]}"/>'
                     f'<rect x="{x + rw / 2 - 5:.1f}" y="{y:.1f}" width="10" height="{rh}" fill="#8F948E"/>')
    g.append(text(px + pw / 2, LY, "약장 받침", 30, 800, INK, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 2D 네 책무 문장 ─────────────────────────
GF, GS = "url(#gGold)", GOLD_D


def icon_sword(s=1.0):
    return (f'<g transform="scale({s})">'
            f'<path d="M0,-58 L9,-44 L9,20 L-9,20 L-9,-44 Z" fill="{GF}" stroke="{GS}" stroke-width="1.2"/>'
            f'<rect x="-30" y="20" width="60" height="10" rx="3" fill="{GF}" stroke="{GS}" stroke-width="1.2"/>'
            f'<rect x="-6" y="30" width="12" height="22" fill="{GF}" stroke="{GS}" stroke-width="1.2"/>'
            f'<circle cx="0" cy="58" r="8" fill="{GF}" stroke="{GS}" stroke-width="1.2"/></g>')


def icon_target(s=1.0):
    return (f'<g transform="scale({s})">'
            f'<circle cx="0" cy="0" r="48" fill="none" stroke="{GF}" stroke-width="9"/>'
            f'<circle cx="0" cy="0" r="27" fill="none" stroke="{GF}" stroke-width="9"/>'
            f'<circle cx="0" cy="0" r="9" fill="{GF}"/></g>')


def icon_gear(s=1.0, n=8, ro=50, ri=38, hole=15):
    pts = []
    for i in range(n):
        a0 = 2 * math.pi * i / n
        for da, r in ((-0.30, ri), (-0.17, ro), (0.17, ro), (0.30, ri)):
            a = a0 + da * (2 * math.pi / n)
            pts.append((r * math.sin(a), -r * math.cos(a)))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
    hole_d = f"M{hole},0 A{hole},{hole} 0 1 0 {-hole},0 A{hole},{hole} 0 1 0 {hole},0 Z"
    return (f'<g transform="scale({s})"><path d="{d} {hole_d}" fill="{GF}" fill-rule="evenodd" stroke="{GS}" stroke-width="1.2"/></g>')


def _teardrop(r, L):
    """밑 원(반지름 r, 가운데 0,0) 위로 뾰족한 끝(0,-L)이 선 불꽃 한 갈래."""
    return (f"M0,{-L} C{r * .55:.1f},{-L * .62:.1f} {r},{-r * 1.6:.1f} {r},0 A{r},{r} 0 0 1 {-r},0 "
            f"C{-r},{-r * 1.6:.1f} {-r * .55:.1f},{-L * .62:.1f} 0,{-L} Z")


def icon_torch(s=1.0):
    """횃불: 불꽃 세 갈래(가운데 크게, 양옆 작게 바깥으로) + 받침 + 자루."""
    fl = (f'<g transform="translate(-13,-4) rotate(-26)"><path d="{_teardrop(9.5, 36)}" fill="{GF}" stroke="{GS}" stroke-width="1.2"/></g>'
          f'<g transform="translate(13,-4) rotate(26)"><path d="{_teardrop(9.5, 36)}" fill="{GF}" stroke="{GS}" stroke-width="1.2"/></g>'
          f'<g transform="translate(0,-10)"><path d="{_teardrop(15, 54)}" fill="{GF}" stroke="{GS}" stroke-width="1.2"/></g>')
    return (f'<g transform="scale({s})">{fl}'
            f'<path d="M-24,6 L24,6 L19,20 L-19,20 Z" fill="{GF}" stroke="{GS}" stroke-width="1.2"/>'
            f'<path d="M-10,20 L10,20 L6,62 L-6,62 Z" fill="{GF}" stroke="{GS}" stroke-width="1.2"/></g>')


DUTY_DIV_Y = 238      # 방패(shield_path 좌표)의 가로 나눔선
DUTY_ICON = {"tl": (128, 136), "tr": (272, 136), "bl": (130, 318), "br": (270, 318)}


def duty_shield(uid, rim=7, icons=True, icon_s=0.86):
    """네 칸 방패(shield_path 좌표 58~342 × 40~470). 가운데 암록 원 + 아래로 향한 갈매기 1."""
    sp = shield_path()
    clip = f'<clipPath id="{uid}Clip"><path d="{sp}"/></clipPath>'
    g = [f'<path d="{sp}" fill="{BLACK}"/>',
         f'<g clip-path="url(#{uid}Clip)">'
         f'<rect x="196" y="30" width="8" height="450" fill="{GF}"/>'
         f'<rect x="50" y="{DUTY_DIV_Y - 4}" width="300" height="8" fill="{GF}"/></g>',
         f'<path d="{sp}" fill="none" stroke="{GF}" stroke-width="{rim}" stroke-linejoin="round"/>']
    if icons:
        for key, fn in (("tl", icon_sword), ("tr", icon_target), ("bl", icon_gear), ("br", icon_torch)):
            x, y = DUTY_ICON[key]
            g.append(f'<g transform="translate({x},{y})">{fn(icon_s)}</g>')
    # 가운데 원(암록) + 갈매기 1
    g.append(f'<circle cx="200" cy="{DUTY_DIV_Y}" r="47" fill="{AMROK}" stroke="{GF}" stroke-width="6"/>')
    g.append(_chev(200, DUTY_DIV_Y + 4, 28, 20, 10))
    return clip, "".join(g)


def ribbon(cx, cy, w, h, label=None, size=28, fill=AMROK):
    """가로 리본(양 끝 접힌 꼬리). label이 있으면 리본 위 글자(문장의 일부)."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    tail, drop = 46, 14
    dark = mix(fill, "#000000", .35)
    g = [f'<path d="M{x0 - tail},{y0 + drop} L{x0 + 6},{y0 + drop} L{x0 + 6},{y1 + drop} L{x0 - tail},{y1 + drop} L{x0 - tail + 16},{(y0 + y1) / 2 + drop} Z" fill="{dark}" stroke="{GOLD_D}" stroke-width="1.5"/>',
         f'<path d="M{x1 + tail},{y0 + drop} L{x1 - 6},{y0 + drop} L{x1 - 6},{y1 + drop} L{x1 + tail},{y1 + drop} L{x1 + tail - 16},{(y0 + y1) / 2 + drop} Z" fill="{dark}" stroke="{GOLD_D}" stroke-width="1.5"/>',
         f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{fill}" stroke="url(#gGold)" stroke-width="3"/>']
    if label:
        g.append(text(cx, cy + size * .36, label, size, 700, GOLD_TXT, "middle"))
    return "".join(g)


def fig_2D():
    defs = gold_grad() + TWILL
    g = []
    # 방패 + 리본 묶음을 캔버스 세로 가운데에(위아래 여백 약 57px)
    S, SX = 1.36, 392
    SY = round((H - (430 * S + 52)) / 2 + 215 * S)
    clip, sh = duty_shield("d2s")
    defs += clip
    g.append(f'<g transform="translate({SX},{SY}) scale({S}) translate(-200,-255)">{sh}</g>')

    def tos(x, y):
        return SX + (x - 200) * S, SY + (y - 255) * S
    # 칸 이름(방패 바깥, 아이콘 높이)
    lx_left = tos(58, 0)[0] - 22
    lx_right = tos(342, 0)[0] + 22
    for key, lab, side in (("tl", "전투지휘", -1), ("tr", "전투기술", 1), ("bl", "기능전문", -1), ("br", "전통계승", 1)):
        _, y = tos(*DUTY_ICON[key])
        g.append(text(lx_left if side < 0 else lx_right, y + 11, lab, 30, 800, INK, "end" if side < 0 else "start"))
    # 리본(방패 끝을 가로지름) — 리본 글자는 문장의 일부
    g.append(ribbon(SX, tos(0, 470)[1] + 10, 590, 56, "전투지휘 · 전투기술 · 기능전문 · 전통계승", 28))

    # 안감 라벨(60×40mm 비율) 축소본 — 방패와 세로 가운데를 맞춤
    LW, LH = 396, 264
    LX, LY = 1176 - LW, round(SY - LH / 2)
    g.append(f'<rect x="{LX}" y="{LY}" width="{LW}" height="{LH}" rx="12" fill="{BLACK}"/>')
    weave = "".join(f'<line x1="{LX + 4}" y1="{y}" x2="{LX + LW - 4}" y2="{y}" stroke="#23262B" stroke-width="1"/>'
                    for y in range(LY + 4, LY + LH - 2, 4))
    g.append(weave)
    g.append(f'<rect x="{LX + 10}" y="{LY + 10}" width="{LW - 20}" height="{LH - 20}" rx="7" fill="none" stroke="{GOLD}" stroke-width="2" stroke-dasharray="7 5"/>')
    clip2, sh2 = duty_shield("d2l", rim=9, icon_s=0.9)
    defs += clip2
    s2 = 0.5
    g.append(f'<g transform="translate({LX + LW / 2},{LY + LH / 2 - 3}) scale({s2}) translate(-200,-255)">{sh2}</g>')
    g.append(text(LX + LW / 2, LY + LH + 54, "안감 라벨", 30, 800, INK, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


FIGS = {
    "2A_jungchu_mark": fig_2A,
    "2B_wreath_mark": fig_2B,
    "2C_color_code": fig_2C,
    "2D_four_duties": fig_2D,
}


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    for key, fn in FIGS.items():
        p = os.path.join(OUT_DIR, key + ".svg")
        with open(p, "w", encoding="utf-8") as f:
            f.write(fn())
        print("saved", os.path.relpath(p, os.path.join(OUT_DIR, "..", "..")))
