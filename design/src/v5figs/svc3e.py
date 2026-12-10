import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E402,E702,F403
"""③ 3E 가슴 근속 휘장(대안) — 3E_service_badge. 캔버스 1200×750, 흰 바탕, 그림 안 제목 없음, 글자 26px 이상.

  python3 design/src/v5figs/svc3e.py [key ...]   → design/v5/<key>.svg

3라운드에 다시 그림(3년 근속 체계 · 2B 팔각 기둥 · 3S 추천에 맞춤). 4라운드에 ③ Q1을 3S 소매로 정해 3E는 옵션에서 뺐다
(그림은 기록으로 두고, 메달이 svc3y.chest_badge_3y라 다듬은 기둥·테가 저절로 따라온다).
위 줄: 3년판 휘장 네 단계 예시 3·12·21·30년(은색 → 금색 → 금색 + 암록 바탕 → 바깥 테)을 흑녹 칸 위에 놓고 굵은 회색 화살표로
       잇는다. 화살표 = 하나를 바꿔 단다(쌓지 않음). 휘장 = svc3y.chest_badge_3y(소매 근속 장식과 같은 메달, 가운데 팔각 기둥).
       칸 아래 한 줄 라벨('3년 · 은색' …). 10단계 전체는 3E_3y(svc3e3y.py).
아래 줄: 같은 배율의 가슴 확대 둘(남군 · 여군). 자리는 E1 = 착용자 왼쪽 가슴주머니(몸판) 가운데(화면 오른쪽 가슴).
       지난 그림은 오른쪽 윗주머니 가운데(지금 30년 휘장 자리)였다. 그 자리에 3년마다 바뀌는 휘장을 달면 3년 차 이상 부사관
       거의 모두가 육군 휘장을 떼게 되어(조사 노트 27, 제안자 결정 6 '육군 휘장은 쉽게 빼면 안 됨') 왼쪽으로 옮겼다.
       자리 지도(5B_place_new)의 '3E 대안 자리'와 같다.
       남군 = 약장(왼쪽 주머니 위) · 뚜껑(태극기는 바깥쪽, 단추는 jacket_front 그대로 r 7.5에 반투명 검정만 조금) ·
              뚜껑 아래 주머니 몸판 가운데 휘장(15년 예). 맞주름 두 선은 옅게(휘장이 띠에 매달려 보이지 않게).
       여군 = 지금 상의(가슴 주머니 없음). 약장을 남군과 같은 높이(아랫줄 = 이름표 아랫변 높이, 미 육군 옛 정복 여군 문장 방식)에
              두고, 약장에서 같은 거리 아래 가운데에 같은 휘장. 태극기는 약장 아랫줄 아래 13mm(자리 지도 조각의 W2 문장).
              앞판 세로 절개선(seams)은 휘장 바로 옆을 세로로 지나 휘장에 끈이 달린 것처럼 보여 그리지 않는다.
       두 칸을 가로지르는 금색 점선 둘: 약장 아래 끝 높이(굵게) = '같은 기준점 · 약장', 휘장 가운데 높이(가늘게).
       (첫 시안은 약장 두 줄의 가운데를 지나 '약장 아랫줄에서 잰 거리'와 어긋나 보였다 — 제미나이 검토로 아래 끝에 맞춤)
       오른쪽 끝 세로 치수 화살표(두 점선 사이) = '같은 거리'. 왼쪽 빈자리에 점선 알약 '대안'과 두 줄 설명.
       여군 상의에 가슴 뚜껑을 두는 ① 1E W1을 고르면 여군도 남군과 똑같은 자리다.
옷 색: 지금 흑녹(③은 ①과 따로 내는 부문이라 3B·3C·3S 그림과 같이 옷 색을 바꾸지 않음).
치수[제안값]: 휘장 지름 32mm(30년 약 36mm) — 재킷 도식 1cm ≈ 7.6px로 32mm = 24.3. 지난 그림의 20(약 26mm)은 작게 그린 값이었다.
TAG3·POCKET_CY는 cat2.py(2A~2D)도 읽으므로 이름과 값을 바꾸지 않는다(POCKET_CY = 가슴 주머니 몸판 가운데 높이, 좌우 같음).
svc3y는 함수 안에서 불러온다: svc3y → cat2 → svc3e(TAG3) 순서로 불러오므로 맨 위에서 부르면 순환 import가 된다.
계급장 모양(맨 V·위로 선 갈매기·가로 막대·마름모·맨 별·홀로 선 무궁화 꽃)은 쓰지 않는다(송이는 잎 관 안, 금색).
라벨 11개: 3년 · 은색 / 12년 · 금색 / 21년 · 암록 바탕 / 30년 · 바깥 테, 남군, 여군, 같은 기준점 · 약장, 같은 거리,
대안, 소매 대신 가슴에, 왼쪽 가슴 · 약장 아래(여군 칸에는 주머니가 없어 '주머니 가운데'라 쓰지 않음).
"""
from svcnew import NAME_DASH  # noqa: E402,F401  (예전 이름표 선 색: 다른 그림이 svc3e에서 찾을 수 있게 남겨 둠)
from cat1 import ribbons  # noqa: E402  (읽기만: 약장 = 1E·자리 지도 그림과 같은 모양)
from cat3new import jacket_view  # noqa: E402  (읽기만: 창 자르기 + 재킷 좌표 덧그림)

