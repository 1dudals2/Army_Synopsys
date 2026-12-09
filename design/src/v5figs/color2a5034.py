import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E702,F403
from gen_options_v5 import _rgb  # noqa: E402  (밑줄 이름은 * 로 들어오지 않음)

"""① 색 — 육군 상징색 #2A5034와 우리 예시값·흑녹 근사 비교 그림 1장. 캔버스 1200×750, 흰 바탕.

  python3 design/src/v5figs/color2a5034.py   → design/v5/1_color_2a5034.svg

위: 색 견본 칩 3개(HEX + 짧은 성격). 아래: 같은 재킷 윗부분(바탕 검정, 위 칼라·견장대 = 각 포인트색, 견장대 금 테)과
'검정 위 밝기비'. 밝기비(WCAG 상대휘도)와 ΔE00(CIEDE2000, kL=kC=kH=1)은 이 파일에서 직접 계산한다
(research/v5/25_육군상징색_2A5034.md 4장의 계산과 같은 식). 공용 부품(gen_options_v5)은 고치지 않고 불러 쓴다.
근거: 육군 누리집 '육군상징색' 페이지 — 암록색 RGB 42/80/52(= #2A5034). 재킷은 화면 시뮬레이션이고 #2E5A3E·#1E2823은 예시·근사값이다.
"""

W, H = 1200, 750
BLACK = COLORS["black"][1]          # #15171A 검정 바탕
GOLD_P = "#C9A13E"                  # 견장대 금 테
OUTDIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")

OFFICIAL = "#2A5034"                # 육군 상징색(암록색) RGB 42/80/52
CHIPS = [  # (색, 이름, 성격) — 성격이 None이면 공식값과의 ΔE00을 적는다
    (OFFICIAL, "육군 상징색", "공식 게시값"),
    ("#2E5A3E", "이전 그림값", None),   # 2026-12-09 공식값으로 바꾸기 전 예시값
    (COLORS["deepgreen"][1], "흑녹 근사", None),   # #1E2823 현행 흑녹 정복 화면 근사
]


# ───────────────────────── 색 계산(sRGB D65) ─────────────────────────
def _lin(c):
    c = c / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rel_lum(h):
    r, g, b = (_lin(v) for v in _rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    ya, yb = sorted((rel_lum(a), rel_lum(b)), reverse=True)
    return (ya + 0.05) / (yb + 0.05)


def lab(h):
    r, g, b = (_lin(v) for v in _rgb(h))
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > (6 / 29) ** 3 else t / (3 * (6 / 29) ** 2) + 4 / 29
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))


def de00(h1, h2):
    """CIEDE2000(kL=kC=kH=1). Sharma 시험쌍 1(Lab 50/2.6772/-79.7751 vs 50/0/-82.7485) = 2.0425."""
    (L1, a1, b1), (L2, a2, b2) = (h1, h2) if isinstance(h1, tuple) else (lab(h1), lab(h2))
    Cb = (math.hypot(a1, b1) + math.hypot(a2, b2)) / 2
    G = 0.5 * (1 - math.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360 if (a1p or b1) else 0
    h2p = math.degrees(math.atan2(b2, a2p)) % 360 if (a2p or b2) else 0
    dhp = 0 if C1p * C2p == 0 else (h2p - h1p + 180) % 360 - 180
    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp / 2))
    Lbp, Cbp = (L1 + L2) / 2, (C1p + C2p) / 2
    if C1p * C2p == 0:
        hbp = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hbp = (h1p + h2p) / 2
    else:
        hbp = (h1p + h2p + 360) / 2 if h1p + h2p < 360 else (h1p + h2p - 360) / 2
    T = (1 - 0.17 * math.cos(math.radians(hbp - 30)) + 0.24 * math.cos(math.radians(2 * hbp))
         + 0.32 * math.cos(math.radians(3 * hbp + 6)) - 0.20 * math.cos(math.radians(4 * hbp - 63)))
    RT = -math.sin(math.radians(60 * math.exp(-((hbp - 275) / 25) ** 2))) * 2 * math.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7))
    SL = 1 + 0.015 * (Lbp - 50) ** 2 / math.sqrt(20 + (Lbp - 50) ** 2)
    SC, SH = 1 + 0.045 * Cbp, 1 + 0.015 * Cbp * T
    dL, dC, dH = (L2 - L1) / SL, (C2p - C1p) / SC, dHp / SH
    return math.sqrt(dL ** 2 + dC ** 2 + dH ** 2 + RT * dC * dH)


