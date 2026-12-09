import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E402,E702,F403
"""③ 근속 표시 — 다른 나라의 네 갈래(3_svc_world). 캔버스 1200×750, 흰 바탕, 그림 안 제목 없음.

  python3 design/src/v5figs/svcworld.py [key ...]   → design/v5/<key>.svg

세로 카드 네 장을 왼쪽에서 오른쪽으로 '세는 방식 → 없음' 순서로 놓는다.
  ㉮ 소매에 줄(미국·덴마크 3~4년) · ㉯ 어깨에 작게(프랑스 5년·최대 4개) ·
  ㉰ 가슴에 메달(가장 흔한 갈래라 연녹색 카드 + '가장 흔함' 배지로 강조) · ㉱ 근속 표지 없음(독일·핀란드)
라벨 8개(칸마다 2개)와 셋째 카드 배지 1개 말고는 글자를 넣지 않는다. 국기·실제 메달 무늬·실제 계급장은 넣지 않은 단순 도식이다.
외국 관행을 보여 주는 그림이라 미국식 소매 사선 줄, 프랑스식 짧은 사선(brisque), 계급 자리를 뜻하는 일반형 V(낮춘 회색 면)를
그대로 그린다(우리 제안 표지가 아님). 근거: research/v5/26_근속표시_다시보기.md 0장·6-1, 22번 3장.
독립 검토(제미나이 1·2차 포함, reviews/v5/figs_3_svc_world_gemini.md) 반영: '가장 흔함' 배지, 낮춘 회색 V와 묶음 위치,
옅어지는 점선, 동·은·금 원의 단색 리본 꼬리, 주머니 뚜껑 대비, 금색은 근속 표지에만(단추는 무광 회색).
공용 부품(gen_options_v5 등)은 고치지 않고 불러 쓴다.
"""
import math  # noqa: E402

W, H = 1200, 750
BLACK = COLORS["black"][1]                 # #15171A
AMROK = "#2A5034"                          # 육군 공식 상징색 암록색(강조 카드 테)
CARD_BG, CARD_HI = "#F2F3F1", "#E6EFE8"    # 보통 카드 / 강조 카드(가장 흔한 갈래)
GRAY = "#959C96"                           # 화살표·점선
SILVER, SILVER_L, SILVER_D = "#C0C4C8", "#F1F3F4", "#7D838A"
BRONZE, BRONZE_L, BRONZE_D = "#A0703C", "#E0B486", "#6E4A22"
RIBBON = "#4A6FA5"                         # 단색 리본(실제 리본 무늬가 아님)
STITCH = mix(BLACK, "#FFFFFF", 0.30)       # 검정 원단 위 바느질·외곽선(jacket_front와 같은 방식)
FLAP_LN = mix(BLACK, "#FFFFFF", 0.44)      # 주머니 뚜껑 테(검토: 660px에서 뚜껑 선이 사라짐 → 밝게)
BTN, BTN_D = "#5F656B", "#33383D"          # 무광 회색 단추(검토: 금색은 근속 표지에만)
RANK_DIM = mix(BLACK, "#FFFFFF", 0.36)     # 계급 자리 V(낮춘 계급장, 검토: 금색 V는 하사 계급장처럼 읽힘)
OUTDIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")
REPO = os.path.join(os.path.dirname(__file__), "..", "..", "..")

CARD_X, CARD_W, CARD_Y0, CARD_Y1, CARD_R = (36, 324, 612, 900), 264, 36, 714, 18
DY = 22                                    # 사양(도식 y 70~470, 라벨 560·608)보다 모두 22~26px 내림: 카드 위아래 빈칸을 맞춤
BIG_Y, SMALL_Y = 586, 634                  # 큰 라벨·작은 라벨 기준선
COS45 = math.cos(math.radians(45))
# 검토 반영: 연녹색 강조만으로는 '가장 흔함'인지 '추천'인지 모름(3_svc_new는 녹색 테 = 추천) → 셋째 카드 위에 배지
BADGE_TXT, BADGE_Y0, BADGE_W, BADGE_H = "가장 흔함", 59, 150, 40   # 카드 안쪽 테(39)와 가슴 판(120) 사이 가운데


