import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from gen_options_v5 import *  # noqa: E401,E402,E702,F403
"""② 2B 팔각 기둥 다듬기(작은 크기에서 'I'·'0'·'1'·'!'로 읽히는 문제) — 옵션 그림 2B_pillar_refine.

  python3 design/src/v5figs/pillar2.py [key ...]   → design/v5/<key>.svg   (key: 2B_pillar_refine)
  python3 design/src/v5figs/pillar2.py --blind DIR [B0 ...]  → DIR/blind_B*.svg (눈가림 판독 시험용 작은 크기 판, 글자 없음)

캔버스 1200×750, 흰 바탕, 그림 안 제목 없음, 글자 26px 이상. 공용 부품(gen_options_v5·cat2·svc3y·svcnew)은 읽기만 하고,
바꿔 그릴 것(기둥·근속 장식·잎 관 마크·띠)은 이 파일로 옮겨 와 기둥 그리는 함수를 인자로 받게 고쳤다.

기둥 변형(모두 (0,0) = 기둥 가운데, 전체 높이 1.3r = 지금 cat2.pillar와 같음):
  V0 지금(참고)   cat2.pillar 그대로: 모서리 깎은 긴 팔각형(폭 0.36r) + 암록 세로 홈 2줄.
  V1 주두·주초    평면 실루엣(그림 이름 '평면 기둥'): 머리 판(주두, 폭 0.54r) + 나팔꼴 목 + 홈 3줄 몸(위 0.38r → 아래 0.41r)
                  + 받침 2단(주초, 폭 0.54r · 0.68r: 머리 판보다 넓어 글자 'I'와 갈림).
  V2 팔각 면      팔각 기둥을 거의 정면에서 본 모양(내려다봄 DEPTH 0.10): 몸에 앞면 1 + 옆면 2(폭 1 : 0.71, 밝은 금 · 금 ·
                  짙은 금)가 보이고, 팔각 머리 판(윗면은 얇은 띠로만 보임)과 두 단 받침. 비례는 V1과 같음. 홈 없음(면의 밝기
                  차이가 '팔각'을 보여 줌). 1차 눈가림 시험(B2·B3)은 DEPTH 0.22로 그렸고, 제미나이 그림 검토('받침대'처럼
                  보이고 주조 때 윗면이 뭉개질 수 있음)를 받아 0.10으로 낮춘 뒤 B6으로 다시 시험했다.
  V3 송이 받침    V2 기둥을 송이 줄 바로 위에 세움(받침 판이 송이에 닿음): 송이가 기둥의 발(받침)이 된다.
송이 자리(arr): 'gap' 지금처럼 기둥 아래 2mm 띄움 · 'touch' 받침이 송이에 닿음 · 'knot' 송이를 잎 관 아래 매듭 자리로
                (두 가지 줄기가 송이 쪽으로 이어짐, 송이 둘레에 좁은 여백 KNOT_GAP). 송이는 늘 금색, 늘 기둥 아래.
추천: V2 + knot(그림에 '추천'). V3 + touch는 시험에서 '!'가 남아 그림에서 뺐다(BLIND_SETS B4로 다시 그릴 수 있음).
계급장과 겹치는 모양(아래 V·위 갈매기·가로 막대·마름모·맨 별·홀로 있는 무궁화)은 쓰지 않는다.
"""
import math  # noqa: E402

from cat2 import pillar as pillar_v0, WP_SPAN  # noqa: E402  (읽기만: 지금 기둥)
from svcnew import wreath as svc_wreath, flower, silver_grad, SILVER, SILVER_L, SILVER_D  # noqa: E402  (읽기만)
from svc3y import (BAND_MM, EDGE_MM, ORN_MM, RIM, RIM3, RK, LEAVES, START, FL_R, RING,  # noqa: E402  (읽기만)
                   tier_of, metal, vine, GOLD_P)

W, H = 1200, 750
BLACK, DEEP, AMROK = "#15171A", "#1E2823", "#2A5034"
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "v5")

