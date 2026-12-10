import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E402,E702,F403
"""② 상징 마크(2A~2D) 옵션 보고서 도식. 캔버스 1200×750, 흰 바탕, 그림 안 제목 없음, 글자 26px 이상.

  python3 design/src/v5figs/cat2.py [key ...]   → design/v5/<key>.svg

options.json '상징 마크'의 검토된 본문·사양대로 다시 그림(2026-12-09):
  2A 검(끝장식 둥근 끝) + 금색 고리(갈매기 없음), 가슴 핀 20mm(오른쪽 뚜껑 가운데 = 2B와 같은 자리, 3라운드 검토에서 옮김).
     주의 상자 '갈매기 3 = 상사 계급장 → 뺌'.
  2B 잎 관(좌우 각 4잎) + 팔각 기둥. 윗줄 셋: 팔각 기둥 큰 판(바깥 핀 20mm) · 가슴 핀 자리(결정한 부사관 정복 1A 재킷,
     오른쪽 뚜껑 가운데) · 행사·증서용 50×55mm. 아래 가족 띠(2B 마크 · ③ 정근장 15년(svc3y.ornament, 가운데 = 같은 기둥)
     · 근속기장 개념도(가운데 횃불)). 가족 띠 글 '③ 정근장'은 4라운드 ③ Q7(정근장 이름 되살림)에 맞췄다(전에는 '③ 근속 장식').
     4라운드(2026-12-10): 기둥 = 다듬은 기둥(pillar_v2: 팔각 면 앞 1 + 옆 2, 홈 없음, ② Q4 결정). 2B 마크는 금 하나(암록 에나멜
     없음 — 시안 4개 눈가림 비교에서 '금 하나'가 가장 세련·또렷, 정근장과 덜 헷갈림), 잎 관 가지 굵기 0.055r(20mm에서 약 0.5mm).
     4라운드 그림 맞춤: 곧은 가지(지난 초안) 칸을 뺐다(② Q1은 오래전에 팔각 기둥으로 정함). 재킷은 ① 결정대로 1A(흑색 + 암록 위
     칼라 면 + 암록 견장대(금 테) + 금 계급장 + 와인색 넥타이, base1.nco_1a)로 그린다. 오른쪽 표지 글을 '안감·행사용'에서
     '행사·증서용'으로 바꿨다(4라운드 그림 맞춤 지시, 크기 50×55mm 그대로).
  2C 암록 바탕 + 금 줄 2개 색 코드. 정모 모테 칸을 빼고 흑색·흑녹 바탕 비교 판, 피하는 색 칩(공군·해병대).
     견장 슬라이드 칸은 1B 그림의 1단계 슬라이드 확대(cat1.closeup_slide)와 같은 모양(흑녹 견장대 끝 + 끼운 암록 슬라이드).
  2D 네 책무 방패(가운데 = 2B 기둥). 칸 이름 대신 리본 글만. 오른쪽은 2×2 비교(20mm = 60px · 60mm = 180px), 열 아래 결론.
2A 재킷: 지금 흑녹 #1E2823, 칼라·견장대는 바탕색(암록 칼라 없음). 2B 재킷: 1A(위). 이름표는 3E·4A 그림과 같은 자리(svc3e.TAG3),
가슴 핀은 2A·2B 모두 오른쪽 가슴 뚜껑 가운데 P1(뚜껑 윗선과 단추 사이, 주머니 가운데 세로축 x 400), 지름 20mm(재킷 좌표 15px).
이름표 위(PIN)는 대통령표창 수장을 다는 자리(군 관행)라 쓰지 않는다(3라운드).
칼라 휘장은 그리지 않음(병과장 자리 확인 못 함, C13).
계급장과 겹치는 모양(아래 V·가로 막대·마름모·맨 별·무궁화 꽃 하나·위 향한 갈매기)은 마크로 쓰지 않음.
공용 부품(gen_options_v5·gen_assets·svcnew·svc3e)은 읽기만 하고, 바꿀 것은 이 파일로 옮겨 와 고쳤다.
"""
import math  # noqa: E402

from gen_options_v5 import _chev  # noqa: E402  (밑줄 이름은 * 로 안 들어옴. duty_shield 기본값 = 예전 그림용)
from gen_assets import mark_geometry, mark_group, shield_path  # noqa: E402
from svcnew import DISC, FLOWER_R, FLOWERS, SILVER, SILVER_L, SILVER_D, WR_EXT, WR_MAX, flower, silver_grad  # noqa: E402  (읽기만)
from svcnew import branch as svc_branch, wreath as svc_wreath  # noqa: E402
from svc3e import TAG3  # noqa: E402  (읽기만: 3E_service_badge 그림의 이름표 자리)
from cat1 import closeup_slide, gold_button  # noqa: E402  (읽기만: 1B 그림의 '1단계 암록 슬라이드' 확대와 같은 모양)

W, H = 1200, 750
BLACK, AMROK = "#15171A", "#2A5034"            # 흑색 바탕, 암록 포인트(육군 공식 상징색 RGB 42/80/52)
DEEP = COLORS["deepgreen"][1]                  # 지금 흑녹 #1E2823(그림 값. 법령 색 이름 '흑녹색'과 별개로 정한 화면 값)
WARN, WARN_BG = "#9B2C27", "#FBF1F0"          # 3_svc_check 의 '헷갈릴 수 있는 것' 색과 같게
GOLD_TXT = "#F1DE9C"                           # 어두운 리본 위 글자(밝은 금)
FAMILY_BG = "#F1F4F1"                          # 2B 잎 관 가족 묶음 판·2A 글 상자·2D 비교 판
NAVY_AVOID, RED_AVOID = "#1F2A44", "#A3262A"   # 2C 피하는 색: 짙은 감색(공군), 적색(해병대)
X_GRAY = "#C3C7CB"                             # 피하는 색 칩 위 사선(밝은 회색: 적색 칩 위에서도 보이게, 재검토)
X_EDGE = "#8A9096"                             # 사선 테(칩 밖 흰 바탕 위에서도 보이게)
GF, GS = "url(#gGold)", GOLD_D
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")
REPO = os.path.join(os.path.dirname(__file__), "..", "..", "..")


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


def lines(x, y, rows, anchor="middle", gap=38):
    """여러 줄 글. rows = [(글, 크기, 굵기, 색), ...], y = 첫 줄 기준선."""
    return "".join(text(x, y + i * gap, s, sz, wt, c, anchor) for i, (s, sz, wt, c) in enumerate(rows))


# ───────────────────────── 2B 잎 관 + 팔각 기둥(2B·2D 공통) ─────────────────────────
# laurel_number(leaves=4)의 잎 끝 범위(r 배수, 잰 값): 가로 ±1.150, 위 -1.177, 아래 1.122(매듭 아래 끝 약 1.135).
WP_HALF_W, WP_TOP, WP_BOT = 1.150, 1.177, 1.135
WP_SPAN = 2.31            # 지름(가로·세로 중 큰 쪽) = 2.31r → '지름 D'로 그리려면 r = D / 2.31


# ── 다듬은 팔각 기둥(4라운드, ② Q4 가) 결정) ──
# 팔각 기둥을 거의 정면에서 본 모양(내려다봄 DEPTH 0.10): 받침 2단(머리 판보다 넓음) · 몸(앞면 1 + 옆면 2, 홈 없음) ·
# 나팔꼴 목 · 팔각 머리 판. 전체 높이 1.3r(예전 기둥과 같음), 몸 폭 0.38r → 0.41r(아래로 조금 굵어짐).
# 면 밝기(빛은 왼쪽 위): 윗면 > 왼쪽 > 앞 > 오른쪽. 홈이 없어 면의 밝기 차이가 '팔각'을 보여 준다.
# 눈가림 시험(pillar2.py, reviews/v5/pillar_*.md)에서 '막대'·'!'로 읽히던 예전 기둥을 '기둥'으로 읽게 한 안이다.
# 예전 기둥(폭 0.36r + 암록 세로 홈 2줄)은 pillar_v0으로 남긴다(2B_pillar_refine의 '지금' 줄 · 눈가림 판 B0).
GOLD_P = "#C9A13E"        # 무광 금(자수용, svc3y.GOLD_P와 같은 값)

