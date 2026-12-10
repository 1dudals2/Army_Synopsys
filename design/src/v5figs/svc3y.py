"""③ 3S 소매 근속 수장 · 3년 근속 장식 — 토론용 옵션 보고서 벡터 도식과 다른 그림이 쓰는 부품.

  python3 design/src/v5figs/svc3y.py [key ...]   → design/v5/<key>.svg   (key: 3S_variants 3S_ladder 3S_sleeve_view 3S_history)

캔버스 1200×750, 흰 바탕, 그림 안 제목 없음, 글자 26px 이상. 화면 왼쪽 = 착용자 오른쪽.
공용 부품(gen_options_v5, cat1, cat2, cat3new, svcnew)은 고치지 않고 가져다 쓰기만 한다.

API — 다른 그림에서 가져다 쓰는 함수(모두 SVG 문자열, 장식·휘장은 (0,0) 가운데):
  defs_3y()                  gGold(금 그라데이션) + gSilver(은 그라데이션). 그림 defs에 한 번 넣는다.
  STEPS                      (3, 6, …, 30) — 10단계. 30년에 10번 바꾼다.
  tier_of(years)             → (단계 1~4, 송이 1~3), 3년 미만은 None.
                             1 = 3·6·9년 은색 | 2 = 12·15·18년 금색 | 3 = 21·24·27년 금색 + 암록 바탕 | 4 = 30년 + 바깥 테
  TIER_NAME[단계]            그림 라벨용 이름.
  ornament(years, D)         근속 장식(3년마다 바꿔 다는 둥근 메달). D = 지름(px). 30년은 바깥 테까지 약 D×1.14.
                             테(은/금, 21년부터 조금 굵게) · 바탕(흑색/암록) · 무궁화 잎 관 · 가운데 팔각 기둥(2B, cat2.pillar)
                             · 아래 금 송이 1·2·3(은색 단계도 송이는 금: 은색 무궁화 1~3개는 영관 계급장과 같은 체계라 피함).
  chest_badge_3y(years, D)   3E 3년판 가슴 근속 휘장 = 같은 메달(같은 물건, 자리만 다름). 지름 32mm(30년 약 36mm) [제안값].
  band_3s(x0, x1, yc, h, years=None, cx=None, D=None, vines=True, seat_mark=True)
                             3S-가 통합형(추천) 띠: 암록 + 위아래 금 테 2mm + 무궁화 잎 줄기 자수 + 가운데 근속 장식.
                             years가 3 미만이면 장식 대신 작은 기둥 자수(장식 자리)만. h = 띠 폭(28mm에 해당하는 px).
  band_split(...)            3S-나 분리형: 지금 금 수장(무궁화 1줄) 그대로 + 띠 위 8mm에 근속 장식.
  band_tier(...)             3S-다 띠 교체형: 띠 전체가 단계 색(바탕·테·잎)을 갖고 가운데 잎 관 + 기둥 + 송이를 자수.
  jacket_cuff_3s(uid, years) 재킷 정면도(gen_options_v5.jacket_front 좌표) 양 소매 덧그림 → (defs, svg).
                             jacket_front(cuff='none')와 함께 쓴다. 장식은 띠 가운데(정면도에서 보이는 소매 앞면 가운데).
치수 [제안값]: 띠 폭 28mm(지금 수장과 같음), 금 테 2mm, 장식 32mm(30년 약 36mm), 송이 약 5mm, 소매 끝에서 7cm.
제미나이 검토(2026-12) 뒤 고침: 장식 30→32mm(띠보다 확실히 크게), 송이 4→5mm, 금 테 3→2mm(멀리서 '금 줄 2개'로
읽힐 위험을 줄임), 잎 줄기 조금 풍성하게, 21년부터 테 1.1→1.9mm(흑색 바탕 2단계와 암록 바탕 3단계를 멀리서도 가르게).
"""
import os, sys  # noqa: E401
import math

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from gen_options_v5 import *  # noqa: E402,F401,F403
from gen_options_v5 import _sleeve_quad  # noqa: E402  (밑줄 이름은 * 로 들어오지 않음)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cat2 import pillar  # noqa: E402  (2B 팔각 기둥, 읽기만)
from svcnew import wreath as svc_wreath, flower, silver_grad, SILVER, SILVER_D  # noqa: E402  (읽기만)
from cat3new import jacket_view, note  # noqa: E402  (읽기만)
from cat1 import women_ribbon_tie  # noqa: E402  (읽기만: 여군 리본형 넥타이)