W, H = 1200, 750
DEEP = COLORS["deepgreen"][1]       # 지금 흑녹 #1E2823(그림 값)
BLACK = COLORS["black"][1]          # #15171A
AMROK = "#2A5034"                   # 육군 공식 상징색 암록색(RGB 42/80/52)
GOLD_P = "#C9A13E"                  # 가는 선용 금색(기준 점선)
ARROW = "#9AA09B"                   # 굵은 회색 화살표(cat3new 3C와 같은 색)
PILL_EDGE = "#9AA19C"               # '대안' 점선 알약 테(자리 지도 5B의 '대안' 알약과 같은 회색)
OUTDIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")
REPO = os.path.join(os.path.dirname(__file__), "..", "..", "..")

# ── 다른 모듈이 읽는 자리 값(바꾸지 않음) ──
TAG3 = (400, 332, 46, 12)           # 착용자 오른쪽 이름표(가운데 x, y, 폭, 높이) — cat2·place5가 같은 값을 쓴다
POCKET_CY = 418                     # 가슴 주머니 몸판 가운데 높이(재킷 좌표). 남군 주머니 몸판 356~468

MM = .76                            # 재킷 도식 1mm(px). jacket_front() 주석의 1cm ≈ 7.6px

# ── 위 줄: 휘장 네 단계 ──
D32 = 160                           # 32mm 휘장 지름(px). 30년은 바깥 테까지 약 1.14배(≈ 182px)
TILE = 210                          # 흑녹 칸(30년 휘장 둘레 약 14px 여유)
TILE_Y = 26
TILE_GAP = 90                       # 칸 사이(화살표 자리)
STAGES = ((3, "3년 · 은색"), (12, "12년 · 금색"), (21, "21년 · 암록 바탕"), (30, "30년 · 바깥 테"))

# ── 아래 줄: 가슴 확대(E1 = 착용자 왼쪽 가슴, 화면 오른쪽) ──
SC = 2.1                            # 재킷 확대 배율(두 칸 같음)
RIB = (1000 - TAG3[0] - TAG3[2] / 2, TAG3[1] - TAG3[3] / 2,      # 약장(2줄 × 3칸): 이름표와 좌우 대칭 = (577, 326, 623, 338).
       1000 - TAG3[0] + TAG3[2] / 2, TAG3[1] + TAG3[3] / 2)      # 아랫줄이 이름표 아랫변과 같은 높이(자리 지도 place5 RIB와 같음)