# 면 색(빛은 왼쪽 위): (윗면, 왼쪽 옆면, 앞면, 오른쪽 옆면, 외곽선). fill 값으로 고른다(_faces_of).
FACES = {
    "gold": ("#F6E8B0", "#E2C46E", "url(#gGold)", "#9A7728", GOLD_D),
    "silver": ("#F1F3F5", "#D8DCE0", "url(#gSilver)", "#8C9299", SILVER_D),
    "flat": ("#E4C873", "#D4B45A", GOLD_P, "#A88733", GOLD_D),          # 자수(무광 금사, 그라데이션 없음)
    "flat_silver": (SILVER_L, "#D3D7DB", SILVER, "#9AA0A6", SILVER_D),   # 자수(은사)
}


def _faces_of(fill):
    if fill == SILVER:
        return FACES["flat_silver"]
    if "Silver" in fill:
        return FACES["silver"]
    if fill == GOLD_P:
        return FACES["flat"]
    return FACES["gold"]


# 기둥 비례(r 배수), 위에서 아래로: 머리 판 · 나팔꼴 목 · 몸 · 받침 2단. 받침 아래 단을 머리 판보다 넓게 두었다.
ABACUS = (-.65, -.555, .54, .54)      # (위 y, 아래 y, 위 폭, 아래 폭)  머리 판 높이 0.095r
ECHINUS = (-.555, -.49, .48, .38)     # 나팔꼴 목 0.065r
SHAFT = (-.49, .44, .38, .41)         # 몸 0.93r(전체의 72%), 아래로 조금 굵어짐
STEP2 = (.44, .53, .54, .54)          # 받침 위 단(머리 판과 같은 폭)
STEP1 = (.53, .65, .68, .68)          # 받침 아래 단(가장 넓음)
OCT_A = math.tan(math.radians(22.5)) / 2       # 앞면 반폭 / 폭(마주 보는 면 사이) = 0.2071
DEPTH = .10                                    # 내려다보는 정도(윗면 깊이 → 화면 y 비율). 거의 정면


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


def pillar_v2(r, fill=GF, stroke=GS, k=1.0, d=DEPTH):
    """다듬은 팔각 기둥(조금 위에서 봄): 받침 2단 + 몸(앞면 1 + 옆면 2) + 나팔꼴 목 + 팔각 머리 판(윗면 보임). 전체 높이 1.3r
    (머리 판 윗면 먼 끝 -0.65r ~ 맨 아래 받침 앞면 아래 끝 +0.65r). 외곽선 색은 면 색 벌(FACES)을 따른다(stroke는 쓰지 않음)."""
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


def pillar(r, fill=GF, stroke=GS, groove=None, k=1.0):
    """2B 팔각 기둥 = 다듬은 기둥(pillar_v2, DEPTH 0.10). 인자는 예전과 같고 groove는 쓰지 않는다(홈이 없어짐).
    (0,0) = 기둥 가운데, 전체 높이 1.3r. 면 색은 fill로 고른다: 금·은 그라데이션(금속 핀·근속 장식), 무광 금·은(자수).
    k = 배율(근속 장식 안에서 줄일 때). ② 2B 마크 · ③ 근속 장식(svc3y)·자리 기둥(svc3y.seat) · 2D 방패가 모두 이 함수를 쓴다."""
    return pillar_v2(r, fill, stroke, k=k)


def pillar_v0(r, fill=GF, stroke=GS, groove=AMROK, k=1.0):
    """예전 2B 팔각 기둥(3라운드까지): 폭 0.36r, 높이 1.3r, 네 모서리를 0.08r씩 깎은 팔각형(금, 외곽선 GOLD_D) +
    세로 홈 2줄(암록, 폭 0.05r, 기둥 높이의 80%). (0,0) = 기둥 가운데. 기록용(2B_pillar_refine '지금' 줄, 눈가림 판 B0)."""
    r = r * k
    w, h, c = 0.36 * r, 1.3 * r, 0.08 * r
    x0, x1, y0, y1 = -w / 2, w / 2, -h / 2, h / 2
    pts = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    gw, gh = 0.05 * r, 0.8 * h
    g = [f'<path d="{path(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{max(.4, r * .014):.2f}" stroke-linejoin="round"/>']
    for gx in (-0.075 * r, 0.075 * r):
        g.append(f'<rect x="{gx - gw / 2:.2f}" y="{-gh / 2:.2f}" width="{gw:.2f}" height="{gh:.2f}" rx="{gw / 2:.2f}" fill="{groove}"/>')
    return "".join(g)


WP_BRANCH = .055         # 잎 관 가지 굵기(r 배수). laurel_number는 0.035r(20mm 핀에서 약 0.3mm)라 주조가 어렵고 2m에서 끊겨 보여
                         # (4라운드 제미나이 검토) 같은 자리에 0.055r(약 0.5mm) 호를 먼저 깔아 굵게 한다(잎은 그 위에 그려짐).


def wreath_branch_under(r, stroke=GS, w=WP_BRANCH):
    """laurel_number(leaves=4)의 두 가지(왼쪽 258°→122°, 오른쪽 -78°→58°)와 같은 호를 굵게. 잎 관보다 먼저 그린다."""
    g = []
    for d0, d1, sweep in ((258, 122, 1), (-78, 58, 0)):
        a0, a1 = math.radians(d0), math.radians(d1)
        g.append(f'<path d="M{r * math.cos(a0):.2f},{-r * math.sin(a0):.2f} A{r:.2f},{r:.2f} 0 0 {sweep} '
                 f'{r * math.cos(a1):.2f},{-r * math.sin(a1):.2f}" fill="none" stroke="{stroke}" stroke-width="{r * w:.2f}"/>')
    return "".join(g)


def wreath_pillar_mark(r, fill=GF, stroke=GS):
    """2B 마크(가슴 핀): 위가 열린 무궁화 잎 관(laurel_number, 좌우 각 4잎, 가지 0.055r) + 가운데 다듬은 팔각 기둥.
    금 하나로 만들고 암록 에나멜은 넣지 않는다(4라운드 결정: 잎 관 안 암록 바탕·암록 고리는 21~27년 정근장(금 테 + 암록 바탕)과
    헷갈리고, 기둥 앞면 암록은 멀리서 기둥을 갈라 보이게 함 — 눈가림 비교 reviews 기록은 fragments/polish.json).
    (0,0) 기준, 지름 약 2.31r."""
    return wreath_branch_under(r, stroke) + laurel_number("", r=r, fill=fill, stroke=stroke, leaves=4) + pillar(r, fill, stroke)


def wreath_branch4_mark(r, fill=GF, stroke=GS):
    """Q1 나) 곧은 가지: gen_options_v5.wreath_branch_mark에서 옮김. 잎 관만 2B와 같은 좌우 각 4잎(laurel_number leaves=4)으로
    바꿔 가)와 가운데 상징만 다르게 둔다(Q1은 가운데 상징만 고름, 잎 관 단순화는 공통). 가지는 svcnew.branch(k=1)
    = wreath_branch_mark의 가지(줄기·잎 3장·봉오리)와 같은 모양. (0,0) 기준, 지름 약 2.31r."""
    return laurel_number("", r=r, fill=fill, stroke=stroke, leaves=4) + svc_branch(r, fill, stroke, k=1.0)


