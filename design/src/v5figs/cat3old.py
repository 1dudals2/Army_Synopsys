import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E402,E702,F403
"""③ 수장·계급 표시 — 기존 그림 3종을 보고서 틀(1200×750, 흰 바탕)에 맞게 다시 배치.

  python3 design/src/v5figs/cat3old.py [key ...]   → design/v5/<key>.svg

gen_options_v5.py 의 fig_shoulder_pair / fig_star_chevron_check / fig_safe_encodings 를 이 파일로 옮겨 와
고쳤다(공용 부품 파일은 고치지 않음). 글자 26px 이상, 그림 안 제목 없음, 내용과 뜻은 기존 그림과 같게.
근속 표지는 계급장처럼 보이지 않는 모양만 쓴다: 잎 관 별(10년)·사선 막대 ／(3년)·소매의 위로 향한 가는 ∧(3년)·
숫자 잎 관. 단 3_svc_check 의 '① 제안 그대로' 열은 헷갈림을 보여 주려고 일부러 맨 별 + 아래 향한 V를 그리고,
바로 옆 빨간 열에 그것과 헷갈리는 실제 계급장(rank_mark)을 둔다.
글자의 '∧'는 Pretendard에 없는 글자라 모양이 같은 'Λ'로 쓴다.

검수 반영(다른 그림과 맞춤): 사선 막대는 공용 svc_star_diag(45°, 모든 그림 통일)를 쓴다. 3A 재킷·견장은 1A 추천안
(흑색 + 암록 칼라·암록 견장대 금 테)으로 3B·3D와 같게, 연결 점선 색도 3B와 같게. 소매 ∧ 굵기·별과의 간격은 3C와 같게.
"""
import math  # noqa: E402
from gen_options_v5 import _chev  # noqa: E402  (밑줄 이름은 * 로 들어오지 않음)

W, H = 1200, 750
BLACK = COLORS["black"][1]          # #15171A
AMROK = "#2A5034"                   # 육군 공식 상징색 암록색(RGB 42/80/52). 검정 위 경계는 금 테가 맡음
GOLD_P = "#C9A13E"                  # 가는 선·테두리용 금색(3B 슬라이드 금 테와 같음)
LINK = "#959C96"                    # 연결 점선: 흰 바탕과 검은 재킷 위 모두에서 보이는 회색(3B와 같음)
WARN, WARN_BG = "#9B2C27", "#FBF1F0"   # 기존 3_svc_check '헷갈릴 수 있는 것' 색
SVC_T = 4.5                         # 소매 ∧ 굵기(단위당) — 3C(cat3new)와 같게. 공용 slim(6)은 계급장 갈매기처럼 굵어 보임
OUTDIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")
REPO = os.path.join(os.path.dirname(__file__), "..", "..", "..")
BACK_COLLAR = 'd="M432,108 Q500,86 568,108 L560,122 Q500,104 440,122 Z" fill="'   # jacket_front()의 목 뒤 칼라 띠


# ───────────────────────── 공통 도우미 ─────────────────────────
def jacket_view(uid, win, scale, at, back_collar=None, **kw):
    """jacket_front()를 창(win = 재킷 좌표 x0,y0,x1,y1)으로 잘라 화면 at에 scale 배로 놓는다.
    back_collar: 목 뒤 칼라 띠 색(collar_fill은 앞 칼라 잎에만 칠해져 목 뒤에서 끊기므로 따로 칠한다; cat3new와 같은 방법).
    반환 (defs, body, J): J(x, y)는 재킷 좌표 → 화면 좌표."""
    x0, y0, x1, y1 = win
    d, b = jacket_front(uid=uid, **kw)
    if back_collar:
        i = b.find(BACK_COLLAR)
        if i >= 0:
            j = b.find('"', i + len(BACK_COLLAR))
            b = b[:i + len(BACK_COLLAR)] + back_collar + b[j:]
    d += f'<clipPath id="{uid}Win"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/></clipPath>'
    ox, oy = at
    body = (f'<g transform="translate({ox:.1f},{oy:.1f}) scale({scale}) translate({-x0},{-y0})">'
            f'<g clip-path="url(#{uid}Win)">{b}</g></g>')

    def J(x, y):
        return ox + (x - x0) * scale, oy + (y - y0) * scale
    return d, body, J


