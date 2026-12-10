import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E702,F403

"""① 정복 디자인 — 옵션 그림 3종(1B·1D·1E). 캔버스 1200×750, 흰 바탕.

  python3 design/src/v5figs/cat1.py          → design/v5/1B_nco_kit.svg, 1D_care_spec.svg, 1E_gender_front.svg
  python3 design/src/v5figs/cat1.py 1E_gender_front

공용 부품(gen_options_v5·gen_assets·gen_assets_v4)을 불러 쓴다. 1E를 위해 jacket_front()에 chest·lower·seams 인자를
더했다(기본값은 예전과 같은 SVG). 실제 계급장은 rank_mark()로만 그린다.
1B(1C 1단계)는 슬라이드에 계급장만 달고 칼라 휘장·근속 표지를 넣지 않는다.
1D는 결정한 부사관 정복 1A를 그대로 읽어 그린다(base1.nco_1a + svc3y.jacket_cuff_3s, 1_officer_vs_nco·5B·1E_women_us·
3S_sleeve_view와 같은 부품). ③은 소매 3S 근속 수장 가운데의 '겉에서 끼우는 정근장'을 가리킨다(예전 흑녹 상의 + 암록 견장 슬라이드는 지웠다).
base1은 svc3y → cat2 → cat1을 불러 쓰므로 1D 함수 안에서 불러온다.
"""

W, H = 1200, 750
DEEP = COLORS["deepgreen"][1]          # 현행 흑녹 #1E2823
AMROK = "#2A5034"                      # 육군 공식 상징색 암록색(RGB 42/80/52, 육군 누리집 게시값)
GOLD_P = "#C9A13E"                     # 가는 선·테두리용 금색
SHIRT_DD = "#7E857D"
OUTDIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")
REPO = os.path.join(os.path.dirname(__file__), "..", "..", "..")


# ───────────────────────── 공통 도우미 ─────────────────────────
def jacket_view(uid, win, scale, at, overlay="", defs_fix=None, **kw):
    """jacket_front()를 창(win = 재킷 좌표 x0,y0,x1,y1)으로 잘라 화면 at에 scale 배로 놓는다.
    overlay = 재킷 좌표로 그린 덧그림(같은 창 안). defs_fix(defs) → 바꾼 defs.
    반환 (defs, body, J): J(x, y)는 재킷 좌표 → 화면 좌표."""
    x0, y0, x1, y1 = win
    d, b = jacket_front(uid=uid, **kw)
    if defs_fix:
        d = defs_fix(d)
    d += f'<clipPath id="{uid}Win"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/></clipPath>'
    ox, oy = at
    body = (f'<g transform="translate({ox},{oy}) scale({scale}) translate({-x0},{-y0})">'
            f'<g clip-path="url(#{uid}Win)">{b}{overlay}</g></g>')

    def J(x, y):
        return ox + (x - x0) * scale, oy + (y - y0) * scale
    return d, body, J


def strap_axes(side):
    """jacket_front()의 견장대 축. side=-1 화면 왼쪽(착용자 오른쪽), +1 화면 오른쪽.
    반환 p0(칼라 쪽 끝), u(어깨 쪽 단위벡터), n(법선), L(길이), rot(내용의 위가 목 쪽을 향하는 회전각)."""
    p0 = (440, 136) if side < 0 else (560, 136)
    p1 = (314, 178) if side < 0 else (686, 178)
    ux, uy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(ux, uy)
    ux, uy = ux / L, uy / L
    return p0, (ux, uy), (uy, -ux), L, math.degrees(math.atan2(-ux, uy))


def strap_pt(side, t, off=0.0):
    """견장대 칼라 쪽 끝에서 어깨 쪽으로 t px, 법선 방향으로 off px 떨어진 재킷 좌표."""
    p0, (ux, uy), (nx, ny), _, _ = strap_axes(side)
    return p0[0] + ux * t + nx * off, p0[1] + uy * t + ny * off


def strap_slide(side, fill, edge, top_svg="", bottom_svg="", t0=17, top_t=46, bottom_t=104, half=16.6, ew=2.4,
                stitch=None, pair_mirror=True):
    """견장대에 끼운 슬라이드(재킷 좌표). 견장대 끝(단추 쪽)은 드러나고 나머지를 덮는다.
    pair_mirror: 착용자 오른쪽(화면 왼쪽, side<0) 슬라이드의 아래 내용(근속 표지)을 좌우로 뒤집어 짝으로 단다.
    같은 모양을 그대로 달면 사선 막대(／)가 견장대 방향과 거의 나란해져, 정면 도식에서 착용자 오른쪽 어깨의
    막대 3개가 가로 막대(≡, 병 계급장)처럼 보인다. 짝으로 뒤집으면 양 어깨 모두 3_shoulder_pair의 근속 견장처럼
    비스듬히 보인다. 계급장은 좌우 대칭이라 뒤집지 않는다."""
    p0, (ux, uy), (nx, ny), L, rot = strap_axes(side)
    a = (p0[0] + ux * t0, p0[1] + uy * t0)
    b = (p0[0] + ux * (L + 1.5), p0[1] + uy * (L + 1.5))
    pts = [(a[0] + nx * half, a[1] + ny * half), (b[0] + nx * half, b[1] + ny * half),
           (b[0] - nx * half, b[1] - ny * half), (a[0] - nx * half, a[1] - ny * half)]
    g = [f'<path d="{path(pts)}" fill="{fill}" stroke="{edge}" stroke-width="{ew}" stroke-linejoin="round"/>']
    if stitch:
        hi = half - 4.2
        ip = [(a[0] + ux * 4 + nx * hi, a[1] + uy * 4 + ny * hi), (b[0] - ux * 4 + nx * hi, b[1] - uy * 4 + ny * hi),
              (b[0] - ux * 4 - nx * hi, b[1] - uy * 4 - ny * hi), (a[0] + ux * 4 - nx * hi, a[1] + uy * 4 - ny * hi)]
        g.append(f'<path d="{path(ip)}" fill="none" stroke="{stitch}" stroke-width=".9" stroke-dasharray="3 2.4"/>')
    for t, content, flip in ((top_t, top_svg, False), (bottom_t, bottom_svg, pair_mirror and side < 0)):
        if content:
            cx, cy = p0[0] + ux * t, p0[1] + uy * t
            sc = " scale(-1,1)" if flip else ""
            g.append(f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot:.1f}){sc}">{content}</g>')
    return "".join(g)


