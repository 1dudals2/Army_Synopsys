import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E402,E702,F403
"""③ 근속 표시 새 후보 4개(3E·3F·3G·3H) — 3_svc_new. 캔버스 1200×750, 흰 바탕, 그림 안 제목 없음.

  python3 design/src/v5figs/svcnew.py [key ...]   → design/v5/<key>.svg

같은 재킷(흑색 #15171A, 암록 칼라 #2A5034)의 부분 그림 네 칸. 화면 왼쪽 = 착용자 오른쪽.
  3E 연륜 휘장: 착용자 오른쪽 가슴(이름표 아래, 윗주머니 가운데) 20년 휘장 + 아래 10→20→30년 견본(바꿔 단다는 화살표)
  3F 임관 연도: 이름표 확대(홍길동 2009)
  3G 어깨 5년 잎: 견장대 확대, 상사 계급장 아래 띄워서 무궁화 잎 4장(20년, 잎 관 아래 절반)
  3H 지금대로: 착용자 왼쪽 가슴 약장 열, 근속기장(파란 바탕 흰 줄 2) 하나만 흰 테, 나머지 흐리게
근거: research/v5/26_근속표시_다시보기.md 3장·6-2. 공용 부품(gen_options_v5 등)은 고치지 않고, 고칠 것은 이 파일로 옮겨 왔다.
우리 표지에는 아래 향한 V·가로 막대·마름모·맨 별을 쓰지 않는다(잎 관·가지·무궁화·잎만). 계급장은 rank_mark()로만 그린다.
지금의 근속 30년 기념휘장(별·갈매기·태극)은 그리지 않는다(3E 기본안 = 30년도 연륜 휘장으로 통일).
암록은 검정 위에서 거의 안 보여(밝기비 1.96:1) 재킷 위 강조는 흰 테, #2A5034는 흰 바탕 위 칸 테두리·라벨에만 쓴다.
"""
import math  # noqa: E402

from gen_assets import mugung_leaf  # noqa: E402

W, H = 1200, 750
BLACK = COLORS["black"][1]          # #15171A
AMROK = "#2A5034"                   # 육군 공식 상징색 암록색(RGB 42/80/52), 25번 노트 이후 공통 상수
LINK = "#959C96"                    # 견본 사이 화살표(cat3new 연결선과 같은 회색)
SILVER, SILVER_L, SILVER_D = "#C0C4C8", "#E6E9EC", "#7D838A"   # 10년 은색: 바탕·밝은 면·테
TAG_BG, TAG_EDGE = "#2B2D30", "#8D939A"                         # 이름표 바탕·테
NAME_GOLD = "#EAD27E"               # 이름표의 임관 연도 글자(밝은 금)
STITCH = "#4A4E52"                  # 견장대 바느질선
OUTDIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")
REPO = os.path.join(os.path.dirname(__file__), "..", "..", "..")

# 칸 배치: 가로 4칸(폭 264), 잘라 보기 창 y 36~432
COL_X = (36, 324, 612, 900)
COL_W = 264
WIN_Y, WIN_H = 36, 396
LAB_Y, SUB_Y = 572, 616             # 큰 라벨·작은 라벨 기준선
BACK_COLLAR = 'd="M432,108 Q500,86 568,108 L560,122 Q500,104 440,122 Z" fill="'   # jacket_front()의 목 뒤 칼라 띠


# ───────────────────────── 공통 도우미 ─────────────────────────
def jacket_view(uid, win, scale, at, back_collar=None, **kw):
    """cat3new.jacket_view 사본. jacket_front()를 창(win = 재킷 좌표 x0,y0,x1,y1)으로 잘라 화면 at에 scale 배로 놓는다.
    back_collar: 목 뒤 칼라 띠 색(collar_fill은 앞 칼라 잎에만 칠해져 목 뒤에서 끊기므로 따로 칠한다).
    반환 (defs, body, J): J(x, y)는 재킷 좌표 → 화면 좌표."""
    x0, y0, x1, y1 = win
    d, b = jacket_front(uid=uid, **kw)
    if back_collar:
        i = b.find(BACK_COLLAR)
        assert i >= 0, "jacket_front()의 목 뒤 칼라 띠를 찾지 못함"
        j = b.find('"', i + len(BACK_COLLAR))
        b = b[:i + len(BACK_COLLAR)] + back_collar + b[j:]
    d += f'<clipPath id="{uid}Win"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/></clipPath>'
    ox, oy = at
    body = (f'<g transform="translate({ox},{oy}) scale({scale}) translate({-x0},{-y0})">'
            f'<g clip-path="url(#{uid}Win)">{b}</g></g>')

    def J(x, y):
        return ox + (x - x0) * scale, oy + (y - y0) * scale
    return d, body, J