# 면 색(빛은 왼쪽 위에서): (윗면, 왼쪽 옆면, 앞면, 오른쪽 옆면, 외곽선)
FACES = {
    "gold": ("#F6E8B0", "#E2C46E", "url(#gGold)", "#9A7728", GOLD_D),
    "silver": ("#F1F3F5", "#D8DCE0", "url(#gSilver)", "#8C9299", SILVER_D),
    "flat": ("#E4C873", "#D4B45A", GOLD_P, "#A88733", GOLD_D),          # 자수(무광 금사, 그라데이션 없음)
    "flat_silver": (SILVER_L, "#D3D7DB", SILVER, "#9AA0A6", SILVER_D),   # 자수(은사, 3S-다 1단계 band_tier용)
}


def _faces_of(fill):
    if fill == SILVER:
        return FACES["flat_silver"]
    if "Silver" in fill:
        return FACES["silver"]
    if fill == GOLD_P:
        return FACES["flat"]
    return FACES["gold"]


# ───────────────────────── 기둥 비례(r 배수) ─────────────────────────
# 위에서 아래로: 머리 판(주두) · 나팔꼴 목 · 몸 · 받침 2단(주초). 받침을 머리 판보다 넓게 두어 위아래가 같은 글자 'I'(세리프)와
# 갈리게 했다(비례 시험 sil.py: 위아래가 같은 폭이면 37~46px에서 'I'로 읽힘). 몸은 지금(0.36r)보다 조금 굵게(0.38~0.42r).
ABACUS = (-.65, -.555, .54, .54)      # (위 y, 아래 y, 위 폭, 아래 폭)  머리 판 높이 0.095r
ECHINUS = (-.555, -.49, .48, .38)     # 나팔꼴 목 0.065r
SHAFT = (-.49, .44, .38, .41)         # 몸 0.93r(전체의 72%), 아래로 조금 굵어짐
STEP2 = (.44, .53, .54, .54)          # 받침 위 단(머리 판과 같은 폭)
STEP1 = (.53, .65, .68, .68)          # 받침 아래 단(가장 넓음: 위아래 폭이 달라 글자 'I'와 갈림)


# ───────────────────────── V1 주두·주초(평면 실루엣) ─────────────────────────
def pillar_v1(r, fill="url(#gGold)", stroke=GOLD_D, k=1.0, flute=None):
    """평면 실루엣: 머리 판 + 나팔꼴 목 + 홈 3줄 몸(아래로 조금 굵어짐) + 받침 2단(아래로 넓어짐). 전체 높이 1.3r.
    홈은 짙은 금(GOLD_D): 암록 홈은 암록 바탕 단계(21~30년)에서 기둥을 세 토막으로 갈라 'III'처럼 보인다."""
    r *= k
    fl = flute or stroke
    sw = max(.35, r * .014)
    g = []
    for (y0, y1, a, b) in (STEP1, STEP2, SHAFT, ECHINUS, ABACUS):
        pts = [(-a / 2 * r, y0 * r), (a / 2 * r, y0 * r), (b / 2 * r, y1 * r), (-b / 2 * r, y1 * r)]
        g.append(f'<path d="{path(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>')
    y0, y1 = SHAFT[0] + .07, SHAFT[1] - .06
    for fx in (-.1, 0, .1):
        g.append(f'<path d="M{fx * .95 * r:.2f},{y0 * r:.2f} L{fx * r:.2f},{y1 * r:.2f}" stroke="{fl}" '
                 f'stroke-width="{.04 * r:.2f}" stroke-linecap="round" fill="none"/>')
    return "".join(g)


# ───────────────────────── V2 팔각 면(조금 위에서 본 팔각 기둥) ─────────────────────────
OCT_A = math.tan(math.radians(22.5)) / 2       # 앞면 반폭 / 폭(마주 보는 면 사이) = 0.2071
DEPTH = .10                                    # 내려다보는 정도(윗면 깊이 → 화면 y 비율). 거의 정면
DEPTH_T1 = .22                                 # 1차 눈가림 시험(B2·B3·B4) 때 값: '받침대'처럼 보인다는 검토로 낮춤