REF_Y = RIB[3] + .7                 # 기준 점선 높이 = 약장 아래 끝(338, 점선 3px가 약장 바로 밑에 보이게 0.7 내림)
BADGE_C = (600, POCKET_CY)          # 휘장 가운데 = 왼쪽 주머니 몸판 가운데(자리 지도 '3E 대안 자리'와 같은 자리)
BADGE_D = 32 * MM                   # 휘장 지름 32mm(재킷 좌표)
BADGE_YEARS = 15                    # 아래 줄 휘장 예시(금색 + 송이 2, 3S 소매 그림·자리 지도와 같은 15년)
FLAG_M = (623, 352)                 # 남군 태극기 가운데: 왼쪽 뚜껑 바깥쪽(자리 지도 place5 P_FLAG와 같음)
FLAG_W = (623, RIB[3] + 13 * MM + 6.5)   # 여군 태극기 가운데: 약장 아랫줄 아래 13mm(자리 지도 조각의 W2 문장)
# 재킷 좌표 창(가로 110 × 세로 158): 약장(326~338) 위 11부터 주머니 아랫단(468) 아래 6까지. 주머니 전체가 보여야 '몸판 가운데'가 읽힌다.
# 약장 위 여유를 5에서 11로 늘렸다(첫 시안에서 약장이 창 위 끝에 붙어 보였다).
WIN = (BADGE_C[0] - 55, 315, BADGE_C[0] + 55, 474)
WIN_W, WIN_H = (WIN[2] - WIN[0]) * SC, (WIN[3] - WIN[1]) * SC   # 231 × 333.9
WIN_Y = 318
LAB_DY = 40                         # 창 아래 끝 → '남군'·'여군' 기준선
WIN_GAP = 64
WIN_X = (612 - WIN_GAP / 2 - WIN_W, 612 + WIN_GAP / 2)        # 오른쪽 라벨 자리 때문에 가운데를 612에 둔다
LINE2_W, LINE2_DASH = 2, "7 6"      # 휘장 가운데 점선: 기준 점선(3px, 10 7)보다 가늘게
# 남군 왼쪽 뚜껑 단추: jacket_front 그대로(r 7.5, 가운데 (600, 368)). 보고서 크기에서 금색 단추가 휘장보다 먼저 보여
# 반투명 검정을 조금 덮는다(지난 그림·4A·3B와 같은 값). 모양·크기·자리는 그대로.
FLAP_BTN = '<circle cx="600" cy="368" r="7.5" '
FLAP_BTN_DIM = .35
# 맞주름(왼쪽 주머니 가운데 두 세로선, jacket_front 그대로 x 592·608): 색만 옅게(흑녹에 흰색 15%, 외곽선은 30%).
PLEAT = '<path d="M592,360 L592,466 M608,360 L608,466" stroke="'
PLEAT_C = mix(DEEP, "#FFFFFF", .15)


def big_arrow(x0, x1, y, w=12, head=26):
    """굵은 회색 화살표 →(하나를 바꿔 단다)."""
    return (f'<path d="M{x0:.1f},{y:.1f} L{x1 - head + 2:.1f},{y:.1f}" stroke="{ARROW}" stroke-width="{w}" fill="none"/>'
            f'<path d="M{x1 - head:.1f},{y - head * .85:.1f} L{x1:.1f},{y:.1f} L{x1 - head:.1f},{y + head * .85:.1f} Z" fill="{ARROW}"/>')


def flag_badge(cx, cy):
    """태극기 표지(가로 2.5cm · 세로 1.7cm ≈ 19×13, 재킷 좌표): 흰 바탕 + 가운데 태극 + 네 귀 괘(작은 막대로 줄임).
    자리 지도(place5.flag_badge)와 같은 모양으로 그린다(그 모듈은 다른 담당이라 불러오지 않고 다시 그림)."""
    w, h = 19, 13
    g = [f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w}" height="{h}" rx=".8" fill="#F5F5F2" stroke="#8C938D" stroke-width=".6"/>',
         f'<circle cx="{cx}" cy="{cy:.1f}" r="3.1" fill="#1F4E9C"/>',
         f'<path d="M{cx - 3.1},{cy:.1f} A3.1,3.1 0 0 1 {cx + 3.1},{cy:.1f} Z" fill="#C8102E"/>']
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        g.append(f'<rect x="{cx + sx * 6.4 - 1.3:.1f}" y="{cy + sy * 3.7 - .9:.1f}" width="2.6" height="1.8" fill="#222"/>')
    return "".join(g)