W, H = 1200, 750
BLACK = COLORS["black"][1]          # 흑색 #15171A
DEEP = COLORS["deepgreen"][1]       # 지금 정복 흑녹 #1E2823(그림 값)
AMROK = "#2A5034"                   # 육군 공식 상징색 암록(RGB 42/80/52)
GOLD_P = "#C9A13E"                  # 무광 금(자수 테·잎 줄기: 그라데이션 없음)
ARROW = "#9AA09B"                   # 지금 → 제안 화살표(cat3new와 같은 회색)
BRK = "#B9BFB9"                     # 묶음 선
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "v5")

STEPS = tuple(range(3, 31, 3))
TIER_NAME = {1: "은색", 2: "금색", 3: "금색 + 암록 바탕", 4: "완성 · 바깥 테"}

# 치수(mm, 제안값)와 메달 비율
BAND_MM, EDGE_MM, ORN_MM, GAP_MM = 28, 2, 32, 8
RIM, RIM3, RK, PK, PDY = .07, .12, .76, .92, -.12   # 테 굵기/R(1·2단계, 3·4단계), 잎 관 반지름/(R-테), 기둥 배율, 기둥 옮김/r
LEAVES, START = 5, 214                           # 잎 관: 한쪽 5장, 아래쪽을 214°까지만(송이 자리)
FL_ARC, FL_R, FL_STEP = .90, .24, 32             # 송이: 잎 관 아래 호(0.9r) 위, 반지름 0.24r(32mm 장식에서 지름 약 5mm), 32° 간격
RING = .14                                       # 30년 바깥 테 굵기/R → 바깥 지름 약 D×1.14(32mm → 약 36mm)
VINE_L, VINE_W, VINE_STEP, VINE_ANG, VINE_STEM = .27, .105, .56, 40, .03   # 잎 줄기(띠 폭 h에 대한 비율)


def defs_3y():
    return gold_grad() + silver_grad()


