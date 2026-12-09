import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E402,E702,F403
"""③ 수장·계급 표시 — 기존 그림 3종을 보고서 틀(1200×750, 흰 바탕)에 맞게 다시 배치.

  python3 design/src/v5figs/cat3old.py [key ...]   → design/v5/<key>.svg

gen_options_v5.py 의 fig_shoulder_pair / fig_star_chevron_check / fig_safe_encodings 를 이 파일로 옮겨 와
고쳤다(공용 부품 파일은 고치지 않음). 글자 26px 이상, 그림 안 제목 없음, 내용과 뜻은 기존 그림과 같게.
근속 표지는 계급장처럼 보이지 않는 모양만 쓴다: 잎 관 별(10년)·사선 막대 ／(3년)·소매의 위로 향한 가는 ∧(3년)·
숫자 잎 관. 단 3_svc_check 의 '① 제안 그대로' 열은 헷갈림을 보여 주려고 일부러 맨 별 + 아래 향한 V를 그리고,
바로 옆 빨간 열에 그것과 헷갈리는 실제 계급장(rank_mark)을 둔다.
글자의 '∧'는 Pretendard에 없는 글자라 모양이 같은 'Λ'로 쓴다.
"""
import math  # noqa: E402
from gen_options_v5 import _chev  # noqa: E402  (밑줄 이름은 * 로 들어오지 않음)

W, H = 1200, 750
BLACK = COLORS["black"][1]          # #15171A
AMROK = "#2E5A3E"                   # 검정 위에서도 읽히는 암록 포인트
WARN, WARN_BG = "#9B2C27", "#FBF1F0"   # 기존 3_svc_check '헷갈릴 수 있는 것' 색
OUTDIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")
REPO = os.path.join(os.path.dirname(__file__), "..", "..", "..")


# ───────────────────────── 공통 도우미 ─────────────────────────
def jacket_view(uid, win, scale, at, **kw):
    """jacket_front()를 창(win = 재킷 좌표 x0,y0,x1,y1)으로 잘라 화면 at에 scale 배로 놓는다.
    반환 (defs, body, J): J(x, y)는 재킷 좌표 → 화면 좌표."""
    x0, y0, x1, y1 = win
    d, b = jacket_front(uid=uid, **kw)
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


def plate(x, y, w, L, base=BLACK, uid="b"):
    """견장 확대(내용 없이). 반환 (svg, 내용 가운데 y): 단추 아래 남은 칸의 가운데."""
    tip = w * 0.42
    btn_bottom = tip + 4 + w * 0.12
    cy = y + (btn_bottom + 8 + L - 10) / 2
    return board(x, y, w=w, L=L, base=base, content="", uid=uid), cy


# ───────────────────────── 근속 표지(기존 부품을 옮겨 와 조금 고침) ─────────────────────────
def svc_diag(years, s=1.0, star_sp=3.9):
    """(가) 잎 관 별 = 10년, 사선 막대 ／ = 3년. gen_options_v5.svc_star_diag 와 같은 모양이되
    별 사이를 조금 넓혀(3.6R → 3.9R) 20·26년의 잎 관 두 개가 붙지 않게 했다. (0,0) 기준."""
    ns, rest = divmod(years, 10)
    nd = rest // 3
    R = 13 * s
    star_h = R * 3.4 if ns else 0
    dh, dw, dt, dsp = 34 * s, 16 * s, 8 * s, 19 * s      # 사선 막대 높이·기울기 폭·굵기·간격
    gap = 12 * s if ns and nd else 0
    total = star_h + gap + (dh if nd else 0)
    y = -total / 2
    g = []
    for k in range(ns):
        cx = (k - (ns - 1) / 2) * R * star_sp
        g.append(f'<g transform="translate({cx:.1f},{y + star_h / 2:.1f})">{wreathed_star(R)}</g>')
    if ns:
        y += star_h + gap
    span = (nd - 1) * dsp
    for k in range(nd):
        cx = -span / 2 + k * dsp
        x0, x1 = cx - dw / 2, cx + dw / 2
        g.append(f'<path d="M{x0:.1f},{y + dh:.1f} L{x1 - dt:.1f},{y:.1f} L{x1:.1f},{y:.1f} L{x0 + dt:.1f},{y + dh:.1f} Z" '
                 f'fill="url(#gGold)" stroke="{GOLD_D}" stroke-width=".8"/>')
    return "".join(g)


def svc_up(years, s=1.0, star_sp=3.9):
    """(나) 잎 관 별 = 10년, 위로 향한 가는 ∧ = 3년(소매용). svc_stars_chevrons(up=True, wreath=True, slim=True)와
    같은 모양이되, ∧가 배정된 칸 위로 굵기만큼 올라가던 것을 바로잡고 별 사이를 조금 넓혔다. (0,0) 기준."""
    ns, rest = divmod(years, 10)
    nc = rest // 3
    R = 13 * s
    star_h = R * 3.4 if ns else 0
    hw, dep, t, step = 30 * s, 16 * s, 6 * s, 12 * s
    chev_h = (dep + t + (nc - 1) * step) if nc else 0
    gap = 12 * s if ns and nc else 0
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


def svc_bare(years, s=1.0):
    """사용자 제안 그대로: 맨 별 = 10년, 아래로 향한 V 갈매기 = 3년. 헷갈림 점검용 예시(근속 표지로 쓰지 않음)."""
    return svc_stars_chevrons(years, s=s)


