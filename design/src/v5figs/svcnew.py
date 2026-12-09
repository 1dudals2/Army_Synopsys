import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E402,E702,F403
"""③ 근속 표시 새 후보 4개(3E·3F·3G·3H) — 3_svc_new. 캔버스 1200×750, 흰 바탕, 그림 안 제목 없음.

  python3 design/src/v5figs/svcnew.py [key ...]   → design/v5/<key>.svg

같은 재킷(흑색 #15171A, 암록 칼라 #2A5034)의 부분 그림 네 칸. 화면 왼쪽 = 착용자 오른쪽.
  3E 연륜 휘장: 착용자 오른쪽 가슴(이름표 아래, 윗주머니 가운데) 20년 휘장 + 창 아래 띠에 10→20→30년 견본(바꿔 단다는 화살표)
  3F 임관 연도: 이름표 확대(홍길동 2009)
  3G 어깨 5년 잎: 견장 확대 — 1B·3B와 같은 1단계 암록 슬라이드(금 테)를 견장대에 끼우고(견장대 끝 단추는 위로 드러남),
     상사 계급장 아래 띄워서 무궁화 잎 4장(20년, 잎 관 아래 절반)
  3H 지금대로: 착용자 왼쪽 가슴 약장 열, 근속기장(파란 바탕 흰 줄 2) 하나만 흰 테, 나머지 흐리게
근거: research/v5/26_근속표시_다시보기.md 3장·6-2. 공용 부품(gen_options_v5 등)은 고치지 않고, 고칠 것은 이 파일로 옮겨 왔다.
우리 표지에는 아래 향한 V·가로 막대·마름모·맨 별을 쓰지 않는다(잎 관·가지·무궁화·잎만). 계급장은 rank_mark()로만 그린다.
지금의 근속 30년 기념휘장(별·갈매기·태극)은 그리지 않는다(3E 기본안 = 30년도 연륜 휘장으로 통일).
암록은 검정 위에서 거의 안 보여(밝기비 1.96:1) 재킷 위 강조는 흰 테, #2A5034는 흰 바탕 위 칸 테두리·라벨에만 쓴다.
"""
import math  # noqa: E402
import re  # noqa: E402

from gen_assets import insignia_center_y, mugung_leaf  # noqa: E402

W, H = 1200, 750
BLACK = COLORS["black"][1]          # #15171A
AMROK = "#2A5034"                   # 육군 공식 상징색 암록색(RGB 42/80/52), 25번 노트 이후 공통 상수
LINK = "#959C96"                    # 견본 사이 화살표(cat3new 연결선과 같은 회색)
SILVER, SILVER_L, SILVER_D = "#C0C4C8", "#E6E9EC", "#7D838A"   # 10년 은색: 바탕·밝은 면·테
TAG_BG, TAG_EDGE = "#2B2D30", "#8D939A"                         # 이름표 바탕·테
NAME_GOLD = "#EAD27E"               # 이름표의 임관 연도 글자(밝은 금)
OUTDIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")
REPO = os.path.join(os.path.dirname(__file__), "..", "..", "..")