def strap_point(side, lx, ly):
    """jacket_front() 견장대 위 내용 좌표(lx, ly; 위 = 목 쪽, 0,0 = 내용 가운데) → 재킷 좌표.
    side=-1 화면 왼쪽(착용자 오른쪽), +1 화면 오른쪽. 계산은 jacket_front()와 같다."""
    p0 = (440, 136) if side < 0 else (560, 136)
    p1 = (314, 178) if side < 0 else (686, 178)
    ux, uy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(ux, uy)
    ux, uy = ux / L, uy / L
    mx, my = p0[0] + ux * L * 0.58, p0[1] + uy * L * 0.58
    a = math.atan2(-ux, uy)
    return mx + lx * math.cos(a) - ly * math.sin(a), my + lx * math.sin(a) + ly * math.cos(a)


def dot(x, y, r=6):
    """설명선 끝 점(가리키는 부품 위)."""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{GOLD_D}" stroke="#FFFFFF" stroke-width="2.2"/>'


def tile(x, y, w, h, fill=BLACK, rx=14):
    """원단 견본 칸(검정 + 아주 옅은 능직 결)."""
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"/>'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="url(#twill)"/>')


def plate(x, y, w, L, base=BLACK, uid="b", edge=None):
    """견장 확대(내용 없이). edge = 금 테 색(None이면 테 없음). 반환 (svg, 내용 가운데 y): 단추 아래 남은 칸의 가운데."""
    tip = w * 0.42
    btn_bottom = tip + 4 + w * 0.12
    cy = y + (btn_bottom + 8 + L - 10) / 2
    return board(x, y, w=w, L=L, base=base, edge=edge, content="", uid=uid), cy


# ───────────────────────── 근속 표지(기존 부품을 옮겨 와 조금 고침) ─────────────────────────
def svc_diag(years, s=1.0):
    """(가) 잎 관 별 = 10년, 사선 막대 ／ = 3년. 공용 svc_star_diag 그대로(사선 막대 45°, 별 사이 3.9R:
    모든 그림 통일). 예전 사본(거의 세운 77° 막대)은 재킷 정면도의 견장 위에서 가로줄(≡, 병 계급장)처럼 누워 보여 버렸다."""
    return svc_star_diag(years, s=s)


def svc_up(years, s=1.0, star_sp=3.9):
    """(나) 잎 관 별 = 10년, 위로 향한 가는 ∧ = 3년(소매용). svc_stars_chevrons(up=True, wreath=True, slim=True)를
    옮겨 와 ∧가 배정된 칸 위로 굵기만큼 올라가던 것을 바로잡았고, 3C(소매 그림)와 같게 ∧를 가늘게(6 → 4.5)·
    별과 ∧ 사이를 넓게(12 → 14: 별 + 갈매기가 원사 계급장처럼 한 덩어리로 읽히지 않게) 했다. (0,0) 기준."""
    ns, rest = divmod(years, 10)
    nc = rest // 3
    R = 13 * s
    star_h = R * 3.4 if ns else 0
    hw, dep, t, step = 30 * s, 16 * s, SVC_T * s, 12 * s
    chev_h = (dep + t + (nc - 1) * step) if nc else 0
    gap = 14 * s if ns and nc else 0
    y = -(star_h + gap + chev_h) / 2
    g = []
    for k in range(ns):
        cx = (k - (ns - 1) / 2) * R * star_sp
        g.append(f'<g transform="translate({cx:.1f},{y + star_h / 2:.1f})">{wreathed_star(R)}</g>')
    if ns:
        y += star_h + gap
    for k in range(nc):
        g.append(_chev(0, y + t + k * step, hw, dep, t, up=True))      # 꼭짓점 = 위, 굵기만큼 내려 둔다
    return "".join(g)


def svc_up_h(years, s=1.0):
    """svc_up(years, s) 그림의 전체 높이(별 칸 + 사이 + ∧ 묶음)."""
    ns, rest = divmod(years, 10)
    nc = rest // 3
    star_h = 13 * s * 3.4 if ns else 0
    chev_h = (16 * s + SVC_T * s + (nc - 1) * 12 * s) if nc else 0
    return star_h + (14 * s if ns and nc else 0) + chev_h


def svc_up_dy(years, all_years, s=1.0):
    """별과 ∧가 함께 있는 칸끼리 잎 관 별 높이를 맞추는 세로 이동값(그중 가장 높은 그림은 칸 가운데 그대로)."""
    both = [y for y in all_years if y >= 10 and (y % 10) // 3]
    if years not in both:
        return 0
    return (svc_up_h(years, s) - max(svc_up_h(y, s) for y in both)) / 2


def svc_bare(years, s=1.0):
    """사용자 제안 그대로: 맨 별 = 10년, 아래로 향한 V 갈매기 = 3년. 헷갈림 점검용 예시(근속 표지로 쓰지 않음)."""
    return svc_stars_chevrons(years, s=s)


# ───────────────────────── 3A 어깨 좌우 분리(계급 / 근속) ─────────────────────────
def fig_shoulder_pair(base=BLACK, rank=(3, False, "상사"), years=19, strap_base=AMROK, edge=GOLD_P):
    """가운데: 상의 윗부분(화면 왼쪽 = 착용자 오른쪽). 양옆: 그 어깨의 견장 확대 — 왼쪽 계급, 오른쪽 근속.
    재킷·견장은 1A 추천안(흑색 + 암록 칼라, 암록 견장대 금 테)으로 3B·3D와 같게 둬서 3A·3B가 '다는 자리만 다름'으로 읽히게 한다."""
    n, st, rname = rank
    defs = gold_grad() + TWILL
    bw, bl = 176, 470                       # 확대 견장
    bx_l, bx_r = 56, W - 56 - bw
    by = 112
    js = 1.25                               # 재킷 배율
    win = (248, 84, 752, 516)               # 맨 위 단추까지 보이고 그 아래는 흐리게
    jw, jh = (win[2] - win[0]) * js, (win[3] - win[1]) * js
    jx0, jy0 = (W - jw) / 2, by - 4
    d, body, J = jacket_view("sp", win, js, (jx0, jy0), back_collar=strap_base, collar_fill=strap_base, base=base,
                             accent=strap_base, strap="accent", strap_edge=edge, cuff="none",
                             strap_left=rank_mark(n, st, .17),
                             strap_right=f'<g transform="scale(.26)">{svc_diag(years)}</g>')
    defs += d + ('<linearGradient id="spFade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" '
                 'stop-opacity="0"/><stop offset="1" stop-color="#FFFFFF"/></linearGradient>')
    jb = jy0 + jh
    g = [body, f'<rect x="{jx0 - 2:.1f}" y="{jb - 56:.1f}" width="{jw + 4:.1f}" height="58" fill="url(#spFade)"/>']

    # 확대 견장 두 장: 화면 왼쪽 = 착용자 오른쪽 어깨(계급), 화면 오른쪽 = 착용자 왼쪽 어깨(근속)
    pl, cy = plate(bx_l, by, bw, bl, strap_base, "bL", edge)
    pr, _ = plate(bx_r, by, bw, bl, strap_base, "bR", edge)
    g += [pl, pr,
          f'<g transform="translate({bx_l + bw / 2},{cy:.1f})">{rank_mark(n, st, .9)}</g>',
          f'<g transform="translate({bx_r + bw / 2},{cy:.1f})">{svc_diag(years, s=1.55)}</g>']

    # 재킷 견장대(표지 바깥쪽 빈 자리) → 같은 쪽 확대 견장(점선, 3B와 같은 색·모양)
    for side, ex in ((-1, bx_l + bw), (1, bx_r)):
        px, py = J(*strap_point(side, 0, 40))
        g.append(f'<path d="M{ex:.1f},{py:.1f} L{px:.1f},{py:.1f}" stroke="{LINK}" stroke-width="2.2" '
                 f'stroke-dasharray="6 5" fill="none"/>')
        g.append(dot(px, py))

    ns, nd = years // 10, (years % 10) // 3
    parts = (["10년" if ns == 1 else f"10년 × {ns}"] if ns else []) + ([f"3년 × {nd}"] if nd else [])
    for bx, where, main, sub in ((bx_l, "착용자 오른쪽 어깨", "계급", rname),
                                 (bx_r, "착용자 왼쪽 어깨", f"근속 {years}년", " + ".join(parts))):
        cx = bx + bw / 2
        g.append(text(cx, by - 26, where, 28, 700, INK, "middle"))
        g.append(text(cx, by + bl + 54, main, 34, 800, INK, "middle"))
        g.append(text(cx, by + bl + 96, sub, 28, 600, MUTED, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 별·V 근속 표시의 헷갈림 점검 ─────────────────────────
def fig_star_chevron_check(base=BLACK):
    """행 = 하사 근속 6년·상사 근속 19년·원사 근속 20년. 열 = ① 제안 그대로 / 헷갈릴 수 있는 실제 계급장(빨간 판) / ② 구분 장치.
    행 이름은 두 줄(계급 / 근속 n년): 'n년차'는 'n번째 해(만 n-1년)'로도 읽혀 표지 개수와 어긋날 수 있고, 다른 그림의 '근속 19년'과 맞춘다."""
    rows = [("하사", 6, "중사", rank_mark(2, False, .66)),
            ("상사", 19, "원사", rank_mark(3, True, .66)),
            ("원사", 20, "소장(개념)", officer_board_content("star", 2, 1.1))]
    bw, bl = 120, 186
    # 행 이름은 ① 견장 바로 왼쪽에 오른쪽 맞춤(이름과 견장 사이가 비지 않게), 전체를 가운데로: 좌우 여백 약 115
    c1, c3 = 323, 983                       # ①·② 열 가운데
    px0, px1 = 481, 821                     # 빨간 판
    top, pitch = 116, 198                   # 열 제목 아래·행 사이를 조금 띄움
    g = [f'<rect x="{px0}" y="28" width="{px1 - px0}" height="{top + 2 * pitch + bl + 16 - 28}" rx="16" fill="{WARN_BG}"/>']
    for cx, h1, h2, col in ((c1, "① 제안 그대로", "별 10년 + 갈매기 3년", INK),
                            ((px0 + px1) / 2, "헷갈릴 수 있는 것", "실제 계급장", WARN),
                            (c3, "② 구분 장치", "잎 관 별 + 사선 막대", INK)):
        g.append(text(cx, 60, h1, 32, 800, col, "middle"))
        g.append(text(cx, 94, h2, 26, 600, MUTED, "middle"))
    rb_x = px0 + 26                          # 빨간 판 안 견장(이름은 그 오른쪽)
    for i, (lab, yrs, rname, rsvg) in enumerate(rows):
        y0 = top + i * pitch
        # ② s=.9: 20년의 잎 관 별 두 개가 견장 재봉선(안쪽 점선) 안에 들어오고, 19년은 단추·아래 재봉선과 띄운다
        for x, content in ((c1 - bw / 2, svc_bare(yrs, s=.85)), (rb_x, rsvg), (c3 - bw / 2, svc_diag(yrs, s=.9))):
            pb, cy = plate(x, y0, bw, bl, base, f"c{i}")
            g.append(pb + f'<g transform="translate({x + bw / 2:.1f},{cy:.1f})">{content}</g>')
        g.append(text(c1 - bw / 2 - 34, cy - 4, lab, 32, 800, INK, "end"))
        g.append(text(c1 - bw / 2 - 34, cy + 32, f"근속 {yrs}년", 28, 600, INK, "end"))
        g.append(text(rb_x + bw + 20, cy + 11, rname, 32, 800, WARN))
    return svg(W, H, "".join(g), gold_grad() + TWILL, bg=PAPER)


# ───────────────────────── 헷갈리지 않는 근속 체계 후보 3가지 ─────────────────────────
def fig_safe_encodings(base=BLACK, years=(3, 6, 10, 13, 19, 26)):
    # 26년 칸의 잎 관 별 두 개가 칸 좌우에 붙지 않게: 칸을 조금 넓히고(gx0 292→284, 칸 사이 14→10) 표지는 s=1.1
    methods = [("가) 잎 관 별 10년", "+ 사선 막대 3년(어깨)", lambda y: svc_diag(y, s=1.1)),
               ("나) 잎 관 별 10년", "+ 가는 Λ 3년(소매)", lambda y: svc_up(y, s=1.1)),
               ("다) 숫자 잎 관", "1년 단위", lambda y: laurel_number(y, r=46))]
    gx0 = 284
    cw = (W - 24 - gx0) / len(years)
    tw = cw - 10
    top, th, gap = 92, 196, 14
    g = []
    for j, yr in enumerate(years):
        g.append(text(gx0 + j * cw + cw / 2, 66, f"{yr}년", 32, 800, INK, "middle"))
    for i, (h1, h2, fn) in enumerate(methods):
        y0 = top + i * (th + gap)
        cy = y0 + th / 2
        g.append(text(30, cy - 6, h1, 30, 800))
        g.append(text(30, cy + 32, h2, 26, 600, MUTED))
        for j, yr in enumerate(years):
            x = gx0 + j * cw + (cw - tw) / 2      # 칸을 연수 제목 아래 가운데에
            g.append(tile(x, y0, tw, th, base))
            # 나) 행: 별 + ∧ 칸(13·19·26년)은 잎 관 별 높이를 맞춘다(∧ 개수에 따라 별이 오르내리지 않게; 가) 행처럼)
            dy = svc_up_dy(yr, years, s=1.1) if i == 1 else 0
            g.append(f'<g transform="translate({x + tw / 2:.1f},{cy + dy:.1f})">{fn(yr)}</g>')
    return svg(W, H, "".join(g), gold_grad() + TWILL, bg=PAPER)


FIGS = {
    "3_shoulder_pair": fig_shoulder_pair,
    "3_svc_check": fig_star_chevron_check,
    "3_svc_safe3": fig_safe_encodings,
}


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    for key in sys.argv[1:] or list(FIGS):
        pth = os.path.join(OUTDIR, key + ".svg")
        with open(pth, "w", encoding="utf-8") as f:
            f.write(FIGS[key]())
        print("saved", os.path.relpath(os.path.normpath(pth), os.path.normpath(REPO)))