# ───────────────────────── 공통 도우미 ─────────────────────────
def metal_grad(gid, light, base, dark):
    """gold_grad()와 같은 짜임의 금속 그러데이션(밝은 색 → 바탕색 → 테 색)."""
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{light}"/><stop offset=".45" stop-color="{base}"/>'
            f'<stop offset="1" stop-color="{dark}"/></linearGradient>')


def bar(cx, cy, L, t, dashed=False, op=1.0):
    """45° 사선 막대(／), (cx, cy) = 막대 가운데. dashed면 회색 점선 윤곽만(op = 불투명도)."""
    geo = (f'x="{cx - L / 2:.1f}" y="{cy - t / 2:.1f}" width="{L}" height="{t}" rx="{t * .15:.1f}" '
           f'transform="rotate(-45 {cx:.1f} {cy:.1f})"')
    if dashed:
        return (f'<rect {geo} fill="none" stroke="{GRAY}" stroke-width="3" stroke-dasharray="7 5" '
                f'stroke-opacity="{op}"/>')
    return f'<rect {geo} fill="url(#gGold)" stroke="{GOLD_D}" stroke-width="1"/>'


def bar_extent(L, t):
    """45° 막대의 보이는 높이(= 폭)."""
    return (L + t) * COS45


def card(i, hi=False):
    x = CARD_X[i]
    if hi:
        return (f'<rect x="{x + 1.5}" y="{CARD_Y0 + 1.5}" width="{CARD_W - 3}" height="{CARD_Y1 - CARD_Y0 - 3}" '
                f'rx="{CARD_R}" fill="{CARD_HI}" stroke="{AMROK}" stroke-width="3"/>')
    return f'<rect x="{x}" y="{CARD_Y0}" width="{CARD_W}" height="{CARD_Y1 - CARD_Y0}" rx="{CARD_R}" fill="{CARD_BG}"/>'


def labels(i, big, small):
    cx = CARD_X[i] + CARD_W / 2
    return text(cx, BIG_Y, big, 30, 800, INK, "middle") + text(cx, SMALL_Y, small, 26, 600, MUTED, "middle")


def badge(i, s=BADGE_TXT):
    """강조 카드 위쪽 가운데의 알약 배지(암록 바탕, 흰 글자)."""
    cx = CARD_X[i] + CARD_W / 2
    return (f'<rect x="{cx - BADGE_W / 2}" y="{BADGE_Y0}" width="{BADGE_W}" height="{BADGE_H}" rx="{BADGE_H / 2}" '
            f'fill="{AMROK}"/>' + text(cx, BADGE_Y0 + 29, s, 26, 700, "#FFFFFF", "middle"))


def fabric(d, fill=BLACK, stroke=None, sw=2):
    """검정 원단 면 + 옅은 능직 결."""
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{st}/><path d="{d}" fill="url(#twill)"/>'


# ───────────────────────── 칸 1 ㉮ 소매에 줄 ─────────────────────────
SLV_TOP, SLV_H, SLV_WT, SLV_WB = 100 + DY, 340, 170, 150
SLV_BAR = (84, 12)          # 막대 길이·굵기
SLV_GAP = 20                # 막대 사이(막대에 수직으로 잰 빈틈)
SLV_UP = 30                 # 소매 끝에서 맨 아래 막대까지