def _oct_block(y_top, y_bot, w_top, w_bot, faces, d, sw, top=True):
    """팔각기둥 토막(앞면이 정면): 보이는 옆면 3개(왼쪽·앞·오른쪽) + (top이면) 윗면. y = 토막 축의 위·아래,
    w = 마주 보는 면 사이 폭, d = 내려다보는 정도. 반환 SVG."""
    tf, lf, ff, rf, st = faces

    def ring(y, w):
        a, h = OCT_A * w, w / 2
        # 평면(x, z) 꼭짓점 → 화면 (x, y + z·d). z>0 = 보는 쪽
        return [(a, y + h * d), (h, y + a * d), (h, y - a * d), (a, y - h * d),
                (-a, y - h * d), (-h, y - a * d), (-h, y + a * d), (-a, y + h * d)]
    T, B = ring(y_top, w_top), ring(y_bot, w_bot)
    g = []
    for (i, j, c) in ((6, 7, lf), (7, 0, ff), (0, 1, rf)):
        pts = [T[i], T[j], B[j], B[i]]
        g.append(f'<path d="{path(pts)}" fill="{c}" stroke="{st}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>')
    if top:
        g.append(f'<path d="{path(T)}" fill="{tf}" stroke="{st}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>')
    return "".join(g)


def pillar_v2(r, fill="url(#gGold)", stroke=GOLD_D, k=1.0, d=DEPTH):
    """팔각 기둥(조금 위에서 봄): 받침 2단 + 몸(앞면 1 + 옆면 2) + 나팔꼴 목 + 팔각 머리 판(윗면 보임). 전체 높이 1.3r
    (머리 판 윗면 먼 끝 -0.65r ~ 맨 아래 받침 앞면 아래 끝 +0.65r). 면 밝기: 윗면 > 왼쪽 > 앞 > 오른쪽. 홈 없음."""
    r *= k
    faces = _faces_of(fill)
    sw = max(.3, r * .012)
    top_shift = ABACUS[2] / 2 * d                 # 머리 판 윗면이 위로 보이는 몫
    bot_shift = STEP1[3] / 2 * d                  # 맨 아래 앞면이 아래로 내려오는 몫
    span = (STEP1[1] - ABACUS[0])
    sc = span / (span + top_shift + bot_shift)    # 깊이로 늘어난 몫을 빼서 전체 화면 높이를 1.3r에 맞춤
    off = -.65 + top_shift - ABACUS[0] * sc       # 머리 판 축 위 끝을 화면 -0.65r + top_shift에
    g = []
    for (y0, y1, a, b), tv in ((STEP1, 1), (STEP2, 1), (SHAFT, 0), (ECHINUS, 0), (ABACUS, 1)):
        g.append(_oct_block((y0 * sc + off) * r, (y1 * sc + off) * r, a * r, b * r, faces, d * sc, sw, top=tv))
    return "".join(g)


# ───────────────────────── V3 무궁화 주춧돌(송이가 기둥의 발) ─────────────────────────
PLATE = (.50, .60, .50, .50)          # 얇은 받침 판 1단(그 아래가 송이 = 주춧돌)
SHAFT3 = (-.49, .50, .38, .41)


def pillar_v3(r, fill="url(#gGold)", stroke=GOLD_D, k=1.0, d=DEPTH):
    """V2와 같은 팔각 머리 판·몸 + 얇은 받침 판 1단(아래 끝 0.60r + 앞면 깊이). 받침 단 대신 송이 줄이 주춧돌이 된다
    (한국 건축의 연화 주초처럼 꽃 모양 초석 위에 선 기둥). 송이 없이 쓰면(가슴 핀) V2를 쓴다."""
    r *= k
    faces = _faces_of(fill)
    sw = max(.3, r * .012)
    g = []
    for (y0, y1, a, b), tv in ((PLATE, 1), (SHAFT3, 0), (ECHINUS, 0), (ABACUS, 1)):
        g.append(_oct_block(y0 * r, y1 * r, a * r, b * r, faces, d, sw, top=tv))
    return "".join(g)


KNOT_START = 222                      # knot: 잎 관 아래 끝 각도(지금 214°보다 조금 아래로)
KNOT_GAP = .035                       # knot: 송이 둘레 여백(r 배수, 32mm 장식에서 약 0.4mm) — 줄기·잎과 송이가 뭉치지 않게
PILLARS = {"V0": pillar_v0, "V1": pillar_v1, "V2": pillar_v2, "V3": pillar_v3}
MARK_PILLAR = {"V0": pillar_v0, "V1": pillar_v1, "V2": pillar_v2, "V3": pillar_v2}   # 가슴 핀(송이 없음)


def pillar_bottom(variant, d=None):
    """기둥 아래 끝(r 배수, k=1). V3만 받침 판 앞면 깊이만큼 내려옴."""
    if variant == "V3":
        return PLATE[1] + PLATE[3] / 2 * (DEPTH if d is None else d)
    return .65