def stages(tile, badge):
    """위 줄: 흑녹 칸 위 휘장 네 단계 + 화살표 + 한 줄 라벨. tile·badge = svc3y.tile·chest_badge_3y."""
    defs, g = "", []
    x0 = (W - (4 * TILE + 3 * TILE_GAP)) / 2
    cy = TILE_Y + TILE / 2
    for i, (yrs, lab) in enumerate(STAGES):
        tx = x0 + i * (TILE + TILE_GAP)
        cx = tx + TILE / 2
        cl, body = tile(f"st{i}", tx, TILE_Y, TILE, TILE, f'<g transform="translate({cx:.1f},{cy:.1f})">{badge(yrs, D32)}</g>', rx=16)
        defs += cl
        g.append(body)
        g.append(text(round(cx, 1), TILE_Y + TILE + 42, lab, 28, 800, INK, "middle"))
        if i < len(STAGES) - 1:
            g.append(big_arrow(tx + TILE + 18, tx + TILE + TILE_GAP - 18, cy))
    return defs, "".join(g)


def chest(i, uid, women, badge):
    """아래 줄 i번째 가슴 확대(착용자 왼쪽 가슴). 반환 (defs, 창 안 재킷, 표지(약장·태극기, 재킷 좌표 묶음), 휘장, 변환 J)."""
    x, y = WIN_X[i], WIN_Y
    kw = dict(chest="none", lower="slant") if women else dict(chest="pocket")
    d, body, J = jacket_view(uid, WIN, SC, (x, y), base=DEEP, cuff="none", **kw)
    if not women:
        assert body.count(FLAP_BTN) == 1, "jacket_front()의 착용자 왼쪽 가슴 뚜껑 단추를 찾지 못함"
        j = body.index("/>", body.index(FLAP_BTN)) + 2
        body = body[:j] + f'<circle cx="600" cy="368" r="8.1" fill="{BLACK}" opacity="{FLAP_BTN_DIM}"/>' + body[j:]
        assert body.count(PLEAT) == 1, "jacket_front()의 착용자 왼쪽 가슴 주머니 맞주름 선을 찾지 못함"
        ip = body.index(PLEAT) + len(PLEAT)
        body = body[:ip] + PLEAT_C + body[body.index('"', ip):]
    tr = f'translate({x:.1f},{y}) scale({SC}) translate({-WIN[0]},{-WIN[1]})'
    marks = (f'<g transform="{tr}">{ribbons(RIB[0], RIB[2], RIB[1], RIB[3])}'
             f'{flag_badge(*(FLAG_W if women else FLAG_M))}</g>')
    bx, by = J(*BADGE_C)
    bd = f'<g transform="translate({bx:.1f},{by:.1f})">{badge(BADGE_YEARS, BADGE_D * SC)}</g>'
    return d, body, marks, bd, J


def dim_arrow(x, y0, y1, c, w=2.4, head=10):
    """세로 치수 화살표(위아래 양쪽 화살촉) — 두 점선 사이 거리."""
    return (f'<path d="M{x:.1f},{y0 + head:.1f} L{x:.1f},{y1 - head:.1f}" stroke="{c}" stroke-width="{w}" fill="none"/>'
            f'<path d="M{x:.1f},{y0:.1f} L{x - head * .6:.1f},{y0 + head + 1:.1f} L{x + head * .6:.1f},{y0 + head + 1:.1f} Z" fill="{c}"/>'
            f'<path d="M{x:.1f},{y1:.1f} L{x - head * .6:.1f},{y1 - head - 1:.1f} L{x + head * .6:.1f},{y1 - head - 1:.1f} Z" fill="{c}"/>')