# ───────────────────────── ③ 3E 20년 근속 휘장(가운데 = 2B 기둥) ─────────────────────────
def svc_badge_pillar(years, D):
    """svcnew.py에서 옮겨 가운데만 기둥으로: svcnew.svc_badge(years, D)와 같고, 가운데 '곧은 가지'(branch, BR_K배)
    자리에 2B 팔각 기둥(pillar)을 같은 배율(0.8)로 둔다. 2B 그림의 가족 띠가 '한 가족'임을 보이려고(Q1 가)를 고른 경우).
    20년: 금 잎 관, 암록 원판 + 가는 금 안쪽 테, 금 무궁화 2송이. (0,0) 가운데, D = 지름(px)."""
    n = {10: 1, 20: 2, 30: 3}[years]
    g = []
    if years == 30:
        sw = 3 * D / 56
        rr = D / 2 - sw / 2
        r = (D / 2 - sw - D * .004) / WR_MAX
        g.append(f'<circle cx="0" cy="0" r="{rr:.2f}" fill="{AMROK}" stroke="url(#gGold)" stroke-width="{sw:.2f}"/>')
        g.append(f'<circle cx="0" cy="0" r="{rr - sw / 2:.2f}" fill="none" stroke="{GOLD_D}" stroke-width="{max(.4, D * .008):.2f}"/>')
    else:
        r = D / 2 / WR_EXT
    fill, stroke = ("url(#gSilver)", SILVER_D) if years == 10 else ("url(#gGold)", GOLD_D)
    if years == 20:
        g.append(f'<circle cx="0" cy="0" r="{r * DISC:.2f}" fill="{AMROK}" stroke="url(#gGold)" stroke-width="{max(.8, r * .055):.2f}"/>')
    g.append(svc_wreath(r, fill, stroke))
    g.append(pillar(r, fill, stroke, k=0.8))          # svcnew BR_K = 0.8 과 같은 배율
    for fx, fy in FLOWERS[n]:
        g.append(flower(fx * r, fy * r, r * FLOWER_R))
    return "".join(g)


# ───────────────────────── 2A 검 + 금색 고리 ─────────────────────────
# gen_assets.mark_geometry()의 칼날·피홈·손잡이만 쓰고 갈매기(chevs)는 뺀다. 갈매기 3단이 코등이 자리(칼날 끝 262 ~
# 손잡이 360)를 채우고 있었으므로, 빼면 칼이 끊겨 보인다: 칼날을 아래로 늘이고(262 → 334) 짧은 코등이를 더했다.
# 코등이는 위로 살짝 휜 짧은 날개(가로 막대처럼 곧지 않게). 좌표는 mark_geometry와 같은 400×470, 가운데 x 200.
# 끝장식은 mark_geometry의 마름모 대신 둥근 끝(2D 방패의 검과 같은 모양): 마름모는 위관 계급장 모양이라 마크에 쓰지 않는다(검토).
SW_TOP, SW_BOT = 26, 452
SW_L = SW_BOT - SW_TOP                    # 검 길이 426
SW_CY = (SW_TOP + SW_BOT) / 2             # 239
RING_R = 0.42 * SW_L                      # 고리 반지름(사양: 검 길이의 0.42배) ≈ 179
RING_T = 14                               # 고리 두께(사양 14px, 이 좌표 기준)
GUARD_Y = 334                             # 코등이 위 끝(가운데)


def sword_paths():
    """(칼날, 피홈, 코등이, 손잡이, 끝장식) path d."""
    blade0, _fuller0, _chevs, grip0, _pommel0 = mark_geometry(False)
    blade = f"M200,{SW_TOP} L216,70 L216,{GUARD_Y + 4} L184,{GUARD_Y + 4} L184,70 Z"      # mark_geometry 칼날을 아래로 늘임
    fuller = f"M200,56 L200,{GUARD_Y - 26}"
    gy = GUARD_Y
    guard = (f"M150,{gy - 6} Q200,{gy + 6} 250,{gy - 6} Q258,{gy - 8} 257,{gy + 2} L254,{gy + 10} "
             f"Q200,{gy + 26} 146,{gy + 10} L143,{gy + 2} Q142,{gy - 8} 150,{gy - 6} Z")
    grip = f"M185,{gy + 16} L215,{gy + 16} L215,418 L185,418 Z"                          # mark_geometry 손잡이(360~418)를 위로 이음
    pr, pcy = 17.5, SW_BOT - 17.5                                                           # 둥근 끝장식(417~452, 손잡이 끝에 1 겹침)
    pommel = f"M{200 - pr},{pcy} A{pr},{pr} 0 1 0 {200 + pr},{pcy} A{pr},{pr} 0 1 0 {200 - pr},{pcy} Z"
    assert grip0.startswith("M185,360") and blade0.startswith("M200,26")
    return blade, fuller, guard, grip, pommel


def sword_ring_group(uid, fill=GF, stroke=GS, gap=16):
    """검 + 둘레 금색 고리(검 앞, 고리 뒤). 고리는 검과 닿는 곳을 gap만큼 띄운다(어떤 바탕에서도 형태가 갈리게).
    반환 (defs, svg) — 좌표 400×470, 고리 가운데 (200, SW_CY)."""
    blade, fuller, guard, grip, pommel = sword_paths()
    sil = (blade, guard, grip, pommel)
    # 고리 아래쪽은 손잡이와 둥근 끝장식이 만나는 곳(y 약 418)을 지나므로, 그 둘레를 세로 띠 하나로 비워 고리 끝을 곧게 자른다
    hw = 17.5 + gap / 2                                   # 끝장식 반지름 + 띄움
    mask = (f'<mask id="{uid}Knock" maskUnits="userSpaceOnUse" x="-20" y="-20" width="440" height="510">'
            f'<rect x="-20" y="-20" width="440" height="510" fill="#fff"/>'
            + "".join(f'<path d="{d}" fill="#000" stroke="#000" stroke-width="{gap}" stroke-linejoin="round"/>' for d in sil)
            + f'<rect x="{200 - hw}" y="{GUARD_Y + 16}" width="{2 * hw}" height="{SW_BOT + gap / 2 - GUARD_Y - 16}" fill="#000"/>'
            + "</mask>")
    sw = 1.6
    g = [f'<circle cx="200" cy="{SW_CY}" r="{RING_R:.1f}" fill="none" stroke="{fill}" stroke-width="{RING_T}" mask="url(#{uid}Knock)"/>',
         f'<circle cx="200" cy="{SW_CY}" r="{RING_R + RING_T / 2:.1f}" fill="none" stroke="{stroke}" stroke-width="1.2" mask="url(#{uid}Knock)"/>',
         f'<circle cx="200" cy="{SW_CY}" r="{RING_R - RING_T / 2:.1f}" fill="none" stroke="{stroke}" stroke-width="1.2" mask="url(#{uid}Knock)"/>']
    for d in (blade, grip, guard, pommel):
        g.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')
    g.append(f'<path d="{fuller}" stroke="{stroke}" stroke-width="3" stroke-linecap="round" fill="none"/>')
    return mask, "".join(g)


def sword_ring_placed(uid, cx, cy, height, **kw):
    """검 + 고리를 (cx, cy) 가운데, 검 길이 = height px로. 반환 (defs, svg). 고리 바깥 지름 = height × 0.873."""
    m, g = sword_ring_group(uid, **kw)
    k = height / SW_L
    return m, f'<g transform="translate({cx:.1f},{cy:.1f}) scale({k:.5f}) translate(-200,{-SW_CY})">{g}</g>'


# 주의 상자용: 초안 시안(검 + 아래 향한 갈매기 3) — gen_assets.mark_group 그대로
MARK_CY = 239            # mark_group 의 세로 가운데(칼날 끝 26 ~ 끝장식 452)
MARK_SPAN = 426


def mark_placed(uid, cx, cy, height, small=False, fill="url(#gGold)"):
    m, g = mark_group(fill, None, uid, small=small)
    k = height / MARK_SPAN
    return m, f'<g transform="translate({cx:.1f},{cy:.1f}) scale({k:.4f}) translate(-200,-{MARK_CY})">{g}</g>'


# ───────────────────────── 재킷(가슴 핀 자리) ─────────────────────────
# 예전(칼라 휘장) 자리: 견장대 아래로 보이는 칼라 잎의 안쪽 원 중심(약 424.5,174, 반지름 약 13.5). 기본값(옛 그림)용으로 남김.
BADGE_L, BADGE_R = (424.5, 174.0), (575.5, 174.0)
BADGE_TILT = 16          # 칼라 잎 방향(위가 목 쪽)으로 기울임