def same_jacket(uid, win, scale, at):
    """네 칸 공통 재킷: 흑색 바탕 + 암록 칼라(목 뒤 띠까지), 수장 없음(창에 소매 끝이 안 들어옴)."""
    return jacket_view(uid, win, scale, at, back_collar=AMROK, base=BLACK, accent=AMROK, collar_fill=AMROK, cuff="none")


def window(i, inner, uid, rec=False, fill=BLACK):
    """i번째 칸의 잘라 보기 창(264×396, 모서리 16). 안은 재킷 검정으로 먼저 채운다(소매와 몸판 사이 틈이 희게 뚫려 보이지 않게).
    rec=True(추천 칸)면 테를 암록 4px로. 반환 (defs, body)."""
    x = COL_X[i]
    rect = f'x="{x}" y="{WIN_Y}" width="{COL_W}" height="{WIN_H}"'
    d = f'<clipPath id="{uid}R"><rect {rect} rx="16"/></clipPath>'
    g = (f'<g clip-path="url(#{uid}R)"><rect {rect} fill="{fill}"/>{inner}</g>'
         f'<rect {rect} rx="16" fill="none" stroke="{AMROK if rec else LINE}" stroke-width="{4 if rec else 2}"/>')
    return d, g


def silver_grad(gid="gSilver"):
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{SILVER_L}"/><stop offset=".5" stop-color="{SILVER}"/>'
            f'<stop offset="1" stop-color="#9BA1A7"/></linearGradient>')


# ───────────────────────── 3E 연륜 휘장 ─────────────────────────
# 잎 관은 laurel_number()의 잎 관 부분을 옮겨 왔다(숫자 글자·아래 매듭 없이: 매듭 자리에 무궁화가 온다).
# 재 보니 잎 끝은 가로 ±1.213r, 세로 -1.177r~+1.122r, 가장 먼 끝 1.246r, 가장 안쪽 잎 0.80r.
WR_EXT, WR_MAX = 1.213, 1.246
DISC = 0.73          # 20년 암록 원판 반지름(r 배수): 휘장 지름의 약 60%, 안쪽 잎(0.80r)과 띄운다
BR_K = 0.80          # 가운데 가지 배율: 봉오리 끝(0.79r)이 원판 안에 들게
FLOWERS = {1: [(0, 1.02)], 2: [(-.3, .98), (.3, .98)], 3: [(-.52, .87), (0, 1.03), (.52, .87)]}   # (x, y) r 배수
FLOWER_R = 0.21      # 무궁화 반지름(r 배수): 지름이 휘장 지름의 약 17%


def wreath(r, fill, stroke, leaves=7):
    """무궁화 잎 관(아래에서 위로 벌어지는 두 가지). laurel_number()와 같은 잎 배치, 숫자·매듭 없음. (0,0) 기준."""
    g = []
    L, Wd = r * 0.36, r * 0.13
    for side in (-1, 1):
        degs = [258 - k / (leaves - 1) * 136 for k in range(leaves)] if side < 0 else \
               [-78 + k / (leaves - 1) * 136 for k in range(leaves)]
        a0, a1 = math.radians(degs[0]), math.radians(degs[-1])
        sweep = 1 if side < 0 else 0
        g.append(f'<path d="M{r * math.cos(a0):.2f},{-r * math.sin(a0):.2f} A{r:.2f},{r:.2f} 0 0 {sweep} '
                 f'{r * math.cos(a1):.2f},{-r * math.sin(a1):.2f}" fill="none" stroke="{stroke}" stroke-width="{r * .035:.2f}"/>')
        for k, deg in enumerate(degs):
            a = math.radians(deg)
            px, py = r * math.cos(a), -r * math.sin(a)
            tang = math.degrees(math.atan2(math.cos(a), math.sin(a)) if side < 0 else math.atan2(-math.cos(a), -math.sin(a)))
            out = -1 if side < 0 else 1
            sc = 0.75 + 0.25 * (k / (leaves - 1))
            for tilt in (34 * out, -30 * out):
                g.append(f'<g transform="translate({px:.2f},{py:.2f}) rotate({tang + tilt:.1f}) scale({sc:.2f})">'
                         f'<path d="{mugung_leaf(L, Wd, 3)}" fill="{fill}" stroke="{stroke}" stroke-width="{max(.3, r * .015):.2f}"/></g>')
    return "".join(g)


