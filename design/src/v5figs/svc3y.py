"""③ 3S 소매 근속 수장 · 3년 근속 장식 — 토론용 옵션 보고서 벡터 도식과 다른 그림이 쓰는 부품.

  python3 design/src/v5figs/svc3y.py [key ...]   → design/v5/<key>.svg
  (key: 3S_variants 3S_ladder 3S_sleeve_view 3S_history 3S_how_swap)

캔버스 1200×750, 흰 바탕, 그림 안 제목 없음, 글자 26px 이상. 화면 왼쪽 = 착용자 오른쪽.
공용 부품(gen_options_v5, cat1, cat2, cat3new, svcnew)은 고치지 않고 가져다 쓰기만 한다.

API — 다른 그림에서 가져다 쓰는 함수(모두 SVG 문자열, 장식·휘장은 (0,0) 가운데):
  defs_3y()                  gGold(금 그라데이션) + gSilver(은 그라데이션). 그림 defs에 한 번 넣는다.
  STEPS                      (3, 6, …, 30) — 10단계. 30년에 10번 바꾼다.
  tier_of(years)             → (단계 1~4, 송이 1~3), 3년 미만은 None.
                             1 = 3·6·9년 은색 | 2 = 12·15·18년 금색 | 3 = 21·24·27년 금색 + 암록 바탕 | 4 = 30년 + 바깥 테
  TIER_NAME[단계]            그림 라벨용 이름.
  ornament(years, D)         근속 장식 = 정근장(4라운드에 이름을 되살림, 3년마다 바꿔 끼우는 둥근 메달). D = 지름(px).
                             30년은 바깥 테까지 약 D×1.14. 테(은/금, 21년부터 조금 굵게, 안쪽 비탈·반사광) · 바탕(흑색/암록,
                             21년부터 햇살 무늬) · 무궁화 잎 관 · 가운데 팔각 기둥(2B, cat2.pillar = 다듬은 기둥)
                             · 잎 관 아래 매듭 자리 금 송이 1·2·3(은색 단계도 송이는 금: 은색 무궁화 1~3개는 영관 계급장과
                             같은 체계라 피함). 30년 바깥 테 가장자리에 톱니.
  chest_badge_3y(years, D)   3E 3년판 가슴 근속 휘장 = 같은 메달(같은 물건, 자리만 다름). 지름 32mm(30년 약 36mm) [제안값].
  band_3s(x0, x1, yc, h, years=None, cx=None, D=None, vines=True, seat_mark=True)
                             3S-가 통합형(4라운드 결정) 띠: 암록 + 위아래 금 테 2mm + 무궁화 잎 줄기 자수(물결 줄기 + 마주 난
                             잎 짝, 잎 끝이 가운데를 향함) + 가운데 정근장(아래 옅은 그림자). years가 3 미만이면 장식 대신
                             작은 기둥 자수(장식 자리)만. h = 띠 폭(28mm에 해당하는 px). 잎 줄기는 장식이 있든 없든 같다.
  center_3s(years, h, D)     띠 가운데 한 칸: 정근장 + 그림자, 또는 1~2년차 자리 기둥(jacket_cuff_3s도 씀).
  vine(cx, xb, yc, h, ...)   잎 줄기 자수 한쪽(가운데 cx → 띠 끝 xb).
  band_split(...)            3S-나 분리형: 지금 금 수장(무궁화 1줄) 그대로 + 띠 위 8mm에 근속 장식.
  band_tier(...)             3S-다 띠 교체형: 띠 전체가 단계 색(바탕·테·잎)을 갖고 가운데 잎 관 + 기둥 + 송이를 자수.
  jacket_cuff_3s(uid, years) 재킷 정면도(gen_options_v5.jacket_front 좌표) 양 소매 덧그림 → (defs, svg).
                             jacket_front(cuff='none')와 함께 쓴다. 장식은 띠 가운데(정면도에서 보이는 소매 앞면 가운데).
치수 [제안값]: 띠 폭 28mm(지금 수장과 같음), 금 테 2mm, 장식 32mm(30년 약 36mm), 송이 약 5mm, 소매 끝에서 7cm.
제미나이 검토(2026-12) 뒤 고침: 장식 30→32mm(띠보다 확실히 크게), 송이 4→5mm, 금 테 3→2mm(멀리서 '금 줄 2개'로
읽힐 위험을 줄임), 잎 줄기 조금 풍성하게, 21년부터 테 1.1→1.9mm(흑색 바탕 2단계와 암록 바탕 3단계를 멀리서도 가르게).
4라운드(2026-12-10): 다듬은 팔각 기둥 + 송이 매듭 자리(pillar.json), 잎 줄기를 곧은 줄기 + 굵은 잎에서 가는 물결 줄기 +
새틴 두 결 잎(잎 끝이 장식을 향함, 장식과 첫 잎 사이 4.5mm)으로, 메달 테에 비탈·반사광·그늘, 띠 위 그림자,
21년부터 햇살 무늬, 30년 테 톱니, 1~2년차 자리 기둥 둘레 여백 넓힘(제미나이 눈가림 비교: 새 안이 더 낫다, 고칠 점 반영).
새 그림 3S_how_swap(통합형 결정 · 띠 교체형 참고), 3S_variants는 통합형 '결정' · 나머지 '참고'로 다시 그림.
4라운드 그림 맞춤(① 1A 결정 = 부사관 정복만 흑색): 3S 그림의 부사관 소매·띠 견본은 흑색 바탕으로 그린다(3S_variants·3S_ladder
견본, 3S_history '제안' 칸, 3S_how_swap). 3S_sleeve_view의 부사관 남군·여군은 결정한 1A 모습(base1.nco_1a: 흑색 + 암록 위 칼라·
견장대 + 금 계급장 + 와인색 넥타이)이고 여군은 W1(여성 맞춤 재단 + 남군과 같은 가슴 뚜껑, place5.women_w1). 장교 소매와
3S_history의 옛·지금 소매는 흑녹 그대로다. tile()·sleeve_close()의 기본 바탕(흑녹)은 다른 그림(3E·4D 등)이 쓰므로 바꾸지 않고
부를 때 바탕을 준다.
4라운드 최종 확인(2026-12-10): 3S_variants 나 칸 부제 '지금 금 수장 + 위에 장식' → '… 위에 정근장'(③ Q7 이름 되살림).
"""
import os, sys  # noqa: E401
import math

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from gen_options_v5 import *  # noqa: E402,F401,F403
from gen_options_v5 import _sleeve_quad  # noqa: E402  (밑줄 이름은 * 로 들어오지 않음)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cat2 import pillar  # noqa: E402  (2B 팔각 기둥, 읽기만)
from svcnew import wreath as svc_wreath, flower, silver_grad, SILVER, SILVER_D  # noqa: E402  (읽기만)
from cat3new import jacket_view, note, text_w  # noqa: E402  (읽기만)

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
RIM, RIM3, RK, PK, PDY = .07, .12, .76, .92, -.14   # 테 굵기/R(1·2단계, 3·4단계), 잎 관 반지름/(R-테), 기둥 배율, 기둥 옮김/r
LEAVES, START = 5, 222                           # 잎 관: 한쪽 5장, 아래쪽 끝 222°(두 끝 사이가 송이 매듭 자리)
FL_ARC, FL_R, FL_STEP = .93, .24, 28             # 송이(매듭 자리): 잎 관 아래 호(0.93r) 위, 반지름 0.24r(32mm 장식에서 지름 약 5mm), 28° 간격
KNOT_GAP, STEM_W, STEM_MIN = .035, .05, .10      # 송이 둘레 여백(바탕색, 32mm에서 약 0.4mm) · 매듭 줄기 굵기 · 줄기를 그릴 최소 길이(r 배수)
RING = .14                                       # 30년 바깥 테 굵기/R → 바깥 지름 약 D×1.14(32mm → 약 36mm)
BEZEL, GUIL, KNURL = .40, 72, 120                # 테 안쪽 비탈 폭/테 · 21년부터 바탕 햇살 무늬(기요셰) 줄 수 · 30년 바깥 테 톱니 수
# 잎 줄기(띠 폭 h 배수, 4라운드 다듬기): 잎 길이·반폭·벌어진 각(°)·짝 간격·줄기 굵기·물결 높이·장식 가장자리에서 첫 잎 끝까지·줄기 시작
VINE_L, VINE_W, VINE_ANG, VINE_STEP, VINE_STEM = .28, .084, 30, .47, .026
VINE_WAVE, VINE_GAP, VINE_S0 = .042, .16, .54
LEAF_LIGHT, LEAF_LIGHT_S = "#D8B85E", "#DADDE0"  # 잎 밝은 쪽(새틴 자수 두 결): 금 · 은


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


