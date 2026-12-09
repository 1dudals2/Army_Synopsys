import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E702,F403
from gen_options_v5 import _chev  # noqa: E402  (밑줄 이름은 * 로 들어오지 않음)
from gen_assets import insignia_center_y  # noqa: E402

# ③ 수장·계급 표시 — 새 옵션 그림 3종(3B·3C·3D). 캔버스 1200×750, 흰 바탕.
#   python3 design/src/v5figs/cat3new.py [key ...]   → design/v5/<key>.svg
# 공용 부품(gen_options_v5)은 고치지 않고 불러 쓴다. 근속 표지는 계급장처럼 보이지 않는 모양만 쓴다:
# 잎 관 별(10년)·사선 막대 ／(3년)·소매의 위로 향한 가는 ∧(3년)·숫자 잎 관. 실제 계급장은 rank_mark()로만 그린다.
# 글자의 '∧'는 Pretendard에 없는 글자라 모양이 같은 'Λ'로 쓴다.

W, H = 1200, 750
BLACK = COLORS["black"][1]          # #15171A
AMROK = "#2E5A3E"                   # 검정 위에서도 읽히는 암록 포인트
GOLD_P = "#C9A13E"                  # 가는 선·테두리용 금색
NOTE_BG = "#F2F3F1"
OUTDIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")