def pointer(x0, y0, x1, y1, halo=True, dot=True):
    """설명선: (x0,y0) = 가리키는 부품 위 점, (x1,y1) = 글 쪽 끝. halo = 어두운 원단 위에서도 보이게 흰 테."""
    g = ""
    if halo:
        g += (f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="#FFFFFF" stroke-width="5.5" fill="none" '
              f'stroke-linecap="round"/>')
    g += f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="{MUTED}" stroke-width="2.2" fill="none"/>'
    if dot:
        g += f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="6.5" fill="{GOLD_D}" stroke="#FFFFFF" stroke-width="2.2"/>'
    return g


def bracket(x, y0, y1, tick=9, c=MUTED, stub=10, sw=3.0):
    """세로 괄호 ] (왼쪽의 묶음을 가리킴) + 오른쪽으로 짧은 선. 반환 (svg, 글 시작 x, 가운데 y).
    sw 3px: 보고서 크기(가로 660px)로 줄여도 흐려지지 않게."""
    ym = (y0 + y1) / 2
    g = (f'<path d="M{x - tick},{y0:.1f} L{x},{y0:.1f} L{x},{y1:.1f} L{x - tick},{y1:.1f} M{x},{ym:.1f} L{x + stub},{ym:.1f}" '
         f'fill="none" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round"/>')
    return g, x + stub + 8, ym


def closeup_slide(cx, y_top, w, L, strap_fill, strap_line, button, slide_fill=AMROK, edge=GOLD_P,
                  top_svg="", bottom_svg="", top_dy=0.0, bottom_dy=0.0, ew=5.0, tip=None, strap_w=None):
    """견장대 끝(단추) + 그 위에 끼운 슬라이드 확대(위 = 목 쪽). button = 단추 SVG 함수(cx, cy, r).
    y_top = 견장대 뾰족한 끝. 슬라이드는 단추 아래부터 L 길이. top_dy·bottom_dy = 슬라이드 위 끝에서 내용 가운데까지.
    반환 (svg, 슬라이드 위 끝 y)."""
    sw = strap_w or w * 0.9
    tip = tip if tip is not None else sw * 0.42
    br = sw * 0.11
    by = y_top + tip + br * 0.2
    ys = by + br + w * 0.14                       # 슬라이드 위 끝
    g = [f'<path d="{path([(cx - sw / 2, y_top + tip), (cx, y_top), (cx + sw / 2, y_top + tip), (cx + sw / 2, ys + 20), (cx - sw / 2, ys + 20)])}" '
         f'fill="{strap_fill}" stroke="{strap_line}" stroke-width="2" stroke-linejoin="round"/>',
         button(cx, by, br)]
    x = cx - w / 2
    rx = w * 0.04
    g.append(f'<rect x="{x:.1f}" y="{ys:.1f}" width="{w}" height="{L}" rx="{rx:.1f}" fill="{slide_fill}"/>')
    ins = ew / 2 + 1.5
    g.append(f'<rect x="{x + ins:.1f}" y="{ys + ins:.1f}" width="{w - 2 * ins:.1f}" height="{L - 2 * ins:.1f}" rx="{max(1, rx - ins):.1f}" '
             f'fill="none" stroke="{edge}" stroke-width="{ew}"/>')
    st = ins + ew / 2 + w * 0.045
    g.append(f'<rect x="{x + st:.1f}" y="{ys + st:.1f}" width="{w - 2 * st:.1f}" height="{L - 2 * st:.1f}" rx="2" fill="none" '
             f'stroke="{mix(slide_fill, "#FFFFFF", .32)}" stroke-width="1.3" stroke-dasharray="5 4"/>')
    if top_svg:
        g.append(f'<g transform="translate({cx:.1f},{ys + top_dy:.1f})">{top_svg}</g>')
    if bottom_svg:
        g.append(f'<g transform="translate({cx:.1f},{ys + bottom_dy:.1f})">{bottom_svg}</g>')
    return "".join(g), ys


def gold_button(cx, cy, r):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width="1.2"/>'


def shirt_button(cx, cy, r):
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#ECEEEB" stroke="{SHIRT_DD}" stroke-width="1.4"/>'
            f'<circle cx="{cx - r * .3:.1f}" cy="{cy - r * .25:.1f}" r="{r * .14:.1f}" fill="{SHIRT_DD}"/>'
            f'<circle cx="{cx + r * .3:.1f}" cy="{cy + r * .25:.1f}" r="{r * .14:.1f}" fill="{SHIRT_DD}"/>')


def matte_grad(gid="gGold"):
    """무광(새틴) 금색: 밝은 반사 없이 거의 평평한 그라데이션(유광 gold_grad는 #F7E7A8→#8A6A1E로 폭이 큼).
    1B 등 유광 단추와 나란히 봐도 차이가 보이게 밝기 폭을 좁혔다."""
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="#C6AE6A"/><stop offset=".5" stop-color="#BA9F58"/>'
            f'<stop offset="1" stop-color="#A88E4C"/></linearGradient>')