def draw_pillar(variant, r, fill, stroke, k=1.0, d=None, mark=False):
    """variant 기둥 그리기. d = 내려다보는 정도(V2·V3만, None이면 DEPTH). mark=True면 송이 없는 자리(핀·자리 기둥)용."""
    fn = (MARK_PILLAR if mark else PILLARS)[variant]
    if fn in (pillar_v2, pillar_v3) and d is not None:
        return fn(r, fill, stroke, k=k, d=d)
    return fn(r, fill, stroke, k=k)


def flower_halo(cx, cy, rf, color, gap):
    """송이 둘레 여백: flower()와 같은 꽃잎을 바탕색으로 gap만큼 두껍게(송이보다 먼저 그림)."""
    petals = []
    for i in range(5):
        deg = -90 + 72 * i
        a = math.radians(deg)
        px, py = cx + rf * .5 * math.cos(a), cy + rf * .5 * math.sin(a)
        petals.append(f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="{rf * .52:.2f}" ry="{rf * .4:.2f}" '
                      f'transform="rotate({deg} {px:.2f} {py:.2f})"/>')
    return (f'<g fill="{color}" stroke="{color}" stroke-width="{max(.3, rf * .09) + 2 * gap:.2f}" '
            f'stroke-linejoin="round">{"".join(petals)}</g>')


# ───────────────────────── 근속 장식(메달): svc3y.ornament 사본 + 기둥 함수·송이 자리 인자 ─────────────────────────
def flower_row(n, r, y, step):
    """송이 n개를 한 줄(가운데 y)로. step = 송이 사이(r 배수)."""
    return [((k - (n - 1) / 2) * step * r, y * r) for k in range(n)]


def ornament2(years, D, variant="V2", arr=None, wreath_start=START, d=None, gap=None):
    """근속 장식: svc3y.ornament(years, D)와 같은 테·바탕·잎 관·송이 + 기둥만 variant로.
    arr: 'gap'(지금: 기둥 아래 띄움, 송이는 호 위) | 'touch'(받침이 송이 줄에 닿음, 송이는 한 줄) | 'knot'(송이를 잎 관 매듭 자리로).
    기본 arr: V0 'gap', V1 'gap', V2 'gap', V3 'touch'. d = 기둥 내려다봄(V2·V3, None이면 DEPTH).
    gap = knot일 때 송이 둘레 여백(r 배수, None이면 KNOT_GAP, 0이면 없음 = 1차 시험 B3·B5)."""
    tn = tier_of(years)
    if not tn:
        return ""
    t, n = tn
    arr = arr or ("touch" if variant == "V3" else "gap")
    fill, st = metal(t)
    field = BLACK if t <= 2 else AMROK
    R = D / 2
    rim = R * (RIM3 if t >= 3 else RIM)
    g = []
    if t == 4:
        ring = R * RING
        g.append(f'<circle r="{R + ring / 2:.2f}" fill="none" stroke="url(#gGold)" stroke-width="{ring:.2f}"/>')
        g.append(f'<circle r="{R + ring:.2f}" fill="none" stroke="{GOLD_D}" stroke-width="{R * .02:.2f}"/>')
    g.append(f'<circle r="{R - rim / 2:.2f}" fill="{field}" stroke="{fill}" stroke-width="{rim:.2f}"/>')
    g.append(f'<circle r="{R:.2f}" fill="none" stroke="{st}" stroke-width="{R * .02:.2f}"/>')
    r = R * (1 - RIM) * RK
    fr = r * FL_R
    bottom = pillar_bottom(variant, d)
    if arr == "gap":                 # 지금 자리: 송이는 잎 관 아래 호(0.9r) 위, 32° 간격
        pk, pdy = .92, -.12
        fl = [(.9 * r * math.cos(math.radians(90 + 32 * (kk - (n - 1) / 2))),
               .9 * r * math.sin(math.radians(90 + 32 * (kk - (n - 1) / 2)))) for kk in range(n)]
    elif arr == "touch":             # 받침(또는 기둥 발)이 송이 줄 윗끝에 닿음. 송이는 한 줄(0.44r 간격)
        fy, pk = .86, .96
        pdy = (fy - FL_R * .80) / 1 - bottom * pk
        fl = flower_row(n, r, fy, .44)
    else:                            # knot: 송이를 잎 관 아래 매듭 자리(0.96r 호, 28° 간격)로, 두 줄기가 송이에서 만남
        pk, pdy = .92, -.14
        fl = [(.96 * r * math.cos(math.radians(90 + 28 * (kk - (n - 1) / 2))),
               .96 * r * math.sin(math.radians(90 + 28 * (kk - (n - 1) / 2)))) for kk in range(n)]
    ws = KNOT_START if arr == "knot" else wreath_start
    g.append(svc_wreath(r, fill, st, leaves=LEAVES, start=ws))
    if arr == "knot":
        for side in (-1, 1):         # 잎 관 줄기 끝(222°)에서 맨 바깥 송이까지 금속 줄기(0.05r: 작은 크기에서도 이어져 보이게)
            a0 = math.radians(ws if side < 0 else 180 - ws)
            a1 = math.radians(270 + side * (14 * (n - 1) + 9))
            sweep = 0 if side < 0 else 1
            g.append(f'<path d="M{r * math.cos(a0):.2f},{-r * math.sin(a0):.2f} A{r:.2f},{r:.2f} 0 0 {sweep} '
                     f'{.96 * r * math.cos(a1):.2f},{-.96 * r * math.sin(a1):.2f}" fill="none" stroke="{fill}" '
                     f'stroke-width="{r * .05:.2f}" stroke-linecap="round"/>')
    g.append(f'<g transform="translate(0,{pdy * r:.2f})">{draw_pillar(variant, r, fill, st, k=pk, d=d)}</g>')
    gp = (KNOT_GAP if gap is None else gap) if arr == "knot" else 0
    if gp > 0:                       # 송이 둘레 좁은 여백(바탕색): 줄기·잎 끝이 송이 앞에서 끊겨 꽃잎 윤곽이 또렷함
        for fx, fy_ in fl:
            g.append(flower_halo(fx, fy_, fr, field, gp * r))
    for fx, fy_ in fl:
        g.append(flower(fx, fy_, fr))
    return "".join(g)