# ───────────────────────── 공통 도우미 ─────────────────────────
def jacket_view(uid, win, scale, at, **kw):
    """jacket_front()를 창(win = 재킷 좌표 x0,y0,x1,y1)으로 잘라 화면 at에 scale 배로 놓는다.
    반환 (defs, body, J): J(x, y)는 재킷 좌표 → 화면 좌표."""
    x0, y0, x1, y1 = win
    d, b = jacket_front(uid=uid, **kw)
    d += f'<clipPath id="{uid}Win"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/></clipPath>'
    ox, oy = at
    body = (f'<g transform="translate({ox},{oy}) scale({scale}) translate({-x0},{-y0})">'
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


def pointer(x0, y0, x1, y1, dot=True):
    """설명선: (x0,y0) = 가리키는 부품 위 점(금 점), (x1,y1) = 글 쪽 끝."""
    g = f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="{MUTED}" stroke-width="2" fill="none"/>'
    if dot:
        g += f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="5.5" fill="{GOLD_D}" stroke="#FFFFFF" stroke-width="2"/>'
    return g


def tile(x, y, w, h, fill=BLACK, rx=14):
    """원단 견본 칸(검정 + 아주 옅은 능직 결)."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#twill)"/>')


def note(cx, y, s, size=26, pad=22):
    """옅은 회색 알약 바탕의 작은 메모(가운데 정렬). y = 글자 기준선."""
    w = text_w(s, size) + pad * 2
    return (f'<rect x="{cx - w / 2:.1f}" y="{y - size * 1.05:.1f}" width="{w:.1f}" height="{size * 1.6:.1f}" rx="{size * .8:.1f}" '
            f'fill="{NOTE_BG}"/>' + text(cx, y, s, size, 600, MUTED, "middle"))


def text_w(s, size):
    """대략적인 글 폭(한글 1em, 숫자·영문 .6em, 빈칸 .28em, 문장부호 .3em)."""
    w = 0
    for ch in s:
        if "가" <= ch <= "힣":
            w += 1.0
        elif ch == " ":
            w += .28
        elif ch.isalnum():
            w += .62
        else:
            w += .32
    return w * size


def slide(x, y, w, L, top_svg, bottom_svg, top_y, bottom_y, uid="sl"):
    """암록 바탕 + 금 테 견장 슬라이드 확대(위 = 목 쪽). top_y·bottom_y = 위 끝에서 내용 가운데까지 거리."""
    g = board(x, y, w=w, L=L, base=AMROK, edge=GOLD_P, content="", uid=uid)
    g += f'<g transform="translate({x + w / 2},{y + top_y})">{top_svg}</g>'
    g += f'<g transform="translate({x + w / 2},{y + bottom_y})">{bottom_svg}</g>'
    return g


def rank_tip(n, scale):
    """rank_mark(n)에서 맨 아래 갈매기 오른팔 위의 점(설명선 끝). (0,0) = rank_mark 가운데."""
    # 맨 아래 갈매기: 꼭짓점 (60,96), 오른팔 끝 (106,65)~(106,77). 팔 가운데쯤(x=88)을 가리킨다.
    x, y = 88, 96 - (88 - 60) * 31 / 46 + 6
    return (x - 60) * scale, (y - insignia_center_y(n)) * scale


# ───────────────────────── 3B 양 어깨 계급장 아래 ─────────────────────────
def fig_3B_shoulder_both():
    defs = gold_grad() + TWILL
    bundle = (f'<g transform="translate(0,-32)">{rank_mark(3, False, .17)}</g>'
              f'<g transform="translate(0,31)">{svc_star_diag(19, s=.23)}</g>')
    js = 1.12
    win = (250, 84, 750, 474)
    sw, sL, sy = 160, 460, 56                      # 확대 슬라이드
    sxL = 40
    jx0, jy0 = sxL + sw + 34, 70
    jw = (win[2] - win[0]) * js
    sxR = jx0 + jw + 34
    d, body, J = jacket_view("q1", win, js, (jx0, jy0), base=BLACK, accent=AMROK, strap="accent",
                             strap_edge=GOLD_P, cuff="none", strap_left=bundle, strap_right=bundle)
    defs += d
    g = [body]

    # 확대 슬라이드 두 장(양 어깨에 같은 것) — 재킷 양옆, 각 어깨 쪽
    r_s, s_s = .75, .95
    top_y, bot_y = 186, 356
    for sx, uid in ((sxL, "bL"), (sxR, "bR")):
        g.append(slide(sx, sy, sw, sL, rank_mark(3, False, r_s), svc_star_diag(19, s=s_s), top_y, bot_y, uid=uid))
    # 재킷 견장 바깥 끝 → 같은 쪽 확대 슬라이드(점선)
    for side, edge_x in ((-1, sxL + sw), (1, sxR)):
        ex, ey = J(*strap_point(side, 0, 54))
        g.append(f'<path d="M{ex:.1f},{ey:.1f} L{edge_x:.1f},{ey:.1f}" stroke="{MUTED}" stroke-width="2" '
                 f'stroke-dasharray="6 5" fill="none"/>')
    # 오른쪽 슬라이드에 이름표(설명선 끝 = 계급장 갈매기 / 잎 관 별)
    cxR = sxR + sw / 2
    lx = sxR + sw + 20
    tx, ty = rank_tip(3, r_s)
    g.append(pointer(cxR + tx, sy + top_y + ty, lx, sy + top_y + ty))
    g.append(text(lx + 10, sy + top_y + ty + 11, "계급", 32, 800))
    R = 13 * s_s
    star_cy = -(R * 3.4 + 12 * s_s + 34 * s_s) / 2 + R * 3.4 / 2   # svc_star_diag 안 잎 관 별 가운데
    wy = sy + bot_y + star_cy
    g.append(pointer(cxR + R * 1.45, wy, lx, wy))
    g.append(text(lx + 10, wy + 11, "근속 19년", 32, 800))
    # 재킷 아래 글
    cx = jx0 + jw / 2
    g.append(text(cx, 594, "양 어깨 같게", 34, 800, INK, "middle"))
    g.append(note(cx, 680, "프랑스 육군: 계급장 아래 5년마다 1개", 26))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 3C 소매 근속 표지 ─────────────────────────
def svc_up(years, s=1.0, star_sp=3.95):
    """잎 관 별(10년) + 위로 향한 가는 갈매기 ∧(3년). svc_stars_chevrons(up=True, wreath=True, slim=True)와 같은
    모양이되 별 사이를 조금 넓히고(30년 별 3개가 붙지 않게) 실제 그림 위·아래 끝을 함께 돌려준다.
    반환 (svg, (top, bottom)), (0,0) = 그림 세로 가운데."""
    ns, rest = divmod(years, 10)
    nc = rest // 3
    R, vis = 13 * s, 24 * s                         # vis = 잎 관 별의 보이는 반지름(잎 끝 포함)
    hw, dep, t, step = 30 * s, 16 * s, 6 * s, 12 * s
    parts, y = [], 0.0
    if ns:
        for k in range(ns):
            cx = (k - (ns - 1) / 2) * R * star_sp
            parts.append(f'<g transform="translate({cx:.1f},{vis:.1f})">{wreathed_star(R)}</g>')
        y = 2 * vis + (8 * s if nc else 0)
    for k in range(nc):
        parts.append(_chev(0, y + t + k * step, hw, dep, t, up=True))
    bottom = (y + t + (nc - 1) * step + dep) if nc else 2 * vis
    return f'<g transform="translate(0,{-bottom / 2:.1f})">{"".join(parts)}</g>', (-bottom / 2, bottom / 2)


def fig_3C_sleeve_service():
    defs = gold_grad() + TWILL
    g = []
    k = 1.2                                       # 소매 확대 배율(sleeve_side: 폭 200, 1cm ≈ 16.6px)
    sh = 470                                      # 소매 길이(수장은 소매 끝에서 7cm 그대로)
    xs = [30, 294, 558]
    y_top = 24
    for i, (yrs, lab) in enumerate(((6, "6년"), (19, "19년"), (30, "30년"))):
        uid = f"sv{i}"
        clip, sl, (yc, bh) = sleeve_side(0, 0, BLACK, band="mugung", stripes=None, uid=uid, h=sh)
        mark, (top, bottom) = svc_up(yrs)
        cy = yc - bh / 2 - 17 - bottom            # 표지 아래 끝이 수장 위 약 1cm(17px)
        defs += clip + (f'<linearGradient id="{uid}F" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
                        f'<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>')
        g.append(f'<g transform="translate({xs[i]},{y_top}) scale({k})">{sl}'
                 f'<g transform="translate(100,{cy:.1f})">{mark}</g>'
                 f'<rect x="-4" y="-2" width="208" height="80" fill="url(#{uid}F)"/></g>')
        g.append(text(xs[i] + 100 * k, y_top + (sh + 10) * k + 56, lab, 34, 800, INK, "middle"))

    # 계급 V ↔ 근속 Λ 비교(실제 중사 계급장 vs 근속 6년 표지)
    px, pw = 846, 330
    ts, row_gap = 120, 44
    ph = 36 * 2 + ts * 2 + row_gap
    py = 236
    g.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="18" fill="{NOTE_BG}"/>')
    svc6, (t6, b6) = svc_up(6, s=1.3)
    rows = [(rank_mark(2, False, .66), "계급 V", "굵게·아래로"),
            (svc6, "근속 Λ", "가늘게·위로")]
    for j, (mk, t1, t2) in enumerate(rows):
        ty = py + 36 + j * (ts + row_gap)
        g.append(tile(px + 24, ty, ts, ts))
        g.append(f'<g transform="translate({px + 24 + ts / 2},{ty + ts / 2})">{mk}</g>')
        g.append(text(px + 24 + ts + 22, ty + 52, t1, 32, 800))
        g.append(text(px + 24 + ts + 22, ty + 94, t2, 28, 600, MUTED))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 3D 숫자 잎 관 ─────────────────────────
def fig_3D_number_badge():
    defs = gold_grad() + TWILL
    g = []
    top = 96
    cap_y = 640
    # 왼쪽: 견본(큰 19 + 작은 3·10·26)
    bx, bw = 24, 340
    g.append(tile(bx, top, bw, bw, rx=20))
    g.append(f'<g transform="translate({bx + bw / 2},{top + bw / 2})">{laurel_number(19, r=88)}</g>')
    sw_, gap = 106, 11
    sy_ = top + bw + 14
    for i, n in enumerate((3, 10, 26)):
        x = bx + i * (sw_ + gap)
        g.append(tile(x, sy_, sw_, sw_))
        g.append(f'<g transform="translate({x + sw_ / 2},{sy_ + sw_ / 2})">{laurel_number(n, r=33)}</g>')
    g.append(text(bx + bw / 2, cap_y, "1년 단위", 32, 800, INK, "middle"))

    # 가운데: 재킷(암록 칼라) + 왼쪽 가슴 주머니 위 숫자 잎 관
    js = 1.16
    win = (252, 84, 748, 484)
    jx0, jy0 = 392, top
    rk = rank_mark(3, False, .15)
    d, body, J = jacket_view("q2", win, js, (jx0, jy0), base=BLACK, accent=AMROK, collar_fill=AMROK,
                             strap="accent", strap_edge=GOLD_P, cuff="none", strap_left=rk, strap_right=rk)
    defs += d
    g.append(body)
    bxj, byj = J(614, 315)                         # 라펠 끝선과 주머니 뚜껑 사이(착용자 왼쪽 = 화면 오른쪽)
    g.append(f'<g transform="translate({bxj:.1f},{byj:.1f}) scale({js})">{laurel_number(19, r=15)}</g>')
    g.append(f'<circle cx="{bxj:.1f}" cy="{byj:.1f}" r="{24 * js:.1f}" fill="none" stroke="#FFFFFF" stroke-width="2.5" '
             f'stroke-dasharray="7 5"/>')
    g.append(text(jx0 + (win[2] - win[0]) * js / 2, cap_y, "가슴 주머니 위", 32, 800, INK, "middle"))

    # 오른쪽: 견장 슬라이드(계급장 아래)
    sw, sL = 160, 464
    sx = W - 24 - sw - 8
    g.append(slide(sx, top, sw, sL, rank_mark(3, False, .75), laurel_number(19, r=31), 186, 356, uid="b3"))
    g.append(text(sx + sw / 2, cap_y, "계급장 아래", 32, 800, INK, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


FIGS = {
    "3B_shoulder_both": fig_3B_shoulder_both,
    "3C_sleeve_service": fig_3C_sleeve_service,
    "3D_number_badge": fig_3D_number_badge,
}


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    for key in sys.argv[1:] or list(FIGS):
        pth = os.path.join(OUTDIR, key + ".svg")
        with open(pth, "w", encoding="utf-8") as f:
            f.write(FIGS[key]())
        print("saved", os.path.normpath(os.path.relpath(pth, os.path.join(os.path.dirname(__file__), "..", "..", ".."))))