# ───────────────────────── 송이 매듭 자리(4라운드: 다듬은 기둥과 함께 정함) ─────────────────────────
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


def flower_pts(n, r):
    """송이 n개 자리(잎 관 아래 매듭 자리): FL_ARC·r 호 위, FL_STEP° 간격, 가운데가 바로 아래. (0,0) = 잎 관 가운데."""
    out = []
    for k in range(n):
        a = math.radians(90 + FL_STEP * (k - (n - 1) / 2))
        out.append((FL_ARC * r * math.cos(a), FL_ARC * r * math.sin(a)))
    return out


def knot(r, n, fill, field, fl_fill="url(#gGold)", fl_stroke=GOLD_D):
    """매듭 자리: 잎 관 두 끝(START°)에서 맨 바깥 송이까지 금속 줄기(STEM_W·r) + 송이 둘레 여백(KNOT_GAP·r, 바탕색) + 송이 n개.
    반환 (줄기, 여백 + 송이) — 줄기는 기둥보다 먼저, 송이는 나중에 그린다. 줄기가 송이 여백에 가려 보이는 길이가
    STEM_MIN·r보다 짧으면(송이 3개 단계: 약 0.05r) 줄기를 그리지 않는다(작은 토막이 티처럼 보이지 않게, 4라운드 검토)."""
    fl = flower_pts(n, r)
    fr = r * FL_R
    halo_r = fr * 1.07 + KNOT_GAP * r            # 송이 + 여백 바깥 반지름(대략: 꽃잎 끝 1.02rf + 선 굵기)
    stems = []
    for side in (-1, 1):
        a0 = math.radians(START if side < 0 else 180 - START)
        x0, y0 = r * math.cos(a0), -r * math.sin(a0)
        fx, fy = min(fl) if side < 0 else max(fl)
        if math.hypot(fx - x0, fy - y0) - halo_r < STEM_MIN * r:
            continue
        a1 = math.radians(270 + side * (FL_STEP / 2 * (n - 1) + 9))
        sweep = 0 if side < 0 else 1
        stems.append(f'<path d="M{x0:.2f},{y0:.2f} A{r:.2f},{r:.2f} 0 0 {sweep} '
                     f'{FL_ARC * r * math.cos(a1):.2f},{-FL_ARC * r * math.sin(a1):.2f}" fill="none" stroke="{fill}" '
                     f'stroke-width="{r * STEM_W:.2f}" stroke-linecap="round"/>')
    tops = [flower_halo(x, y, fr, field, KNOT_GAP * r) for x, y in fl]
    tops += [flower(x, y, fr, fl_fill, fl_stroke) for x, y in fl]
    return "".join(stems), "".join(tops)