def mark2(r, variant="V2", fill="url(#gGold)", stroke=GOLD_D, d=None):
    """2B 마크(가슴 핀): 위가 열린 무궁화 잎 관(laurel_number, 좌우 각 4잎) + 가운데 기둥(variant). (0,0) 기준, 지름 약 2.31r."""
    return laurel_number("", r=r, fill=fill, stroke=stroke, leaves=4) + draw_pillar(variant, r, fill, stroke, d=d, mark=True)


def seat2(h, variant="V2", fill=GOLD_P, stroke=GOLD_D, d=None):
    """1~2년차 장식 자리(띠 가운데 작은 기둥 자수): svc3y.seat와 같은 크기(r = 0.46h)."""
    return draw_pillar(variant, h * .46, fill, stroke, d=d, mark=True)


def band2(x0, x1, yc, h, years=None, variant="V2", cx=None, D=None, vines=True, arr=None, d=None, gap=None):
    """svc3y.band_3s 사본(3S-가 통합형 띠) — 가운데 장식·자리 기둥만 variant로."""
    cx = (x0 + x1) / 2 if cx is None else cx
    D = D or h * ORN_MM / BAND_MM
    gl = h * EDGE_MM / BAND_MM
    g = [f'<rect x="{x0:.2f}" y="{yc - h / 2:.2f}" width="{x1 - x0:.2f}" height="{h:.2f}" fill="{AMROK}"/>',
         f'<rect x="{x0:.2f}" y="{yc - h / 2:.2f}" width="{x1 - x0:.2f}" height="{gl:.2f}" fill="{GOLD_P}"/>',
         f'<rect x="{x0:.2f}" y="{yc + h / 2 - gl:.2f}" width="{x1 - x0:.2f}" height="{gl:.2f}" fill="{GOLD_P}"/>']
    if vines:
        vg = D / 2 + h * .06
        g.append(vine(cx - vg, x0, yc, h))
        g.append(vine(cx + vg, x1, yc, h))
    if tier_of(years):
        g.append(f'<g transform="translate({cx:.2f},{yc:.2f})">{ornament2(years, D, variant, arr, d=d, gap=gap)}</g>')
    else:
        g.append(f'<g transform="translate({cx:.2f},{yc:.2f})">{seat2(h, variant, d=d)}</g>')
    return "".join(g)


def defs2():
    return gold_grad() + silver_grad()