def alt_block(x, y):
    """왼쪽 빈자리: 점선 알약 '대안' + 두 줄 설명. (x, y) = 알약 왼쪽 위."""
    pw, ph = 118, 52
    return (f'<rect x="{x}" y="{y}" width="{pw}" height="{ph}" rx="{ph / 2}" fill="#FFFFFF" stroke="{PILL_EDGE}" '
            f'stroke-width="2.6" stroke-dasharray="8 6"/>'
            + text(x + pw / 2, y + ph / 2 + 11, "대안", 30, 800, INK, "middle")
            + text(x, y + ph + 50, "소매 대신 가슴에", 28, 800, INK)
            + text(x, y + ph + 90, "왼쪽 가슴 · 약장 아래", 28, 700, MUTED))


def fig_3E_service_badge():
    from svc3y import chest_badge_3y, defs_3y, tile      # 읽기만(맨 위에서 부르면 순환 import, 위 설명)
    defs = defs_3y() + TWILL
    sd, sg = stages(tile, chest_badge_3y)
    defs += sd
    g = [sg]
    bodies, marks, badges, J = [], [], [], None
    for i, (lab, women) in enumerate((("남군", False), ("여군", True))):
        uid = f"c{i}"
        d, body, mk, bd, J = chest(i, uid, women, chest_badge_3y)
        x = WIN_X[i]
        rect = f'x="{x:.1f}" y="{WIN_Y}" width="{WIN_W:.1f}" height="{WIN_H:.1f}"'
        defs += d + f'<clipPath id="{uid}R"><rect {rect} rx="16"/></clipPath>'
        bodies.append((uid, rect, body))
        marks.append(f'<g clip-path="url(#{uid}R)">{mk}</g>')
        badges.append(bd)
        g.append(text(round(x + WIN_W / 2, 1), round(WIN_Y + WIN_H + LAB_DY, 1), lab, 30, 800, INK, "middle"))
    line_y, badge_y = J(0, REF_Y)[1], J(0, BADGE_C[1])[1]
    # 순서: 창(재킷) → 점선 둘(약장 아래 끝·휘장 가운데 높이, 표지·휘장 뒤로 지나감) → 약장·태극기·휘장 → 창 테 → 치수 화살표
    for uid, rect, body in bodies:
        g.append(f'<g clip-path="url(#{uid}R)"><rect {rect} fill="{DEEP}"/>{body}</g>')
    lx0, lx1 = WIN_X[0] - 18, WIN_X[1] + WIN_W + 18
    g.append(f'<path d="M{lx0:.1f},{line_y:.1f} L{lx1:.1f},{line_y:.1f}" stroke="{GOLD_P}" stroke-width="3" '
             f'stroke-dasharray="10 7" fill="none"/>')
    g.append(f'<path d="M{lx0:.1f},{badge_y:.1f} L{lx1:.1f},{badge_y:.1f}" stroke="{GOLD_P}" stroke-width="{LINE2_W}" '
             f'stroke-dasharray="{LINE2_DASH}" fill="none"/>')
    g += marks + badges
    for uid, rect, body in bodies:
        g.append(f'<rect {rect} rx="16" fill="none" stroke="{LINE}" stroke-width="2"/>')
    ax = lx1 + 12
    g.append(dim_arrow(ax, line_y, badge_y, GOLD_D))
    g.append(text(round(ax + 16, 1), round(line_y + 10, 1), "같은 기준점 · 약장", 28, 800, GOLD_D))
    g.append(text(round(ax + 16, 1), round((line_y + badge_y) / 2 + 10, 1), "같은 거리", 28, 800, GOLD_D))
    g.append(alt_block(44, round(WIN_Y + WIN_H / 2 - 92)))          # 알약 + 두 줄 묶음(높이 약 150)을 창 높이 가운데에
    return svg(W, H, "".join(g), defs, bg=PAPER)


FIGS = {"3E_service_badge": fig_3E_service_badge}


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    for key in sys.argv[1:] or list(FIGS):
        pth = os.path.join(OUTDIR, key + ".svg")
        tmp = pth + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(FIGS[key]())
        os.replace(tmp, pth)
        print("saved", os.path.relpath(os.path.normpath(pth), os.path.normpath(REPO)))