# ───────────────────────── 근속 장식(메달) ─────────────────────────
def glint(r, a0, a1, w, op, color="#FFFFFF"):
    """가운데 (0,0) 원호(a0 → a1°, 수학 각도·반시계): 테 반사광(흰색)·테 밑 그늘(검정). 새 그라데이션 없이 불투명도로만."""
    x0, y0 = r * math.cos(math.radians(a0)), -r * math.sin(math.radians(a0))
    x1, y1 = r * math.cos(math.radians(a1)), -r * math.sin(math.radians(a1))
    return (f'<path d="M{x0:.2f},{y0:.2f} A{r:.2f},{r:.2f} 0 0 0 {x1:.2f},{y1:.2f}" fill="none" stroke="{color}" '
            f'stroke-width="{w:.2f}" stroke-linecap="round" stroke-opacity="{op}"/>')


def ornament(years, D):
    """근속 장식: 둥근 메달(가운데 0,0, 지름 D). 바탕을 꽉 채워 띠의 금 테가 메달 뒤로 숨게 한다.
    1·2단계 바탕은 흑색: 암록 띠 위에서 3단계('암록 바탕')로 바뀌는 것이 보이게 하려고 둔다.
    3·4단계는 테를 조금 굵게(RIM3): 암록 바탕은 멀리서 흑색과 잘 갈리지 않아 금 면적으로 한 번 더 가른다.
    안쪽(잎 관·기둥·송이) 크기는 모든 단계가 같다.
    4라운드 다듬기(제미나이 눈가림 비교 뒤): 테 안쪽 비탈(BEZEL, 거꾸로 된 그라데이션) + 테·바탕 사이 가는 선 + 왼쪽 위 반사광
    + 테 밑 그늘로 도드라진 금속 테를 보인다. 21년부터 바탕에 햇살 무늬(기요셰, 반투명 에나멜 밑), 30년 바깥 테 가장자리에
    톱니(널링). 새 그라데이션 id 없이 gGold·gSilver와 불투명도만 쓴다(cat4 그림 defs에는 이 둘만 있다)."""
    tn = tier_of(years)
    if not tn:
        return ""
    t, n = tn
    fill, st = metal(t)
    field = BLACK if t <= 2 else AMROK
    R = D / 2
    rim = R * (RIM3 if t >= 3 else RIM)
    g = []
    if t == 4:                                   # 30년: 바깥 금 테('완성') + 안쪽 비탈 + 바깥 가장자리 톱니(널링)
        ring = R * RING
        g.append(f'<circle r="{R + ring / 2:.2f}" fill="none" stroke="url(#gGold)" stroke-width="{ring:.2f}"/>')
        g.append(f'<circle r="{R + ring * .15:.2f}" fill="none" stroke="url(#gGold)" stroke-width="{ring * .30:.2f}" '
                 f'transform="rotate(180)"/>')
        ticks = []
        for i in range(KNURL):
            a = 2 * math.pi * i / KNURL
            c, s = math.cos(a), math.sin(a)
            ticks.append(f"M{(R + ring * .62) * c:.2f},{(R + ring * .62) * s:.2f} L{(R + ring * .98) * c:.2f},{(R + ring * .98) * s:.2f}")
        g.append(f'<path d="{" ".join(ticks)}" stroke="{GOLD_D}" stroke-width="{R * .012:.2f}" stroke-opacity=".55"/>')
        g.append(f'<circle r="{R + ring:.2f}" fill="none" stroke="{GOLD_D}" stroke-width="{R * .02:.2f}"/>')
        g.append(glint(R + ring * .62, 108, 172, R * .024, .42))
    g.append(f'<circle r="{R - rim / 2:.2f}" fill="{field}" stroke="{fill}" stroke-width="{rim:.2f}"/>')
    if t >= 3:                                   # 21년부터: 반투명 암록 에나멜 밑 햇살 무늬(기요셰) — 검정 불투명 바탕과 한 번 더 가른다
        rays = []
        for i in range(GUIL):
            a = 2 * math.pi * (i + .5) / GUIL
            c, s = math.cos(a), math.sin(a)
            rays.append(f"M{R * .06 * c:.2f},{R * .06 * s:.2f} L{(R - rim) * c:.2f},{(R - rim) * s:.2f}")
        g.append(f'<path d="{" ".join(rays)}" stroke="#FFFFFF" stroke-width="{R * .010:.2f}" stroke-opacity=".10"/>')
    bw = rim * BEZEL                             # 테 안쪽 비탈: 같은 그라데이션을 거꾸로(빛 반대쪽이 밝음) → 도드라진 테
    g.append(f'<circle r="{R - rim + bw / 2:.2f}" fill="none" stroke="{fill}" stroke-width="{bw:.2f}" transform="rotate(180)"/>')
    g.append(f'<circle r="{R - rim:.2f}" fill="none" stroke="{st}" stroke-width="{R * .014:.2f}"/>')
    g.append(glint(R - rim - R * .025, 25, 155, R * .05, .22, "#000000"))   # 테 밑 바탕 그늘(위쪽)
    g.append(f'<circle r="{R:.2f}" fill="none" stroke="{st}" stroke-width="{R * .02:.2f}"/>')
    g.append(glint(R - rim * .32, 112, 168, R * .02, .5))                   # 테 왼쪽 위 반사광
    r = R * (1 - RIM) * RK
    g.append(svc_wreath(r, fill, st, leaves=LEAVES, start=START))
    stems, flowers = knot(r, n, fill, field)
    g.append(stems)
    g.append(f'<g transform="translate(0,{PDY * r:.2f})">{pillar(r, fill, st, k=PK)}</g>')
    g.append(flowers)
    return "".join(g)