# ───────────────────────── 3A 어깨 좌우 분리(계급 / 근속) ─────────────────────────
def fig_shoulder_pair(base=BLACK, rank=(3, False, "상사"), years=19):
    """가운데: 상의 윗부분(화면 왼쪽 = 착용자 오른쪽). 양옆: 그 어깨의 견장 확대 — 왼쪽 계급, 오른쪽 근속."""
    n, st, rname = rank
    defs = gold_grad() + TWILL
    bw, bl = 176, 470                       # 확대 견장
    bx_l, bx_r = 56, W - 56 - bw
    by = 112
    js = 1.25                               # 재킷 배율
    win = (248, 84, 752, 516)               # 맨 위 단추까지 보이고 그 아래는 흐리게
    jw, jh = (win[2] - win[0]) * js, (win[3] - win[1]) * js
    jx0, jy0 = (W - jw) / 2, by - 4
    d, body, J = jacket_view("sp", win, js, (jx0, jy0), base=base, accent=AMROK, cuff="none",
                             strap_left=rank_mark(n, st, .17),
                             strap_right=f'<g transform="scale(.26)">{svc_diag(years)}</g>')
    defs += d + ('<linearGradient id="spFade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" '
                 'stop-opacity="0"/><stop offset="1" stop-color="#FFFFFF"/></linearGradient>')
    jb = jy0 + jh
    g = [body, f'<rect x="{jx0 - 2:.1f}" y="{jb - 56:.1f}" width="{jw + 4:.1f}" height="58" fill="url(#spFade)"/>']

    # 확대 견장 두 장: 화면 왼쪽 = 착용자 오른쪽 어깨(계급), 화면 오른쪽 = 착용자 왼쪽 어깨(근속)
    pl, cy = plate(bx_l, by, bw, bl, base, "bL")
    pr, _ = plate(bx_r, by, bw, bl, base, "bR")
    g += [pl, pr,
          f'<g transform="translate({bx_l + bw / 2},{cy:.1f})">{rank_mark(n, st, .9)}</g>',
          f'<g transform="translate({bx_r + bw / 2},{cy:.1f})">{svc_diag(years, s=1.55)}</g>']

    # 재킷 견장대(표지 바깥쪽 빈 자리) → 같은 쪽 확대 견장(점선)
    for side, ex in ((-1, bx_l + bw), (1, bx_r)):
        px, py = J(*strap_point(side, 0, 40))
        g.append(f'<path d="M{ex:.1f},{py:.1f} L{px:.1f},{py:.1f}" stroke="{MUTED}" stroke-width="2" '
                 f'stroke-dasharray="7 5" fill="none"/>')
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
    """행 = 하사 6년차·상사 19년차·원사 20년차. 열 = ① 제안 그대로 / 헷갈릴 수 있는 실제 계급장(빨간 판) / ② 구분 장치."""
    rows = [("하사 6년차", 6, "중사", rank_mark(2, False, .66)),
            ("상사 19년차", 19, "원사", rank_mark(3, True, .66)),
            ("원사 20년차", 20, "소장(개념)", officer_board_content("star", 2, 1.1))]
    bw, bl = 120, 186
    c1, c3 = 394, 1054                      # ①·② 열 가운데
    px0, px1 = 552, 892                     # 빨간 판
    top, pitch = 112, 196
    g = [f'<rect x="{px0}" y="28" width="{px1 - px0}" height="{top + 2 * pitch + bl + 16 - 28}" rx="16" fill="{WARN_BG}"/>']
    for cx, h1, h2, col in ((c1, "① 제안 그대로", "별 10년 + 갈매기 3년", INK),
                            ((px0 + px1) / 2, "헷갈릴 수 있는 것", "실제 계급장", WARN),
                            (c3, "② 구분 장치", "잎 관 별 + 사선 막대", INK)):
        g.append(text(cx, 60, h1, 32, 800, col, "middle"))
        g.append(text(cx, 94, h2, 26, 600, MUTED, "middle"))
    rb_x = px0 + 26                          # 빨간 판 안 견장(이름은 그 오른쪽)
    for i, (lab, yrs, rname, rsvg) in enumerate(rows):
        y0 = top + i * pitch
        for x, content in ((c1 - bw / 2, svc_bare(yrs, s=.85)), (rb_x, rsvg), (c3 - bw / 2, svc_diag(yrs, s=1.0))):
            pb, cy = plate(x, y0, bw, bl, base, f"c{i}")
            g.append(pb + f'<g transform="translate({x + bw / 2:.1f},{cy:.1f})">{content}</g>')
        g.append(text(30, cy + 11, lab, 32, 800))
        g.append(text(rb_x + bw + 20, cy + 11, rname, 32, 800, WARN))
    return svg(W, H, "".join(g), gold_grad() + TWILL, bg=PAPER)


# ───────────────────────── 헷갈리지 않는 근속 체계 후보 3가지 ─────────────────────────
def fig_safe_encodings(base=BLACK, years=(3, 6, 10, 13, 19, 26)):
    methods = [("가) 잎 관 별 10년", "+ 사선 막대 3년(어깨)", lambda y: svc_diag(y, s=1.15)),
               ("나) 잎 관 별 10년", "+ 가는 Λ 3년(소매)", lambda y: svc_up(y, s=1.1)),
               ("다) 숫자 잎 관", "1년 단위", lambda y: laurel_number(y, r=46))]
    gx0 = 292
    cw = (W - 24 - gx0) / len(years)
    tw = cw - 14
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
            x = gx0 + j * cw + 7
            g.append(tile(x, y0, tw, th, base))
            g.append(f'<g transform="translate({x + tw / 2:.1f},{cy:.1f})">{fn(yr)}</g>')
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
