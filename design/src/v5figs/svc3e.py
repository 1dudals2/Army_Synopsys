import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E402,E702,F403
"""③ 3E 근속 휘장(별칭 연륜 휘장) — 3E_service_badge. 캔버스 1200×750, 흰 바탕, 그림 안 제목 없음.

  python3 design/src/v5figs/svc3e.py [key ...]   → design/v5/<key>.svg

위 줄: 휘장 세 단계를 크게(10·20년 지름 190px, 30년 214px = 36/32배), 검정 원단 칸 위에 놓고 굵은 회색 화살표로 잇는다.
       화살표 = 하나를 바꿔 단다(쌓지 않음). 칸 아래 두 줄 라벨.
아래 줄: 같은 배율의 가슴 확대 둘(착용자 오른쪽 가슴 = 화면 왼쪽). 자리 규칙(결정): 이름표 아랫변에서 같은 거리만큼 아래 가운데.
       이 거리는 남군 상의에서 오른쪽 윗주머니 몸판 가운데에 오는 거리(지금 30년 기념휘장 자리)이고, 여군도 같은 거리에 단다.
       남군 = 이름표 · 주머니 뚜껑(단추는 jacket_front 그대로 r 7.5, 조금 어둡게) · 뚜껑 아래 몸판 가운데 20년 휘장.
       주머니 아랫단까지 창 안에 넣어 휘장이 주머니 몸판 가운데에 있음이 보이게 한다. 맞주름 두 선은 옅게(휘장이 띠에 매달려 보이지 않게).
       뚜껑 위는 뚜껑 단추와 겹쳐 쓰지 않는다(32~36mm 휘장이 단추와 함께 뚜껑에 들어가지 않음).
       여군 = 가슴 주머니 없음(jacket_front chest='none'), 같은 높이 이름표, 그 아래 같은 거리에 같은 휘장.
       두 칸을 가로지르는 금색 점선 둘: 이름표 가운데 높이(굵게) = '같은 기준점', 휘장 가운데 높이(가늘게).
       오른쪽 끝 세로 치수 화살표(두 점선 사이) = '같은 거리'.
휘장·이름표 그리기·재킷 창은 svcnew.py(3_svc_new)에서 불러 써 같은 모양을 유지한다.
이름표 자리(TAG3)만 이 그림에서 따로 정한다(아래 설명: 이름표·휘장·뚜껑 단추를 주머니 가운데 한 세로축에 맞춤).
TAG3는 cat2.py(2A~2D)도 읽으므로 바꾸지 않는다.
계급장 모양(아래 향한 V·가로 막대·마름모·맨 별·무궁화 꽃 하나만)은 쓰지 않는다(휘장 안 무궁화 송이는 잎 관과 한 덩어리, 가슴 자리).
라벨 10개: 10년 / 은 · 속 비움, 20년 / 금 · 암록 바탕, 30년 / 금 · 테 · 큰 원, 남군, 여군, 같은 기준점, 같은 거리.
"""
from svcnew import NAME_DASH, jacket_view, name_tag, silver_grad, svc_badge, swatch_tile  # noqa: E402

W, H = 1200, 750
BLACK = COLORS["black"][1]          # #15171A
AMROK = "#2A5034"                   # 육군 공식 상징색 암록색(RGB 42/80/52)
GOLD_P = "#C9A13E"                  # 가는 선용 금색(기준 점선)
ARROW = "#9AA09B"                   # 굵은 회색 화살표(cat3new 3C와 같은 색)
OUTDIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")
REPO = os.path.join(os.path.dirname(__file__), "..", "..", "..")

# ── 위 줄: 휘장 세 단계 ──
D32 = 190                           # 32mm 휘장(10·20년) 지름(px)
D36 = D32 * 36 / 32                 # 36mm 휘장(30년) 지름 ≈ 214px
TILE = 248                          # 검정 원단 칸(30년 휘장 둘레 약 17px 여유). 검토 뒤 고침: 236이면 30년 테가 칸 끝에 붙어 답답했다
TILE_Y = 30
TILE_CX = (240, 600, 960)
STAGES = ((10, D32, "10년", "은 · 속 비움"), (20, D32, "20년", "금 · 암록 바탕"), (30, D36, "30년", "금 · 테 · 큰 원"))