# 이름표(재킷 좌표, 착용자 오른쪽 가슴): 자리·크기는 3E_service_badge·4A 그림과 같게 svc3e.TAG3(가운데 (400, 332), 46×12
# → 377~423 × 326~338, 주머니 가운데 세로축 x 400)에서 가져온다. 그러면 '이름표 위 = ② 가슴 핀, 이름표 아래 = ③ 근속 휘장'이
# 한 세로축에 놓인다. 모양·색은 사양대로 밝은 판(#F4F4F2, cat1.py 1E 이름표와 같은 판 + 이름 자리 회색 선).
# 사양 좌표(352~447 × 314~336)는 이 재킷 도식의 넓은 라펠(바깥 선이 y 314에서 x 417.5)에 걸쳐서 쓰지 않았다.
TAG = (TAG3[0] - TAG3[2] / 2, TAG3[1] - TAG3[3] / 2, TAG3[0] + TAG3[2] / 2, TAG3[1] + TAG3[3] / 2)
TAG_FILL, TAG_EDGE, TAG_LINE = "#F4F4F2", "#8C938D", "#6F7770"
# 가슴 핀: 지름 20mm = 재킷 좌표 15px(1px ≈ 1.33mm). 이름표 윗변 위 10mm(7.5px), 이름표 가운데 → 가운데 (400, 311).
# 사양 (400, 300)은 핀이 라펠 바깥 선에 1.5px 걸려(가운데에서 선까지 6.0 < 반지름 7.5) 이름표를 따라 아래로 옮겼다(선까지 12.5).
PIN_D = 15
PIN = ((TAG[0] + TAG[2]) / 2, TAG[1] - 7.5 - PIN_D / 2)
STRAP_TOP_L = ((309.3, 163.8), (435.3, 121.8))     # 화면 왼쪽 견장대 윗선(재킷 좌표): 설명선이 재킷에 들어가는 곳
# 2B 핀 새 자리 P1(3라운드, place5.py 5B_place_new와 같음): 오른쪽 가슴주머니 뚜껑 가운데 = 뚜껑 윗선(340)과 뚜껑 단추
# 윗끝(368 − 7.5)의 가운데. 이름표 위(PIN)는 대통령표창 수장을 다는 자리(군 관행)라 2A·2B 그림 모두 옮긴다(2A는 3라운드 검토).
PIN_P1 = ((TAG[0] + TAG[2]) / 2, (340 + 368 - 7.5) / 2)
assert PIN_P1[1] - PIN_D / 2 > 341 and PIN_P1[1] + PIN_D / 2 < 368 - 7.5 - 1, "P1 핀이 뚜껑 윗선·단추에 닿음"


def _lapel_dist(x, y):
    """(x, y)와 착용자 오른쪽 라펠 바깥 선(TIP → BREAK) 사이 수직 거리(재킷 좌표)."""
    dx, dy = BREAK[0] - TIP[0], BREAK[1] - TIP[1]
    return abs((x - TIP[0]) * dy - (y - TIP[1]) * dx) / math.hypot(dx, dy)


# 핀(반지름 7.5)이 라펠 선(굵기 2.2)과 이름표에 닿지 않는지
assert _lapel_dist(*PIN) - PIN_D / 2 - 1.1 > 2 and TAG[1] - (PIN[1] + PIN_D / 2) >= 7.5, "가슴 핀 자리가 라펠·이름표에 닿음"


def name_tag_svg(x0, y0, x1, y1):
    """이름표(재킷 좌표): 밝은 판 + 이름 자리 가는 선(cat1.name_tag와 같은 모양)."""
    w, h = x1 - x0, y1 - y0
    return (f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="1.5" fill="{TAG_FILL}" stroke="{TAG_EDGE}" stroke-width="1"/>'
            f'<path d="M{x0 + w * .2:.1f},{y0 + h / 2:.1f} L{x1 - w * .2:.1f},{y0 + h / 2:.1f}" stroke="{TAG_LINE}" stroke-width="2.6"/>')


def jacket_badged(uid, crop, scale, badge_svg, tilt=BADGE_TILT, base=BLACK, collar=AMROK, strap="accent", strap_edge=GOLD,
                  spots=None, tag=None):
    """재킷 윗부분 + 휘장. badge_svg: (0,0) 기준 휘장(재킷 좌표).
    기본값은 예전 그림과 같다(흑색 몸판 + 암록 칼라·견장대(금 테), 휘장은 칼라 두 곳에 기울여).
    base·collar(None = 몸판색)·strap('plain'|'accent')·strap_edge(None = 테 없음)로 재킷을 바꾼다.
    spots = [(x, y), ...]면 휘장을 그 자리(기울이지 않음)에, tag = (x0, y0, x1, y1)이면 이름표를 그린다(재킷 좌표).
    반환 (defs, body, (w, h), to_screen) — to_screen(x, y)는 재킷 좌표 → 이 그림 안 좌표."""
    d, b = jacket_front(base, AMROK, cuff="none", strap=strap, strap_edge=strap_edge, collar_fill=collar, uid=uid)
    if tag:
        b += name_tag_svg(*tag)
    if spots is None:
        for (bx, by), rot in ((BADGE_L, tilt), (BADGE_R, -tilt)):
            b += f'<g transform="translate({bx},{by}) rotate({rot})">{badge_svg}</g>'
    else:
        for bx, by in spots:
            b += f'<g transform="translate({bx},{by})">{badge_svg}</g>'
    x0, y0, x1, y1 = crop
    d += f'<clipPath id="{uid}Crop"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/></clipPath>'
    body = f'<g transform="scale({scale}) translate({-x0},{-y0})"><g clip-path="url(#{uid}Crop)">{b}</g></g>'

    def to_screen(x, y):
        return (x - x0) * scale, (y - y0) * scale
    return d, body, ((x1 - x0) * scale, (y1 - y0) * scale), to_screen


def today_jacket(uid, crop, scale, badge_svg, pin=PIN):
    """지금 흑녹 재킷(칼라·견장대 바탕색, 테 없음) + 이름표 + 가슴 핀(기본 이름표 위, 2B는 pin=PIN_P1)."""
    return jacket_badged(uid, crop, scale, badge_svg, base=DEEP, collar=None, strap="plain", strap_edge=None,
                         spots=[pin], tag=TAG)


def pin_callout(JX, JY, tos, scale, lab_y, gap=5.0):
    """위 글자(아래 끝 y = lab_y)에서 가슴 핀 바로 위까지 내려오는 세로 설명선 + 작은 화살촉.
    재킷 위에서는 흰 선, 흰 바탕에서는 회색 선(견장대 윗선에서 바꿈). 핀 둘레 고리 표시는 핀의 테처럼 보이고(검토),
    핀이 라펠 선·이름표와 가까워(각 약 5·7.5 재킷 px) 넉넉한 고리를 둘 자리도 없어 쓰지 않는다.
    gap = 화살촉 끝과 핀 위 끝 사이(px). 2.5px이면 660px 폭에서 화살촉이 핀에 붙어 핀 모양을 가려(독립 검토) 5px로 띄움."""
    px, py = tos(*PIN)
    px, py = JX + px, JY + py
    tip = py - PIN_D / 2 * scale - gap                 # 화살촉 끝: 핀 위 끝에서 gap만큼 위
    ah, aw = 12, 7
    p_lab, p_end = (px, lab_y), (px, tip - ah + 1)
    sx = lambda p: (JX + tos(*p)[0], JY + tos(*p)[1])          # noqa: E731  재킷 좌표 → 화면
    cut = seg_cross(p_lab, p_end, sx(STRAP_TOP_L[0]), sx(STRAP_TOP_L[1]))
    on = cut or p_lab                                  # 재킷에 들어가는 점
    head = f"M{px - aw:.1f},{tip - ah:.1f} L{px + aw:.1f},{tip - ah:.1f} L{px:.1f},{tip:.1f} Z"
    g = []
    if cut:
        g.append(leader(*p_lab, *cut))
    # 재킷 위 흰 선·화살촉 밑에 몸판색 테(halo): 라펠 선을 건너는 곳(화살촉 바로 위)이 깔끔하게 끊겨 보이게
    g.append(leader(*on, *p_end, DEEP, 6.6))
    g.append(f'<path d="{head}" fill="{DEEP}" stroke="{DEEP}" stroke-width="4" stroke-linejoin="round"/>')
    g.append(leader(*on, *p_end, "#FFFFFF", 2.6))
    g.append(f'<path d="{head}" fill="#FFFFFF"/>')
    return "".join(g), (px, py)


