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
AMROK = "#2A5034"                   # 육군 공식 상징색 암록색(RGB 42/80/52). 검정 위 경계는 금 테가 맡음
GOLD_P = "#C9A13E"                  # 가는 선·테두리용 금색
NOTE_BG = "#F2F3F1"
LINK = "#959C96"                    # 연결 점선: 흰 바탕과 검은 재킷 위 모두에서 보이는 회색
DIVIDER = "#AFB4AE"                 # 칸 구분선
COLLAR_3D = AMROK                   # 3D 재킷 칼라색: 1A 추천안(흑색 + 암록 칼라)에 맞춘다. 3B도 같은 암록 칼라
OUTDIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")


# ───────────────────────── 공통 도우미 ─────────────────────────
BACK_COLLAR = 'd="M432,108 Q500,86 568,108 L560,122 Q500,104 440,122 Z" fill="'   # jacket_front()의 목 뒤 칼라 띠


def jacket_view(uid, win, scale, at, back_collar=None, **kw):
    """jacket_front()를 창(win = 재킷 좌표 x0,y0,x1,y1)으로 잘라 화면 at에 scale 배로 놓는다.
    back_collar: 목 뒤 칼라 띠 색. jacket_front()의 collar_fill은 앞 칼라 잎에만 칠해져 칼라가 목 뒤에서 끊겨
    보이므로, 공용 부품을 고치지 않고 여기서 그 띠의 색만 바꾼다.
    반환 (defs, body, J): J(x, y)는 재킷 좌표 → 화면 좌표."""
    x0, y0, x1, y1 = win
    d, b = jacket_front(uid=uid, **kw)
    if back_collar:
        i = b.find(BACK_COLLAR)
        assert i >= 0, "jacket_front()의 목 뒤 칼라 띠를 찾지 못함"
        j = b.find('"', i + len(BACK_COLLAR))
        b = b[:i + len(BACK_COLLAR)] + back_collar + b[j:]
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


def dot(x, y, r=6):
    """설명선·연결선 끝 점(가리키는 부품 위). 3A(어깨 좌우 분리) 그림과 같은 모양."""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{GOLD_D}" stroke="#FFFFFF" stroke-width="2.2"/>'


def bracket(x, y0, y1, tick=10):
    """세로 괄호(끝이 왼쪽으로 꺾임): 확대 슬라이드 오른쪽에서 부품 하나의 위아래 범위를 묶는다."""
    return (f'<path d="M{x - tick:.1f},{y0:.1f} L{x:.1f},{y0:.1f} L{x:.1f},{y1:.1f} L{x - tick:.1f},{y1:.1f}" '
            f'fill="none" stroke="{MUTED}" stroke-width="2.4" stroke-linejoin="round"/>')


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