# ── 아래 줄: 가슴 확대 ──
SC = 1.96                           # 재킷 확대 배율(두 칸 같음). 창을 주머니 아랫단까지 늘려 2.7 → 2.35 → 1.96으로 줄였다
# 이름표: 3_svc_new의 TAG(394.5, 330, 52, 12)는 라펠 선을 피하려 주머니 가운데(400)에서 5.5 비켜나 있어, 이 확대에서는
# 이름표·휘장(이름표 가운데)과 남군 뚜껑 단추(주머니 가운데)가 세로로 어긋나 보였다(검토). 그래서 이 그림에서만 이름표를
# 주머니 가운데에 두고 폭을 46으로 줄여 라펠 선과 약 1.2(3px) 띄운다. 높이는 2 내려 아래 끝 338(뚜껑 윗선 340).
TAG3 = (400, 332, 46, 12)
# 휘장 가운데 높이(재킷 좌표): 남군 오른쪽 윗주머니 몸판 가운데. 3_svc_new 3E 칸(J(400, 418))과 같은 값.
# 이름표 아랫변(338)에서 80 아래 = 약 10.5cm(jacket_front 1cm ≈ 7.6). 정확한 거리는 시착으로 정한다.
POCKET_CY = 418
# 재킷 좌표 창(가로 110 × 세로 153): 이름표(326~338) 위 5부터 주머니 아랫단(468) 아래 6까지.
# 독립 검토 뒤 고침: 아랫단이 창 밖(창 아래 끝 444)이면 휘장이 창 바닥 가까이 몰려 '주머니 아래쪽'에 단 것처럼 보였다
# (제미나이 3차 1번). 주머니 전체(몸판 356~468)가 보여야 '몸판 가운데'가 읽힌다. 그 대신 배율을 2.35에서 1.96으로 줄였다
# (위 줄은 그대로 두고, '남군'·'여군' 라벨 아래 여백 약 24px를 남기는 가장 큰 배율).
WIN = (TAG3[0] - 55, 321, TAG3[0] + 55, 474)
WIN_W, WIN_H = (WIN[2] - WIN[0]) * SC, (WIN[3] - WIN[1]) * SC   # 215.6 × 299.9
WIN_Y = 380
LAB_DY = 39                         # 창 아래 끝 → '남군'·'여군' 기준선
WIN_GAP = 70
WIN_X = (600 - WIN_GAP / 2 - WIN_W, 600 + WIN_GAP / 2)        # 두 칸을 화면 가운데(600)에 맞춘다
BADGE_D = 20                        # 휘장 지름(재킷 좌표) — 3_svc_new 3E 칸과 같은 크기(32mm)
LINE2_W, LINE2_DASH = 2, "7 6"      # 휘장 가운데 점선: 이름표 점선(3px, 10 7)보다 가늘게
# 남군 뚜껑 단추: jacket_front 그대로(r 7.5, 가운데 (400, 368)). 예전에는 휘장이 뚜껑 위에 있어 이 그림에서만 r 6으로 줄였으나
# (실제 옷과 다름) 휘장을 뚜껑 아래 몸판으로 옮겨 되돌렸다. 다만 보고서 크기(가로 660px)에서 금색 단추가 휘장보다 먼저 보여
# (제미나이 검토) 4A·3B 가슴 그림과 같이 반투명 검정을 조금 덮는다. 모양·크기·자리는 그대로.
FLAP_BTN = '<circle cx="400" cy="368" r="7.5" '
FLAP_BTN_DIM = .35
# 맞주름(주머니 가운데 두 세로선, jacket_front 그대로 x 392·408): 주머니 외곽선과 같은 밝기면 보고서 크기에서 휘장이 세로 띠나
# 끈에 매달린 것처럼 보였다(제미나이 3차, 3E·4A 모두). 자리·굵기는 그대로 두고 색만 옅게(재킷 검정에 흰색 15%, 외곽선은 30%).
PLEAT = '<path d="M392,360 L392,466 M408,360 L408,466" stroke="'
PLEAT_C = mix(BLACK, "#FFFFFF", .15)