def panel_sleeve(cx):
    y0, h = SLV_TOP, SLV_H
    yb = y0 + h
    xl0, xr0 = cx - SLV_WT / 2, cx + SLV_WT / 2
    xl1, xr1 = cx - SLV_WB / 2, cx + SLV_WB / 2
    d = f"M{xl0},{y0} L{xr0},{y0} L{xr1},{yb} Q{cx},{yb + 10} {xl1},{yb} Z"
    g = [fabric(d, stroke=STITCH)]
    # 소매단 선(소매 끝 접힘)
    hy = yb - 16
    t = (hy - y0) / h
    xl, xr = xl0 + (xl1 - xl0) * t, xr0 + (xr1 - xr0) * t
    g.append(f'<path d="M{xl + 1:.1f},{hy:.1f} Q{cx},{hy + 10:.1f} {xr - 1:.1f},{hy:.1f}" fill="none" stroke="{STITCH}" '
             f'stroke-width="2"/>')
    # 금색 사선 줄 3개 + 점선 윤곽(계속 쌓임). 검토 반영: 점선 2개만 또렷하면 '최대 5개'로 읽혀,
    # 위로 갈수록 옅게 하고 셋째 점선은 소매 윗부분 흐림 속으로 사라지게 함
    L, tb = SLV_BAR
    ext = bar_extent(L, tb)
    pitch = (tb + SLV_GAP) / COS45            # 세로로 잰 막대 사이
    cy0 = yb - SLV_UP - ext / 2
    for k in range(6):
        g.append(bar(cx, cy0 - k * pitch, L, tb, dashed=k >= 3, op=(1, 1, 1, .9, .55, .3)[k]))
    # 소매 윗부분은 카드 바탕색으로 흐리게(위로 이어짐)
    g.append(f'<rect x="{xl0 - 3:.1f}" y="{y0 - 3}" width="{SLV_WT + 6}" height="64" fill="url(#slvFade)"/>')
    defs = ('<linearGradient id="slvFade" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{CARD_BG}"/><stop offset=".2" stop-color="{CARD_BG}"/>'
            f'<stop offset="1" stop-color="{CARD_BG}" stop-opacity="0"/></linearGradient>')
    return defs, "".join(g)


# ───────────────────────── 칸 2 ㉯ 어깨에 작게 ─────────────────────────
SLD_H, SLD_WB, SLD_WT = 250, 156, 117
SLD_TOP = 145 + DY
SLD_V = (56, 9, 19)         # 일반형 V 폭·굵기·깊이
SLD_BAR = (40, 7)           # 짧은 사선 길이·굵기
SLD_PITCH = 22              # 짧은 사선 사이(가로, 가운데끼리). 16이면 빗금처럼 붙어 4개가 세어지지 않음


def panel_slide(cx):
    y0, h = SLD_TOP, SLD_H
    pts = [(cx - SLD_WT / 2, y0), (cx + SLD_WT / 2, y0), (cx + SLD_WB / 2, y0 + h), (cx - SLD_WB / 2, y0 + h)]
    g = [fabric(path(pts), stroke=MUTED, sw=2)]
    # 안쪽 바느질선(board()의 재봉선과 같은 모양)
    ins = 8
    ip =[(cx - SLD_WT / 2 + ins, y0 + ins), (cx + SLD_WT / 2 - ins, y0 + ins),
          (cx + SLD_WB / 2 - ins, y0 + h - ins), (cx - SLD_WB / 2 + ins, y0 + h - ins)]
    g.append(f'<path d="{path(ip)}" fill="none" stroke="{STITCH}" stroke-width="1.3" stroke-dasharray="5 4"/>')
    # 위 끝 단추(지름 14). 검토 반영: 금색은 근속 표지에만 쓰도록 단추는 무광 회색 금속
    g.append(f'<circle cx="{cx}" cy="{y0 + 20}" r="7" fill="{BTN}" stroke="{BTN_D}" stroke-width="1.2"/>')
    # 일반형 V(계급 자리). 검토 반영 두 가지:
    #  - 금색으로 꽉 채우면 한국 하사 계급장처럼 읽히고 근속 사선과 같은 금색이라 주인공이 흐려짐 → 어두운 회색 면
    #    (회색 윤곽만 그리면 축소 시 두 줄이 흐려지고 아래 사선을 가리키는 화살표처럼 보였음)
    #  - 사양의 '위쪽 1/3'이면 슬라이드 아래 절반이 비어, V+사선 묶음을 단추 아래 남는 높이의 가운데로 내림
    #    (프랑스 규정도 계급장·brisque를 슬라이드 아래쪽에 둠: Instruction 10300 6.9)
    vw, vt, vd = SLD_V
    v_top = y0 + 96
    cyv, hw = v_top + vd, vw / 2
    top = cyv - vd
    vpath = (f"M{cx - hw:.1f},{top:.1f} L{cx:.1f},{cyv:.1f} L{cx + hw:.1f},{top:.1f} L{cx + hw:.1f},{top + vt:.1f} "
             f"L{cx:.1f},{cyv + vt:.1f} L{cx - hw:.1f},{top + vt:.1f} Z")
    g.append(f'<path d="{vpath}" fill="{RANK_DIM}" stroke="{mix(RANK_DIM, "#FFFFFF", .18)}" stroke-width="1" '
             f'stroke-linejoin="miter"/>')
    v_bot = v_top + vd + vt
    # 26px 아래 짧은 사선 4개
    L, tb = SLD_BAR
    ext = bar_extent(L, tb)
    by = v_bot + 26 + ext / 2
    for j in range(4):
        g.append(bar(cx + (j - 1.5) * SLD_PITCH, by, L, tb))
    return "".join(g)