def pin_callout_elbow(JX, JY, tos, scale, lab_y, pin=PIN_P1, vx=344, gap=5.0):
    """위 글자(아래 끝 y = lab_y)에서 이름표 왼쪽(재킷 x = vx, 소매 쪽)으로 내려와 핀 높이에서 오른쪽으로 꺾어 핀 왼쪽 끝
    바로 앞까지 오는 설명선 + 작은 화살촉. P1 핀은 바로 위에 이름표, 바로 아래에 뚜껑 단추가 있어 세로 설명선을 못 쓴다.
    흰 바탕에서는 회색 선, 재킷 위(견장대 윗선부터)는 몸판색 테 + 흰 선(pin_callout과 같은 방식)."""
    sx = lambda p: (JX + tos(*p)[0], JY + tos(*p)[1])          # noqa: E731  재킷 좌표 → 화면
    px, py = sx(pin)
    x_v = sx((vx, pin[1]))[0]
    tip = px - PIN_D / 2 * scale - gap                 # 화살촉 끝: 핀 왼쪽 끝에서 gap만큼 왼쪽
    ah, aw = 12, 7
    p_lab, corner, p_end = (x_v, lab_y), (x_v, py), (tip - ah + 1, py)
    cut = seg_cross(p_lab, corner, sx(STRAP_TOP_L[0]), sx(STRAP_TOP_L[1]))
    on = cut or p_lab
    head = f"M{tip - ah:.1f},{py - aw:.1f} L{tip - ah:.1f},{py + aw:.1f} L{tip:.1f},{py:.1f} Z"
    d_on = f"M{on[0]:.1f},{on[1]:.1f} L{corner[0]:.1f},{corner[1]:.1f} L{p_end[0]:.1f},{p_end[1]:.1f}"
    g = []
    if cut:
        g.append(leader(*p_lab, *cut))
    g.append(f'<path d="{d_on}" stroke="{DEEP}" stroke-width="6.6" fill="none" stroke-linejoin="round"/>')
    g.append(f'<path d="{head}" fill="{DEEP}" stroke="{DEEP}" stroke-width="4" stroke-linejoin="round"/>')
    g.append(f'<path d="{d_on}" stroke="#FFFFFF" stroke-width="2.6" fill="none" stroke-linejoin="round"/>')
    g.append(f'<path d="{head}" fill="#FFFFFF"/>')
    return "".join(g), (px, py)


def pin_callout_side(J, scale, lab_y, vx, pin=PIN_P1, halo=BLACK, gap=5.0):
    """2B 재킷(cat3new.jacket_view, J = 재킷 좌표 → 화면)용 설명선: 위 글자(아래 끝 y = lab_y)에서 재킷 왼쪽 바깥(재킷 x = vx,
    소매 바깥 선보다 왼쪽 흰 바탕)으로 곧게 내려와 핀 높이에서 오른쪽으로 꺾어 핀 왼쪽 끝 바로 앞까지 오는 선 + 작은 화살촉.
    1A 견장대(암록 + 금 테 + 계급장) 위를 지나지 않게 재킷 밖으로 돈다. 흰 바탕에서는 회색 선, 소매 바깥 선(SP → SL_CO)부터는
    몸판색 테 + 흰 선(pin_callout_elbow와 같은 방식)."""
    px, py = J(*pin)
    x_v = J(vx, pin[1])[0]
    tip = px - PIN_D / 2 * scale - gap                 # 화살촉 끝: 핀 왼쪽 끝에서 gap만큼 왼쪽
    ah, aw = 12, 7
    p_lab, corner, p_end = (x_v, lab_y), (x_v, py), (tip - ah + 1, py)
    cut = seg_cross(corner, p_end, J(*SP), J(*SL_CO))    # 가로 선이 소매 바깥 선과 만나는 곳 = 재킷에 들어가는 점
    assert cut, "설명선이 소매 바깥 선과 만나지 않음(vx가 소매 안쪽)"
    head = f"M{tip - ah:.1f},{py - aw:.1f} L{tip - ah:.1f},{py + aw:.1f} L{tip:.1f},{py:.1f} Z"
    d_on = f"M{cut[0]:.1f},{cut[1]:.1f} L{p_end[0]:.1f},{p_end[1]:.1f}"
    g = [f'<path d="M{p_lab[0]:.1f},{p_lab[1]:.1f} L{corner[0]:.1f},{corner[1]:.1f} L{cut[0]:.1f},{cut[1]:.1f}" '
         f'stroke="{MUTED}" stroke-width="2.2" fill="none" stroke-linejoin="round"/>',
         f'<path d="{d_on}" stroke="{halo}" stroke-width="6.6" fill="none"/>',
         f'<path d="{head}" fill="{halo}" stroke="{halo}" stroke-width="4" stroke-linejoin="round"/>',
         f'<path d="{d_on}" stroke="#FFFFFF" stroke-width="2.6" fill="none"/>',
         f'<path d="{head}" fill="#FFFFFF"/>']
    return "".join(g), (px, py)


# ───────────────────────── 2A 중추 마크(검) ─────────────────────────
def fig_2A():
    defs = gold_grad() + TWILL
    g = []
    TOP = 58
    # ① 지금 안: 검 + 고리(크게, 검은 판 위 금색)
    tx, tw = 24, 362
    th = 560
    ty = TOP
    g.append(tile(tx, ty, tw, th))
    m, mk = sword_ring_placed("a2big", tx + tw / 2, ty + th / 2, 372)
    defs += m
    g.append(mk)
    g.append(text(tx + tw / 2, ty + th + 56, "지금 안: 검 + 고리", 32, 800, INK, "middle"))

    # ② 가슴 핀 20mm(오른쪽 뚜껑 가운데 P1 = 2B와 같은 자리): 지금 흑녹 재킷. 이름표 위는 표창 수장 자리라 옮겼다(3라운드 검토).
    pin_k = PIN_D / (SW_L * 0.873)                 # 고리 바깥 지름 = 15px(20mm)
    m_p, g_p = sword_ring_group("a2pin")
    defs += m_p
    badge = f'<g transform="scale({pin_k:.5f}) translate(-200,{-SW_CY})">{g_p}</g>'
    crop, sc = (338, 96, 662, 520), 1.29
    JX, JY = 404, TOP + 78
    d, body, (jw, jh), tos = today_jacket("a2j", crop, sc, badge, pin=PIN_P1)
    defs += d
    g.append(f'<g transform="translate({JX},{JY})">{body}</g>')
    bxs, bys = JX + tos(PIN_P1[0], 368)[0], JY + tos(PIN_P1[0], 368)[1]
    g.append(f'<circle cx="{bxs:.1f}" cy="{bys:.1f}" r="{8.1 * sc:.1f}" fill="#000" opacity=".35"/>')   # 금 단추를 흐리게(2B와 같음)
    lab_x, lab_y = JX, TOP + 32
    co, (px, py) = pin_callout_elbow(JX, JY, tos, sc, lab_y + 12)
    g.append(co)
    g.append(text(lab_x, lab_y, "가슴 핀 20mm(오른쪽 뚜껑)", 30, 800, INK, "start"))

    # ③ 주의 상자: 초안 시안의 갈매기 3 = 상사 계급장 → 뺌
    PX, PW = 832, 344
    PY, PH = TOP, 372
    g.append(tile(PX, PY, PW, PH, WARN_BG, 16))
    g.append(text(PX + PW / 2, PY + 46, "갈매기 3 = 상사 계급장 → 뺌", 28, 800, WARN, "middle"))
    t1x, t2x, tty, ttw, tth = PX + 18, PX + PW - 18 - 136, PY + 76, 136, 274
    g.append(tile(t1x, tty, ttw, tth, BLACK, 12))
    g.append(tile(t2x, tty, ttw, tth, BLACK, 12))
    m2, mk2 = mark_placed("a2cmp", t1x + ttw / 2, tty + tth / 2, 224)
    defs += m2
    g.append(mk2)
    g.append(f'<g transform="translate({t2x + ttw / 2},{tty + tth / 2})">{rank_mark(3, False, 1.0)}</g>')
    g.append(text(PX + PW / 2, tty + tth / 2 + 14, "=", 44, 800, WARN, "middle"))

    # ④ 글 상자: 모든 착용자 같은 크기 · 2B와 같은 자리(오른쪽 뚜껑 가운데)
    by0 = PY + PH + 28
    bh = TOP + th - by0
    g.append(tile(PX, by0, PW, bh, FAMILY_BG, 16))
    cy = by0 + bh / 2
    g.append(lines(PX + PW / 2, cy - 8, [("모든 착용자 같은 크기", 28, 800, INK), ("2B와 같은 자리", 28, 800, INK)], gap=44))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 2B 잎 관 중추 기둥 ─────────────────────────