# ───────────────────────── 눈가림 판독 시험 판(글자 없음) ─────────────────────────
# 크기: 사람 눈 1px ≈ 1.5분(약 40px/1°, 시력 0.7 안팎·흘끗 보기)로 잡았다. 20mm 핀: 1m 1.15° → 46px, 2m 0.57° → 23px.
# 32mm 장식: 1m 1.83° → 73px, 2m 0.92° → 37px. 소매 띠(28mm): 2m 0.80° → 32px. 보고서 크기 = 1E_women_us(1200폭)의 소매 장식 약 15px.
BLIND_PX = {"pin1m": 46, "pin2m": 23, "orn1m": 73, "orn2m": 37, "band2m": 32, "band_rep": 13}


def blind_sheet(variant, arr=None, d=None, gap=None):
    """768×768, 흑녹 바탕, 글자 없음. 1줄 가슴 핀(1m·2m) / 2줄 송이 1 장식 3·12·21년(1m) / 3줄 같은 것(2m) /
    4줄 송이 3 장식 9·18년(1m 둘 · 2m 둘) / 5줄 소매 띠(12년): 보고서 크기(작게) · 2m(조금 크게)."""
    B = BLIND_PX
    g = [f'<rect width="768" height="768" fill="{DEEP}"/>']
    for x, s_ in ((300, B["pin1m"]), (468, B["pin2m"])):
        g.append(f'<g transform="translate({x},78)">{mark2(s_ / WP_SPAN, variant, d=d)}</g>')
    for i, yv in enumerate((3, 12, 21)):
        g.append(f'<g transform="translate({214 + i * 170},210)">{ornament2(yv, B["orn1m"], variant, arr, d=d, gap=gap)}</g>')
        g.append(f'<g transform="translate({214 + i * 170},330)">{ornament2(yv, B["orn2m"], variant, arr, d=d, gap=gap)}</g>')
    for x, yv, s_ in ((170, 9, B["orn1m"]), (300, 18, B["orn1m"]), (478, 9, B["orn2m"]), (568, 18, B["orn2m"])):
        g.append(f'<g transform="translate({x},460)">{ornament2(yv, s_, variant, arr, d=d, gap=gap)}</g>')
    h = B["band_rep"]
    g.append(f'<g>{band2(358, 410, 588, h, 12, variant, D=h * 15 / 13, arr=arr, d=d, gap=gap)}</g>')
    h = B["band2m"]
    g.append(f'<g>{band2(320, 448, 680, h, 12, variant, arr=arr, d=d, gap=gap)}</g>')
    return svg(768, 768, "".join(g), defs2())


# ───────────────────────── 그림 2B_pillar_refine ─────────────────────────
# 줄 = 변형(지금 + 다듬은 안 2), 열 = 쓰는 곳: 큰 마크(잎 관 + 기둥) · 근속 장식 3년(송이 1) · 18년(송이 3) · 작은 크기
# (가슴 핀 1m 46px · 3년 장식 2m 37px · 소매 띠 보고서 크기 = 1E_women_us와 같은 띠 13px·장식 15px). 추천 줄은 암록 테 + '추천'.
# 다듬은 두 안은 모두 송이를 잎 관 매듭 자리로 옮김(눈가림 시험에서 '!'를 없앤 유일한 배치). V3(송이 받침)는 시험에서
# '!'가 남아(5줄 중 3줄) 그림에서 뺐다(BLIND_SETS B4로 다시 그릴 수 있음). V2는 DEPTH 0.10(거의 정면), 송이 둘레 여백 KNOT_GAP.
# V1 이름은 쉬운 말 '평면 기둥'(제미나이 검토: '주두·주초'는 낯선 건축 용어).
FIG_ROWS = [("V0", "gap", "지금", "참고"),
            ("V1", "knot", "평면 기둥", "홈 3줄"),
            ("V2", "knot", "팔각 면", "면 3개")]
FIG_REC = "V2"
PANEL_BG = "#F1F4F1"                   # 추천 줄 바탕(cat2 FAMILY_BG와 같은 옅은 회녹색)