# ───────────────────────── 칸 3·4 가슴 판 ─────────────────────────
PLT_W, PLT_H, PLT_TOP = 200, 250, 98 + DY  # 셋째 카드 배지 아래 여백을 위해 14px 더 내림(칸 4도 같이 맞춤)
MEDAL_DY = 120              # 판 위 끝에서 메달(또는 빈 자리) 가운데까지
COIN_Y = 444 + DY           # 동·은·금 원 가운데(판 아래)


def chest_plate(cx, uid):
    """검정 가슴 판(둥근 사각). 아래쪽에 가슴 주머니 뚜껑을 판 모양으로 잘라 넣어 '가슴'으로 읽히게 한다."""
    x0, y0 = cx - PLT_W / 2, PLT_TOP
    rect = f'<rect x="{x0}" y="{y0}" width="{PLT_W}" height="{PLT_H}" rx="16"'
    defs = f'<clipPath id="{uid}Clip">{rect}/></clipPath>'
    g = [f'{rect} fill="{BLACK}"/>', f'{rect} fill="url(#twill)"/>']
    fw, ft, fp = 138, 34, 14                 # 뚜껑 폭·옆 높이·가운데 뾰족한 정도
    fy = y0 + 200
    flap = [(cx - fw / 2, fy), (cx + fw / 2, fy), (cx + fw / 2, fy + ft), (cx, fy + ft + fp), (cx - fw / 2, fy + ft)]
    g.append(f'<g clip-path="url(#{uid}Clip)"><path d="{path(flap)}" fill="{mix(BLACK, "#FFFFFF", .10)}" '
             f'stroke="{FLAP_LN}" stroke-width="2.2" stroke-linejoin="round"/>'
             f'<circle cx="{cx}" cy="{fy + ft - 4}" r="7" fill="{BTN}" stroke="{BTN_D}" stroke-width="1.2"/></g>')
    return defs, "".join(g)


def medal(cx, cy):
    """짧은 단색 리본(가운데 흰 줄) + 금색 원형 메달(안쪽 가는 동심원). (cx, cy) = 메달 가운데."""
    r = 32
    ry = cy - r - 56 + 3                     # 리본 아래 끝이 메달 위 끝에 3px 겹침
    return (f'<rect x="{cx - 20}" y="{ry:.1f}" width="40" height="56" fill="{RIBBON}"/>'
            f'<rect x="{cx - 3}" y="{ry:.1f}" width="6" height="56" fill="#FFFFFF"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width="1.6"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r - 8}" fill="none" stroke="{GOLD_D}" stroke-width="1.4"/>')