def branch(r, fill, stroke, k=BR_K):
    """wreath_branch_mark()의 가운데 가지(줄기·잎 3장·봉오리)를 옮겨 와 k배로 줄였다. (0,0) 기준."""
    g = []
    sw = max(1.2, r * 0.07)
    top, bot = -r * 0.62, r * 0.66
    g.append(f'<path d="M{-sw * .55:.2f},{top + r * .1:.2f} L{sw * .55:.2f},{top + r * .1:.2f} L{sw * .8:.2f},{bot:.2f} '
             f'L{-sw * .8:.2f},{bot:.2f} Z" fill="{fill}" stroke="{stroke}" stroke-width="{max(.3, r * .015):.2f}"/>')
    L, Wd = r * 0.40, r * 0.15
    for (yy, ang, sc) in ((r * 0.30, -150, 1.0), (r * 0.02, -32, 1.0), (-r * 0.24, -146, 0.86)):
        g.append(f'<g transform="translate(0,{yy:.2f}) rotate({ang}) scale({sc})">'
                 f'<path d="{mugung_leaf(L, Wd, 3)}" fill="{fill}" stroke="{stroke}" stroke-width="{max(.3, r * .015):.2f}"/>'
                 f'<path d="M1,0 L{L * .8:.2f},0" stroke="{stroke}" stroke-width="{max(.4, r * .012):.2f}"/></g>')
    g.append(f'<ellipse cx="0" cy="{top:.2f}" rx="{r * .11:.2f}" ry="{r * .17:.2f}" fill="{fill}" stroke="{stroke}" '
             f'stroke-width="{max(.3, r * .015):.2f}"/>')
    g.append(f'<path d="M{-r * .1:.2f},{top + r * .1:.2f} Q0,{top + r * .02:.2f} {r * .1:.2f},{top + r * .1:.2f}" fill="none" '
             f'stroke="{stroke}" stroke-width="{max(.5, r * .02):.2f}"/>')
    return f'<g transform="scale({k})">{"".join(g)}</g>'