def tier_of(years):
    """3년 단위 근속 → (단계, 송이). 3·6·9 → (1,1~3), 12·15·18 → (2,1~3), 21·24·27 → (3,1~3), 30 이상 → (4,3)."""
    if years is None or years < 3:
        return None
    s = min(int(years), 30) // 3
    if s >= 10:
        return (4, 3)
    return ((s - 1) // 3 + 1, (s - 1) % 3 + 1)


def metal(t):
    """단계별 금속 색(그라데이션 채움, 외곽선)."""
    return ("url(#gSilver)", SILVER_D) if t == 1 else ("url(#gGold)", GOLD_D)


# ───────────────────────── 근속 장식(메달) ─────────────────────────
def ornament(years, D):
    """근속 장식: 둥근 메달(가운데 0,0, 지름 D). 바탕을 꽉 채워 띠의 금 테가 메달 뒤로 숨게 한다.
    1·2단계 바탕은 흑색: 암록 띠 위에서 3단계('암록 바탕')로 바뀌는 것이 보이게 하려고 둔다.
    3·4단계는 테를 조금 굵게(RIM3): 암록 바탕은 멀리서 흑색과 잘 갈리지 않아 금 면적으로 한 번 더 가른다.
    안쪽(잎 관·기둥·송이) 크기는 모든 단계가 같다."""
    tn = tier_of(years)
    if not tn:
        return ""
    t, n = tn
    fill, st = metal(t)
    field = BLACK if t <= 2 else AMROK
    R = D / 2
    rim = R * (RIM3 if t >= 3 else RIM)
    g = []
    if t == 4:                                   # 30년: 바깥 금 테('완성')
        ring = R * RING
        g.append(f'<circle r="{R + ring / 2:.2f}" fill="none" stroke="url(#gGold)" stroke-width="{ring:.2f}"/>')
        g.append(f'<circle r="{R + ring:.2f}" fill="none" stroke="{GOLD_D}" stroke-width="{R * .02:.2f}"/>')
    g.append(f'<circle r="{R - rim / 2:.2f}" fill="{field}" stroke="{fill}" stroke-width="{rim:.2f}"/>')
    g.append(f'<circle r="{R:.2f}" fill="none" stroke="{st}" stroke-width="{R * .02:.2f}"/>')
    r = R * (1 - RIM) * RK
    g.append(svc_wreath(r, fill, st, leaves=LEAVES, start=START))
    g.append(f'<g transform="translate(0,{PDY * r:.2f})">{pillar(r, fill, st, k=PK)}</g>')
    for k in range(n):
        a = math.radians(90 + FL_STEP * (k - (n - 1) / 2))
        g.append(flower(FL_ARC * r * math.cos(a), FL_ARC * r * math.sin(a), r * FL_R))
    return "".join(g)


def chest_badge_3y(years, D):
    """3E 3년판 가슴 근속 휘장(가운데 0,0, 지름 D): 소매 근속 장식과 같은 메달 — 같은 물건을 가슴에 단다.
    잎 관 + 팔각 기둥 + 색 4단계 + 송이 1·2·3, 30년은 바깥 테. 지름 32mm(30년 약 36mm) [제안값]."""
    return ornament(years, D)


# ───────────────────────── 띠(수장) 세 가지 ─────────────────────────
def vine(xa, xb, yc, h, fill=GOLD_P, stroke=GOLD_D):
    """잎 줄기 자수: xa(장식 쪽)에서 xb(띠 끝) 쪽으로 뻗는 가는 줄기 + 바깥을 향한 무궁화 잎 짝."""
    d = 1 if xb > xa else -1
    g = [f'<path d="M{xa:.2f},{yc:.2f} L{xb:.2f},{yc:.2f}" stroke="{fill}" stroke-width="{h * VINE_STEM:.2f}" fill="none"/>']
    L, Wd = h * VINE_L, h * VINE_W
    x = xa + d * h * .16
    while (xb - x) * d > h * .1:
        for s in (-1, 1):
            ang = (0 if d > 0 else 180) + s * d * (-VINE_ANG)
            g.append(f'<g transform="translate({x:.2f},{yc:.2f}) rotate({ang:.1f})"><path d="{mugung_leaf(L, Wd, 3)}" '
                     f'fill="{fill}" stroke="{stroke}" stroke-width="{max(.25, h * .012):.2f}"/></g>')
        x += d * h * VINE_STEP
    return "".join(g)


def seat(h, fill=GOLD_P, stroke=GOLD_D):
    """1~2년차 장식 자리: 띠 가운데 작은 팔각 기둥 자수(가운데 0,0). 3년차부터 근속 장식이 이 자리를 덮는다."""
    return pillar(h * .46, fill, stroke)


def band_3s(x0, x1, yc, h, years=None, cx=None, D=None, vines=True, seat_mark=True):
    """3S-가 통합형(추천): 암록 띠 + 위아래 금 테 + 잎 줄기 + 가운데 근속 장식. 띠는 한 번 달고 장식만 바꾼다."""
    cx = (x0 + x1) / 2 if cx is None else cx
    D = D or h * ORN_MM / BAND_MM
    gl = h * EDGE_MM / BAND_MM
    g = [f'<rect x="{x0:.2f}" y="{yc - h / 2:.2f}" width="{x1 - x0:.2f}" height="{h:.2f}" fill="{AMROK}"/>',
         f'<rect x="{x0:.2f}" y="{yc - h / 2:.2f}" width="{x1 - x0:.2f}" height="{gl:.2f}" fill="{GOLD_P}"/>',
         f'<rect x="{x0:.2f}" y="{yc + h / 2 - gl:.2f}" width="{x1 - x0:.2f}" height="{gl:.2f}" fill="{GOLD_P}"/>']
    if vines:
        gap = D / 2 + h * .06
        g.append(vine(cx - gap, x0, yc, h))
        g.append(vine(cx + gap, x1, yc, h))
    if tier_of(years):
        g.append(f'<g transform="translate({cx:.2f},{yc:.2f})">{ornament(years, D)}</g>')
    elif seat_mark:
        g.append(f'<g transform="translate({cx:.2f},{yc:.2f})">{seat(h)}</g>')
    return "".join(g)


def band_split(x0, x1, yc, h, years=None, cx=None, D=None):
    """3S-나 분리형: 지금 금 수장(무궁화잎과 꽃 1줄, 위관과 같음) + 띠 위 8mm에 근속 장식(옷감에 바로)."""
    cx = (x0 + x1) / 2 if cx is None else cx
    D = D or h * ORN_MM / BAND_MM
    g = [band_mugung(x0, x1, yc, h, "url(#gGold)", GOLD_D, max(.35, h * .011))]
    if tier_of(years):
        oy = yc - h / 2 - h * GAP_MM / BAND_MM - D / 2
        g.append(f'<g transform="translate({cx:.2f},{oy:.2f})">{ornament(years, D)}</g>')
    return "".join(g)


def band_tier(x0, x1, yc, h, years=None, cx=None, D=None):
    """3S-다 띠 교체형: 띠 전체가 단계를 나타낸다(1 흑색+은, 2 흑색+금, 3 암록+금, 4 암록+굵은 금 테).
    가운데에 잎 관 + 기둥 + 송이를 자수로 넣고, 3년마다 띠를 통째로 새로 단다."""
    tn = tier_of(years)
    if not tn:
        return ""
    t, n = tn
    cx = (x0 + x1) / 2 if cx is None else cx
    flat, flat_d = (SILVER, SILVER_D) if t == 1 else (GOLD_P, GOLD_D)
    ground = BLACK if t <= 2 else AMROK
    gl = h * (5.5 if t == 4 else EDGE_MM) / BAND_MM
    g = [f'<rect x="{x0:.2f}" y="{yc - h / 2:.2f}" width="{x1 - x0:.2f}" height="{h:.2f}" fill="{ground}"/>',
         f'<rect x="{x0:.2f}" y="{yc - h / 2:.2f}" width="{x1 - x0:.2f}" height="{gl:.2f}" fill="{flat}"/>',
         f'<rect x="{x0:.2f}" y="{yc + h / 2 - gl:.2f}" width="{x1 - x0:.2f}" height="{gl:.2f}" fill="{flat}"/>']
    r = (h - 2 * gl) * .40                       # 잎 관(위 -1.18r ~ 송이 아래 1.14r)이 테 사이에 들어가는 크기
    gap = r * 1.32
    g.append(vine(cx - gap, x0, yc, h, flat, flat_d))
    g.append(vine(cx + gap, x1, yc, h, flat, flat_d))
    e = [svc_wreath(r, flat, flat_d, leaves=LEAVES, start=START),
         f'<g transform="translate(0,{PDY * r:.2f})">{pillar(r, flat, flat_d, k=PK)}</g>']
    for k in range(n):
        a = math.radians(90 + FL_STEP * (k - (n - 1) / 2))
        e.append(flower(FL_ARC * r * math.cos(a), FL_ARC * r * math.sin(a), r * FL_R, GOLD_P, GOLD_D))
    g.append(f'<g transform="translate({cx:.2f},{yc + r * .02:.2f})">{"".join(e)}</g>')
    return "".join(g)


# ───────────────────────── 재킷 정면도 덧그림 ─────────────────────────
def jacket_cuff_3s(uid, years=15):
    """재킷 정면도(jacket_front 좌표) 양 소매에 3S-가 근속 수장을 덧그린다. 반환 (defs, svg).
    jacket_front()의 수장 구간(소매 끝에서 t 0.112~0.158 = 약 7cm, 폭 약 2.8cm)과 같은 자리."""
    t0, t1 = 0.112, 0.158
    d, g = "", []
    for side in (-1, 1):
        q = _sleeve_quad(t0, t1)
        q = q if side < 0 else mirror(q)
        cid = f"{uid}C3y{'L' if side < 0 else 'R'}"
        d += f'<clipPath id="{cid}"><path d="{path(q)}"/></clipPath>'
        (ax, ay), (bx, by), (cx_, cy_), (dx, dy) = q
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        if math.cos(math.radians(ang)) < 0:      # 오른쪽 소매(거울)는 방향이 뒤집혀 장식이 거꾸로 서지 않게
            ang -= 180
        midx, midy = (ax + bx + cx_ + dx) / 4, (ay + by + cy_ + dy) / 4
        wlen = math.hypot(bx - ax, by - ay) + 20
        hh = math.hypot(dx - ax, dy - ay)
        tr = f'translate({midx:.2f},{midy:.2f}) rotate({ang:.2f})'
        g.append(f'<g clip-path="url(#{cid})"><g transform="{tr}">'
                 f'{band_3s(-wlen / 2, wlen / 2, 0, hh, None, seat_mark=False)}</g></g>')
        g.append(f'<g transform="{tr}">{ornament(years, hh * ORN_MM / BAND_MM) if tier_of(years) else seat(hh)}</g>')
    return d, "".join(g)


# ───────────────────────── 그림 도우미 ─────────────────────────
SL_H = 240                                       # 소매 확대 높이(sleeve_side 단위, 1cm ≈ 16.6). 띠는 아래에서 7cm


def sleeve_close(uid, x, y, k, content, base=DEEP, h=SL_H):
    """sleeve_side() 소매 확대(폭 200 단위)를 (x, y)에 k배로 놓는다. content(yc, bh) → 소매 안(소매 모양으로 자름) SVG."""
    clip, sl, (yc, bh) = sleeve_side(0, 0, base, band="none", uid=uid, h=h)
    body = (f'<g transform="translate({x:.1f},{y:.1f}) scale({k})">{sl}'
            f'<g clip-path="url(#{uid}C)">{content(yc, bh)}</g></g>')
    return clip, body, (yc, bh)


def tile(uid, x, y, w, h, inner, rx=10, fill=DEEP):
    """옷감 색 둥근 칸 + 칸 모양으로 자른 내용."""
    clip = f'<clipPath id="{uid}"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}"/></clipPath>'
    body = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"/>'
            f'<g clip-path="url(#{uid})">{inner}</g>')
    return clip, body