def medal(r=64):
    """근속기장 메달 단순형(개념도, 별표 21의 실제 도형 아님): 고리 + 금 테 원판 + 둘레 잎 관 + 가운데 횃불. (0,0) 기준.
    가운데는 예전 그림의 별 대신 횃불(실제 근속기장 가운데의 별·횃불·무궁화 가운데 하나, 2D 방패의 횃불과 같은 모양):
    맨 별은 원사·장성 계급장 모양이고, 잎 관 + 별이 버린 근속 표지 '잎 관 별'처럼 보여(검토) 쓰지 않는다."""
    g = [f'<circle cx="0" cy="{-r - 10:.1f}" r="{r * .16:.1f}" fill="none" stroke="url(#gGold)" stroke-width="{r * .07:.1f}"/>',
         f'<circle cx="0" cy="0" r="{r:.1f}" fill="#22262A" stroke="url(#gGold)" stroke-width="{r * .085:.1f}"/>',
         f'<circle cx="0" cy="0" r="{r * .9:.1f}" fill="none" stroke="{GOLD_D}" stroke-width="1"/>',
         laurel_number("", r=r * .64, leaves=6),
         f'<g transform="translate(0,{r * .01:.1f})">{icon_torch(r * .62 / 126)}</g>']     # 횃불 키 126 → 0.62r
    return "".join(g)


def lining_label(x, y, w=200, h=220, uid="lab"):
    """행사·증서용 표지 50×55mm(200×220px): 암록 바탕(가는 직조 결) + 금 테 3px + 가운데 2B 마크(금사).
    (함수 이름은 예전 '안감·행사용 라벨' 때 것 그대로. 4라운드에 그림 글만 '행사·증서용'으로 바꿈)"""
    weave = "".join(f'<line x1="{x + 4}" y1="{yy}" x2="{x + w - 4}" y2="{yy}" stroke="#244A2E" stroke-width="1"/>'
                    for yy in range(y + 5, y + h - 3, 4))
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{AMROK}"/>{weave}'
            f'<rect x="{x + 8}" y="{y + 8}" width="{w - 16}" height="{h - 16}" rx="4" fill="none" stroke="url(#gGold)" stroke-width="3"/>'
            f'<g transform="translate({x + w / 2},{y + h / 2 + 2})">{wreath_pillar_mark(70)}</g>')


def fig_2B():
    from base1 import nco_1a               # 읽기만(결정한 부사관 정복 1A 모습). base1이 svc3y → cat2를 불러 쓰므로 함수 안에서
    from cat3new import jacket_view        # 읽기만(창 자르기 + 목 뒤 칼라 띠 색 + 재킷 좌표 덧그림)
    defs = gold_grad() + silver_grad() + TWILL
    g = []
    TOP = 66
    # 윗줄 셋(4라운드): ① 팔각 기둥 큰 판 · ② 가슴 핀 자리(1A 재킷) · ③ 행사·증서용 표지. 세 칸 아래 끝을 386에 맞추고,
    # 칸 글(두 줄)도 같은 기준선(ly)에 둔다. 곧은 가지(지난 초안) 칸은 뺐다(② Q1은 팔각 기둥으로 정함).
    bx, bs = 24, 320
    g.append(tile(bx, TOP, bs, bs))
    rb = (bs - 40) / WP_SPAN
    g.append(f'<g transform="translate({bx + bs / 2},{TOP + bs / 2 + 2})">{wreath_pillar_mark(rb)}</g>')
    ly = TOP + bs + 40
    g.append(lines(bx + bs / 2, ly, [("팔각 기둥", 28, 800, INK), ("바깥 핀 20mm", 26, 700, MUTED)], gap=36))

    # ③ 행사·증서용 표지 50×55mm(200×220px): 아래 끝을 큰 판과 맞추고 글도 같은 기준선(ly)에
    lx, lw, lh = 1176 - 200, 200, 220
    g.append(lining_label(lx, TOP + bs - lh, lw, lh))
    g.append(lines(lx + lw / 2, ly, [("행사·증서용", 28, 800, INK), ("50×55mm", 26, 700, MUTED)], gap=36))

    # ② 가슴 핀(오른쪽 뚜껑 가운데, P1): 결정한 부사관 정복 1A 재킷(흑색 + 암록 위 칼라 면 + 암록 견장대(금 테) + 금 계급장
    #    + 와인색 넥타이). 자르기: 위 = 칼라 꼭대기(재킷 y 약 96) 바로 위 90, 아래 = 뚜껑 단추·뾰족한 끝(384)이 보이는 400 →
    #    높이를 큰 판과 같게(배율 320/310). 가로는 양 어깨 견장대 끝과 소매 바깥 선(핀 높이에서 x 272)까지 보이게 262~738,
    #    큰 판과 표지 사이 가운데에 둔다. 이름표 위는 대통령표창 수장 자리라 핀은 뚜껑 가운데(3라운드).
    rp = PIN_D / WP_SPAN
    crop = (262, 90, 738, 400)
    sc = bs / (crop[3] - crop[1])
    jw = (crop[2] - crop[0]) * sc
    JX, JY = (bx + bs + lx) / 2 - jw / 2, TOP
    k1a, o1a = nco_1a("b2j")
    over = (name_tag_svg(*TAG) + f'<circle cx="{PIN_P1[0]}" cy="368" r="8.1" fill="#000" opacity=".35"/>'   # 금 단추를 흐리게
            + f'<g transform="translate({PIN_P1[0]},{PIN_P1[1]})">{wreath_pillar_mark(rp)}</g>' + o1a)
    d, body, J = jacket_view("b2j", crop, sc, (JX, JY), overlay=over, **k1a)
    defs += d
    g.append(body)
    lab_y = TOP - 18
    vx = 256                                           # 설명선 세로 부분(재킷 x): 소매 바깥 선(핀 높이 x 272) 왼쪽 흰 바탕
    co, (px, py) = pin_callout_side(J, sc, lab_y + 10, vx)
    g.append(co)
    g.append(text(J(vx, 0)[0] - 10, lab_y, "가슴 핀(오른쪽 뚜껑)", 28, 800, INK, "start"))
    g.append(lines(JX + jw / 2, ly, [("부사관 정복(1A)", 28, 800, INK), ("흑색 · 암록 칼라", 26, 700, MUTED)], gap=36))

    # ④ 같은 잎 관 가족: 2B 마크 · ③ 정근장 15년(svc3y: 금색 + 송이 2, 가운데 같은 기둥) · 근속기장 개념도
    #    ③ 장식은 3S 소매 그림(3S_*·5B·1E·1_officer_vs_nco)과 같은 부품. svc3y가 cat2.pillar를 읽으므로 함수 안에서 가져온다.
    from svc3y import ornament as orn3y
    PY0, PY1 = 494, 726
    g.append(tile(24, PY0, 1152, PY1 - PY0, FAMILY_BG, 18))
    fw, fh, gap = 200, 152, 32
    fy = PY0 + 18
    x0 = 1176 - 28 - 3 * fw - 2 * gap
    g.append(lines((24 + x0) / 2, fy + fh / 2 - 6, [("같은 잎 관", 34, 800, INK), ("= 쌓인 시간", 34, 800, INK)], gap=48))
    items = [(wreath_pillar_mark((fh - 26) / WP_SPAN), 2), (orn3y(15, fh - 22), 0), (medal(58), 9)]
    cxs = []
    for i, (svgc, dy) in enumerate(items):
        x = x0 + i * (fw + gap)
        g.append(tile(x, fy, fw, fh, BLACK, 14))
        g.append(f'<g transform="translate({x + fw / 2},{fy + fh / 2 + dy})">{svgc}</g>')
        cxs.append(x + fw / 2)
    # 칸 글 셋을 한 줄로(각 낱말은 제 칸 아래 가운데, '·'는 앞뒤 낱말 사이 빈칸 가운데)
    sep = f'<tspan fill="{MUTED}">·</tspan>'
    parts = ["2B 마크", "③ 정근장", "근속기장(개념도)"]
    half = [45, 52, 95.5]                            # 낱말 폭의 절반(28px·700, 렌더러로 잰 값 89.8·104.1·191.2)
    ty = fy + fh + 39
    row = "".join(f'<tspan x="{cx:.1f}">{s}</tspan>' for cx, s in zip(cxs, parts))
    row += "".join(f'<tspan x="{(cxs[i] + half[i] + cxs[i + 1] - half[i + 1]) / 2:.1f}">{sep}</tspan>' for i in range(2))
    g.append(f'<text y="{ty}" font-family="{SANS}" font-size="28" font-weight="700" fill="{MUTED}" text-anchor="middle">{row}</text>')
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 2C 부사관 색 코드 ─────────────────────────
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