def fig_2B_pillar_refine(rows=None, rec=None):
    rows = rows or FIG_ROWS
    rec = rec or FIG_REC
    defs = defs2()
    g = []
    TX0, TW, TG, TH = 236, 222, 16, 186          # 첫 칸 x, 칸 폭, 칸 사이, 칸 높이
    Y0, PITCH = 80, 210
    cols = [TX0 + i * (TW + TG) for i in range(4)]
    heads = ["큰 마크", "3년 · 송이 1", "18년 · 송이 3", "작은 크기"]
    for x, h in zip(cols, heads):
        g.append(text(x + TW / 2, 56, h, 28, 800, INK, "middle"))
    for i, (v, arr, name, sub) in enumerate(rows):
        y = Y0 + i * PITCH
        cy = y + TH / 2
        if v == rec:
            g.append(f'<rect x="12" y="{y - 8}" width="1176" height="{TH + 16}" rx="18" fill="{PANEL_BG}" '
                     f'stroke="{AMROK}" stroke-width="3.5"/>')
        g.append(text(32, cy - 8, name, 30, 800, AMROK if v == rec else INK, "start"))
        if v == rec:
            g.append(f'<rect x="32" y="{cy + 10}" width="80" height="40" rx="20" fill="{AMROK}"/>')
            g.append(text(72, cy + 39, "추천", 26, 800, "#FFFFFF", "middle"))
        else:
            g.append(text(32, cy + 34, sub, 26, 700, MUTED, "start"))
        # ① 큰 마크(검은 칸, 2B 그림과 같은 바탕)
        x = cols[0]
        g.append(f'<rect x="{x}" y="{y}" width="{TW}" height="{TH}" rx="14" fill="{BLACK}"/>')
        g.append(f'<g transform="translate({x + TW / 2},{cy + 2})">{mark2((TH - 24) / WP_SPAN, v)}</g>')
        # ② 3년 · ③ 18년(흑녹 칸 = 지금 재킷 색)
        for j, yv in ((1, 3), (2, 18)):
            x = cols[j]
            g.append(f'<rect x="{x}" y="{y}" width="{TW}" height="{TH}" rx="14" fill="{DEEP}"/>')
            g.append(f'<g transform="translate({x + TW / 2},{cy})">{ornament2(yv, TH - 22, v, arr)}</g>')
        # ④ 작은 크기: 핀 1m(46) · 3년 장식 2m(37) · 소매 띠 보고서 크기(띠 13 · 장식 15)
        x = cols[3]
        g.append(f'<rect x="{x}" y="{y}" width="{TW}" height="{TH}" rx="14" fill="{DEEP}"/>')
        g.append(f'<g transform="translate({x + 44},{cy})">{mark2(BLIND_PX["pin1m"] / WP_SPAN, v)}</g>')
        g.append(f'<g transform="translate({x + 109},{cy})">{ornament2(3, BLIND_PX["orn2m"], v, arr)}</g>')
        g.append(band2(x + 146, x + 208, cy, 13, 12, v, D=15, arr=arr))
    g.append(text(600, 734, "작은 크기: 가슴 핀 1m · 3년 장식 2m · 소매 띠(보고서 크기)", 26, 700, MUTED, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)

# 눈가림 시험 판: (기둥, 송이 자리, 내려다봄 d, 송이 여백 gap). B0~B5 = 1차(DEPTH 0.22, 여백 없음), B6 = 고친 뒤 최종안.
BLIND_SETS = {"B0": ("V0", "gap", None, 0), "B1": ("V1", "gap", None, 0), "B2": ("V2", "gap", DEPTH_T1, 0),
              "B3": ("V2", "knot", DEPTH_T1, 0), "B4": ("V3", "touch", DEPTH_T1, 0), "B5": ("V1", "knot", None, 0),
              "B6": ("V2", "knot", None, None)}
FIGS = {"2B_pillar_refine": fig_2B_pillar_refine}

if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--blind"]:
        out = args[1]
        os.makedirs(out, exist_ok=True)
        for name in args[2:] or list(BLIND_SETS):
            v, a, dd, gp = BLIND_SETS[name]
            with open(os.path.join(out, f"blind_{name}.svg"), "w", encoding="utf-8") as f:
                f.write(blind_sheet(v, a, d=dd, gap=gp))
            print("saved", name)
        sys.exit(0)
    os.makedirs(OUT_DIR, exist_ok=True)
    for key in args or list(FIGS):
        p = os.path.join(OUT_DIR, key + ".svg")
        with open(p, "w", encoding="utf-8") as f:
            f.write(FIGS[key]())
        print("saved", os.path.normpath(p))