def arrow(x0, x1, y, w=4, head=11):
    """가로 화살표(회색)."""
    return (f'<path d="M{x0:.1f},{y} L{x1 - head + 1:.1f},{y}" stroke="{GRAY}" stroke-width="{w}" fill="none"/>'
            f'<path d="M{x1 - head:.1f},{y - head * .62:.1f} L{x1:.1f},{y} L{x1 - head:.1f},{y + head * .62:.1f} Z" '
            f'fill="{GRAY}"/>')


def step_coins(cx, cy, pitch=82, r=20):
    """동 → 은 → 금 작은 원 3개를 화살표로 이음(마디마다 하나를 높여 줌).
    검토 반영: 원만 있으면 단추·동전처럼 보여 짧은 리본 꼬리를 붙임. 가운데 흰 줄이 있으면 축소 시 두 갈래 핀처럼
    보여 단색 리본(메달 지름의 약 60%)으로 함. 묶음 폭(204)은 위 가슴 판(200)과 거의 같게(간격 88 → 82)."""
    g = []
    rw, rh = 24, 18
    for j, gid in enumerate(("gBronze", "gSilver", "gGold")):
        x = cx + (j - 1) * pitch
        rim = (BRONZE_D, SILVER_D, GOLD_D)[j]
        ry = cy - r - rh + 3
        g.append(f'<rect x="{x - rw / 2}" y="{ry}" width="{rw}" height="{rh}" fill="{RIBBON}"/>')
        g.append(f'<circle cx="{x}" cy="{cy}" r="{r}" fill="url(#{gid})" stroke="{rim}" stroke-width="1.6"/>'
                 f'<circle cx="{x}" cy="{cy}" r="{r - 6}" fill="none" stroke="{rim}" stroke-width="1.2"/>')
        if j < 2:
            g.append(arrow(x + r + 7, x + pitch - r - 7, cy))
    return "".join(g)


# ───────────────────────── 그림 ─────────────────────────
def fig_3_svc_world():
    defs = (gold_grad() + TWILL + metal_grad("gSilver", SILVER_L, SILVER, SILVER_D)
            + metal_grad("gBronze", BRONZE_L, BRONZE, BRONZE_D))
    g = [card(0), card(1), card(2, hi=True), card(3)]
    cxs = [x + CARD_W / 2 for x in CARD_X]

    d, s = panel_sleeve(cxs[0])
    defs += d
    g.append(s)
    g.append(labels(0, "소매에 줄", "미국·덴마크 3~4년"))

    g.append(panel_slide(cxs[1]))
    g.append(labels(1, "어깨에 작게", "프랑스 5년·최대 4개"))

    d, s = chest_plate(cxs[2], "pl3")
    defs += d
    g.append(s)
    g.append(medal(cxs[2], PLT_TOP + MEDAL_DY))
    g.append(step_coins(cxs[2], COIN_Y))
    g.append(badge(2))
    g.append(labels(2, "가슴에 메달", "영국·일본 등 5~15년"))

    d, s = chest_plate(cxs[3], "pl4")
    defs += d
    g.append(s)
    g.append(f'<circle cx="{cxs[3]}" cy="{PLT_TOP + MEDAL_DY}" r="35" fill="none" stroke="{GRAY}" stroke-width="3" '
             f'stroke-dasharray="8 6"/>')
    g.append(labels(3, "근속 표지 없음", "독일·핀란드"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


FIGS = {"3_svc_world": fig_3_svc_world}


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    for key in sys.argv[1:] or list(FIGS):
        pth = os.path.join(OUTDIR, key + ".svg")
        with open(pth, "w", encoding="utf-8") as f:
            f.write(FIGS[key]())
        print("saved", os.path.relpath(os.path.normpath(pth), os.path.normpath(REPO)))