# 칸 배치: 가로 4칸(폭 264). 사양은 창 y 36~432(264×396)·견본 452~516·라벨 572/616이었으나, 그러면 위 여백 36에 아래가
# 약 130px 비어 그림이 위로 쏠린다(같은 보고서의 3C·3D는 위 64~96·아래 90~100). 그래서 창을 y 60부터 내렸다.
# 검토 뒤 고침(제미나이 5번·1번): 3E만 창 아래에 견본 줄이 있어 3F~3H 창 아래 140px가 비고 라벨이 창과 떨어져 보였고,
# 추천인 3E 창이 다른 칸보다 작아 보였다. 그래서 네 칸 창을 모두 같은 높이(504)로 하고, 3E는 그 안을 재킷 420px +
# 아래 견본 띠 84px(연한 녹회색)로 나눴다. 암록 테가 재킷과 견본을 함께 둘러 3E가 한 덩어리 '추천 칸'으로 읽힌다.
# 재킷 확대 배율·창 위 끝은 사양 그대로라 3F~3H는 아래로 조금 더 보인다.
COL_X = (36, 324, 612, 900)
COL_W = 264
WIN_Y, WIN_H = 68, 504                # 위 여백 68 · 아래 여백 약 74(작은 라벨 아래 끝 약 676)
CROP_E = 420                        # 3E 창 안 재킷 부분 높이(그 아래 84px = 견본 띠)
STRIP = "#EDF2EE"                   # 3E 견본 띠 바탕(흰 바탕과 구별되는 연한 녹회색)
LAB_Y = WIN_Y + WIN_H + 56          # 큰 라벨 기준선(창 아래 56px, 사양과 같은 간격)
SUB_Y = LAB_Y + 44                  # 작은 라벨 기준선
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
    """i번째 칸의 잘라 보기 창(COL_W×WIN_H, 모서리 16). 안은 재킷 검정으로 먼저 채운다(소매와 몸판 사이 틈이 희게 뚫려 보이지 않게).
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
# 잎 관은 laurel_number()의 잎 관 부분을 옮겨 왔다. 숫자 글자·아래 매듭은 빼고, 가지 아래 끝을 258°에서 246°로
# 조금 올려(잎 7쌍 그대로) 두 가지가 만나는 아래쪽을 비웠다: 그 자리에 무궁화 1~3송이가 잎에 묻히지 않고 놓인다.
# 잎 끝을 재 보면(246°부터) 가로 ±1.210r, 위 -1.177r, 아래 1.036r, 가장 먼 끝 1.246r, 가장 안쪽 잎 0.80r.
WR_EXT, WR_MAX = 1.210, 1.246
WR_START = 246       # 왼쪽 가지 아래 끝 각도(laurel_number는 258)
DISC = 0.73          # 20년 암록 원판 반지름(r 배수): 휘장 지름의 약 60%, 안쪽 잎(0.80r)과 띄운다
BR_K = 0.80          # 가운데 가지 배율: 봉오리 끝(0.79r)이 원판 안에 들게
FLOWERS = {1: [(0, 1.0)], 2: [(-.24, .97), (.24, .97)], 3: [(-.42, .91), (0, 1.0), (.42, .91)]}   # (x, y) r 배수
FLOWER_R = 0.18      # 무궁화 반지름(r 배수): 지름이 휘장 지름의 약 15%


def wreath(r, fill, stroke, leaves=7, start=WR_START):
    """무궁화 잎 관(아래에서 위로 벌어지는 두 가지). laurel_number()와 같은 잎 모양, 숫자·매듭 없음. (0,0) 기준."""
    g = []
    L, Wd = r * 0.36, r * 0.13
    for side in (-1, 1):
        degs = [start - k / (leaves - 1) * (start - 122) for k in range(leaves)]
        if side > 0:
            degs = [180 - dg for dg in degs]          # 오른쪽 가지 = 왼쪽의 좌우 거울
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


# 이름표(재킷 좌표 가운데 x, y, 폭, 높이). 사양은 (400, 324, 56, 12)이나, 재킷 도식의 넓은 라펠 선(TIP→BREAK)이 오른쪽 위
# 모서리를 지나가서 이름표가 라펠에 걸쳐 보였다. 처음 고친 (397, 326, 52)도 모서리가 라펠 선에 약 2.3 겹쳤다(3E 5px, 3F 7px).
# 검토 뒤 고침: 뚜껑 쪽으로 내리고(아래 끝 336, 뚜껑 윗선 340) 왼쪽으로 옮겨 라펠 선과 수직 거리 약 2(3E 4.5px, 3F 7px)를 둔다.
# 폭 52는 3F 글자('홍길동 2009' 약 146px)가 3.3배에서 양옆 약 13px 여유를 갖게 그대로 둔다. 주머니 가운데(400)에서 5.5 비켜남.
TAG = (394.5, 330, 52, 12)
# 3E 칸 이름표: 위 TAG는 주머니 가운데(400)에서 5.5 비켜나 있어, 3E 칸에서 이름표와 뚜껑 단추·휘장(주머니 가운데)의 세로 줄이
# 어긋나 보였다(독립 검토·제미나이 3차 2번). 새 자리 규칙은 '이름표 아랫변에서 같은 거리만큼 아래 가운데'이므로, 3E 칸만
# svc3e TAG3와 같은 값(주머니 가운데, 폭 46 = 라펠 선과 약 1.2 띄움)을 쓴다. 3F 칸은 글자 폭 때문에 TAG 그대로.
TAG_E = (400, 332, 46, 12)


def _lapel_gap(cx, cy, w, h, sw):
    """이름표 오른쪽 위 모서리(테 바깥)와 착용자 오른쪽 라펠 바깥선(테 바깥) 사이 수직 거리(재킷 좌표). 음수면 겹침."""
    k = (BREAK[0] - TIP[0]) / (BREAK[1] - TIP[1])
    top, right = cy - h / 2 - sw / 2, cx + w / 2 + sw / 2
    lap_x = TIP[0] + (top - TIP[1]) * k - 2.2 / 2           # jacket_front 외곽선 굵기 2.2
    return (lap_x - right) * math.cos(math.atan(k))


def name_tag(J, cx, cy, w, h, sw=1.6):
    """이름표(재킷 좌표 가운데 cx, cy, 크기 w×h)를 화면 좌표로. 반환 (svg, (x0, y0, x1, y1) 화면)."""
    x0, y0 = J(cx - w / 2, cy - h / 2)
    x1, y1 = J(cx + w / 2, cy + h / 2)
    return (f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" rx="{(y1 - y0) * .08:.1f}" '
            f'fill="{TAG_BG}" stroke="{TAG_EDGE}" stroke-width="{sw}"/>'), (x0, y0, x1, y1)


NAME_DASH = "#A3A9AE"   # 3E 이름표의 이름 자리 선: 흰색이면 창 안에서 가장 밝아 휘장보다 먼저 눈에 띄어(검토) 회색으로 낮춤
# 3E 칸 맞주름(주머니 가운데 두 세로선, jacket_front 그대로 x 392·408): 휘장이 두 선 사이에 걸려 보고서 크기에서 세로 띠에
# 매달린 것처럼 보였다(3E_service_badge·4A·3B 가슴과 같은 문제, 독립 검토). 자리·굵기는 그대로 두고 색만 옅게(재킷 검정에
# 흰색 15%, 외곽선 30%) — svc3e PLEAT_C·cat4 MS_PLEAT_C와 같은 값. 3F·3H 칸은 주머니에 휘장이 없어 그대로 둔다.
E_PLEAT = '<path d="M392,360 L392,466 M408,360 L408,466" stroke="'
E_PLEAT_C = mix(BLACK, "#FFFFFF", .15)


def panel_3E():
    i = 0
    x = COL_X[i]
    d, body, J = same_jacket("e", (335, 285, 455, 285 + CROP_E / 2.2), 2.2, (x, WIN_Y))
    assert body.count(E_PLEAT) == 1, "jacket_front()의 착용자 오른쪽 가슴 주머니 맞주름 선을 찾지 못함"
    ip = body.index(E_PLEAT) + len(E_PLEAT)
    body = body[:ip] + E_PLEAT_C + body[body.index('"', ip):]   # 맞주름 색만 옅게(E_PLEAT_C, 위 설명)
    g = [body]
    tag, (tx0, ty0, tx1, ty1) = name_tag(J, *TAG_E)
    g.append(tag)
    # 이름 자리: 글자 대신 짧은 가로선 3개(그림 글자는 26px 이상이어야 해서). 3F '홍길동' 세 글자와 같은 수
    tcy, seg, gap = (ty0 + ty1) / 2, 20, 11
    sx = (tx0 + tx1) / 2 - (3 * seg + 2 * gap) / 2
    for k in range(3):
        g.append(f'<rect x="{sx + k * (seg + gap):.1f}" y="{tcy - 2.4:.1f}" width="{seg}" height="4.8" rx="2.4" fill="{NAME_DASH}"/>')
    bx, by = J(400, 418)
    g.append(f'<g transform="translate({bx:.1f},{by:.1f})">{svc_badge(20, 20 * 2.2)}</g>')
    # 창 아래쪽 띠(창 테 안): 10년 → 20년 → 30년 견본(하나를 바꿔 단다). 검정 사각은 띠 가운데, 테 안쪽 끝과 5px 띄움.
    # 사각은 사양 64 → 66: 30년(지름 56)의 바깥 테가 사각 끝에 4px로 붙어 답답했다(제미나이 재검토 1번). 휘장 크기는 그대로.
    sy0 = WIN_Y + CROP_E
    g.append(f'<rect x="{x}" y="{sy0}" width="{COL_W}" height="{WIN_H - CROP_E}" fill="{STRIP}"/>')
    ts, gp = 66, 26
    tx = x + (COL_W - (3 * ts + 2 * gp)) / 2
    ty = sy0 + (WIN_H - CROP_E - ts) / 2
    for k, (yrs, dd) in enumerate(((10, 50), (20, 50), (30, 56))):
        sx_ = tx + k * (ts + gp)
        g.append(swatch_tile(sx_, ty, ts))
        g.append(f'<g transform="translate({sx_ + ts / 2},{ty + ts / 2})">{svc_badge(yrs, dd)}</g>')
        if k < 2:
            g.append(arrow(sx_ + ts + 4, sx_ + ts + gp - 4, ty + ts / 2))
    dw, gw = window(i, "".join(g), "eW", rec=True)
    return d + dw, gw


# ───────────────────────── 3F 임관 연도 ─────────────────────────
def panel_3F():
    i = 1
    x = COL_X[i]
    # 창은 사양 (360,296)–(440,416)에서 이름표를 옮긴 만큼(가로 -5.5) 옮겨 이름표가 칸 가운데에 오게
    d, body, J = same_jacket("f", (TAG[0] - 40, 296, TAG[0] + 40, 296 + WIN_H / 3.3), 3.3, (x, WIN_Y))
    g = [body]
    tag, (tx0, ty0, tx1, ty1) = name_tag(J, *TAG, sw=2)
    g.append(tag)
    cx, cy = (tx0 + tx1) / 2, (ty0 + ty1) / 2
    g.append(f'<text x="{cx:.1f}" y="{cy + 9.5:.1f}" font-family="{SANS}" font-size="26" font-weight="700" fill="#FFFFFF" '
             f'text-anchor="middle">홍길동<tspan dx="12" fill="{NAME_GOLD}">2009</tspan></text>')
    dw, gw = window(i, "".join(g), "fW")
    return d + dw, gw


# ───────────────────────── 3G 어깨 5년 잎 ─────────────────────────
def _leaf_pts(L, Wd, rot, px, py):
    """mugung_leaf(L, Wd, 3) 윤곽 점을 rot°로 돌려 (px, py)에 놓은 좌표(잎 무리의 위·아래 끝을 재려고)."""
    pts = [tuple(map(float, q.split(","))) for q in re.findall(r"-?[\d.]+,-?[\d.]+", mugung_leaf(L, Wd, 3))]
    a = math.radians(rot)
    return [(px + x * math.cos(a) - y * math.sin(a), py + x * math.sin(a) + y * math.cos(a)) for x, y in pts]


# 잎 4장 자리(오른쪽 절반, 왼쪽은 좌우 거울): (잎자루 x, y, 잎이 가리키는 각도 = 가로에서 위로 °). (0,0) = 잎 무리 아래 가운데.
# 검토 뒤 고침(제미나이 6번): 처음 배치(반지름 40 원 위 20°·60°, 잎을 30°·70°로 세움)는 안쪽 잎이 바깥 잎 쪽으로 비스듬히
# 이어져 잎 무리 윤곽이 V가 되어, 바로 위 갈매기(V)의 네 번째 줄처럼 보였다. 안쪽 2장은 거의 눕히고(16°) 바깥 2장은 거의
# 세워(74°) 바닥이 평평한 U(잔 모양)로 바꿨다: 2B 잎 관의 아래 절반(아래는 누운 잎, 옆은 선 잎)과 같고, 4장이 따로 떨어져 보인다.
# 제미나이 재검토 2번(660px에서 잎이 흩어진 조각처럼 보임)으로 조금 안쪽으로 모았다(폭 약 100 → 92px). 더 모으면 두 장씩 뭉친다.
LEAVES = ((12, 0, 18), (35, -18, 70))
LEAF_L, LEAF_W = 26, 10             # 사양: 길이 26·폭 10px(mugung_leaf 인자)


def leaf_arc(pos=LEAVES, L=LEAF_L, Wd=LEAF_W):
    """금색 무궁화 잎 4장(5·10·15·20년)을 위로 열린 U(가운데 아래가 빈 반 관, 폭 약 100px)로 놓는다.
    반환 (svg, (top, bottom)) — 잎 윤곽의 위·아래 끝 y."""
    g, ys = [], []
    for px0, py, ang in pos:
        for sd in (-1, 1):
            px = sd * px0
            rot = -ang if sd > 0 else 180 + ang       # 오른쪽: 오른쪽 위로, 왼쪽: 왼쪽 위로
            g.append(f'<g transform="translate({px:.2f},{py:.2f}) rotate({rot:.1f})">'
                     f'<path d="{mugung_leaf(L, Wd, 3)}" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width=".8"/>'
                     f'<path d="M2,0 L{L * .8:.1f},0" stroke="{GOLD_D}" stroke-width=".9"/></g>')
            ys += [q[1] for q in _leaf_pts(L, Wd, rot, px, py)]
    return "".join(g), (min(ys), max(ys))


G_SW, G_SL = 140, 330                # 3G 슬라이드 폭·길이(px): 폭은 1B_nco_kit 확대와 같은 140, 길이는 창(504)에 맞춤(약 2.4 : 1)


def panel_3G():
    """견장 확대(위 = 목 쪽): 1B_nco_kit·3B_shoulder_both와 같은 1단계 암록 슬라이드(암록 #2A5034 바탕 + 금 테)를
    견장대에 끼운 모습. 견장대 끝(재킷 검정, 금 단추)은 슬라이드 위로 드러난다. 슬라이드에 상사 계급장, 그 아래 40px 띄워
    잎 4장. 계급장 + 간격 + 잎 묶음을 슬라이드 가운데에, 견장대 끝 + 슬라이드를 창 가운데에 둔다.
    슬라이드 모양은 cat1.closeup_slide(1B 그림의 확대)를 그대로 불러 쓴다(함수 안에서만 불러 다른 그림에 영향 없음)."""
    from cat1 import closeup_slide, gold_button       # 읽기만(cat1.py는 고치지 않음)
    i = 2
    x = COL_X[i]
    cx = x + COL_W / 2
    strap_fill, strap_line = mix(BLACK, "#FFFFFF", 0.06), mix(BLACK, "#FFFFFF", 0.30)   # 재킷 검정 견장대(겹친 면·외곽선 밝기)
    _, ys0 = closeup_slide(cx, 0, G_SW, G_SL, strap_fill, strap_line, gold_button)     # 견장대 끝 ~ 슬라이드 위 끝 높이
    y_top = WIN_Y + (WIN_H - (ys0 + G_SL)) / 2                                        # 견장대 끝 + 슬라이드를 창 가운데에
    s = .68
    c = insignia_center_y(3)
    r_top, r_bot = (25 - c) * s, (151 - c) * s        # 상사 계급장 위(맨 위 갈매기)·아래(받침 잎) 끝, 가운데 기준
    gap = 40                                          # 받침과 잎 사이(사양 30 → 40, 약 17mm): 계급장 일부로 붙어 보이지 않게(제미나이 6번)
    leaves, (l_top, l_bot) = leaf_arc()
    total = (r_bot - r_top) + gap + (l_bot - l_top)
    rank_dy = G_SL / 2 - total / 2 - r_top            # 슬라이드 위 끝에서 계급장 가운데까지(묶음이 슬라이드 가운데)
    leaf_dy = rank_dy + r_bot + gap - l_top
    sl, _ = closeup_slide(cx, y_top, G_SW, G_SL, strap_fill, strap_line, gold_button,
                          top_svg=rank_mark(3, False, s), top_dy=rank_dy, bottom_svg=leaves, bottom_dy=leaf_dy)
    d, gw = window(i, sl, "gW")                       # 창 바탕은 다른 칸 재킷처럼 결 없는 검정(window()가 칠함)
    return d, gw


# ───────────────────────── 3H 지금대로 ─────────────────────────
RIBBONS = ["#8C6D46", "#4E6E8E", "#7A4A4A", "#5F7A5A", "#8A7A9A", "#9A8A5A", "#5A6A7A", "#7A5A3A"]
SVC_BLUE = "#2E5FA8"                 # 근속기장 약장 도식: 파란 바탕 흰 줄(20년 = 2줄)


# 약장 열(재킷 좌표). 사양은 리본 22×6.5, 가운데 x 600, 아랫줄 아래 끝 y 334이나, 이 재킷 도식에서는 왼쪽 리본이
# 라펠 선(윗줄 y 314에서 x 582) 위에 걸치고, 오른쪽으로 옮기면 소매 이음선(x 약 646~650)에 닿는다.
# 처음 고친 값(19×5.8, 가운데 613, 아래 끝 337)은 근속기장 흰 테 아래 끝이 주머니 뚜껑 윗선에 닿았다(검토·제미나이 4번).
# 검토 뒤 고침: 리본을 18×5.3(약 29×8.5mm, 실물 35×10mm 비율 3.4:1)으로 줄이고 사양의 아래 끝 334 가까이(334.5) 올려
# 흰 테와 뚜껑 선 사이 약 4.7px, 라펠 선과 약 11px·소매 이음선과 약 7px(재킷 좌표 각각 4.9·3.4)를 둔다(제미나이 재검토 4번).
RACK_CX, RACK_BOT, RIB_W, RIB_H, RIB_GAP = 614.8, 334.5, 18, 5.3, 0.6


def panel_3H():
    i = 3
    x = COL_X[i]
    sc = 2.2
    d, body, J = same_jacket("h", (RACK_CX - 60, 255, RACK_CX + 60, 255 + WIN_H / sc), sc, (x, WIN_Y))
    g = [body]
    rw, rh, gp = RIB_W, RIB_H, RIB_GAP
    x0 = RACK_CX - (3 * rw + 2 * gp) / 2
    colors = iter(RIBBONS)
    hi = None
    for row in range(3):                              # row 0 = 아랫줄
        y1 = RACK_BOT - row * (rh + gp)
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
# 작은 라벨은 'N번 + 무엇 · 언제' 꼴로 맞췄다(검토·제미나이 2번). 3F 사양 '0번 · 처음 한 번'은 '0번'과 '한 번'이 서로 어긋나
# 보여 '0번 교체 · 임관 때 한 번'(약 241px)으로, 3G 사양 '4번 · …'은 무엇이 4번인지 빠져 '4번 추가 · …'(약 258px,
# 칸 폭 264 안, 옆 라벨과 39px 이상)로 고쳤다. 3G는 잎을 더하는 것이라 '교체'가 아니라 '추가'.
LABELS = (("3E 연륜 휘장", "3번 교체 · 10·20·30년"),
          ("3F 임관 연도", "0번 교체 · 임관 때 한 번"),
          ("3G 어깨 5년 잎", "4번 추가 · 5·10·15·20년"),
          ("3H 지금대로", "새 표지 0번"))


def fig_3_svc_new():
    # 이름표가 라펠 선에 걸치지 않는지(3E 테 1.6px/2.2배, 3F 테 2px/3.3배) — 재킷 좌표 1.5(약 3~5px) 이상
    assert min(_lapel_gap(*TAG, 1.6 / 2.2), _lapel_gap(*TAG, 2 / 3.3)) > 1.5, "이름표가 라펠 선에 닿음"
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
