import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E702,F403
from gen_options_v5 import _chev  # noqa: E402  (밑줄 이름은 * 로 들어오지 않음)
from gen_assets import insignia_center_y  # noqa: E402

# ③ 수장·계급 표시 — 옵션 그림(3B·3C·3D). 캔버스 1200×750, 흰 바탕.
#   python3 design/src/v5figs/cat3new.py [key ...]   → design/v5/<key>.svg
# 공용 부품(gen_options_v5)은 고치지 않고 불러 쓴다. 실제 계급장은 rank_mark()로만 그린다.
# 지금 쓰는 그림: 3B_shoulder_both(양 어깨 암록 슬라이드에 계급장만), 3C_nco_cuffband(지금 수장 → 암록 바탕 부사관 수장).
#   두 안 모두 옷은 그대로 두고 한 부분만 바꾸므로 상의·소매는 지금 흑녹(#1E2823)으로 그린다(①의 1A 색을 빌리지 않음).
#   제안자가 옛 근속 표지(3A~3D: 잎 관 별·사선 막대 ／·소매 ∧·숫자 잎 관)를 모두 물려, 두 그림의 어깨·소매에는 근속 표지가 없다.
#   근속은 가슴 휘장 하나(3E, svc3e.py)가 맡는다(3B 오른쪽 아래 작은 가슴 칸).
# 예전 그림(3C_sleeve_service·3D_number_badge)은 기록용으로 함수와 키를 그대로 둔다.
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