# ───────────────────────── 3B 양 어깨 계급장 아래 ─────────────────────────
def fig_3B_shoulder_both():
    defs = gold_grad() + TWILL
    # 견장 위 묶음: 계급장(위)과 근속 표지(아래)의 자리를 확대 슬라이드와 같은 비율로 둔다(바깥 끝은 연결점 자리로 비움)
    bundle = (f'<g transform="translate(0,-32)">{rank_mark(3, False, .17)}</g>'
              f'<g transform="translate(0,24)">{svc_star_diag(19, s=.23)}</g>')
    # 정면도는 견장 내용을 견장 방향대로 돌려 단다. 같은 그림을 그대로 돌리면 화면 왼쪽 견장에서 사선 막대가
    # 거의 가로줄(≡, 병 계급장처럼)로 눕는다. 그래서 화면 왼쪽 견장에는 좌우를 뒤집은 거울 짝을 단다:
    # 양쪽 막대가 모두 사선으로 보이고 양 어깨가 거울처럼 같아 보인다(계급장·잎 관 별은 좌우 대칭이라 그대로).
    bundle_l = f'<g transform="scale(-1,1)">{bundle}</g>'
    js = 1.12
    win = (250, 84, 750, 474)
    sw, sL, sy = 160, 460, 56                      # 확대 슬라이드
    sxL = 40
    jx0, jy0 = sxL + sw + 34, 70
    jw = (win[2] - win[0]) * js
    sxR = jx0 + jw + 34
    d, body, J = jacket_view("q1", win, js, (jx0, jy0), back_collar=AMROK, collar_fill=AMROK, base=BLACK, accent=AMROK, strap="accent",
                             strap_edge=GOLD_P, cuff="none", strap_left=bundle_l, strap_right=bundle)
    defs += d
    g = [body]

    # 확대 슬라이드 두 장(양 어깨에 같은 것) — 재킷 양옆, 각 어깨 쪽
    r_s, s_s = .75, .95
    top_y, bot_y = 186, 356
    # 확대 슬라이드도 재킷 견장과 같은 마주 보는 짝: 화면 왼쪽(착용자 오른쪽) 것은 근속 표지를 좌우로 뒤집는다
    svc_r = svc_star_diag(19, s=s_s)
    svc_l = f'<g transform="scale(-1,1)">{svc_r}</g>'
    for sx, uid, svc in ((sxL, "bL", svc_l), (sxR, "bR", svc_r)):
        g.append(slide(sx, sy, sw, sL, rank_mark(3, False, r_s), svc, top_y, bot_y, uid=uid))
    # 재킷 견장 바깥 끝(점) → 같은 쪽 확대 슬라이드(점선)
    for side, edge_x in ((-1, sxL + sw), (1, sxR)):
        ex, ey = J(*strap_point(side, 0, 49))
        g.append(f'<path d="M{ex:.1f},{ey:.1f} L{edge_x:.1f},{ey:.1f}" stroke="{LINK}" stroke-width="2.2" '
                 f'stroke-dasharray="6 5" fill="none"/>')
        g.append(dot(ex, ey))
    # 오른쪽 슬라이드 옆 괄호 이름표: 계급장 전체 / 근속 표지 전체(잎 관 별 + 사선 막대)
    bx = sxR + sw + 18
    c_r = sy + top_y
    r_top, r_bot = c_r + (25 - insignia_center_y(3)) * r_s, c_r + (151 - insignia_center_y(3)) * r_s
    R = 13 * s_s
    half = svc_star_diag_h(19, s=s_s) / 2           # svc_star_diag 전체 높이의 절반
    c_s = sy + bot_y
    s_top, s_bot = c_s - half - (24 * s_s - R * 1.7), c_s + half   # 잎 관 잎 끝이 별 칸보다 조금 위로 나옴
    for (y0, y1), lab in (((r_top, r_bot), "계급"), ((s_top, s_bot), "근속 19년")):
        g.append(bracket(bx, y0, y1))
        g.append(text(bx + 14, (y0 + y1) / 2 + 11, lab, 32, 800))
    # 아래 글: 재킷 가운데 축(넥타이·단추)에 맞춘다
    cx = jx0 + jw / 2
    g.append(text(cx, 592, "양 어깨 같게", 34, 800, INK, "middle"))
    g.append(note(cx, 678, "프랑스 육군: 계급장 아래 5년마다 1개", 28))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 3C 소매 근속 표지 ─────────────────────────
SVC_T = 4.5    # 소매 ∧ 굵기(단위당). 공용 부품(slim)은 6이라 계급장 갈매기와 굵기가 거의 같아 보인다 → 확실히 가늘게.


def svc_up(years, s=1.0, star_sp=4.15, gap=14, tu=SVC_T):
    """잎 관 별(10년) + 위로 향한 가는 갈매기 ∧(3년). svc_stars_chevrons(up=True, wreath=True, slim=True)를 옮겨 와
    ∧를 더 가늘게(굵기 6 → 4.5), 별 사이를 넓게(30년 별 3개가 붙지 않게), 별과 ∧ 사이를 넓게(별 + 갈매기가 한 덩어리
    원사 계급장처럼 읽히지 않게) 고쳤고, 실제 그림 위·아래 끝을 함께 돌려준다.
    반환 (svg, (top, bottom)), (0,0) = 그림 세로 가운데."""
    ns, rest = divmod(years, 10)
    nc = rest // 3
    R, vis = 13 * s, 24 * s                         # vis = 잎 관 별의 보이는 반지름(잎 끝 포함)
    hw, dep, t, step = 30 * s, 16 * s, tu * s, 12 * s
    parts, y = [], 0.0
    if ns:
        for k in range(ns):
            cx = (k - (ns - 1) / 2) * R * star_sp
            parts.append(f'<g transform="translate({cx:.1f},{vis:.1f})">{wreathed_star(R)}</g>')
        y = 2 * vis + (gap * s if nc else 0)
    for k in range(nc):
        parts.append(_chev(0, y + t + k * step, hw, dep, t, up=True))
    bottom = (y + t + (nc - 1) * step + dep) if nc else 2 * vis
    return f'<g transform="translate(0,{-bottom / 2:.1f})">{"".join(parts)}</g>', (-bottom / 2, bottom / 2)