def cloth_board(x, y, w, h, base, rx=10):
    """원단 판(바탕색 + 능직 결 + 옅은 테)."""
    ln = mix(base, "#FFFFFF", .22)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{base}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#twill)"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="none" stroke="{ln}" stroke-width="1.5"/>')


def avoid_chip(x, y, w, h, fill, over=4):
    """피하는 색 칩: 색 사각 + 회색 사선(왼쪽 아래 → 오른쪽 위). 사선은 칩 밖으로 over px씩 나가게 그어 칩 안 줄무늬가
    아니라 '지움' 표시로 읽히게 했다(독립 검토). 흰 바탕 위로 나간 끝도 보이게 짙은 회색 테 + 밝은 회색 속."""
    d = f"M{x - over},{y + h + over} L{x + w + over},{y - over}"
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}"/>'
            f'<path d="{d}" stroke="{X_EDGE}" stroke-width="7.4" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="{X_GRAY}" stroke-width="4" stroke-linecap="round"/>')


def slide_1b(cx, y_top, height):
    """견장 슬라이드: ① 1B 그림의 '1단계 암록 슬라이드' 확대(cat1.fig_1B_nco_kit의 closeup_slide 인자 그대로:
    폭 140, 길이 420, 흑녹 견장대 끝 + 금 단추, 암록 슬라이드에 금 테·점선 박음질, 계급장 상사 보기)를 전체 높이 height에
    맞게 같은 비율로 줄여 그림. 위 끝 = y_top(견장대 뾰족한 끝)."""
    strap, line = mix(DEEP, "#FFFFFF", .06), mix(DEEP, "#FFFFFF", .3)       # 1B와 같은 견장대 색
    ys0 = closeup_slide(0, 0, 140, 420, strap, line, gold_button)[1]        # 견장대 끝 ~ 슬라이드 위 끝(폭에 비례)
    k = height / (ys0 + 420)
    sl, _ = closeup_slide(cx, y_top, 140 * k, 420 * k, strap, line, gold_button,
                          top_svg=rank_mark(3, False, .64 * k), top_dy=118 * k, ew=5.0 * k)
    return sl