def chest_badge_3y(years, D):
    """3E 3년판 가슴 근속 휘장(가운데 0,0, 지름 D): 소매 근속 장식과 같은 메달 — 같은 물건을 가슴에 단다.
    잎 관 + 팔각 기둥 + 색 4단계 + 송이 1·2·3, 30년은 바깥 테. 지름 32mm(30년 약 36mm) [제안값]."""
    return ornament(years, D)


# ───────────────────────── 띠(수장) 세 가지 ─────────────────────────
def leaf_paths(L, Wd, teeth=3):
    """무궁화 잎(gen_assets.mugung_leaf와 같은 모양, 좌표만 소수 둘째 자리) → (잎 전체, 위쪽 반). 잎자루 (0,0) → 잎끝 (L,0)."""
    n = teeth * 2
    up = []
    for k in range(n + 1):
        s = k / n
        w = Wd * (math.sin(math.pi * s) ** 0.72) * (1 - 0.28 * s)
        if 0 < k < n and k % 2 == 1:
            w *= 1.2
        up.append((s * L, -w))
    full = up + [(x, -y) for x, y in reversed(up[1:-1])]
    return ("M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in full) + " Z",
            "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in up) + " Z")


def vine(cx, xb, yc, h, D=None, fill=GOLD_P, stroke=GOLD_D, light=LEAF_LIGHT, rc=None, s0=None, gap=None):
    """잎 줄기 자수(띠에 한 번 박는 부분): 가운데 cx에서 띠 끝 xb 쪽으로. 가는 물결 줄기 + 마주 난 무궁화 잎 짝.
    잎 끝은 가운데(장식)를 향한다. 잎 짝은 줄기가 가운데 줄을 지나는 자리에 놓고 줄기 기울기를 따른다(첫 짝까지는 곧게).
    잎은 새틴 자수 두 결(밝은 쪽 light + 가운데 잎맥). 첫 짝의 잎 끝은 장식 가장자리(rc, 기본 D/2)에서 gap(기본 VINE_GAP·h)
    띄운다. 줄기는 가운데에서 s0(기본 VINE_S0·h = 장식 밑에 숨는 거리)부터: 장식이 있든 없든(1~2년차 자리 기둥) 같은 자수다."""
    D = D or h * ORN_MM / BAND_MM
    rc = D / 2 if rc is None else rc
    s0 = VINE_S0 * h if s0 is None else s0
    gap = VINE_GAP * h if gap is None else gap
    d = 1 if xb > cx else -1
    L, Wd, step, amp = VINE_L * h, VINE_W * h, VINE_STEP * h, VINE_WAVE * h
    first = rc + gap + L * math.cos(math.radians(VINE_ANG))     # 첫 잎 짝 자리(가운데에서 거리)
    u_end = abs(xb - cx)
    n = max(2, int((u_end - s0) / (h * .04)))
    pts = []
    for i in range(n + 1):
        u = s0 + (u_end - s0) * i / n
        pts.append((cx + d * u, yc + (amp * math.sin(math.pi * (u - first) / step) if u > first else 0)))
    g = ['<path d="M' + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + f'" stroke="{fill}" '
         f'stroke-width="{h * VINE_STEM:.2f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>']
    full, half = leaf_paths(L, Wd)
    sw = max(.25, h * .010)
    base = 180 if d > 0 else 0                   # 잎 끝이 가운데 쪽
    k = 0
    while first + k * step - L <= u_end:
        x = cx + d * (first + k * step)
        tilt = math.degrees(math.atan(amp * math.pi / step * math.cos(math.pi * k))) * d
        for s in (-1, 1):
            phi = base + s * VINE_ANG + tilt
            flip = ' transform="scale(1,-1)"' if math.cos(math.radians(phi)) < 0 else ""   # 밝은 쪽 = 위를 보는 반
            g.append(f'<g transform="translate({x:.2f},{yc:.2f}) rotate({phi:.1f})">'
                     f'<path d="{full}" fill="{fill}" stroke="{stroke}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
                     f'<path d="{half}" fill="{light}"{flip}/>'
                     f'<path d="M{L * .05:.2f},0 L{L * .82:.2f},0" stroke="{stroke}" stroke-width="{sw:.2f}" '
                     f'stroke-linecap="round"/></g>')
        k += 1
    return "".join(g)


def seat(h, fill=GOLD_P, stroke=GOLD_D):
    """1~2년차 장식 자리: 띠 가운데 작은 팔각 기둥 자수(가운데 0,0). 3년차부터 근속 장식이 이 자리를 덮는다."""
    return pillar(h * .46, fill, stroke)


def center_3s(years, h, D=None):
    """띠 가운데(0,0): 3년부터 근속 장식 + 아래 옅은 그림자(띠 위에 따로 끼운 금속 물건으로 보이게), 1~2년차는 자리 기둥 자수."""
    D = D or h * ORN_MM / BAND_MM
    tn = tier_of(years)
    if not tn:
        return seat(h)
    rr = D / 2 * (1 + RING if tn[0] == 4 else 1)
    return f'<circle cx="{rr * .03:.2f}" cy="{rr * .06:.2f}" r="{rr:.2f}" fill="#000000" fill-opacity=".30"/>' + ornament(years, D)


def band_3s(x0, x1, yc, h, years=None, cx=None, D=None, vines=True, seat_mark=True):
    """3S-가 통합형(결정): 암록 띠 + 위아래 금 테(안쪽 가는 바느질 선) + 잎 줄기 + 가운데 근속 장식(정근장).
    띠는 상의마다 한 번 박고, 3년마다 가운데 장식만 빼고 끼운다. years가 3 미만이면 자리 기둥(seat_mark=False면 비움)."""
    cx = (x0 + x1) / 2 if cx is None else cx
    D = D or h * ORN_MM / BAND_MM
    gl = h * EDGE_MM / BAND_MM
    g = [f'<rect x="{x0:.2f}" y="{yc - h / 2:.2f}" width="{x1 - x0:.2f}" height="{h:.2f}" fill="{AMROK}"/>',
         f'<rect x="{x0:.2f}" y="{yc - h / 2:.2f}" width="{x1 - x0:.2f}" height="{gl:.2f}" fill="{GOLD_P}"/>',
         f'<rect x="{x0:.2f}" y="{yc + h / 2 - gl:.2f}" width="{x1 - x0:.2f}" height="{gl:.2f}" fill="{GOLD_P}"/>']
    for yy in (yc - h / 2 + gl, yc + h / 2 - gl):
        g.append(f'<path d="M{x0:.2f},{yy:.2f} L{x1:.2f},{yy:.2f}" stroke="{GOLD_D}" stroke-width="{h * .012:.2f}" stroke-opacity=".8"/>')
    if vines:
        g.append(vine(cx, x0, yc, h, D))
        g.append(vine(cx, x1, yc, h, D))
    if tier_of(years) or seat_mark:
        g.append(f'<g transform="translate({cx:.2f},{yc:.2f})">{center_3s(years, h, D)}</g>')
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
    r = (h - 2 * gl) * .38                       # 잎 관(위 -1.18r ~ 송이 아래 1.15r)이 테 사이에 들어가는 크기(28mm 띠: 위아래 약 1.3mm 여백)
    light = LEAF_LIGHT_S if t == 1 else LEAF_LIGHT
    for xb in (x0, x1):                          # 잎 줄기: 잎 관 옆(r)에서 시작, 첫 잎 끝은 잎 관 바깥(1.21r)에서 0.08h
        g.append(vine(cx, xb, yc, h, fill=flat, stroke=flat_d, light=light, rc=r * 1.21, s0=r, gap=h * .08))
    stems, flowers = knot(r, n, flat, ground, GOLD_P, GOLD_D)
    e = [svc_wreath(r, flat, flat_d, leaves=LEAVES, start=START), stems,
         f'<g transform="translate(0,{PDY * r:.2f})">{pillar(r, flat, flat_d, k=PK)}</g>', flowers]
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
        g.append(f'<g transform="{tr}">{center_3s(years, hh)}</g>')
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
    """세 가지 비교(4라운드): 가 통합형 = 결정(초록 테), 나·다 = 참고(흐리게). 3S_how_swap이 결정 까닭을 보인다."""
    defs = defs_3y()
    g = []
    K, Y_SL = 1.45, 112
    CXS = (200, 600, 1000)
    cols = [("가 · 통합형 (결정)", "띠 고정 · 정근장만 바꿈", band_3s),
            ("나 · 분리형 (참고)", "지금 금 수장 + 위에 정근장", band_split),
            ("다 · 띠 교체형 (참고)", "3년마다 띠를 통째로", band_tier)]
    g.append(f'<rect x="14" y="10" width="372" height="648" rx="18" fill="none" stroke="{AMROK}" stroke-width="2.5"/>')
    TW, TH, TG, MB = 80, 92, 8, 32               # 작은 견본 칸 폭·높이·사이, 견본 띠 폭
    for i, (title, sub, fn) in enumerate(cols):
        cx = CXS[i]
        g.append(text(cx, 50, title, 30, 800, INK if i == 0 else MUTED, "middle"))
        g.append(text(cx, 88, sub, 26, 700, MUTED, "middle"))
        clip, body, _ = sleeve_close(f"v{i}", cx - 100 * K, Y_SL, K,
                                     lambda yc, bh, fn=fn: fn(-10, 210, yc, bh, 15, cx=100), base=BLACK)
        defs += clip
        col = [body]
        # 3·12·21·30년 작은 견본(멀리서 보이는 색 단계)
        x0 = cx - (4 * TW + 3 * TG) / 2
        ty = 498
        for j, yv in enumerate((3, 12, 21, 30)):
            tx = x0 + j * (TW + TG)
            tcx = tx + TW / 2
            yc = ty + TH - 8 - MB / 2 if fn is band_split else ty + TH / 2
            c, b = tile(f"v{i}t{j}", tx, ty, TW, TH, fn(tx - 2, tx + TW + 2, yc, MB, yv, cx=tcx), rx=8, fill=BLACK)
            defs += c
            col.append(b)
        g.append("".join(col) if i == 0 else f'<g opacity=".55">{"".join(col)}</g>')
        g.append(text(cx, ty + TH + 40, "3 · 12 · 21 · 30년", 26, 700, MUTED, "middle"))
    g.append(text(600, 714, "모두 양 소매 · 소매 끝에서 7cm · 남녀 같은 자리", 26, 700, INK, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 그림 2: 결정안(통합형) 10단계 ─────────────────────────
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
                c, b = tile(f"L{yv}", tx, ty, TW, TH, band_3s(tx - 2, tx + TW + 2, ty + TH / 2, BH, yv, cx=tx + TW / 2),
                            fill=BLACK)
                defs += c
                g.append(b)
                g.append(text(tx + TW / 2, ty + TH + 42, f"{yv}년", 28, 800, INK, "middle"))
            x += gw + GGAP
    # 1~2년차: 띠만(장식 자리) — 30년 칸과 떨어뜨려 맨 오른쪽 칸 줄에
    g2 = x_start + 3 * (TW + GAP) - GAP + GGAP           # 둘째 묶음(12년·30년 칸) 왼쪽 끝
    tx = g2 + 2 * (TW + GAP)                              # 18년 칸 아래
    ty = 384 + 26
    c, b = tile("L0", tx, ty, TW, TH, band_3s(tx - 2, tx + TW + 2, ty + TH / 2, BH, None, cx=tx + TW / 2), fill=BLACK)
    defs += c
    g.append(b)
    g.append(text(tx + TW / 2, ty + TH + 42, "1~2년 · 띠만", 28, 800, MUTED, "middle"))
    sx = (g2 + TW + tx) / 2                               # 30년 칸과 1~2년 칸 사이
    g.append(f'<path d="M{sx:.1f},{ty - 6:.1f} L{sx:.1f},{ty + TH + 50:.1f}" stroke="{BRK}" stroke-width="2" stroke-dasharray="6 6"/>')
    g.append(note(W / 2, 712, "멀리서는 색 4단계 · 가까이서는 송이 1·2·3"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 그림 3: 남군·여군·장교 소매 ─────────────────────────
def fig_3S_sleeve_view():
    from base1 import nco_1a, WINE    # 읽기만(결정한 1A 모습·넥타이 색). base1이 이 모듈을 불러 쓰므로 함수 안에서 불러온다
    from place5 import women_w1       # 읽기만(여군 W1 재단·가슴 뚜껑). place5도 이 모듈을 불러 쓴다
    defs = defs_3y()
    g = []
    S, WIN, TOP = 0.66, (226, 86, 774, 690), 80
    CX = (200, 600, 1000)
    rank_o = officer_board_content("dia", 3, .55)       # 위관(대위) 은색 다이아몬드 3개
    yb = TOP + (583 - WIN[1]) * S                        # 수장 띠 높이(재킷 y≈583)의 화면 y
    g.append(f'<path d="M8,{yb:.1f} L1192,{yb:.1f}" stroke="{BRK}" stroke-width="2" stroke-dasharray="8 7"/>')
    heads = ("장교 · 위관 (지금)", "부사관 · 남군", "부사관 · 여군")
    for i in range(3):
        uid = f"sv{i}"
        at = (CX[i] - (500 - WIN[0]) * S, TOP)
        if i == 0:
            # 장교 넥타이도 와인색(1_officer_vs_nco와 같음, 법령 선택지 '흑색 또는 와인색'): 넥타이 색이 장교·부사관 차이로 읽히지 않게(4라운드 검토)
            d, b, J = jacket_view(uid, WIN, S, at, base=DEEP, cuff="mugung", tie=WINE, strap_left=rank_o, strap_right=rank_o)
        else:                                            # 부사관: 결정한 1A(흑색 + 암록 위 칼라·견장대 + 금 계급장), 여군은 W1
            cd, cg = jacket_cuff_3s(uid, 15)
            kw, o1a = nco_1a(uid)
            over = cg + o1a
            if i == 2:
                kw.update(chest="none", lower="slant", seams=True)
                over = women_w1(uid, base=BLACK, marks=False) + over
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
        c, bb = tile(f"svi{i}", ix, iy, iw, ih, inner, rx=12, fill=DEEP if i == 0 else BLACK)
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
    heads = [("1983~2017", "정근장 · 3년에 1줄"), ("2017~지금", "수장 · 위관과 같은 1줄"), ("제안", "근속 수장 + 정근장")]
    contents = [lambda yc, bh: old_stripes(100, yc),
                lambda yc, bh: band_mugung(-10, 210, yc, bh, "url(#gGold)", GOLD_D, .5),
                lambda yc, bh: band_3s(-10, 210, yc, bh, 9, cx=100)]
    unders = ["9년 = 가로 줄 3개", "근속 표시 없음", "9년 = 은색 + 송이 3"]
    ybs = []
    for i in range(3):
        cx = CXS[i]
        g.append(text(cx, 50, heads[i][0], 30, 800, INK, "middle"))
        g.append(text(cx, 88, heads[i][1], 26, 700, MUTED, "middle"))
        clip, body, (yc, bh) = sleeve_close(f"h{i}", cx - 100 * K, Y_SL, K, contents[i],
                                            base=BLACK if i == 2 else DEEP)   # 옛·지금 = 흑녹, 제안 = 1A 흑색
        defs += clip
        g.append(body)
        ybs.append(Y_SL + yc * K)
        g.append(text(cx, Y_SL + (SL_H + 8) * K + 46, unders[i], 28, 800, INK, "middle"))
    for i in range(2):
        g.append(arrow(CXS[i] + 100 * K + 22, CXS[i + 1] - 100 * K - 22, ybs[i]))
    g.append(note(CXS[0], Y_SL + (SL_H + 8) * K + 102, "모양·색·자리는 짐작"))
    g.append(text(600, 690, "해군·해병대는 지금도 정근장(3년에 1줄)", 26, 700, MUTED, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 그림 5: 바꿔 다는 법 — 통합형(결정) · 띠 교체형(참고) ─────────────────────────
def curved_arrow(sx0, sy0, cx_, cy_, tx_, ty_, c=GOLD_D, sw=3.4, halo=True):
    """점선 굽은 화살표(cat4.curved_arrow와 같은 모양): (sx0, sy0) → 조절점 (cx_, cy_) → 화살촉 끝 (tx_, ty_).
    흰 테를 둘러 어두운 옷감 위에서도 보이게. halo=False면 흰 테 없이(밝은 금색처럼 검정·흰 바탕 둘 다에서 보이는 색과 함께)."""
    dx_, dy_ = tx_ - cx_, ty_ - cy_
    dl = math.hypot(dx_, dy_)
    dx_, dy_ = dx_ / dl, dy_ / dl
    ex, ey = tx_ - dx_ * 15, ty_ - dy_ * 15
    nx_, ny_ = -dy_, dx_
    d = f"M{sx0:.1f},{sy0:.1f} Q{cx_:.1f},{cy_:.1f} {ex:.1f},{ey:.1f}"
    hl = (f'<path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="{sw + 3:.1f}" stroke-linecap="round" stroke-opacity=".9"/>'
          if halo else "")
    return (hl + f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-dasharray="7 5" stroke-linecap="round"/>'
            f'<path d="M{tx_:.1f},{ty_:.1f} L{ex + nx_ * 8:.1f},{ey + ny_ * 8:.1f} L{ex - nx_ * 8:.1f},{ey - ny_ * 8:.1f} Z" '
            f'fill="{c}" stroke="{"#FFFFFF" if halo else GOLD_D}" stroke-width="1.4" stroke-linejoin="round"/>')


def lifted_medal(years, D, sy=.74):
    """띠에서 빼 든 근속 장식(가운데 0,0): 앞면을 위아래 sy배로 눌러 비스듬히 + 두께 + 뒷면 핀(아래로 나온 짧은 기둥)."""
    R = D / 2
    th, pw = D * .075, D * .08
    edge = mix(GOLD_D, GOLD_P, .35)
    return (f'<rect x="{-pw / 2:.2f}" y="0" width="{pw:.2f}" height="{R * sy + th + R * .42:.2f}" rx="{pw * .35:.2f}" '
            f'fill="{GOLD_P}" stroke="{GOLD_D}" stroke-width="1"/>'
            f'<ellipse cx="0" cy="{R * sy + th + R * .42:.2f}" rx="{pw * .95:.2f}" ry="{pw * .38:.2f}" fill="{GOLD_P}" '
            f'stroke="{GOLD_D}" stroke-width="1"/>'
            f'<ellipse cy="{th:.2f}" rx="{R:.2f}" ry="{R * sy:.2f}" fill="{edge}" stroke="{GOLD_D}" stroke-width="1"/>'
            f'<rect x="{-R:.2f}" y="0" width="{2 * R:.2f}" height="{th:.2f}" fill="{edge}"/>'
            f'<g transform="scale(1,{sy})">{ornament(years, D)}</g>')


def pill(x, y, s, fill, color, size=26, pad=16):
    """글자 알약(왼쪽 x, 글자 기준선 y)."""
    w = text_w(s, size) + pad * 2
    return (f'<rect x="{x:.1f}" y="{y - size * 1.08:.1f}" width="{w:.1f}" height="{size * 1.55:.1f}" rx="{size * .78:.1f}" '
            f'fill="{fill}"/>' + text(x + w / 2, y, s, size, 800, color, "middle")), w


def fig_3S_how_swap():
    """근속 표시를 바꾸는 법: 왼쪽(크게) 통합형 = 결정 — 띠는 상의마다 한 번 박고, 3년마다 가운데 정근장만 빼고 끼움
    (30년: 띠 1번 · 정근장 10개). 오른쪽(작고 흐리게) 띠 교체형 = 참고 — 3년마다 양 소매 띠를 뜯고 다시 박음
    (30년: 박음질 10번 · 옷감 상함). 소매는 흑색(1A)."""
    defs = defs_3y()
    g = []
    # ── 왼쪽: 통합형(결정)
    g.append(f'<rect x="14" y="10" width="750" height="728" rx="18" fill="none" stroke="{AMROK}" stroke-width="2.5"/>')
    hw = text_w("통합형", 32)
    pw_ = pill(0, 0, "결정", AMROK, "#FFFFFF")[1]
    x0 = 389 - (hw + 14 + pw_) / 2
    g.append(text(x0, 64, "통합형", 32, 800, INK))
    g.append(pill(x0 + hw + 14, 62, "결정", AMROK, "#FFFFFF")[0])
    K, SX, SY = 1.62, 210, 266                              # 소매 확대(폭 200 → 324px) 가운데 x, 위 y
    clip, body, (yc, bh) = sleeve_close("hsL", SX - 100 * K, SY, K,
                                        lambda yc, bh: band_3s(-10, 210, yc, bh, None, cx=100), base=BLACK)
    defs += clip
    g.append(body)
    byc, bhh = SY + yc * K, bh * K                          # 띠 가운데·폭(화면)
    D = bhh * ORN_MM / BAND_MM
    g.append(f'<circle cx="{SX}" cy="{byc:.1f}" r="{D / 2:.1f}" fill="none" stroke="#FFFFFF" stroke-opacity=".85" '
             f'stroke-width="2.4" stroke-dasharray="5 4"/>')
    my = 154                                                # 빼 든 장식(15년) 가운데
    g.append(f'<g transform="translate({SX},{my})">{lifted_medal(15, D)}</g>')
    g.append(curved_arrow(SX - D / 2 - 10, byc - 18, SX - D * 1.25, (my + byc) / 2, SX - D / 2 - 8, my + 8,
                          GOLD_P, halo=False))   # 빼고(위로) — 흰 테 없이 금색(검정 소매 위에서 흰 선이 거칠어 보여서)
    g.append(curved_arrow(SX + D / 2 + 10, my + 8, SX + D * 1.25, (my + byc) / 2, SX + D / 2 + 8, byc - 18,
                          GOLD_P, halo=False))   # 끼움(아래로)
    LX = 404
    g.append(text(LX, my + 10, "3년마다 가운데", 28, 800, INK))
    g.append(text(LX, my + 48, "정근장만 빼고 끼움", 28, 800, INK))
    g.append(f'<path d="M{LX - 12},{my + 18} L{SX + D * .62:.1f},{my + 4:.1f}" stroke="{BRK}" stroke-width="2.2"/>')
    g.append(text(LX, byc - 4, "띠는 상의마다", 28, 800, INK))
    g.append(text(LX, byc + 34, "한 번 박음", 28, 800, INK))
    g.append(f'<path d="M{LX - 12},{byc + 4:.1f} L{SX + 100 * K - 22:.1f},{byc:.1f}" stroke="{BRK}" stroke-width="2.2"/>')
    # 30년 동안: 정근장 10개(3·6·…·30년)
    d10, gp = 29, 4.2
    for i, yv in enumerate(STEPS):
        cxm = LX + d10 / 2 + i * (d10 + gp) + (d10 * RING / 2 if yv == 30 else 0)
        g.append(f'<g transform="translate({cxm:.1f},{610})">{ornament(yv, d10)}</g>')
    g.append(note(LX + 166, 694, "30년: 띠 1번 · 정근장 10개", 26, 16))   # 오른쪽 '30년' 알약과 같은 높이
    # ── 오른쪽: 띠 교체형(참고) — 작고 흐리게
    RC = 976
    hw2 = text_w("띠 교체형", 28)
    pw2 = text_w("참고", 26) + 28
    x1 = RC - (hw2 + 12 + pw2) / 2
    g.append(text(x1, 64, "띠 교체형", 28, 800, MUTED))
    g.append(pill(x1 + hw2 + 12, 62, "참고", "#E4E6E3", MUTED, 26, 14)[0])
    K2, SX2, SY2 = 1.08, RC, 270                           # 오른쪽 묶음을 30 올려 아래 알약을 왼쪽과 같은 높이로
    def holes(yc, bh):
        out = [f'<rect x="-10" y="{yc - bh / 2:.1f}" width="220" height="{bh:.1f}" fill="none" stroke="#FFFFFF" '
               f'stroke-opacity=".35" stroke-width="1.4" stroke-dasharray="5 5"/>']
        for yy in (yc - bh / 2 + 2.5, yc + bh / 2 - 2.5):
            out += [f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="1.5" fill="#FFFFFF" fill-opacity=".75"/>' for x in range(-6, 214, 7)]
        return "".join(out)
    clip2, body2, (yc2, bh2) = sleeve_close("hsR", SX2 - 100 * K2, SY2, K2, holes, base=BLACK)
    defs += clip2
    byc2 = SY2 + yc2 * K2
    bw2 = 200 * K2 + 30
    lb = band_tier(-bw2 / 2, bw2 / 2, 0, bh2 * K2, 12)
    defs += f'<clipPath id="hsRb"><rect x="{-bw2 / 2:.1f}" y="{-bh2 * K2 / 2:.1f}" width="{bw2:.1f}" height="{bh2 * K2:.1f}" rx="6"/></clipPath>'
    lifted = (f'<g transform="translate({RC + 18},{148}) rotate(-7)"><rect x="{-bw2 / 2 + 3:.1f}" y="{-bh2 * K2 / 2 + 5:.1f}" '
              f'width="{bw2:.1f}" height="{bh2 * K2:.1f}" rx="6" fill="#000000" fill-opacity=".18"/>'
              f'<g clip-path="url(#hsRb)">{lb}</g></g>')
    g.append(f'<g opacity=".7">{body2}{lifted}'
             f'{curved_arrow(RC - 70, byc2 - 6, RC - 150, 206, RC - 86, 166, MUTED)}</g>')
    g.append(text(RC, 610, "3년마다 양 소매 띠를", 26, 700, MUTED, "middle"))
    g.append(text(RC, 646, "뜯고 다시 박음", 26, 700, MUTED, "middle"))
    g.append(note(RC, 694, "30년: 박음질 10번 · 옷감 상함", 26, 16))
    return svg(W, H, "".join(g), defs, bg=PAPER)


FIGS = {"3S_variants": fig_3S_variants, "3S_ladder": fig_3S_ladder,
        "3S_sleeve_view": fig_3S_sleeve_view, "3S_history": fig_3S_history, "3S_how_swap": fig_3S_how_swap}

if __name__ == "__main__":
    keys = sys.argv[1:] or list(FIGS)
    os.makedirs(OUTDIR, exist_ok=True)
    for k in keys:
        with open(os.path.join(OUTDIR, f"{k}.svg"), "w", encoding="utf-8") as f:
            f.write(FIGS[k]())
        print("wrote", k)