def big_arrow(x0, x1, y, w=12, head=26):
    """굵은 회색 화살표 →(하나를 바꿔 단다)."""
    return (f'<path d="M{x0:.1f},{y:.1f} L{x1 - head + 2:.1f},{y:.1f}" stroke="{ARROW}" stroke-width="{w}" fill="none"/>'
            f'<path d="M{x1 - head:.1f},{y - head * .85:.1f} L{x1:.1f},{y:.1f} L{x1 - head:.1f},{y + head * .85:.1f} Z" fill="{ARROW}"/>')


def stages():
    """위 줄: 검정 칸 위 휘장 세 단계 + 화살표 + 두 줄 라벨."""
    g = []
    cy = TILE_Y + TILE / 2
    for i, (yrs, dd, lab1, lab2) in enumerate(STAGES):
        cx = TILE_CX[i]
        g.append(swatch_tile(cx - TILE / 2, TILE_Y, TILE, rx=18))
        g.append(f'<g transform="translate({cx},{cy})">{svc_badge(yrs, dd)}</g>')
        g.append(text(cx, TILE_Y + TILE + 42, lab1, 30, 800, INK, "middle"))
        g.append(text(cx, TILE_Y + TILE + 78, lab2, 26, 700, MUTED, "middle"))
        if i < 2:
            g.append(big_arrow(cx + TILE / 2 + 22, TILE_CX[i + 1] - TILE / 2 - 22, cy))
    return "".join(g)


def chest(i, uid, women):
    """아래 줄 i번째 가슴 확대(착용자 오른쪽 가슴). 반환 (defs, 창 안 재킷, 이름표, 휘장, 이름표 가운데 화면 y, 휘장 가운데 화면 y).
    남군 칸: 뚜껑 단추는 jacket_front 그대로(r 7.5, 가운데 (400, 368)) — 휘장이 뚜껑 아래 몸판으로 내려가 단추와 겹치지 않는다
    (반투명 검정만 조금 덮음, FLAP_BTN_DIM). 맞주름 두 선은 색만 옅게(PLEAT_C).
    여군 칸: 가슴 주머니 없음. 앞판 세로 절개선(seams)은 이 창에서 이름표·휘장 한가운데를 세로로 지나
    휘장에 끈이 달린 것처럼 보여 그리지 않는다(이 그림은 기준점만 비교)."""
    x, y = WIN_X[i], WIN_Y
    kw = dict(chest="none", lower="slant") if women else dict(chest="pocket")
    d, body, J = jacket_view(uid, WIN, SC, (x, y), back_collar=AMROK, base=BLACK, accent=AMROK, collar_fill=AMROK,
                             cuff="none", **kw)
    if not women:
        assert body.count(FLAP_BTN) == 1, "jacket_front()의 착용자 오른쪽 가슴 뚜껑 단추를 찾지 못함"
        j = body.index("/>", body.index(FLAP_BTN)) + 2
        body = body[:j] + f'<circle cx="400" cy="368" r="8.1" fill="{BLACK}" opacity="{FLAP_BTN_DIM}"/>' + body[j:]
        assert body.count(PLEAT) == 1, "jacket_front()의 착용자 오른쪽 가슴 주머니 맞주름 선을 찾지 못함"
        ip = body.index(PLEAT) + len(PLEAT)
        body = body[:ip] + PLEAT_C + body[body.index('"', ip):]
    # 이름표(TAG3, 위 설명) + 이름 자리 짧은 회색 선 3개(글자 대신, 3_svc_new 3E 칸과 같은 표현). 크기는 배율에 맞춘다
    k = SC / 2.7
    tag, (tx0, ty0, tx1, ty1) = name_tag(J, *TAG3, sw=2)
    tcy, seg, gp, th = (ty0 + ty1) / 2, 24 * k, 13 * k, 5.8 * k
    sx = (tx0 + tx1) / 2 - (3 * seg + 2 * gp) / 2
    for q in range(3):
        tag += (f'<rect x="{sx + q * (seg + gp):.1f}" y="{tcy - th / 2:.1f}" width="{seg:.1f}" height="{th:.1f}" '
                f'rx="{th / 2:.1f}" fill="{NAME_DASH}"/>')
    # 휘장: 이름표 아랫변에서 같은 거리 아래 가운데(남녀 같은 규칙) = 남군 주머니 몸판 가운데. 20년 단계
    bx, by = J(TAG3[0], POCKET_CY)
    badge = f'<g transform="translate({bx:.1f},{by:.1f})">{svc_badge(20, BADGE_D * SC)}</g>'
    return d, body, tag, badge, tcy, by