def marker(cx, cy, n, r=19, size=26):
    """번호 표지(흰 원 + 검은 테 + 숫자). 어두운 원단 위에서도 보인다."""
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="#FFFFFF" stroke="{INK}" stroke-width="2.6"/>'
            + text(f"{cx:.1f}", f"{cy + size * 0.36:.1f}", str(n), size, 800, INK, "middle"))


# ───────────────────────── 1B 흑녹 유지 + 끼우는 암록 견장 슬라이드(1C 1단계) ─────────────────────────
# 슬라이드에는 지금 금속 계급장(상사)만 단다. 근속 표지(옛 3A~3D)는 제안자가 모두 물려 지웠고, 슬라이드 아래쪽은 비워 둔다.
# 칼라 휘장도 지웠다: 정복 깃에 병과장이 이미 달리는지 확인하지 못했다(C13). 비운 왼쪽 위로 셔츠 원을 올린다.
# 라벨 4개: '1단계 암록 슬라이드 (금 테 3mm)'·'금속 계급장 그대로'·'셔츠에도 옮겨 달기'·'정복은 지금 흑녹 그대로'.


def shirt_vignette(cx, cy, r, uid="sv"):
    """셔츠 원단 동그라미 안에 셔츠 견장대 끝(흰 단추) + 같은 암록 슬라이드(계급장만)."""
    cid = f"{uid}Clip"
    defs = f'<clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
    # 보고서 크기(가로 660px)에서도 계급장이 뭉개지지 않게 슬라이드를 원 안에서 크게(72×170) 둔다.
    # 슬라이드 아래 모서리가 원에 걸리지 않게 견장대 끝을 원 위쪽에 바짝 붙인다.
    rk = rank_mark(3, False, .32)
    sl, _ = closeup_slide(cx, cy - r + 4, 72, 170, mix(SHIRT, "#FFFFFF", .30), SHIRT_DD, shirt_button,
                          top_svg=rk, top_dy=42, ew=3.0, strap_w=60, tip=25)
    g = (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{SHIRT}"/>'
         f'<g clip-path="url(#{cid})"><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#twillD)"/>{sl}</g>'
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{SHIRT_D}" stroke-width="2"/>')
    return defs, g


TWILL_D = ('<pattern id="twillD" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(-35)">'
           '<line x1="0" y1="0" x2="0" y2="6" stroke="#000000" stroke-opacity=".035" stroke-width="2"/></pattern>')


def fig_1B_nco_kit():
    defs = gold_grad() + TWILL + TWILL_D
    g = []
    # ── 가운데: 현행 흑녹 상의 + 양 어깨에 끼운 암록 슬라이드(금 테 3mm). 슬라이드 위에는 금속 계급장만
    rk = rank_mark(3, False, .18)
    ov = "".join(strap_slide(s, AMROK, GOLD_P, rk) for s in (-1, 1))
    # 자르기 경계: 둘째 단추(재킷 y 533~555)가 다 보이고 조금 아래에서 자른다(반쯤 잘린 단추가 남지 않게).
    win, js = (225, 84, 775, 576), 1.0
    d, body, J = jacket_view("k1", win, js, (270, 160), ov, base=DEEP, cuff="none", strap="plain")
    defs += d
    g.append(body)
    jx_mid = J(500, 0)[0]
    g.append(text(jx_mid, 702, "정복은 지금 흑녹 그대로", 30, 800, INK, "middle"))

    # ── 오른쪽: 견장 슬라이드 확대(위 = 목 쪽). 슬라이드 아래 끝을 상의 자르기 경계(y 652)에 맞춘다. 아래쪽은 비워 둔다.
    scx, sw_, sL = 912, 140, 420
    over = mix(DEEP, "#FFFFFF", .06)
    sl, ys = closeup_slide(scx, 142, sw_, sL, over, mix(DEEP, "#FFFFFF", .3), gold_button,
                           top_svg=rank_mark(3, False, .64), top_dy=118)
    g.append(sl)
    # 위 글은 한 줄이면 가로 400px 가까이 되어 두 줄로: 이름 + (금 테 3mm)
    g.append(text(scx, 70, "1단계 암록 슬라이드", 32, 800, INK, "middle"))
    g.append(text(scx, 108, "(금 테 3mm)", 28, 700, MUTED, "middle"))
    # 화면 오른쪽(착용자 왼쪽) 견장 → 위 글 첫 줄 왼쪽 끝
    sxj, syj = J(*strap_pt(1, 75))
    g.append(pointer(sxj, syj, scx - 136, 60))
    # 계급장 설명(근속 표지가 빠져 괄호는 계급장 하나만 묶는다). 오른쪽 여백이 좁아 두 줄로
    ry = ys + 118
    bg_, tx_, ym_ = bracket(scx + sw_ / 2 + 14, ry - 41, ry + 42)
    g.append(bg_)
    g.append(text(tx_, ym_ - 6, "금속 계급장", 30, 800, INK))
    g.append(text(tx_, ym_ + 30, "그대로", 30, 800, INK))

    # ── 왼쪽 위: 같은 슬라이드를 셔츠 견장대에(비운 칼라 휘장 자리로 올림)
    vcx, vcy, vr = 152, 300, 116
    vd, vg = shirt_vignette(vcx, vcy, vr)
    defs += vd
    g.append(vg)
    g.append(text(vcx, vcy + vr + 46, "셔츠에도 옮겨 달기", 30, 800, INK, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 1D 10년 입는 옷 사양 ─────────────────────────
def waist_tab(side=-1, base=DEEP, grad="gGold"):
    """허리 옆 조절 탭(재킷 좌표): 옆선 바로 안쪽 앞판에 붙은 탭 + 단추 + 조절 화살표(↔).
    옆선(y 546에서 x 약 362) 밖으로 삐져나오면 옷 윤곽이 어색해 보이므로 몸판 안쪽에만 그린다. base = 상의 바탕색.
    grad = 탭 단추 그라데이션 id(1D는 재킷 단추와 같은 무광 '{uid}Gold'. gGold는 계급장·정근장용 유광이라 쓰지 않는다)."""
    x_edge, y = 362, 546
    x0, x1 = (x_edge + 3, x_edge + 51) if side < 0 else (1000 - x_edge - 51, 1000 - x_edge - 3)
    over = mix(base, "#FFFFFF", .12)
    ln = mix(base, "#FFFFFF", .45)
    bx = x1 - 11 if side < 0 else x0 + 11
    ay = y + 25
    a0, a1 = (x0 + 2, x1 + 2) if side < 0 else (x0 - 2, x1 - 2)
    arrow = (f'<path d="M{a0},{ay} L{a1},{ay}" stroke="#FFFFFF" stroke-opacity=".9" stroke-width="2.4"/>'
             f'<path d="M{a0 + 8},{ay - 6} L{a0},{ay} L{a0 + 8},{ay + 6} M{a1 - 8},{ay - 6} L{a1},{ay} L{a1 - 8},{ay + 6}" '
             f'fill="none" stroke="#FFFFFF" stroke-opacity=".9" stroke-width="2.4" stroke-linejoin="round"/>')
    return (f'<rect x="{x0}" y="{y - 12}" width="{x1 - x0}" height="24" rx="5" fill="{over}" stroke="{ln}" stroke-width="2"/>'
            f'<rect x="{x0 + 3.5}" y="{y - 8.5}" width="{x1 - x0 - 7}" height="17" rx="3" fill="none" stroke="{ln}" stroke-width="1" '
            f'stroke-dasharray="3 2.5"/>'
            f'<circle cx="{bx}" cy="{y}" r="6" fill="url(#{grad})" stroke="{GOLD_D}" stroke-width="1"/>' + arrow)


def seam_allowance(side=1):
    """솔기 여유분(재킷 좌표): 옆선·소매 안쪽 솔기 안쪽에 숨은 여유 천을 점선으로."""
    s = 1 if side > 0 else -1
    X = (lambda x: 1000 - x) if s > 0 else (lambda x: x)
    inset = 10
    # 몸판 옆선(Q 곡선)을 안쪽으로 inset 만큼 옮긴 점선
    body = (f"M{X(352 + inset)},{340} Q{X(372 + inset)},540 {X(354 + inset)},{770}")
    # 소매 안쪽 솔기(겨드랑이 → 소매 끝 안쪽)를 소매 안쪽으로 옮긴 점선
    y_end = 578
    x_end = 352 + (316 - 352) * (y_end - 322) / (668 - 322)
    sl = f"M{X(352 - 9)},{338} L{X(x_end - 9):.1f},{y_end}"
    st = 'fill="none" stroke="#FFFFFF" stroke-opacity=".85" stroke-width="2.4" stroke-dasharray="7 5"'
    # 허리 주머니 뚜껑(재킷 좌표 x 532~640, y 600~654)과 가슴 주머니(뚜껑 포함 x 557~643, y 340~468) 위로는
    # 점선을 그리지 않는다. 가슴 주머니 오른쪽 끝이 옆선에 거의 붙어 있어 그 높이에서는 점선이 주머니를 지나가기 때문.
    fx0 = 532 if s > 0 else 360
    cx0 = 562 if s > 0 else 362
    mask = (f'<mask id="seamMask" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000">'
            f'<rect width="1000" height="1000" fill="#fff"/>'
            f'<path d="{path([(fx0 - 3, 597), (fx0 + 111, 597), (fx0 + 111, 643), (fx0 + 54, 657), (fx0 - 3, 643)])}" fill="#000"/>'
            f'<rect x="{cx0 - 8}" y="336" width="92" height="138" fill="#000"/></mask>')
    return mask + f'<path d="{body}" {st} mask="url(#seamMask)"/><path d="{sl}" {st}/>'


def care_label_spot():
    """안쪽 손질법 라벨 자리(재킷 좌표, 화면 오른쪽 가슴 안쪽): 점선 사각 + 글줄 표시."""
    x, y, w, h = 516, 474, 40, 52
    g = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="none" stroke="#FFFFFF" stroke-opacity=".9" '
         f'stroke-width="2.2" stroke-dasharray="5 4"/>']
    for k in range(3):
        g.append(f'<path d="M{x + 9},{y + 16 + k * 11} L{x + w - 9 - (k % 2) * 6},{y + 16 + k * 11}" stroke="#FFFFFF" '
                 f'stroke-opacity=".7" stroke-width="2"/>')
    return "".join(g)


def garment_cover(x, y, s=1.0):
    """통기 보관 커버(옷 덮개): 어깨선이 있는 긴 덮개 + 가운데 지퍼 + 아래 통기 그물 + 옷걸이 고리."""
    def P(px, py):
        return f"{x + px * s:.1f},{y + py * s:.1f}"
    fill, ln = "#E9ECE7", "#7F877E"
    bag = (f"M{P(85, 26)} C{P(58, 26)} {P(20, 42)} {P(6, 60)} L{P(6, 240)} Q{P(6, 252)} {P(18, 252)} "
           f"L{P(152, 252)} Q{P(164, 252)} {P(164, 240)} L{P(164, 60)} C{P(150, 42)} {P(112, 26)} {P(85, 26)} Z")
    hook = f"M{P(85, 27)} L{P(85, 12)} C{P(85, -4)} {P(106, -6)} {P(108, 8)}"
    g = [f'<path d="{hook}" fill="none" stroke="#5E655F" stroke-width="{4 * s:.1f}" stroke-linecap="round"/>',
         f'<path d="{bag}" fill="{fill}" stroke="{ln}" stroke-width="{2.2 * s:.1f}" stroke-linejoin="round"/>']
    # 통기 그물(아래 띠)
    mx0, my0, mx1, my1 = 16, 176, 154, 238
    cid = "covMesh"
    g.append(f'<clipPath id="{cid}"><rect x="{x + mx0 * s:.1f}" y="{y + my0 * s:.1f}" width="{(mx1 - mx0) * s:.1f}" '
             f'height="{(my1 - my0) * s:.1f}" rx="{6 * s:.1f}"/></clipPath>')
    lines = []
    for k in range(-12, 26):
        x0 = mx0 + k * 9
        lines.append(f"M{P(x0, my0)} L{P(x0 + (my1 - my0), my1)}")
        lines.append(f"M{P(x0 + (my1 - my0), my0)} L{P(x0, my1)}")
    g.append(f'<rect x="{x + mx0 * s:.1f}" y="{y + my0 * s:.1f}" width="{(mx1 - mx0) * s:.1f}" height="{(my1 - my0) * s:.1f}" '
             f'rx="{6 * s:.1f}" fill="#D5DAD3" stroke="{ln}" stroke-width="{1.6 * s:.1f}"/>')
    g.append(f'<g clip-path="url(#{cid})"><path d="{" ".join(lines)}" stroke="{ln}" stroke-width="{1.1 * s:.1f}" '
             f'stroke-opacity=".75" fill="none"/></g>')
    # 지퍼(가운데) + 손잡이
    g.append(f'<path d="M{P(85, 40)} L{P(85, 170)}" stroke="#5E655F" stroke-width="{2.6 * s:.1f}" stroke-dasharray="{3 * s:.1f} {3 * s:.1f}"/>')
    g.append(f'<rect x="{x + 79 * s:.1f}" y="{y + 40 * s:.1f}" width="{12 * s:.1f}" height="{20 * s:.1f}" rx="{3 * s:.1f}" fill="#5E655F"/>')
    return "".join(g)


def wide_hanger(x, y, s=1.0):
    """어깨가 넓은 옷걸이(나무): 고리 + 두툼한 어깨 + 아래 바지걸이 막대."""
    def P(px, py):
        return f"{x + px * s:.1f},{y + py * s:.1f}"
    wood, wood_d, wood_l = "#A07A52", "#6E5236", "#C29A6C"
    hook = f"M{P(110, 34)} L{P(110, 16)} C{P(110, -2)} {P(133, -4)} {P(135, 12)}"
    bodyp = (f"M{P(110, 30)} C{P(78, 30)} {P(30, 52)} {P(10, 70)} Q{P(0, 80)} {P(4, 94)} Q{P(9, 106)} {P(26, 103)} "
             f"C{P(48, 98)} {P(78, 66)} {P(110, 63)} C{P(142, 66)} {P(172, 98)} {P(194, 103)} Q{P(211, 106)} {P(216, 94)} "
             f"Q{P(220, 80)} {P(210, 70)} C{P(190, 52)} {P(142, 30)} {P(110, 30)} Z")
    bar = f'<rect x="{x + 16 * s:.1f}" y="{y + 99 * s:.1f}" width="{188 * s:.1f}" height="{9 * s:.1f}" rx="{4.5 * s:.1f}" fill="{wood}" stroke="{wood_d}" stroke-width="{2 * s:.1f}"/>'
    return (f'<path d="{hook}" fill="none" stroke="#5E655F" stroke-width="{4.5 * s:.1f}" stroke-linecap="round"/>'
            + bar
            + f'<path d="{bodyp}" fill="{wood}" stroke="{wood_d}" stroke-width="{2 * s:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{P(30, 84)} C{P(60, 60)} {P(86, 48)} {P(110, 46)} C{P(134, 48)} {P(160, 60)} {P(190, 84)}" fill="none" '
            f'stroke="{wood_l}" stroke-width="{2 * s:.1f}" stroke-opacity=".8"/>')


def fig_1D_care_spec():
    """결정한 부사관 정복 1A(base1.nco_1a: 흑색 바탕 + 암록 위 칼라·견장대 금 테 + 금색 계급장 + 와인색 넥타이)에
    ③ 3S 근속 수장(svc3y.jacket_cuff_3s, 15년 예)을 단 상의 위에 10년 입는 옷 사양 6가지를 번호로 단다.
    1_officer_vs_nco·5B·1E_women_us·3S_sleeve_view와 같은 부품을 읽기만 하고, 여기서 새로 그리는 것은 사양 표시
    (조절 탭·솔기 점선·라벨 자리)와 설명선·번호뿐이다. 단추 그라데이션만 ④ '무광 금색 단추'에 맞춰 무광으로 바꾼다.
    ③ 정근장: 띠에 박은 받침에 겉에서 끼우고 3년마다 바꾸는 가운데 장식. 화면 왼쪽(착용자 오른쪽) 소매 것을 가리킨다."""
    from base1 import BLACK, SVC_YEARS, nco_1a          # 읽기만. base1 → svc3y → cat2 → cat1 순환을 피해 함수 안에서 부른다
    from cat3new import jacket_view as jacket_view_1a   # 읽기만(목 뒤 칼라 띠 색 = nco_1a의 back_collar)
    from svc3y import ORN_MM, BAND_MM, defs_3y, jacket_cuff_3s
    from gen_options_v5 import _sleeve_quad
    uid = "d1"
    win, js, at = (222, 82, 778, 802), 0.92, (24, 40)
    kw, o1a = nco_1a(uid)
    sd, sg = jacket_cuff_3s(uid, SVC_YEARS)
    ov = waist_tab(-1, BLACK, f"{uid}Gold") + seam_allowance(1) + care_label_spot() + o1a + sg
    d, body, J = jacket_view_1a(uid, win, js, at, overlay=ov, **kw)
    d = d.replace(gold_grad(f"{uid}Gold"), matte_grad(f"{uid}Gold"))     # ④ 무광 금색 단추(견장대 단추 포함)
    defs = defs_3y() + d + sd
    g = [body]
    # ③ 설명선: 화면 왼쪽 소매 띠 가운데 정근장 → 곧게 아래로 → 소매 끝 아래 흰 여백의 번호.
    # 점을 찍으면 작은 정근장을 가리므로 정근장 둘레에 가는 흰 고리를 두르고 선은 고리에서 시작한다.
    # 고리와 정근장 사이를 넉넉히(+9, 흰 테 4.5) 띄운다: 예전(+4.5, 흰 테 5.5)은 틈이 2px도 안 돼 660px에서
    # 고리가 정근장의 흰 테두리(베젤)처럼 읽혔다(r6 검토 제미나이). 반대쪽 소매 정근장에는 고리가 없다.
    q = _sleeve_quad(0.112, 0.158)
    ox, oy = J(sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4)
    hh = math.hypot(q[3][0] - q[0][0], q[3][1] - q[0][1])
    rr = hh * ORN_MM / BAND_MM / 2 * js + 9            # 정근장 반지름(화면 약 11.7) + 9
    m3 = (ox, J(0, 712)[1])                            # ④ 번호와 같은 높이(소매 끝 아래 흰 여백)
    g.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{rr:.1f}" fill="none" stroke="#FFFFFF" stroke-width="4.5"/>'
             f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{rr:.1f}" fill="none" stroke="{MUTED}" stroke-width="2.2"/>')
    g.append(pointer(ox, oy + rr + 1.5, m3[0], m3[1] - 19, halo=True, dot=False))
    marks = [
        (1, J(442, 546)),      # 허리 옆 조절 탭 오른쪽
        (2, J(603, 690)),      # 몸판 옆선 점선 옆
        (2, J(712, 455)),      # 소매 안쪽 솔기 점선 옆(같은 ② 사양)
        (3, m3),
        (4, J(458, 712)),
        (5, J(596, 500)),
    ]
    for n, (mx, my) in marks:
        g.append(marker(mx, my, n))
    # 범례(오른쪽 단). 아래 좌표는 예전 자리 그대로 두고, 맨 끝에서 단 전체를 RDY만큼 올린다.
    r = []
    items = [(1, "허리 옆 조절 탭", "±2.5cm"), (2, "솔기 여유분", "2cm"), (3, "겉에서 끼우는 정근장", ""),
             (4, "무광 금색 단추", ""), (5, "안쪽 손질법 라벨", ""), (6, "함께 지급: 보관 커버·옷걸이", "")]
    lx, ly0, step = 616, 96, 62
    for i, (n, lab, val) in enumerate(items):
        y = ly0 + i * step
        r.append(marker(lx, y, n))
        r.append(text(lx + 34, y + 11, lab + (f' <tspan fill="{GOLD_D}">{val}</tspan>' if val else ""), 30, 800, INK))
    # ⑥ 보관 커버 + 옷걸이: 옅은 바탕 상자로 묶고 바닥선을 맞춘다(⑥이 둘 다 가리키게). 번호는 범례 번호와 같은 x.
    px0, py0, px1, py1 = 582, 444, 1100, 724
    r.append(f'<rect x="{px0}" y="{py0}" width="{px1 - px0}" height="{py1 - py0}" rx="16" fill="#F2F4F1"/>')
    cs = .92
    cx0, cy0 = 646, 470                     # 커버: 고리 위 끝 y 약 464, 바닥 y 약 702
    r.append(garment_cover(cx0, cy0, cs))
    bottom = cy0 + 252 * cs
    r.append(wide_hanger(846, bottom - 108, 1.0))   # 옷걸이 바지걸이 막대 아래 끝을 커버 바닥에 맞춤
    r.append(marker(lx, py0 + 34, 6))
    # 캔버스 가운데 맞춤(r6 검토): 예전 자리는 왼쪽 여백 32px·오른쪽 100px, 오른쪽 단이 재킷보다 25px 낮아
    # 판 바닥(724)이 밑단(695)보다 처지고 아래 여백이 26px뿐이었다. 그림 전체를 (DX, DY), 오른쪽 단을 RDY 더 옮겨
    # 좌우 여백 약 66px, 위아래 약 48px, 오른쪽 단 위·아래 끝을 재킷 위·아래 끝에 가깝게 맞춘다. 서로의 간격은 그대로.
    DX, DY, RDY = 34, -4, -18
    return svg(W, H, f'<g transform="translate({DX},{DY})">{"".join(g)}'
                     f'<g transform="translate(0,{RDY})">{"".join(r)}</g></g>', defs, bg=PAPER)


# ───────────────────────── 1E 남녀 같은 기준점 ─────────────────────────
GREEN_GRAY = "#5A6B60"                 # 약장 칸 셋째 색
Q_GRAY = "#9AA19C"                     # '?' 표지 원
BAND_BG = "#F4F6F3"                    # 아래 규칙 띠 바탕
REF_Y = 340                            # 같은 높이 기준선(재킷 좌표) = 남군 가슴 뚜껑 윗선. 여군 제안 뚜껑도 이 높이
# 패널: 처음 사양(배율 .55, y_cut 700, 위 96)은 재킷 아래와 규칙 띠 사이가 160px 가까이 비어,
# 밑단까지 보이게(y_cut 800) 하고 조금 키웠다(.60). 재킷 가운데 x = G_CX, jacket_crop 원점(150,70) → 화면 (X, G_TOP)
G_SCALE, G_TOP, G_CUT, G_CX = .60, 68, 800, (195, 600, 1005)
BAND_Y, BAND_H = 570, 140


def lapel_edge_x(y):
    """jacket_front() 라펠 바깥 선(피크 끝 TIP → 꺾임점 BREAK)의 화면 왼쪽 x(재킷 좌표)."""
    return TIP[0] + (BREAK[0] - TIP[0]) * (y - TIP[1]) / (BREAK[1] - TIP[1])


# 이름표·약장 자리(재킷 좌표). 기준선 바로 위에 아랫변을 둔다.
# 이 도식은 라펠이 넓어 기준선 위 가슴 폭이 70px 남짓이라, 라펠(바깥 선)과 소매 솔기에 닿지 않는 폭으로 줄였다.
TAG_B = REF_Y - 6                      # 아랫변(기준선 3px 선과 겹치지 않게)
TAG_H = 20
TAG_X0 = 357                           # 소매 솔기(약 352)에서 조금 안쪽
TAG_X1 = math.floor(lapel_edge_x(TAG_B - TAG_H)) - 4      # 라펠 바깥 선에서 4px 안쪽 → 413


def name_tag(x0, x1, y0, y1):
    """이름표(재킷 좌표, 착용자 오른쪽 가슴): 밝은 판 + 이름 자리 가는 선."""
    w, h = x1 - x0, y1 - y0
    return (f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="1.5" fill="#F4F4F2" stroke="#8C938D" stroke-width="1"/>'
            f'<path d="M{x0 + w * .2:.1f},{y0 + h / 2:.1f} L{x1 - w * .2:.1f},{y0 + h / 2:.1f}" stroke="#6F7770" '
            f'stroke-width="2.6"/>')


def ribbons(x0, x1, y0, y1, rows=2, cols=3):
    """약장(재킷 좌표, 착용자 왼쪽 가슴): rows줄 × cols칸, 금·암록·회녹을 번갈아."""
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    order = (GOLD_P, AMROK, GREEN_GRAY)
    g = []
    for r in range(rows):
        for c in range(cols):
            col = order[(r + c) % 3]
            g.append(f'<rect x="{x0 + c * cw:.2f}" y="{y0 + r * ch:.2f}" width="{cw:.2f}" height="{ch:.2f}" fill="{col}" '
                     f'stroke="#101311" stroke-width=".8"/>')
    return "".join(g)


def qmark(cx, cy, r=18, size=26):
    """'?' 표지(화면 좌표): 회색 원 + 짙은 물음표."""
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{Q_GRAY}" stroke="#FFFFFF" stroke-width="2"/>'
            + text(f"{cx:.1f}", f"{cy + size * .36:.1f}", "?", size, 800, INK, "middle"))


def women_ribbon_tie():
    """여군 리본형 넥타이(재킷 좌표, jacket_front 위에 덧그림). 별도 2 여군 정복 그림처럼 가운데 매듭 + 좌우 고리 +
    아래로 벌어진 꼬리 둘(Λ)이다(꼬리는 엇갈리지 않음. 엇갈린 검은 리본은 근조 리본처럼 읽힌다).
    jacket_front의 일반 넥타이를 V자 셔츠 자리(칼라 잎·라펠 안쪽 선 사이)만큼 셔츠색으로 덮고, 덮을 때 가려진
    칼라 잎·라펠 안쪽 선의 안쪽 절반을 다시 그린 뒤 리본을 얹는다. 옵션 1E는 넥타이를 바꾸지 않으므로 여군 두 상의에 같이 쓴다."""
    ln = mix(DEEP, "#FFFFFF", 0.30)                       # jacket_front 외곽선 색(같은 바탕)
    v = [(461, 119), (539, 119), (1000 - ROLL[0], ROLL[1]), BREAK, ROLL]     # 칼라 잎 안쪽 → 라펠 안쪽 선
    g = [f'<path d="{path(v)}" fill="{SHIRT}"/>',
         f'<path d="M461,119 L{ROLL[0]},{ROLL[1]} L{BREAK[0]},{BREAK[1]} L{1000 - ROLL[0]},{ROLL[1]} L539,119" fill="none" '
         f'stroke="{ln}" stroke-width="2.2" stroke-linejoin="round"/>']
    edge = mix(TIE, "#FFFFFF", .35)
    st = f'fill="{TIE}" stroke="{edge}" stroke-width="1.1" stroke-linejoin="round"'
    # 꼬리: 매듭 밑 (495,137)에서 (479,187)로 내려가는 띠(폭 10) + 끝 V자 홈. 다른 꼬리는 좌우 대칭
    (ax, ay), (bx, by), hw, notch = (495, 137), (479, 187), 5.0, 5.5
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    nx, ny = uy, -ux
    tail = [(ax + nx * hw, ay + ny * hw), (bx + nx * hw, by + ny * hw), (bx - ux * notch, by - uy * notch),
            (bx - nx * hw, by - ny * hw), (ax - nx * hw, ay - ny * hw)]
    for pts in (tail, mirror(tail)):
        g.append(f'<path d="{path(pts)}" {st}/>')
    # 좌우 고리(매듭 쪽이 좁고 바깥 끝이 둥근 날개) + 가운데 매듭
    g.append(f'<path d="M494,125.5 L469,120 Q462,131 469,142 L494,136.5 Z" {st}/>'
             f'<path d="M506,125.5 L531,120 Q538,131 531,142 L506,136.5 Z" {st}/>')
    g.append(f'<rect x="493" y="124" width="14" height="14" rx="2.5" {st}/>')
    return "".join(g)


def fig_1E_gender_front():
    defs = gold_grad()
    g = []
    # 패널 제목: 이름(진하게) + 가슴 상태(옅게). 셋째 상의의 가슴 뚜껑이 작아 660px에서 눈에 덜 띄어 제목에서 짚어 준다.
    # 여군 상의에는 허리 사선 주머니가 있으므로 둘째는 '주머니 없음'이 아니라 '가슴 주머니 없음'.
    panels = [(("남군 지금", "가슴 주머니"), dict(chest="pocket")),
              (("여군 지금", "가슴 주머니 없음"), dict(chest="none", lower="slant", seams=True)),
              (("여군 제안", "가슴 뚜껑"), dict(chest="flap", lower="slant", seams=True))]
    ref_sy = G_TOP + (REF_Y - 70) * G_SCALE          # 기준선 화면 y
    marks = []
    for i, (((title, sub), kw), cx) in enumerate(zip(panels, G_CX)):
        X = cx - (500 - 150) * G_SCALE
        d, body, _ = jacket_crop(DEEP, None, f"g{i + 1}", scale=G_SCALE, y_cut=G_CUT, cuff="mugung", strap="plain", **kw)
        defs += d
        g.append(f'<g transform="translate({X:.1f},{G_TOP})">{body}</g>')
        if kw["chest"] != "pocket":                   # 여군 상의(지금·제안): 리본형 넥타이
            g.append(f'<g transform="translate({X:.1f},{G_TOP}) scale({G_SCALE}) translate(-150,-70)">{women_ribbon_tie()}</g>')

        def S(x, y, X=X):
            return X + (x - 150) * G_SCALE, G_TOP + (y - 70) * G_SCALE
        g.append(text(cx, 60, f'{title} <tspan fill="{MUTED}" font-weight="700">· {sub}</tspan>', 28, 800, INK, "middle"))
        if kw["chest"] == "none":
            # 주머니가 없어 기준이 없음: 이름표·약장 자리에 '?'
            for xm in ((TAG_X0 + TAG_X1) / 2, 1000 - (TAG_X0 + TAG_X1) / 2):
                qx = S(xm, 0)[0]
                marks.append(qmark(qx, ref_sy - 1.5 - 3 - 18))
        else:
            tags = name_tag(TAG_X0, TAG_X1, TAG_B - TAG_H, TAG_B) + ribbons(1000 - TAG_X1, 1000 - TAG_X0, TAG_B - TAG_H, TAG_B)
            marks.append(f'<g transform="translate({X:.1f},{G_TOP}) scale({G_SCALE}) translate(-150,-70)">{tags}</g>')
    # 같은 높이 기준선(세 패널을 가로지름) + 그 위 이름표·약장·'?'
    g.append(f'<path d="M20,{ref_sy:.1f} L1180,{ref_sy:.1f}" stroke="{GOLD_P}" stroke-width="3" stroke-dasharray="10 7" fill="none"/>')
    g += marks
    # 기준선 이름: 오른쪽 끝 위는 셋째 재킷의 소매·가슴과 겹치므로 둘째·셋째 재킷 사이 빈자리에 두 줄로
    gx = (G_CX[1] + G_CX[2]) / 2
    g.append(text(f"{gx:.1f}", f"{ref_sy - 40:.1f}", "같은 높이", 26, 800, GOLD_D, "middle"))
    g.append(text(f"{gx:.1f}", f"{ref_sy - 9:.1f}", "기준선", 26, 800, GOLD_D, "middle"))
    # 아래 규칙 띠. 1줄은 그림의 좌우 순서(화면 왼쪽 이름표 → 오른쪽 약장)대로 쓰고, 절 사이는 '·'(낱말 묶음)와 갈리게
    # 옅은 세로줄로 끊는다. 2줄 '주머니·뚜껑 없는 옷'은 뚜껑만 단 여군 제안 상의가 이 예외에 들지 않음을 분명히 한다.
    sep = f'\u00a0\u00a0<tspan fill="{Q_GRAY}" font-weight="400">|</tspan>\u00a0\u00a0'
    g.append(f'<rect x="15" y="{BAND_Y}" width="1170" height="{BAND_H}" rx="16" fill="{BAND_BG}"/>')
    g.append(text(600, BAND_Y + 58, f"착용자 오른쪽 가슴 = 이름·소속{sep}왼쪽 가슴 = 약장·자격", 28, 800, INK, "middle"))
    g.append(text(600, BAND_Y + 104, f"주머니·뚜껑 없는 옷: 맨 위 단추 위 ○cm{sep}모든 착용자 ±○cm", 26, 700, MUTED, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


FIGS = {
    "1B_nco_kit": fig_1B_nco_kit,
    "1D_care_spec": fig_1D_care_spec,
    "1E_gender_front": fig_1E_gender_front,
}


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    keys = sys.argv[1:] or list(FIGS)
    for key in keys:
        pth = os.path.join(OUTDIR, key + ".svg")
        tmp = pth + ".tmp"                     # 다 그린 뒤에 바꿔 넣는다(그리다 실패해도 예전 SVG가 남게)
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(FIGS[key]())
        os.replace(tmp, pth)
        print("saved", os.path.relpath(pth, REPO))