def jacket_view(uid, win, scale, at, back_collar=None, overlay="", **kw):
    """jacket_front()를 창(win = 재킷 좌표 x0,y0,x1,y1)으로 잘라 화면 at에 scale 배로 놓는다.
    back_collar: 목 뒤 칼라 띠 색. jacket_front()의 collar_fill은 앞 칼라 잎에만 칠해져 칼라가 목 뒤에서 끊겨
    보이므로, 공용 부품을 고치지 않고 여기서 그 띠의 색만 바꾼다.
    overlay: 재킷 좌표로 그린 덧그림(같은 창 안, 재킷 위). 기본값 ""이면 예전과 같은 SVG.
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
            f'<g clip-path="url(#{uid}Win)">{b}{overlay}</g></g>')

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


# ───────────────────────── 3B 양 어깨 같게: 암록 슬라이드에 계급장만 ─────────────────────────
# 3B는 옷은 그대로 두고 견장 슬라이드만 바꾼다(③은 ①과 따로 내는 부문). 그래서 상의는 지금 흑녹(칼라 암록 없음)이고,
# 슬라이드는 1C 1단계(그림 1B_nco_kit)와 같은 것: 견장대 끝(단추)은 드러나고 나머지를 암록 + 금 테가 덮는다.
# 슬라이드에는 금속 계급장(상사)만 단다. 근속은 어깨에 두지 않고 가슴 휘장 하나(3E)가 맡는다 — 오른쪽 아래 작은 가슴 칸.
# 옛 그림의 근속 표지·괄호·점선 연결선은 지웠다. 확대 슬라이드는 남녀 한 치수(작은 견장 115×50mm 이하)라 약 2.3 : 1.
# 라벨 4개: '양 어깨 같게' · '계급장만' · '근속은 가슴 휘장(3E)' · '남녀 한 치수(작은 견장 115×50mm 이하)'.
DEEP = COLORS["deepgreen"][1]          # 지금 흑녹 #1E2823
B_JS, B_WIN, B_AT = 1.18, (232, 84, 768, 500), (50, 50)     # 재킷 배율·창(재킷 좌표)·화면 왼쪽 위(좌우 여백 약 74px로 가운데)
B_RJ = .17                             # 재킷 슬라이드 위 계급장 배율(1B는 .18)
B_SCX, B_STOP, B_SW, B_SL = 931, 48, 128, 296   # 확대 슬라이드: 가운데 x, 견장대 끝 y, 폭, 길이(약 2.3 : 1)
B_RS, B_RDY = .60, 104                 # 확대 슬라이드 계급장 배율(폭 약 72px = 슬라이드 폭의 56%) · 슬라이드 위 끝에서 가운데까지


# cat1.py에서 옮김(1B_nco_kit와 같은 슬라이드 모양). cat1.py는 다른 검토가 고치는 중이라 불러오지 않고 사본을 둔다.
def strap_axes(side):
    """jacket_front()의 견장대 축. side=-1 화면 왼쪽(착용자 오른쪽), +1 화면 오른쪽.
    반환 p0(칼라 쪽 끝), u(어깨 쪽 단위벡터), n(법선), L(길이), rot(내용의 위가 목 쪽을 향하는 회전각)."""
    p0 = (440, 136) if side < 0 else (560, 136)
    p1 = (314, 178) if side < 0 else (686, 178)
    ux, uy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(ux, uy)
    ux, uy = ux / L, uy / L
    return p0, (ux, uy), (uy, -ux), L, math.degrees(math.atan2(-ux, uy))


def strap_slide(side, fill, edge, top_svg="", t0=17, top_t=46, half=16.6, ew=2.4):
    """cat1.py에서 옮김(아래 내용·바느질선 인자는 뺌). 견장대에 끼운 슬라이드(재킷 좌표).
    견장대 끝(단추 쪽)은 드러나고 나머지를 덮는다. 계급장은 좌우 대칭이라 양 어깨에 그대로 단다."""
    p0, (ux, uy), (nx, ny), L, rot = strap_axes(side)
    a = (p0[0] + ux * t0, p0[1] + uy * t0)
    b = (p0[0] + ux * (L + 1.5), p0[1] + uy * (L + 1.5))
    pts = [(a[0] + nx * half, a[1] + ny * half), (b[0] + nx * half, b[1] + ny * half),
           (b[0] - nx * half, b[1] - ny * half), (a[0] - nx * half, a[1] - ny * half)]
    g = [f'<path d="{path(pts)}" fill="{fill}" stroke="{edge}" stroke-width="{ew}" stroke-linejoin="round"/>']
    if top_svg:
        cx, cy = p0[0] + ux * top_t, p0[1] + uy * top_t
        g.append(f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot:.1f})">{top_svg}</g>')
    return "".join(g)


def gold_button(cx, cy, r):
    """cat1.py에서 옮김."""
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width="1.2"/>'


def closeup_slide(cx, y_top, w, L, strap_fill, strap_line, button, slide_fill=AMROK, edge=GOLD_P,
                  top_svg="", top_dy=0.0, ew=5.0):
    """cat1.py에서 옮김(아래 내용 인자는 뺌). 견장대 끝(단추) + 그 위에 끼운 슬라이드 확대(위 = 목 쪽).
    y_top = 견장대 뾰족한 끝. 슬라이드는 단추 아래부터 L 길이. top_dy = 슬라이드 위 끝에서 내용 가운데까지.
    반환 (svg, 슬라이드 위 끝 y)."""
    sw = w * 0.9
    tip = sw * 0.42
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
    return "".join(g), ys


# 가슴 칸(3B 오른쪽 아래): 3E 자리 규칙(결정)을 작게 보인다 — 이름표 아랫변에서 같은 거리만큼 아래 가운데,
# 남군 상의에서는 뚜껑 아래 오른쪽 윗주머니 몸판 가운데(뚜껑 위는 단추와 겹쳐 쓰지 않음). 왼쪽 재킷과 같은 흑녹 상의
# (jacket_front, 가슴 주머니·뚜껑·단추 그대로)를 창으로 잘라 확대하고, 이름표·휘장 자리는 svc3e(3E_service_badge)와 같다.
C_JS = 1.8                             # 가슴 칸 재킷 배율(왼쪽 재킷 1.18의 약 1.5배)
C_WIN = (344, 318, 456, 440)           # 재킷 좌표 창(112 × 122): 이름표 위 8 ~ 휘장(408~428) 아래 12, 주머니 축 400 가운데
C_LINE = ('stroke-width="2.2"', 'stroke-width="1.2"')   # 칸 안 재킷 외곽선(뚜껑·주머니·라펠)을 가늘게: 작은 칸에서 휘장보다 먼저 보이지 않게
C_BTN = '<circle cx="400" cy="368" r="7.5" '            # jacket_front()의 착용자 오른쪽 가슴 뚜껑 단추(크기·자리 그대로)
C_BTN_DIM = .35                        # 단추 위 반투명 검정: 보고서 크기에서 금색 단추가 작은 휘장보다 먼저 보여서(4A와 같은 값)
C_PLEAT = '<path d="M392,360 L392,466 M408,360 L408,466" stroke="'   # jacket_front()의 착용자 오른쪽 가슴 주머니 맞주름 두 선
C_PLEAT_K = .15                        # 맞주름 색 = 흑녹에 흰색 15%(외곽선 30%): 휘장이 세로 띠에 매달려 보이지 않게(3E·4A와 같은 값)


def chest_cell(cx, y, uid="bc"):
    """작은 가슴 칸(흑녹 상의, 착용자 오른쪽 가슴): 이름표(이름 자리 회색 선 3개, 3E 그림과 같은 표현) · 주머니 뚜껑과 단추 ·
    뚜껑 아래 주머니 몸판 가운데 20년 근속 휘장(svcnew.svc_badge). 오른쪽 위로 라펠이 지나가 가슴임을 보인다.
    크기는 C_WIN × C_JS(가로 약 202 · 세로 약 220px). 재킷 외곽선은 가늘게(C_LINE), 맞주름은 옅게(C_PLEAT_K), 뚜껑 단추는 조금 눌러(C_BTN_DIM)
    뚜껑은 옅은 윤곽 + 단추로 뒤에 서고 휘장이 앞에 선다. 반환 (defs, svg, 칸 높이)."""
    from svcnew import NAME_DASH, name_tag, svc_badge      # 읽기만
    from svc3e import POCKET_CY, TAG3                       # 읽기만: 3E_service_badge 그림의 이름표·휘장 자리
    w, h = (C_WIN[2] - C_WIN[0]) * C_JS, (C_WIN[3] - C_WIN[1]) * C_JS
    x = cx - w / 2
    d, body, J = jacket_view(uid, C_WIN, C_JS, (x, y), base=DEEP, cuff="none", strap="plain")
    assert body.count(C_LINE[0]) > 5, "jacket_front() 외곽선 굵기(2.2)를 찾지 못함"
    body = body.replace(*C_LINE)
    i = body.find(C_BTN)
    assert i >= 0, "jacket_front()의 착용자 오른쪽 가슴 뚜껑 단추를 찾지 못함"
    j = body.index("/>", i) + 2
    body = body[:j] + f'<circle cx="400" cy="368" r="8.1" fill="{BLACK}" opacity="{C_BTN_DIM}"/>' + body[j:]
    assert body.count(C_PLEAT) == 1, "jacket_front()의 착용자 오른쪽 가슴 주머니 맞주름 선을 찾지 못함"
    ip = body.index(C_PLEAT) + len(C_PLEAT)
    body = body[:ip] + mix(DEEP, "#FFFFFF", C_PLEAT_K) + body[body.index('"', ip):]
    rect = f'x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h:.1f}"'
    d += f'<clipPath id="{uid}C"><rect {rect} rx="14"/></clipPath>'
    k = C_JS / 2.7                                          # svc3e 가슴 확대(2.7배 기준)의 이름표 선 굵기·이름 자리 선을 이 배율로
    tag, (tx0, ty0, tx1, ty1) = name_tag(J, *TAG3, sw=1.6)
    tcy, seg, gp, th = (ty0 + ty1) / 2, 24 * k, 13 * k, 5.8 * k
    sx = (tx0 + tx1) / 2 - (3 * seg + 2 * gp) / 2
    for q in range(3):
        tag += (f'<rect x="{sx + q * (seg + gp):.1f}" y="{tcy - th / 2:.1f}" width="{seg:.1f}" height="{th:.1f}" '
                f'rx="{th / 2:.1f}" fill="{NAME_DASH}"/>')
    bx, by = J(TAG3[0], POCKET_CY)
    badge = f'<g transform="translate({bx:.1f},{by:.1f})">{svc_badge(20, 20 * C_JS)}</g>'
    g = (f'<g clip-path="url(#{uid}C)"><rect {rect} fill="{DEEP}"/>{body}{tag}{badge}</g>'
         f'<rect {rect} rx="14" fill="none" stroke="{LINE}" stroke-width="2"/>')
    return d, g, h


def fig_3B_shoulder_both():
    defs = gold_grad() + TWILL
    # 재킷: 지금 흑녹, 칼라 암록 없음. 양 어깨에 1B와 같은 암록 슬라이드 + 계급장(좌우 같은 그림, 견장대 방향대로 돌아갈 뿐)
    rk = rank_mark(3, False, B_RJ)
    ov = "".join(strap_slide(s, AMROK, GOLD_P, rk) for s in (-1, 1))
    d, body, J = jacket_view("q1", B_WIN, B_JS, B_AT, overlay=ov, base=DEEP, cuff="none", strap="plain")
    defs += d
    g = [body]
    jcx = J(500, 0)[0]
    jbot = J(0, B_WIN[3])[1]
    g.append(text(jcx, jbot + 62, "양 어깨 같게", 34, 800, INK, "middle"))
    g.append(note(jcx, jbot + 146, "남녀 한 치수(작은 견장 115×50mm 이하)", 28, 22))

    # 오른쪽 위: 슬라이드 확대(위 = 목 쪽, 견장대 끝 단추는 드러남). 계급장만, 아래쪽은 비워 둠
    over = mix(DEEP, "#FFFFFF", .06)
    sl, ys = closeup_slide(B_SCX, B_STOP, B_SW, B_SL, over, mix(DEEP, "#FFFFFF", .3), gold_button,
                           top_svg=rank_mark(3, False, B_RS), top_dy=B_RDY)
    g.append(sl)
    g.append(text(B_SCX + B_SW / 2 + 24, ys + B_RDY + 11, "계급장만", 32, 800, INK))

    # 오른쪽 아래: 작은 가슴 칸(이름표 · 뚜껑 아래 주머니 몸판의 3E 20년 휘장) — 근속은 어깨가 아니라 가슴에서 따로
    cy0 = round(ys + B_SL + 26, 1)
    cd, cg, ch = chest_cell(B_SCX, cy0)
    defs += cd
    g.append(cg)
    g.append(text(B_SCX, round(cy0 + ch + 44, 1), "근속은 가슴 휘장(3E)", 28, 800, INK, "middle"))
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


# ───────────────────────── 3C 부사관 수장(암록 바탕) ─────────────────────────
# 소매 둘(지금 흑녹 상의, 소매 끝이 아래)을 나란히: 왼쪽 지금 수장(위관과 같음) → 오른쪽 부사관 수장.
# 3C는 옷은 그대로 두고 수장 바탕만 바꾸는 안이라(3B와 같이) 소매는 지금 흑녹이다. 암록 띠는 흑녹 위에서 밝기 차가
# 작아(1.66:1, 본문 단점) 위아래 금 테가 경계를 세운다 — 그림도 그 모습 그대로 보여 준다.
# 수장 그림은 3C_sleeve_service·jacket_front(cuff='mugung')와 같은 band_mugung(무궁화 잎·꽃 금색 1줄)을 sleeve_side()로 그린다.
# sleeve_side 1cm ≈ 16.6px: 수장 폭 2.8cm(46px), 소매 끝에서 7cm(116px). 부사관 수장은 같은 폭·같은 자리에 암록 띠를 깔고
# 위아래에 얇은 금 테(3px ≈ 1.8mm)를 둔 뒤 같은 자수를 그대로 얹는다(자수 높이는 띠의 약 72%라 금 테와 닿지 않음).
# 소매에 근속 표지는 없다(근속은 3E 가슴 휘장). 라벨 4개: 두 소매 이름 · '암록 바탕 + 금 무궁화' · '소매 끝에서 7cm'.
# 검토 뒤 고침: 소매 윗부분(빈 천)이 그림 높이의 절반 가까이라 수장 비교가 아래로 몰려 보였다 → 소매를 420 → 330으로 줄이고
# 배율을 1.4 → 1.5로 키웠다(수장은 여전히 소매 끝에서 7cm). 오른쪽 설명선 끝점이 금 잎 위에 얹혀 자수만 가리키는 것처럼
# 보였다 → 띠 위아래 금 테를 묶는 괄호로 바꿔 띠 전체(암록 바탕 + 금 무궁화)를 가리킨다.
CB_K, CB_H = 1.5, 330                  # 소매 확대 배율, 소매 길이(sleeve_side 단위)
CB_GL = 3.0                            # 암록 띠 위아래 금 테 굵기(sleeve_side 단위)
CB_XS, CB_TOP = (214, 690), 72         # 두 소매의 왼쪽 위 끝(화면)
ARROW = "#9AA09B"                      # 굵은 회색 화살표(지금 → 제안)


def cb_band_nco(uid, yc, bh):
    """부사관 수장: 암록 띠 + 위아래 얇은 금 테 + 지금과 같은 금색 무궁화 자수. sleeve_side 좌표, 소매 윤곽으로 자른다."""
    return (f'<g clip-path="url(#{uid}C)">'
            f'<rect x="-10" y="{yc - bh / 2:.1f}" width="220" height="{bh}" fill="{AMROK}"/>'
            f'<rect x="-10" y="{yc - bh / 2:.1f}" width="220" height="{CB_GL}" fill="{GOLD_P}"/>'
            f'<rect x="-10" y="{yc + bh / 2 - CB_GL:.1f}" width="220" height="{CB_GL}" fill="{GOLD_P}"/>'
            f'{band_mugung(-10, 210, yc, bh, "url(#gGold)", GOLD_D, 0.5)}</g>')


def fig_3C_nco_cuffband():
    defs = gold_grad() + TWILL
    g = []
    k, sh = CB_K, CB_H
    band = None
    for i, nco in enumerate((False, True)):
        uid = f"cb{i}"
        clip, sl, (yc, bh) = sleeve_side(0, 0, DEEP, band="none" if nco else "mugung", uid=uid, h=sh)
        band = (yc, bh)
        defs += clip + (f'<linearGradient id="{uid}F" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
                        f'<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>')
        extra = cb_band_nco(uid, yc, bh) if nco else ""
        # 윗부분은 흰색으로 흐리게(소매가 위로 이어짐)
        g.append(f'<g transform="translate({CB_XS[i]},{CB_TOP}) scale({k})">{sl}{extra}'
                 f'<rect x="-4" y="-2" width="208" height="72" fill="url(#{uid}F)"/></g>')
    yc, bh = band

    def X(i, x):
        return CB_XS[i] + x * k

    def Y(y):
        return CB_TOP + y * k

    def left_edge(y):                      # sleeve_side 왼쪽 변: (0,0) → (10, sh)
        return 10 * y / sh

    # 두 소매 이름(아래)
    for i, lab in enumerate(("지금 · 위관과 같음", "제안 · 부사관 수장")):
        g.append(text(X(i, 100), Y(sh + 5) + 62, lab, 32, 800, INK, "middle"))

    # 지금 → 제안 화살표(두 소매 사이, 수장 높이)
    ay = Y(yc)
    ax0, ax1 = X(0, 200 - left_edge(yc)) + 34, X(1, left_edge(yc)) - 34
    hd = 26
    g.append(f'<path d="M{ax0:.1f},{ay:.1f} L{ax1 - hd + 2:.1f},{ay:.1f}" stroke="{ARROW}" stroke-width="12" fill="none"/>'
             f'<path d="M{ax1 - hd:.1f},{ay - hd * .85:.1f} L{ax1:.1f},{ay:.1f} L{ax1 - hd:.1f},{ay + hd * .85:.1f} Z" fill="{ARROW}"/>')

    # 오른쪽 소매 띠 → '암록 바탕 + 금 무궁화'(두 줄): 띠 위아래 끝(금 테)을 묶는 괄호
    kx = X(1, 200 - left_edge(yc)) + 16
    g.append(bracket(kx, Y(yc - bh / 2), Y(yc + bh / 2), tick=10))
    tx = kx + 16
    g.append(text(tx, ay - 8, "암록 바탕", 28, 800, INK))
    g.append(text(tx, ay + 28, "+ 금 무궁화", 28, 800, INK))

    # 왼쪽 소매: 소매 끝 → 수장 아래 끝 = 7cm (치수선)
    yb, yh = Y(sh - 116), Y(sh)
    xd = X(0, 0) - 24
    ext = (f'<path d="M{xd - 8:.1f},{yb:.1f} L{X(0, left_edge(sh - 116)) - 4:.1f},{yb:.1f} '
           f'M{xd - 8:.1f},{yh:.1f} L{X(0, left_edge(sh)) - 4:.1f},{yh:.1f}" stroke="{MUTED}" stroke-width="2" fill="none"/>')
    ah = 11
    dim = (f'<path d="M{xd:.1f},{yb + ah:.1f} L{xd:.1f},{yh - ah:.1f}" stroke="{MUTED}" stroke-width="2.4" fill="none"/>'
           f'<path d="M{xd:.1f},{yb:.1f} L{xd - 6:.1f},{yb + ah + 2:.1f} L{xd + 6:.1f},{yb + ah + 2:.1f} Z" fill="{MUTED}"/>'
           f'<path d="M{xd:.1f},{yh:.1f} L{xd - 6:.1f},{yh - ah - 2:.1f} L{xd + 6:.1f},{yh - ah - 2:.1f} Z" fill="{MUTED}"/>')
    g.append(ext + dim)
    ym = (yb + yh) / 2
    g.append(text(xd - 16, ym - 6, "소매 끝에서", 28, 800, INK, "end"))
    g.append(text(xd - 16, ym + 30, "7cm", 28, 800, INK, "end"))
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
    "3C_nco_cuffband": fig_3C_nco_cuffband,
    "3C_sleeve_service": fig_3C_sleeve_service,     # 예전 그림(소매 근속 표지, 제안자가 물림) — 기록용
    "3D_number_badge": fig_3D_number_badge,         # 예전 그림(숫자 잎 관, 제안자가 물림) — 기록용
}


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    for key in sys.argv[1:] or list(FIGS):
        pth = os.path.join(OUTDIR, key + ".svg")
        with open(pth, "w", encoding="utf-8") as f:
            f.write(FIGS[key]())
        print("saved", os.path.normpath(os.path.relpath(pth, os.path.join(os.path.dirname(__file__), "..", "..", ".."))))