def fig_2C():
    defs = gold_grad() + TWILL
    defs += ('<linearGradient id="satin" x1="0" y1="0" x2="1" y2="1">'
             '<stop offset="0" stop-color="#2A2D33"/><stop offset=".5" stop-color="#1A1C20"/><stop offset="1" stop-color="#2C2F35"/></linearGradient>')
    g = []
    # ① 색 코드 견본(크게) + 글
    g.append(code_band(24, 30, 760, 132, rx=8))
    g.append(text(816, 72, "암록 바탕", 32, 800, INK, "start"))
    g.append(text(816, 112, "+ 금 줄 2개", 32, 800, INK, "start"))
    # 피하는 색 칩 2개(감색 = 공군, 적색 = 해병대) + 글. 칩은 위 '쓰는 색' 글과 넉넉히 띄우고(약 35px) 아래 제 글에
    # 붙인다(칩 아래 끝에서 글 위 끝까지 약 17px): 위아래 간격이 비슷하면 칩이 '암록 바탕 + 금 줄 2개'의 구성 색처럼 묶여 보였다(독립 검토).
    cw_, ch_ = 70, 44
    g.append(avoid_chip(816, 150, cw_, ch_, NAVY_AVOID))
    g.append(avoid_chip(816 + cw_ + 14, 150, cw_, ch_, RED_AVOID))
    g.append(text(816, 234, "피하는 색(공군·해병대)", 28, 800, MUTED, "start"))

    FLOOR, LY = 642, 694      # 적용 칸: 그림 아래 끝을 맞추고 이름은 바로 아래
    # ② 견장 슬라이드(계급장 그대로): 1B 그림의 1단계 슬라이드 확대와 같은 모양(흑녹 견장대 끝 + 끼운 암록 슬라이드).
    #    예전 칸(뾰족한 끝까지 통째 암록 + 금 테)은 1C 2단계 '암록 견장대'처럼 보여 1B와 어긋났다(독립 검토).
    g.append(slide_1b(139, FLOOR - 410, 410))
    g.append(text(139, LY, "견장 슬라이드", 30, 800, INK, "middle"))
    # ③ 바탕 비교: 흑색 · 흑녹 판(각 120×380) 위 같은 색 코드 테이프(폭 40)
    bw, bh = 120, 380
    for bx, base in ((300, BLACK), (440, DEEP)):
        g.append(cloth_board(bx, FLOOR - bh, bw, bh, base))
        g.append(code_band_v(bx + (bw - 40) / 2, FLOOR - bh, 40, bh))
    # 글 한 줄 '흑색 위 · 흑녹 위'(사양 '흑색 · 흑녹 위'를 판마다 나눔): 각 낱말을 제 판 바로 아래 가운데에.
    # '위'를 뒤 낱말에만 붙이면 판 사이가 넓어 '흑녹'에만 걸려 보여(재검토) 둘 다 붙였다.
    cl, cr = 300 + bw / 2, 440 + bw / 2
    g.append(f'<text y="{LY}" font-family="{SANS}" font-size="30" font-weight="800" fill="{INK}" text-anchor="middle">'
             f'<tspan x="{cl:.1f}">흑색 위</tspan><tspan x="{(cl + cr) / 2:.1f}" fill="{MUTED}">·</tspan><tspan x="{cr:.1f}">흑녹 위</tspan></text>')
    # ④ 안감 테이프: 앞판 안쪽(겉감 안단 | 안감) 이음선을 따라. 안단 = 지금 흑녹 겉감
    lx, lw, lh = 646, 236, 380
    ly = FLOOR - lh
    g.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="10" fill="url(#satin)"/>')
    g.append(f'<path d="M{lx + 10},{ly} L{lx + 72},{ly} L{lx + 72},{ly + lh} L{lx + 10},{ly + lh} Q{lx},{ly + lh} {lx},{ly + lh - 10} '
             f'L{lx},{ly + 10} Q{lx},{ly} {lx + 10},{ly} Z" fill="{DEEP}"/>')
    g.append(f'<rect x="{lx}" y="{ly}" width="72" height="{lh}" fill="url(#twill)"/>')
    g.append(code_band_v(lx + 72, ly, 30, lh, stripe=3.6, inset=4))
    px0, px1, py0 = lx + 132, lx + 214, ly + 150          # 안주머니 입구 + 단추 고리
    pk = "#858B92"                                         # 안주머니 선: 660px에서도 보이게 밝게(검토)
    g.append(f'<rect x="{px0}" y="{py0}" width="{px1 - px0}" height="9" rx="2" fill="#0F1012" stroke="{pk}" stroke-width="2.6"/>')
    g.append(f'<path d="M{(px0 + px1) / 2 - 12},{py0 + 9} L{(px0 + px1) / 2 + 12},{py0 + 9} L{(px0 + px1) / 2},{py0 + 30} Z" fill="#1E2024" stroke="{pk}" stroke-width="2.6" stroke-linejoin="round"/>')
    g.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="10" fill="none" stroke="#4A4F55" stroke-width="2"/>')
    g.append(text(lx + lw / 2, LY, "안감 테이프", 30, 800, INK, "middle"))
    # ⑤ 약장 받침(가슴 원단 = 지금 흑녹 위)
    pw, ph = 250, 250
    px, py = 1176 - pw, FLOOR - ph
    g.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10" fill="{DEEP}"/>'
             f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10" fill="url(#twill)"/>')
    rw, rh, rg, mg = 60, 24, 4, 15
    cols, rows = 3, 2
    bw2, bh2 = cols * rw + (cols - 1) * rg + 2 * mg, rows * rh + (rows - 1) * rg + 2 * mg
    bx2, by2 = px + (pw - bw2) / 2, py + (ph - bh2) / 2
    g.append(f'<rect x="{bx2:.1f}" y="{by2:.1f}" width="{bw2}" height="{bh2}" rx="3" fill="{AMROK}"/>')
    g.append(f'<rect x="{bx2 + 4:.1f}" y="{by2 + 4:.1f}" width="{bw2 - 8}" height="{bh2 - 8}" rx="2" fill="none" stroke="url(#gGold)" stroke-width="3.4"/>')
    shades = ["#A9AEA8", "#C6C9C4", "#B7BBB5"]
    for r_ in range(rows):
        for c_ in range(cols):
            x = bx2 + mg + c_ * (rw + rg)
            y = by2 + mg + r_ * (rh + rg)
            g.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{rw}" height="{rh}" fill="{shades[(r_ + c_) % 3]}"/>'
                     f'<rect x="{x + rw / 2 - 5:.1f}" y="{y:.1f}" width="10" height="{rh}" fill="#8F948E"/>')
    g.append(text(px + pw / 2, LY, "약장 받침", 30, 800, INK, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 2D 네 책무 문장 ─────────────────────────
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
DUTY_R = 47           # 가운데 암록 원 반지름
SHIELD_W, SHIELD_H, SHIELD_CY = 284, 430, 255      # shield_path 58~342 × 40~470


def duty_shield(uid, rim=7, icons=True, icon_s=0.86, centre="chevron"):
    """네 칸 방패(shield_path 좌표 58~342 × 40~470) + 가운데 암록 원.
    centre='chevron'(기본, 예전 그림: 아래로 향한 갈매기 1) | 'pillar'(2B 팔각 기둥, 높이 = 원 지름의 0.8배)."""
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
    g.append(f'<circle cx="200" cy="{DUTY_DIV_Y}" r="{DUTY_R}" fill="{AMROK}" stroke="{GF}" stroke-width="6"/>')
    if centre == "pillar":
        rp = 0.8 * 2 * DUTY_R / 1.3                   # 기둥 높이 1.3r = 원 지름 × 0.8
        g.append(f'<g transform="translate(200,{DUTY_DIV_Y})">{pillar(rp)}</g>')
    else:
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


def shield_at(uid, cx, cy, size, rim=7, icon_s=0.86):
    """네 책무 방패(가운데 기둥)를 (cx, cy) 가운데, 키(세로) = size px로. 반환 (defs, svg)."""
    clip, sh = duty_shield(uid, rim=rim, icon_s=icon_s, centre="pillar")
    k = size / SHIELD_H
    return clip, f'<g transform="translate({cx:.1f},{cy:.1f}) scale({k:.5f}) translate(-200,{-SHIELD_CY})">{sh}</g>'


def fig_2D():
    defs = gold_grad() + TWILL
    g = []
    # 방패 + 리본 묶음(왼쪽). 칸 이름은 리본 글과 겹쳐 지우고 리본 글만 둔다.
    S = 1.36
    RW = 520                                         # 리본 폭(글 약 450px + 양옆 35)
    SX = 24 + 46 + RW / 2                            # 리본 꼬리 왼쪽 끝 = 24
    SY = round((H - (430 * S + 52)) / 2 + 215 * S)
    clip, sh = duty_shield("d2s", centre="pillar")
    defs += clip
    g.append(f'<g transform="translate({SX},{SY}) scale({S}) translate(-200,-255)">{sh}</g>')
    g.append(ribbon(SX, SY + (470 - 255) * S + 10, RW, 56, "전투지휘 · 전투기술 · 기능전문 · 전통계승", 28))

    # 비교 판(오른쪽, 2×2): 왼쪽 열 = 방패, 오른쪽 열 = 2B. 위 줄 = 같은 지름 60px(20mm, 글 '20mm로 줄이면'),
    # 아래 줄 = 180px(60mm, 같은 1mm = 3px). 바탕은 재킷 흑녹. 판 아래 글은 열마다 결론: 방패 열 밑 '2D는 행사·증서용(60mm 이상)'
    # (두 줄, '60mm'가 바로 위 큰 방패의 크기를 알려 줌), 2B 열 밑 '겉 핀은 2B'. 줄 머리에 결론을 두면 한 줄에 든 2B까지
    # 가리키는 것처럼 읽혀(재검토) 열 아래로 옮겼다.
    PX0, PX1 = 690, 1176
    PC = (PX0 + PX1) / 2
    CL, CR = PC - 120, PC + 120                      # 두 열 가운데
    # 오른쪽 묶음(첫 글 위 끝 top+9 ~ 끝 글 기준선 top+480)의 가운데를 방패 가운데 높이(SY)에
    top = SY - 245
    g.append(text(PC, top + 30, "20mm로 줄이면", 28, 800, INK, "middle"))
    r1y, r1h = top + 48, 96
    g.append(tile(PX0, r1y, PX1 - PX0, r1h, DEEP, 16))
    c1 = r1y + r1h / 2
    d1, s1 = shield_at("d2s60", CL, c1, 60)
    defs += d1
    g.append(s1)
    g.append(f'<g transform="translate({CR},{c1 + 1})">{wreath_pillar_mark(60 / WP_SPAN)}</g>')
    r2y, r2h = r1y + r1h + 24, 232
    g.append(tile(PX0, r2y, PX1 - PX0, r2h, DEEP, 16))
    c2 = r2y + r2h / 2
    d2, s2 = shield_at("d2s180", CL, c2, 180)
    defs += d2
    g.append(s2)
    g.append(f'<g transform="translate({CR},{c2 + 3})">{wreath_pillar_mark(180 / WP_SPAN)}</g>')
    ty = r2y + r2h + 46
    g.append(lines(CL, ty, [("2D는 행사·증서용", 28, 800, INK), ("(60mm 이상)", 28, 800, INK)], gap=38))
    g.append(text(CR, ty, "겉 핀은 2B", 28, 800, AMROK, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


FIGS = {
    "2A_jungchu_mark": fig_2A,
    "2B_wreath_mark": fig_2B,
    "2C_color_code": fig_2C,
    "2D_four_duties": fig_2D,
}


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    for key in sys.argv[1:] or list(FIGS):
        p = os.path.join(OUT_DIR, key + ".svg")
        with open(p, "w", encoding="utf-8") as f:
            f.write(FIGS[key]())
        print("saved", os.path.relpath(os.path.normpath(p), os.path.normpath(REPO)))