def fig_3C_sleeve_service():
    defs = gold_grad() + TWILL
    g = []
    k = 1.3                                       # 소매 확대 배율(sleeve_side: 폭 200, 1cm ≈ 16.6px)
    sh = 400                                      # 소매 길이(수장은 소매 끝에서 7cm 그대로, 윗부분만 줄임)
    xs = [24, 302, 580]
    y_top = 64
    for i, (yrs, lab) in enumerate(((6, "6년"), (19, "19년"), (30, "30년"))):
        uid = f"sv{i}"
        clip, sl, (yc, bh) = sleeve_side(0, 0, BLACK, band="mugung", stripes=None, uid=uid, h=sh)
        mark, (top, bottom) = svc_up(yrs)
        cy = yc - bh / 2 - 17 - bottom            # 표지 아래 끝이 수장 위 약 1cm(17px)
        defs += clip + (f'<linearGradient id="{uid}F" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
                        f'<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>')
        g.append(f'<g transform="translate({xs[i]},{y_top}) scale({k})">{sl}'
                 f'<g transform="translate(100,{cy:.1f})">{mark}</g>'
                 f'<rect x="-4" y="-2" width="208" height="72" fill="url(#{uid}F)"/></g>')
        g.append(text(xs[i] + 100 * k, y_top + (sh + 10) * k + 54, lab, 34, 800, INK, "middle"))

    # 계급 V ↔ 근속 Λ 비교(실제 중사 계급장 vs 소매 6년 표지와 같은 크기의 ∧ 2개): 위아래로 쌓은 판
    px, pw = 866, W - 24 - 866
    ts = 128
    py, ph = y_top + 14, 510
    cx = px + pw / 2
    g.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="18" fill="{NOTE_BG}"/>')
    svc6, _ = svc_up(6, s=k)                       # 소매의 6년 표지와 같은 크기·굵기
    rows = [(rank_mark(2, False, .82), "계급 V", "굵게·아래로"),
            (svc6, "근속 Λ", "가늘게·위로")]
    for j, (mk, t1, t2) in enumerate(rows):
        ty = py + 26 + j * (ts + 92 + 24)
        g.append(tile(cx - ts / 2, ty, ts, ts))
        g.append(f'<g transform="translate({cx},{ty + ts / 2})">{mk}</g>')
        g.append(text(cx, ty + ts + 44, t1, 32, 800, INK, "middle"))
        g.append(text(cx, ty + ts + 82, t2, 28, 600, MUTED, "middle"))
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

    # 가운데: 재킷(COLLAR_3D 칼라, 목 뒤 칼라 띠까지) + 왼쪽 가슴 주머니 위 숫자 잎 관
    js = 1.16
    win = (252, 84, 748, 484)
    jx0, jy0 = 392, top
    rk = rank_mark(3, False, .15)
    d, body, J = jacket_view("q2", win, js, (jx0, jy0), back_collar=COLLAR_3D, base=BLACK, accent=AMROK,
                             collar_fill=COLLAR_3D, strap="accent", strap_edge=GOLD_P, cuff="none",
                             strap_left=rk, strap_right=rk)
    defs += d
    g.append(body)
    bxj, byj = J(617, 312)                         # 라펠·주머니 뚜껑·소매 이음선 사이(착용자 왼쪽 = 화면 오른쪽)
    g.append(f'<g transform="translate({bxj:.1f},{byj:.1f}) scale({js})">{laurel_number(19, r=14)}</g>')
    g.append(f'<circle cx="{bxj:.1f}" cy="{byj:.1f}" r="{22.5 * js:.1f}" fill="none" stroke="#FFFFFF" stroke-width="2.5" '
             f'stroke-dasharray="7 5"/>')
    jr = jx0 + (win[2] - win[0]) * js
    g.append(text(jx0 + (win[2] - win[0]) * js / 2, cap_y, "가슴 주머니 위", 32, 800, INK, "middle"))

    # 오른쪽: 견장 슬라이드(계급장 아래) — 재킷 견장의 확대가 아니라 다른 자리라서 세로 구분선으로 떼어 둔다
    sw, sL = 160, 464
    sx = W - 24 - sw
    g.append(f'<path d="M{(jr + sx) / 2:.1f},{top} L{(jr + sx) / 2:.1f},{top + sL}" stroke="{DIVIDER}" stroke-width="2.6"/>')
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