def dim_arrow(x, y0, y1, c, w=2.4, head=10):
    """세로 치수 화살표(위아래 양쪽 화살촉) — 두 점선 사이 거리."""
    return (f'<path d="M{x:.1f},{y0 + head:.1f} L{x:.1f},{y1 - head:.1f}" stroke="{c}" stroke-width="{w}" fill="none"/>'
            f'<path d="M{x:.1f},{y0:.1f} L{x - head * .6:.1f},{y0 + head + 1:.1f} L{x + head * .6:.1f},{y0 + head + 1:.1f} Z" fill="{c}"/>'
            f'<path d="M{x:.1f},{y1:.1f} L{x - head * .6:.1f},{y1 - head - 1:.1f} L{x + head * .6:.1f},{y1 - head - 1:.1f} Z" fill="{c}"/>')


def fig_3E_service_badge():
    defs = gold_grad() + silver_grad() + TWILL
    g = [stages()]
    bodies, tags, badges, line_y, badge_y = [], [], [], None, None
    for i, (lab, women) in enumerate((("남군", False), ("여군", True))):
        uid = f"c{i}"
        d, body, tag, badge, tcy, bcy = chest(i, uid, women)
        x = WIN_X[i]
        rect = f'x="{x:.1f}" y="{WIN_Y}" width="{WIN_W:.1f}" height="{WIN_H:.1f}"'
        defs += d + f'<clipPath id="{uid}R"><rect {rect} rx="16"/></clipPath>'
        # 창: 재킷 검정으로 먼저 채우고(소매·몸판 틈이 희게 뚫리지 않게) 둥근 모서리로 자른다
        bodies.append((uid, rect, body))
        tags.append(tag)
        badges.append(badge)
        line_y, badge_y = tcy, bcy
        g.append(text(round(x + WIN_W / 2, 1), round(WIN_Y + WIN_H + LAB_DY, 1), lab, 30, 800, INK, "middle"))
    # 순서: 창(재킷) → 점선 둘(이름표 가운데·휘장 가운데 높이, 이름표·휘장 뒤로 지나감) → 이름표·휘장 → 창 테 → 치수 화살표
    for uid, rect, body in bodies:
        g.append(f'<g clip-path="url(#{uid}R)"><rect {rect} fill="{BLACK}"/>{body}</g>')
    lx0, lx1 = WIN_X[0] - 18, WIN_X[1] + WIN_W + 18
    g.append(f'<path d="M{lx0:.1f},{line_y:.1f} L{lx1:.1f},{line_y:.1f}" stroke="{GOLD_P}" stroke-width="3" '
             f'stroke-dasharray="10 7" fill="none"/>')
    g.append(f'<path d="M{lx0:.1f},{badge_y:.1f} L{lx1:.1f},{badge_y:.1f}" stroke="{GOLD_P}" stroke-width="{LINE2_W}" '
             f'stroke-dasharray="{LINE2_DASH}" fill="none"/>')
    g += tags + badges
    for uid, rect, body in bodies:
        g.append(f'<rect {rect} rx="16" fill="none" stroke="{LINE}" stroke-width="2"/>')
    ax = lx1 + 12
    g.append(dim_arrow(ax, line_y, badge_y, GOLD_D))
    g.append(text(round(ax + 16, 1), round(line_y + 10, 1), "같은 기준점", 28, 800, GOLD_D))
    g.append(text(round(ax + 16, 1), round((line_y + badge_y) / 2 + 10, 1), "같은 거리", 28, 800, GOLD_D))
    return svg(W, H, "".join(g), defs, bg=PAPER)


FIGS = {"3E_service_badge": fig_3E_service_badge}


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    for key in sys.argv[1:] or list(FIGS):
        pth = os.path.join(OUTDIR, key + ".svg")
        with open(pth, "w", encoding="utf-8") as f:
            f.write(FIGS[key]())
        print("saved", os.path.relpath(os.path.normpath(pth), os.path.normpath(REPO)))