def flower(cx, cy, rf, fill="url(#gGold)", stroke=GOLD_D):
    """금색 무궁화 한 송이(꽃잎 5장 + 가운데 짙은 점). (cx, cy) 가운데, 반지름 rf."""
    petals = []
    for i in range(5):
        deg = -90 + 72 * i
        a = math.radians(deg)
        px, py = cx + rf * .5 * math.cos(a), cy + rf * .5 * math.sin(a)
        petals.append(f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="{rf * .52:.2f}" ry="{rf * .4:.2f}" '
                      f'transform="rotate({deg} {px:.2f} {py:.2f})"/>')
    return (f'<g fill="{fill}" stroke="{stroke}" stroke-width="{max(.3, rf * .09):.2f}">{"".join(petals)}</g>'
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{rf * .22:.2f}" fill="{stroke}"/>')


def svc_badge(years, D):
    """3E 연륜 휘장(근속 휘장) 한 개. (0,0) 가운데, D = 화면에서 보이는 지름(px).
    10년: 은색 잎 관·가지, 속 비움(상의 검정이 비침), 금 무궁화 1
    20년: 금색 잎 관·가지, 가지 뒤 암록 원판 + 가는 금 안쪽 테, 금 무궁화 2
    30년: 금색 잎 관·가지, 암록 원판을 바깥 닫힌 금 테(지름 56 기준 3px)까지 채움, 금 무궁화 3 — 한 단계 큰 테 두른 원판"""
    n = {10: 1, 20: 2, 30: 3}[years]
    g = []
    if years == 30:
        sw = 3 * D / 56
        rr = D / 2 - sw / 2                         # 바깥 테 가운데 반지름
        r = (D / 2 - sw - D * .004) / WR_MAX        # 잎 끝이 테 안쪽에 닿을 듯 말 듯
        g.append(f'<circle cx="0" cy="0" r="{rr:.2f}" fill="{AMROK}" stroke="url(#gGold)" stroke-width="{sw:.2f}"/>')
        g.append(f'<circle cx="0" cy="0" r="{rr - sw / 2:.2f}" fill="none" stroke="{GOLD_D}" stroke-width="{max(.4, D * .008):.2f}"/>')
    else:
        r = D / 2 / WR_EXT
    fill, stroke = ("url(#gSilver)", SILVER_D) if years == 10 else ("url(#gGold)", GOLD_D)
    if years == 20:
        g.append(f'<circle cx="0" cy="0" r="{r * DISC:.2f}" fill="{AMROK}" stroke="url(#gGold)" stroke-width="{max(.8, r * .055):.2f}"/>')
    g.append(wreath(r, fill, stroke))
    g.append(branch(r, fill, stroke))
    for fx, fy in FLOWERS[n]:
        g.append(flower(fx * r, fy * r, r * FLOWER_R))
    return "".join(g)


def arrow(x0, x1, y, c=LINK, w=4, head=9):
    """굵은 회색 화살표 →(바꿔 단다)."""
    return (f'<path d="M{x0},{y} L{x1 - head + 1},{y}" stroke="{c}" stroke-width="{w}" fill="none"/>'
            f'<path d="M{x1 - head},{y - head * .8:.1f} L{x1},{y} L{x1 - head},{y + head * .8:.1f} Z" fill="{c}"/>')


def swatch_tile(x, y, s=64, rx=10):
    return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{rx}" fill="{BLACK}"/>'
            f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{rx}" fill="url(#twill)"/>')


def name_tag(J, cx, cy, w, h, sw=1.6):
    """이름표(재킷 좌표 가운데 cx, cy, 크기 w×h)를 화면 좌표로. 반환 (svg, (x0, y0, x1, y1) 화면)."""
    x0, y0 = J(cx - w / 2, cy - h / 2)
    x1, y1 = J(cx + w / 2, cy + h / 2)
    return (f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" rx="{(y1 - y0) * .08:.1f}" '
            f'fill="{TAG_BG}" stroke="{TAG_EDGE}" stroke-width="{sw}"/>'), (x0, y0, x1, y1)


def panel_3E():
    i = 0
    x = COL_X[i]
    d, body, J = same_jacket("e", (335, 285, 455, 465), 2.2, (x, WIN_Y))
    g = [body]
    tag, (tx0, ty0, tx1, ty1) = name_tag(J, 400, 324, 56, 12)
    g.append(tag)
    # 이름 자리: 글자 대신 흰 짧은 가로선 3개(그림 글자는 26px 이상이어야 해서)
    tcy, seg, gap = (ty0 + ty1) / 2, 20, 11
    sx = (tx0 + tx1) / 2 - (3 * seg + 2 * gap) / 2
    for k in range(3):
        g.append(f'<rect x="{sx + k * (seg + gap):.1f}" y="{tcy - 2.4:.1f}" width="{seg}" height="4.8" rx="2.4" fill="#FFFFFF"/>')
    bx, by = J(400, 418)
    g.append(f'<g transform="translate({bx:.1f},{by:.1f})">{svc_badge(20, 20 * 2.2)}</g>')
    dw, gw = window(i, "".join(g), "eW", rec=True)
    d += dw
    # 창 아래: 10년 → 20년 → 30년 견본(하나를 바꿔 단다)
    out = [gw]
    ty, ts = 452, 64
    for sx_, yrs, dd in ((36, 10, 50), (136, 20, 50), (236, 30, 56)):
        out.append(swatch_tile(sx_, ty, ts))
        out.append(f'<g transform="translate({sx_ + ts / 2},{ty + ts / 2})">{svc_badge(yrs, dd)}</g>')
    out.append(arrow(106, 130, ty + ts / 2))
    out.append(arrow(206, 230, ty + ts / 2))
    return d, "".join(out)


# ───────────────────────── 3F 임관 연도 ─────────────────────────
def panel_3F():
    i = 1
    x = COL_X[i]
    d, body, J = same_jacket("f", (360, 296, 440, 416), 3.3, (x, WIN_Y))
    g = [body]
    tag, (tx0, ty0, tx1, ty1) = name_tag(J, 400, 324, 56, 12, sw=2)
    g.append(tag)
    cx, cy = (tx0 + tx1) / 2, (ty0 + ty1) / 2
    g.append(f'<text x="{cx:.1f}" y="{cy + 9.5:.1f}" font-family="{SANS}" font-size="26" font-weight="700" fill="#FFFFFF" '
             f'text-anchor="middle">홍길동<tspan dx="12" fill="{NAME_GOLD}">2009</tspan></text>')
    dw, gw = window(i, "".join(g), "fW")
    return d + dw, gw


# ───────────────────────── 3G 어깨 5년 잎 ─────────────────────────
def strap_board(x, y, w=120, L=300, base=None):
    """board() 사본: 바탕은 재킷 검정보다 6% 밝게, 바느질선 STITCH, 위 끝 금 단추(위 = 목 쪽)."""
    base = base or mix(BLACK, "#FFFFFF", 0.06)
    ln = mix(BLACK, "#FFFFFF", 0.30)               # jacket_front() 외곽선과 같은 밝기
    tip = w * 0.42
    pts = [(x, y + tip), (x + w / 2, y), (x + w, y + tip), (x + w, y + L), (x, y + L)]
    g = [f'<path d="{path(pts)}" fill="{base}" stroke="{ln}" stroke-width="2"/>',
         f'<path d="{path([(x + 9, y + tip + 6), (x + w / 2, y + 12), (x + w - 9, y + tip + 6), (x + w - 9, y + L - 9), (x + 9, y + L - 9)])}" '
         f'fill="none" stroke="{STITCH}" stroke-width="1.6" stroke-dasharray="5 4"/>',
         f'<circle cx="{x + w / 2}" cy="{y + tip + 4}" r="{w * 0.12:.1f}" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width="1"/>']
    return "".join(g), y + tip + 4 + w * 0.12      # (svg, 단추 아래 끝 y)


def leaf_arc(n=4, L=26, Wd=10, span=90, sag=14, tilt=34):
    """금색 무궁화 잎 n장을 위로 열린 얕은 호(폭 약 span) 위에 놓는다: 2B 잎 관의 아래 절반처럼
    가운데에서 바깥으로 갈수록 잎이 위로 선다. (0,0) = 호의 가장 낮은 점. 반환 (svg, (top, bottom))."""
    g = []
    half = span / 2 - L * .55
    R = (half ** 2 + sag ** 2) / (2 * sag)           # 호의 반지름: 양 끝이 sag만큼 올라감
    phis = [(-1 + 2 * (k + .5) / n) for k in range(n)]
    amax = math.asin(min(1, half / R))
    ys = []
    for f in phis:
        a = f * amax
        px, py = R * math.sin(a), -R * (1 - math.cos(a))
        side = 1 if f > 0 else -1
        ang = math.degrees(a) * 1.0                  # 접선 기울기
        rot = (ang - tilt) if side > 0 else (180 + ang + tilt)
        g.append(f'<g transform="translate({px:.2f},{py:.2f}) rotate({rot:.1f})">'
                 f'<path d="{mugung_leaf(L, Wd, 3)}" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width=".8"/>'
                 f'<path d="M2,0 L{L * .8:.1f},0" stroke="{GOLD_D}" stroke-width=".9"/></g>')
        ys.append(py)
    return "".join(g)


def panel_3G():
    i = 2
    x = COL_X[i]
    bw, bl = 120, 300
    bx, by = x + (COL_W - bw) / 2, WIN_Y + (WIN_H - bl) / 2
    brd, btn_bot = strap_board(bx, by, bw, bl)
    g = [f'<rect x="{x}" y="{WIN_Y}" width="{COL_W}" height="{WIN_H}" fill="url(#twill)"/>', brd]
    s = .68
    from gen_assets import insignia_center_y
    c = insignia_center_y(3)
    r_top, r_bot = (25 - c) * s, (151 - c) * s        # 상사 계급장 위·아래 끝(가운데 기준)
    gap = 30
    arc_h = 26
    total = (r_bot - r_top) + gap + arc_h
    top = btn_bot + (by + bl - 9 - btn_bot - total) / 2
    rcy = top - r_top
    g.append(f'<g transform="translate({bx + bw / 2},{rcy:.1f})">{rank_mark(3, False, s)}</g>')
    ly = rcy + r_bot + gap + arc_h * .8
    g.append(f'<g transform="translate({bx + bw / 2},{ly:.1f})">{leaf_arc()}</g>')
    d, gw = window(i, "".join(g), "gW")
    return d, gw


# ───────────────────────── 3H 지금대로 ─────────────────────────
RIBBONS = ["#8C6D46", "#4E6E8E", "#7A4A4A", "#5F7A5A", "#8A7A9A", "#9A8A5A", "#5A6A7A", "#7A5A3A"]
SVC_BLUE = "#2E5FA8"                 # 근속기장 약장 도식: 파란 바탕 흰 줄(20년 = 2줄)


def panel_3H():
    i = 3
    x = COL_X[i]
    sc = 2.2
    d, body, J = same_jacket("h", (545, 255, 665, 435), sc, (x, WIN_Y))
    g = [body]
    rw, rh, gp = 22, 6.5, 0.8
    x0 = 600 - (3 * rw + 2 * gp) / 2
    colors = iter(RIBBONS)
    hi = None
    for row in range(3):                              # row 0 = 아랫줄
        y1 = 334 - row * (rh + gp)
        for col in range(3):
            rx0 = x0 + col * (rw + gp)
            (sx0, sy0), (sx1, sy1) = J(rx0, y1 - rh), J(rx0 + rw, y1)
            rect = f'x="{sx0:.1f}" y="{sy0:.1f}" width="{sx1 - sx0:.1f}" height="{sy1 - sy0:.1f}"'
            if row == 0 and col == 1:                 # 근속기장(20년): 파란 바탕 흰 줄 2
                wbar = (sx1 - sx0) * .085
                g.append(f'<rect {rect} fill="{SVC_BLUE}"/>')
                for f in (.38, .62):
                    cxs = sx0 + (sx1 - sx0) * f
                    g.append(f'<rect x="{cxs - wbar / 2:.1f}" y="{sy0:.1f}" width="{wbar:.1f}" height="{sy1 - sy0:.1f}" fill="#FFFFFF"/>')
                hi = (sx0, sy0, sx1, sy1)
            else:
                g.append(f'<rect {rect} fill="{next(colors)}"/>'
                         f'<rect {rect} fill="#000000" fill-opacity=".5"/>')
    sx0, sy0, sx1, sy1 = hi
    o = 3.5
    g.append(f'<rect x="{sx0 - o:.1f}" y="{sy0 - o:.1f}" width="{sx1 - sx0 + 2 * o:.1f}" height="{sy1 - sy0 + 2 * o:.1f}" rx="3" '
             f'fill="none" stroke="#FFFFFF" stroke-width="3"/>')
    dw, gw = window(i, "".join(g), "hW")
    return d + dw, gw


# ───────────────────────── 그림 ─────────────────────────
LABELS = (("3E 연륜 휘장", "3번 교체 · 10·20·30년"),
          ("3F 임관 연도", "0번 · 처음 한 번"),
          ("3G 어깨 5년 잎", "4번 · 5·10·15·20년"),
          ("3H 지금대로", "새 표지 0번"))


def fig_3_svc_new():
    defs = gold_grad() + silver_grad() + TWILL
    g = []
    for fn in (panel_3E, panel_3F, panel_3G, panel_3H):
        d, b = fn()
        defs += d
        g.append(b)
    for i, (big, small) in enumerate(LABELS):
        cx = COL_X[i] + COL_W / 2
        g.append(text(cx, LAB_Y, big, 30, 800, AMROK if i == 0 else INK, "middle"))
        g.append(text(cx, SUB_Y, small, 26, 600, MUTED, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


FIGS = {"3_svc_new": fig_3_svc_new}


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    for key in sys.argv[1:] or list(FIGS):
        pth = os.path.join(OUTDIR, key + ".svg")
        with open(pth, "w", encoding="utf-8") as f:
            f.write(FIGS[key]())
        print("saved", os.path.relpath(os.path.normpath(pth), os.path.normpath(REPO)))