def arrow(x0, x1, y, c=ARROW, sw=7, head=16):
    return (f'<path d="M{x0:.1f},{y:.1f} L{x1 - head:.1f},{y:.1f}" stroke="{c}" stroke-width="{sw}" fill="none"/>'
            f'<path d="M{x1:.1f},{y:.1f} L{x1 - head * 1.3:.1f},{y - head * .8:.1f} L{x1 - head * 1.3:.1f},{y + head * .8:.1f} Z" fill="{c}"/>')


def pointer(x0, y0, x1, y1):
    """설명선: (x0,y0) 가리키는 곳(점) → (x1,y1). 어두운 옷감 위에서도 보이게 흰 테(base1과 같은 모양)."""
    return (f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="#FFFFFF" stroke-width="5.5" fill="none" stroke-linecap="round"/>'
            f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="{MUTED}" stroke-width="2.2" fill="none"/>'
            f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="6" fill="{GOLD_D}" stroke="#FFFFFF" stroke-width="2.2"/>')


# ───────────────────────── 그림 1: 세 가지 변형 ─────────────────────────
def fig_3S_variants():
    defs = defs_3y()
    g = []
    K, Y_SL = 1.45, 112
    CXS = (200, 600, 1000)
    cols = [("가 · 통합형 (추천)", "고정 띠 + 장식만 바꿈", band_3s),
            ("나 · 분리형", "지금 금 수장 + 위에 장식", band_split),
            ("다 · 띠 교체형", "3년마다 띠를 통째로", band_tier)]
    g.append(f'<rect x="14" y="10" width="372" height="648" rx="18" fill="none" stroke="{AMROK}" stroke-width="2.5"/>')
    TW, TH, TG, MB = 80, 92, 8, 32               # 작은 견본 칸 폭·높이·사이, 견본 띠 폭
    for i, (title, sub, fn) in enumerate(cols):
        cx = CXS[i]
        g.append(text(cx, 50, title, 30, 800, INK, "middle"))
        g.append(text(cx, 88, sub, 26, 700, MUTED, "middle"))
        clip, body, _ = sleeve_close(f"v{i}", cx - 100 * K, Y_SL, K,
                                     lambda yc, bh, fn=fn: fn(-10, 210, yc, bh, 15, cx=100))
        defs += clip
        g.append(body)
        # 3·12·21·30년 작은 견본(멀리서 보이는 색 단계)
        x0 = cx - (4 * TW + 3 * TG) / 2
        ty = 498
        for j, yv in enumerate((3, 12, 21, 30)):
            tx = x0 + j * (TW + TG)
            tcx = tx + TW / 2
            yc = ty + TH - 8 - MB / 2 if fn is band_split else ty + TH / 2
            c, b = tile(f"v{i}t{j}", tx, ty, TW, TH, fn(tx - 2, tx + TW + 2, yc, MB, yv, cx=tcx), rx=8)
            defs += c
            g.append(b)
        g.append(text(cx, ty + TH + 40, "3 · 12 · 21 · 30년", 26, 700, MUTED, "middle"))
    g.append(text(600, 714, "모두 양 소매 · 소매 끝에서 7cm · 남녀 같은 자리", 26, 700, INK, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 그림 2: 추천안 10단계 ─────────────────────────
def fig_3S_ladder():
    defs = defs_3y()
    g = []
    TW, TH, GAP, GGAP, BH = 168, 170, 12, 56, 78
    x_start = (W - (6 * TW + 4 * GAP + GGAP)) / 2
    rows = [(56, [(1, (3, 6, 9)), (2, (12, 15, 18))]),
            (384, [(3, (21, 24, 27)), (4, (30,))])]
    for hy, groups in rows:
        x = x_start
        ty = hy + 26
        for t, yrs in groups:
            gw = len(yrs) * TW + (len(yrs) - 1) * GAP
            g.append(text(x + gw / 2, hy, TIER_NAME[t], 28, 800, INK, "middle"))
            for k, yv in enumerate(yrs):
                tx = x + k * (TW + GAP)
                c, b = tile(f"L{yv}", tx, ty, TW, TH, band_3s(tx - 2, tx + TW + 2, ty + TH / 2, BH, yv, cx=tx + TW / 2))
                defs += c
                g.append(b)
                g.append(text(tx + TW / 2, ty + TH + 42, f"{yv}년", 28, 800, INK, "middle"))
            x += gw + GGAP
    # 1~2년차: 띠만(장식 자리) — 30년 칸과 떨어뜨려 맨 오른쪽 칸 줄에
    g2 = x_start + 3 * (TW + GAP) - GAP + GGAP           # 둘째 묶음(12년·30년 칸) 왼쪽 끝
    tx = g2 + 2 * (TW + GAP)                              # 18년 칸 아래
    ty = 384 + 26
    c, b = tile("L0", tx, ty, TW, TH, band_3s(tx - 2, tx + TW + 2, ty + TH / 2, BH, None, cx=tx + TW / 2))
    defs += c
    g.append(b)
    g.append(text(tx + TW / 2, ty + TH + 42, "1~2년 · 띠만", 28, 800, MUTED, "middle"))
    sx = (g2 + TW + tx) / 2                               # 30년 칸과 1~2년 칸 사이
    g.append(f'<path d="M{sx:.1f},{ty - 6:.1f} L{sx:.1f},{ty + TH + 50:.1f}" stroke="{BRK}" stroke-width="2" stroke-dasharray="6 6"/>')
    g.append(note(W / 2, 712, "멀리서는 색 4단계 · 가까이서는 송이 1·2·3"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 그림 3: 남군·여군·장교 소매 ─────────────────────────
def fig_3S_sleeve_view():
    defs = defs_3y()
    g = []
    S, WIN, TOP = 0.66, (226, 86, 774, 690), 80
    CX = (200, 600, 1000)
    rank_o = officer_board_content("dia", 3, .55)       # 위관(대위) 은색 다이아몬드 3개
    rank_n = rank_mark(3, False, .18)                    # 부사관 계급장(예: 상사)
    yb = TOP + (583 - WIN[1]) * S                        # 수장 띠 높이(재킷 y≈583)의 화면 y
    g.append(f'<path d="M8,{yb:.1f} L1192,{yb:.1f}" stroke="{BRK}" stroke-width="2" stroke-dasharray="8 7"/>')
    heads = ("장교 · 위관 (지금)", "부사관 · 남군", "부사관 · 여군")
    for i in range(3):
        uid = f"sv{i}"
        at = (CX[i] - (500 - WIN[0]) * S, TOP)
        if i == 0:
            d, b, J = jacket_view(uid, WIN, S, at, base=DEEP, cuff="mugung", strap_left=rank_o, strap_right=rank_o)
        else:
            cd, cg = jacket_cuff_3s(uid, 15)
            kw = dict(base=DEEP, cuff="none", strap_left=rank_n, strap_right=rank_n)
            over = cg
            if i == 2:
                kw.update(chest="none", lower="slant", seams=True)
                over = women_ribbon_tie() + cg
            d, b, J = jacket_view(uid, WIN, S, at, overlay=over, **kw)
            d += cd
        defs += d
        g.append(b)
        g.append(text(CX[i], 50, heads[i], 30, 800, INK, "middle"))
        # 화면 왼쪽 소매(착용자 오른쪽) 띠 바깥쪽 점 → 아래 확대 칸. 점은 바깥 선에서 0.15(지난 판 0.25는 점의 흰 테가
        # 근속 장식 왼쪽 끝에 닿았음, 3라운드 검토). 1_officer_vs_nco 설명선 점과 같은 자리.
        a_, b_, c_, d_ = _sleeve_quad(0.112, 0.158)
        px = (a_[0] + d_[0]) / 2 * .85 + (b_[0] + c_[0]) / 2 * .15
        py = (a_[1] + d_[1]) / 2 * .85 + (b_[1] + c_[1]) / 2 * .15
        sx, sy = J(px, py)
        iy, ih, iw = 528, 84, 300
        g.append(pointer(sx, sy, sx, iy))
        ix = CX[i] - iw / 2
        if i == 0:
            inner = band_mugung(ix - 4, ix + iw + 4, iy + ih / 2, 54, "url(#gGold)", GOLD_D, .5)
            lab = "금 수장 1줄"
        else:
            inner = band_3s(ix - 4, ix + iw + 4, iy + ih / 2, 54, 15, cx=CX[i])
            lab = "근속 수장 (15년 예)"
        c, bb = tile(f"svi{i}", ix, iy, iw, ih, inner, rx=12)
        defs += c
        g.append(bb)
        g.append(text(CX[i], iy + ih + 40, lab, 28, 800, INK, "middle"))
    # 남녀 같은 자리 묶음
    y0 = 682
    g.append(f'<path d="M{CX[1] - 150},{y0 - 12} L{CX[1] - 150},{y0} L{CX[2] + 150},{y0} L{CX[2] + 150},{y0 - 12}" '
             f'fill="none" stroke="{BRK}" stroke-width="2.5"/>')
    g.append(text(800, y0 + 40, "남녀 같은 자리 · 같은 크기 (소매 끝에서 7cm)", 26, 700, INK, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 그림 4: 정근장 → 지금 → 제안 ─────────────────────────
def old_stripes(cx, yc, n=3, mm=1.66, fill=GOLD_P, stroke=GOLD_D):
    """옛 육군 정근장(모양·색은 짐작): 해군 정근장 틀(60mm 틀, 줄 8mm, 간격 2mm, 여백 5mm)을 빌린 가로 금 줄 n개."""
    wl, lt, gp = 50 * mm, 8 * mm, 2 * mm
    tot = n * lt + (n - 1) * gp
    y = yc - tot / 2
    g = []
    for _ in range(n):
        g.append(f'<rect x="{cx - wl / 2:.2f}" y="{y:.2f}" width="{wl:.2f}" height="{lt:.2f}" fill="{fill}" stroke="{stroke}" stroke-width=".6"/>')
        y += lt + gp
    fw, fh = 60 * mm, tot + 10 * mm
    g.append(f'<rect x="{cx - fw / 2:.2f}" y="{yc - fh / 2:.2f}" width="{fw:.2f}" height="{fh:.2f}" fill="none" '
             f'stroke="#8E968F" stroke-width="1.2" stroke-dasharray="4 3"/>')
    return "".join(g)


def fig_3S_history():
    defs = defs_3y()
    g = []
    K, Y_SL = 1.5, 118
    CXS = (200, 600, 1000)
    heads = [("1983~2017", "정근장 · 3년에 1줄"), ("2017~지금", "수장 · 위관과 같은 1줄"), ("제안", "근속 수장")]
    contents = [lambda yc, bh: old_stripes(100, yc),
                lambda yc, bh: band_mugung(-10, 210, yc, bh, "url(#gGold)", GOLD_D, .5),
                lambda yc, bh: band_3s(-10, 210, yc, bh, 9, cx=100)]
    unders = ["9년 = 가로 줄 3개", "근속 표시 없음", "9년 = 은색 + 송이 3"]
    ybs = []
    for i in range(3):
        cx = CXS[i]
        g.append(text(cx, 50, heads[i][0], 30, 800, INK, "middle"))
        g.append(text(cx, 88, heads[i][1], 26, 700, MUTED, "middle"))
        clip, body, (yc, bh) = sleeve_close(f"h{i}", cx - 100 * K, Y_SL, K, contents[i])
        defs += clip
        g.append(body)
        ybs.append(Y_SL + yc * K)
        g.append(text(cx, Y_SL + (SL_H + 8) * K + 46, unders[i], 28, 800, INK, "middle"))
    for i in range(2):
        g.append(arrow(CXS[i] + 100 * K + 22, CXS[i + 1] - 100 * K - 22, ybs[i]))
    g.append(note(CXS[0], Y_SL + (SL_H + 8) * K + 102, "모양·색·자리는 짐작"))
    g.append(text(600, 690, "해군·해병대는 지금도 정근장(3년에 1줄)", 26, 700, MUTED, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


FIGS = {"3S_variants": fig_3S_variants, "3S_ladder": fig_3S_ladder,
        "3S_sleeve_view": fig_3S_sleeve_view, "3S_history": fig_3S_history}

if __name__ == "__main__":
    keys = sys.argv[1:] or list(FIGS)
    os.makedirs(OUTDIR, exist_ok=True)
    for k in keys:
        with open(os.path.join(OUTDIR, f"{k}.svg"), "w", encoding="utf-8") as f:
            f.write(FIGS[k]())
        print("wrote", k)