assert abs(de00((50, 2.6772, -79.7751), (50, 0, -82.7485)) - 2.0425) < 1e-4


# ───────────────────────── 그림 도우미 ─────────────────────────
BACK_COLLAR = 'd="M432,108 Q500,86 568,108 L560,122 Q500,104 440,122 Z" fill="'   # jacket_front()의 목 뒤 칼라 띠


def jacket_view(uid, win, scale, at, back_collar=None, **kw):
    """jacket_front()를 창(win = 재킷 좌표 x0,y0,x1,y1)으로 잘라 화면 at에 scale 배로 놓는다(cat3new.py와 같음).
    back_collar: 목 뒤 칼라 띠 색(collar_fill은 앞 칼라 잎에만 칠해져 목 뒤에서 끊겨 보이므로 여기서 띠만 바꾼다)."""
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
    return d, body


def fig_color_2a5034():
    defs = gold_grad()
    g = []
    col_w, gap = 360, 40
    x_left = (W - 3 * col_w - 2 * gap) / 2
    chip_y, chip_h = 26, 120
    win = (296, 88, 704, 440)                     # 재킷 좌표: 위 칼라·견장대·가슴 주머니 뚜껑(첫 단추 위에서 자름)
    js = col_w / (win[2] - win[0])
    jy = 258
    jh = (win[3] - win[1]) * js
    for i, (c, name, kind) in enumerate(CHIPS):
        x0 = x_left + i * (col_w + gap)
        cx = x0 + col_w / 2
        # 색 견본 칩: HEX는 칩 안에 흰 글자(세 색 모두 흰 글자와 밝기비 7.9:1 이상)
        g.append(f'<rect x="{x0:.1f}" y="{chip_y}" width="{col_w}" height="{chip_h}" rx="16" fill="{c}"/>')
        g.append(text(cx, chip_y + chip_h / 2 + 13, c, 38, 800, "#FFFFFF", "middle", 1))
        g.append(text(cx, chip_y + chip_h + 44, name, 32, 800, INK, "middle"))
        sub = kind or f"공식값과 ΔE00 {de00(OFFICIAL, c):.2f}"
        g.append(text(cx, chip_y + chip_h + 84, sub, 27, 600, MUTED, "middle"))
        # 같은 재킷 윗부분: 바탕 검정, 위 칼라(목 뒤 띠 포함)·견장대 = 포인트색, 견장대 금 테
        d, body = jacket_view(f"c{i}", win, js, (x0, jy), back_collar=c, base=BLACK, accent=c, collar_fill=c,
                              strap="accent", strap_edge=GOLD_P, cuff="none")
        defs += d
        g.append(body)
        g.append(text(cx, jy + jh + 50, f"검정 바탕 대비 {contrast(c, BLACK):.2f}:1", 30, 800, INK, "middle"))
    g.append(text(W / 2, H - 24, f"바탕 검정 {BLACK} · 화면 시뮬레이션 · 실제 원단색은 견본으로 정함", 26, 600, MUTED, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    pth = os.path.join(OUTDIR, "1_color_2a5034.svg")
    with open(pth, "w", encoding="utf-8") as f:
        f.write(fig_color_2a5034())
    for c, name, _ in CHIPS:
        print(f"{name} {c}: 검정 위 {contrast(c, BLACK):.2f}:1 · 공식값과 ΔE00 {de00(OFFICIAL, c):.2f}")
    print("saved", os.path.normpath(os.path.relpath(pth, os.path.join(os.path.dirname(__file__), "..", "..", ".."))))
