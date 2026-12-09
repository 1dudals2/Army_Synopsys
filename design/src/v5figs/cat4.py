import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gen_options_v5 import *  # noqa: E402,F401,F403
from gen_options_v5 import _chev  # noqa: E402  (밑줄 이름은 * 로 들어오지 않는다)
from gen_assets import SERIF  # noqa: E402

# ④ 역사와 전통(4A·4B·4C·4D) — 토론용 옵션 보고서의 벡터 도식.
#   python3 design/src/v5figs/cat4.py [key ...]   → design/v5/<key>.svg
# 캔버스 1200×750(보고서 카드 16:10), 흰 바탕, 글자 26px 이상, 그림 안에 제목을 넣지 않는다.
# 공용 부품(gen_options_v5 등)은 고치지 않고 가져다 쓰기만 한다.

try:
    from PIL import ImageFont
except Exception:  # PIL이 없으면 글자 폭을 어림으로 잡는다
    ImageFont = None

W, H = 1200, 750
BLACK, DEEP, AMROK = "#15171A", "#1E2823", "#2E5A3E"
GOLD_T = "#C9A13E"                       # 가는 선·글자용 금색(그라데이션 아님)
RED_LINE, RED_1897 = "#9B2335", "#B3262B"
RED_D = "#7A1A1F"
YELLOW_K, YELLOW_D = "#D9B648", "#9C7F25"
KHAKI = "#74664A"   # 광복군 군복 개념색(1944 「육군제복도안」 '적황색에 가깝다' → 검정이 아님). 예시값
CARD = "#F2F4F1"
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "v5")

# ───────────────────────── 도우미 ─────────────────────────
_FONT_FILES = {500: "Pretendard-Medium.otf", 600: "Pretendard-SemiBold.otf", 700: "Pretendard-Bold.otf",
               800: "Pretendard-ExtraBold.otf", 900: "Pretendard-Black.otf"}
_FONT_DIRS = [os.path.expanduser("~/.fonts"), "/usr/share/fonts", "/usr/local/share/fonts"]
_fc = {}


def tw(s, size, w=700, serif=False):
    """글자 폭(px) 어림. 겹침 계산용(Pretendard/Noto Serif KR이 있으면 실제 폭)."""
    key = (size, w, serif)
    if key not in _fc:
        f = None
        name = ("NotoSerifKR-Black.ttf" if w >= 800 else "NotoSerifKR-Bold.ttf") if serif else _FONT_FILES.get(w, "Pretendard-Bold.otf")
        if ImageFont:
            for d in _FONT_DIRS:
                p = os.path.join(d, name)
                if os.path.exists(p):
                    f = ImageFont.truetype(p, size)
                    break
        _fc[key] = f
    f = _fc[key]
    return f.getlength(s) if f else len(s) * size * 0.92


def stext(x, y, s, size, w=900, c=GOLD_T, anchor="start", ls=0):
    return (f'<text x="{x}" y="{y}" font-family="{SERIF}" font-size="{size}" font-weight="{w}" fill="{c}" '
            f'text-anchor="{anchor}" letter-spacing="{ls}">{s}</text>')


def arrow_h(x0, x1, y, c=MUTED, sw=3.4, head=14):
    """왼쪽 → 오른쪽 화살표."""
    return (f'<path d="M{x0:.1f},{y:.1f} L{x1 - head * .9:.1f},{y:.1f}" stroke="{c}" stroke-width="{sw}" '
            f'stroke-linecap="round" fill="none"/>'
            f'<path d="M{x1:.1f},{y:.1f} L{x1 - head:.1f},{y - head * .62:.1f} L{x1 - head:.1f},{y + head * .62:.1f} Z" fill="{c}"/>')


def leader(x0, y0, x1, y1, dot=GOLD_L):
    """설명선: 흰 테두리를 깔아 어두운 원단 위에서도 보이게. (x0,y0) = 가리키는 부분."""
    return (f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" fill="none"/>'
            f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="{INK}" stroke-width="2.2" fill="none"/>'
            f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="5.5" fill="{dot}" stroke="{INK}" stroke-width="2"/>')


def wedge_up(x, y, w, h, t, c=RED_1897, stroke=RED_D):
    """글줄 안에 넣는 작은 ∧ 모양(글꼴에 ∧가 없어 도형으로). (x, y) = 왼쪽 아래."""
    return _chev(x + w / 2, y - h + t, w / 2, h - t, t, up=True, fill=c, stroke=stroke)


def svc_h(years, s=1.0):
    """svc_star_diag(years, s) 그림의 전체 높이."""
    ns, rest = divmod(years, 10)
    nd = rest // 3
    return (13 * s * 3.4 if ns else 0) + (12 * s if ns and nd else 0) + (34 * s if nd else 0)


def slide_content(n, years, rank_s, svc_s, rank_y, svc_top):
    """견장 내용: 계급장(시각 중심 rank_y) + 근속 표지(윗선 svc_top, 위에서부터 쌓임). (0,0) = 견장 내용 중심."""
    g = f'<g transform="translate(0,{rank_y:.1f})">{rank_mark(n, False, rank_s)}</g>'
    if years >= 3:
        g += f'<g transform="translate(0,{svc_top + svc_h(years, svc_s) / 2:.1f})">{svc_star_diag(years, s=svc_s)}</g>'
    return g


def board_slots(top, w, L):
    """board()가 내용을 놓는 세로 중심(절대 y)과 단추 아래 끝."""
    tip = w * 0.42
    return top + tip + (L - tip) * 0.56, top + tip + 4 + w * 0.12


def jacket_view(uid, crop, scale, base, accent=AMROK, extra="", **kw):
    """jacket_front를 crop=(x0,y0,x1,y1)(재킷 좌표) 부분만 scale배로. extra는 재킷 좌표계에 덧그린다.
    반환 (defs, body, (w, h)) — body의 (0,0)은 crop 왼쪽 위."""
    d, b = jacket_front(base, accent, uid=uid, **kw)
    x0, y0, x1, y1 = crop
    d += f'<clipPath id="{uid}Cp"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/></clipPath>'
    body = f'<g transform="scale({scale}) translate({-x0},{-y0})"><g clip-path="url(#{uid}Cp)">{b}{extra}</g></g>'
    return d, body, ((x1 - x0) * scale, (y1 - y0) * scale)


def fade_def(gid, up=False, c="#FFFFFF"):
    """세로 흐림(잘린 끝을 바탕색으로 흐리게). up=True면 위가 진하고 아래로 투명."""
    a, b = ("1", "0") if up else ("0", "1")
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c}" stop-opacity="{a}"/>'
            f'<stop offset="1" stop-color="{c}" stop-opacity="{b}"/></linearGradient>')


# ───────────────────────── 4A 진급·근속 때 쌓이는 표지 ─────────────────────────
def fig_4A_accumulate():
    """임관 → 3년 → 6년 → 10년 → 19년: 암록 견장(금 테) 위에 계급(예시) + 근속 표지가 쌓인다."""
    defs = gold_grad()
    steps = [("임관", 0, 1, "가족이 계급장"), ("3년", 3, 1, ""), ("6년", 6, 2, ""),
             ("10년", 10, 2, "근속기장과 함께"), ("19년", 19, 3, "")]     # 계급 1·1·2·2·3 = 하사·하사·중사·중사·상사(예시)
    cw = (W - 48) / len(steps)
    bw, bl, top = 164, 494, 32
    ccy, _ = board_slots(top, bw, bl)
    rank_abs, svc_abs = 236, 344          # 계급장 시각 중심, 근속 표지 윗선(절대 y)
    rank_s, svc_s = .95, 1.35
    arr_y = 320
    ax_y = top + bl + 40
    xs = [24 + cw * (i + .5) for i in range(len(steps))]
    g = [f'<path d="M{xs[0]:.1f},{ax_y} L{xs[-1]:.1f},{ax_y}" stroke="{LINE}" stroke-width="4" stroke-linecap="round"/>']
    for i, (lab, yrs, n, note) in enumerate(steps):
        cx = xs[i]
        content = slide_content(n, yrs, rank_s, svc_s, rank_abs - ccy, svc_abs - ccy)
        g.append(board(cx - bw / 2, top, w=bw, L=bl, base=AMROK, edge=GOLD_T, content=content))
        if i < len(steps) - 1:
            g.append(arrow_h(cx + bw / 2 + 13, xs[i + 1] - bw / 2 - 13, arr_y))
        g.append(f'<circle cx="{cx:.1f}" cy="{ax_y}" r="10" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width="1.5"/>')
        g.append(text(cx, ax_y + 58, lab, 34, 800, INK, "middle"))
        if note:
            g.append(text(cx, ax_y + 102, note, 28, 700, AMROK, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 4B 안감 계보 라벨 ─────────────────────────
LABEL_YEARS = (3, 6, 9, 10, 13, 16, 19, 20, 30)


def heritage_label(mm=12):
    """60×30mm 직조 라벨을 mm(px/mm)배로. (0,0) = 라벨 왼쪽 위. 반환 (svg, (w, h))."""
    LW, LH = 60 * mm, 30 * mm
    k = mm / 12                                    # 아래 수치는 12배 기준
    g = [f'<rect width="{LW}" height="{LH}" rx="{8 * k:.1f}" fill="{BLACK}"/>']
    g.append("".join(f'<line x1="0" y1="{y:.1f}" x2="{LW}" y2="{y:.1f}" stroke="#1F2226" stroke-width="{1.4 * k:.2f}"/>'
                     for y in [i * 5 * k for i in range(1, int(LH / (5 * k)))]))
    ins = 17 * k
    g.append(f'<rect x="{ins:.1f}" y="{ins:.1f}" width="{LW - 2 * ins:.1f}" height="{LH - 2 * ins:.1f}" rx="{5 * k:.1f}" '
             f'fill="none" stroke="{GOLD_T}" stroke-width="{2.6 * k:.1f}"/>')
    # 왼쪽 1/3: 2B '연륜 잎 관' 마크
    g.append(f'<g transform="translate({126 * k:.1f},{LH / 2:.1f})">{wreath_branch_mark(r=76 * k)}</g>')
    g.append(f'<path d="M{246 * k:.1f},{54 * k:.1f} L{246 * k:.1f},{LH - 54 * k:.1f}" stroke="{GOLD_T}" stroke-width="{2 * k:.1f}" opacity=".6"/>')
    tx = 274 * k
    g.append(stext(round(tx, 1), round(96 * k, 1), "대한민국 육군 부사관", max(30, round(40 * k)), 900, GOLD_T, ls=1))
    g.append(text(round(tx + 2 * k, 1), round(148 * k, 1), "정교 · 정사 · 하사관 · 부사관", max(26, round(29 * k)), 700, GOLD_T))
    g.append(text(round(tx + 2 * k, 1), round(199 * k, 1), "임관  ____년  __월", max(26, round(29 * k)), 700, GOLD_T))
    pitch, bx = 46 * k, 17 * k
    for j, yr in enumerate(LABEL_YEARS):
        cx = tx + 18 * k + j * pitch
        g.append(text(round(cx, 1), round(256 * k, 1), str(yr), max(26, round(26 * k)), 700, GOLD_T, "middle"))
        g.append(f'<rect x="{cx - bx:.1f}" y="{268 * k:.1f}" width="{2 * bx:.1f}" height="{2 * bx:.1f}" rx="{3 * k:.1f}" '
                 f'fill="none" stroke="{GOLD_T}" stroke-width="{2.2 * k:.1f}"/>')
    return "".join(g), (LW, LH)


def fig_4B_heritage_label():
    """왼쪽: 라벨 11배 확대. 오른쪽: 상의(흑녹) 위에 안쪽 왼가슴 안주머니 위 위치(점선)."""
    defs = gold_grad() + fade_def("lbFade") + (
        '<linearGradient id="lbFadeL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF" stop-opacity="1"/>'
        '<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>')
    lab, (LW, LH) = heritage_label(11)
    LX, LY = 27, (H - LH) / 2
    g = [f'<g transform="translate({LX},{LY:.1f})">{lab}</g>']
    # 상의: 착용자 왼쪽(화면 오른쪽) 안쪽 — 라벨(60×30mm, 실제 비율)과 그 아래 안주머니 입구를 점선(숨은선)으로
    lbl = (522, 482, 46, 23)                       # 재킷 좌표(1cm ≈ 7.6px)
    extra = (f'<rect x="539" y="522" width="86" height="8" rx="4" fill="none" stroke="#D2D8D2" stroke-width="2.4" stroke-dasharray="7 5"/>'
             f'<rect x="{lbl[0]}" y="{lbl[1]}" width="{lbl[2]}" height="{lbl[3]}" rx="2" fill="{GOLD_L}" fill-opacity=".40" '
             f'stroke="{GOLD_L}" stroke-width="2.8" stroke-dasharray="6 3"/>')
    crop = (300, 84, 778, 598)
    jx0 = LX + LW + 30
    s = (W - 24 - jx0) / (crop[2] - crop[0])
    d, jb, (jw, jh) = jacket_view("lb", crop, s, DEEP, AMROK, extra=extra, cuff="none")
    defs += d
    ty_gap = 70                                    # 재킷 아래 끝 → 설명 글 기준선
    JX, JY = jx0, (H - (jh + ty_gap)) / 2 - 6
    g.append(f'<g transform="translate({JX:.1f},{JY:.1f})">{jb}</g>')
    g.append(f'<rect x="{JX - 2:.1f}" y="{JY + jh - 40:.1f}" width="{jw + 4:.1f}" height="42" fill="url(#lbFade)"/>')
    g.append(f'<rect x="{JX - 2:.1f}" y="{JY - 2:.1f}" width="46" height="{jh + 4:.1f}" fill="url(#lbFadeL)"/>')

    def J(x, y):
        return JX + (x - crop[0]) * s, JY + (y - crop[1]) * s
    px, py = J(lbl[0] + 6, lbl[1] + lbl[3])         # 라벨 아래 테 왼쪽 → 곧게 아래로(안주머니 선을 피함)
    ty = JY + jh + ty_gap
    g.append(leader(px, py, px, ty - 38))
    g.append(text(round(px, 1), round(ty, 1), "안주머니 위", 32, 800, INK, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 4C 소매 홍색 계보선 ─────────────────────────
def fig_4C_lineage_cuff():
    """① 1897 하사(정교) 홍색 줄 ② 광복군 황색 바탕 ∧ ③ 지금 무궁화 수장 ④ 제안: 수장 + 홍색 선 하나."""
    HI = "#F7EEEF"                           # ④(제안) 강조 바탕
    defs = gold_grad() + fade_def("cTopW", up=True) + fade_def("cTopH", up=True, c=HI)
    cw = (W - 48) / 4
    sw_t, sw_b, sh, top = 200, 180, 462, 46
    cuff = top + sh                          # 소매 끝(옆선 기준). sleeve_side: 1px ≈ 0.6mm
    band_bot = cuff - 116                    # 수장 아래 끝(소매 끝에서 7cm)
    cells = [("① 1897 하사", "홍색 줄", BLACK, "none"),
             ("② 광복군", "황색 바탕", KHAKI, "none"),
             ("③ 지금", "장교와 같은 수장", DEEP, "mugung"),
             ("④ 제안", "수장 + 홍색 선", BLACK, "mugung")]
    xs = [24 + cw * (i + .5) for i in range(4)]
    t1_y, t2_y = cuff + 60, cuff + 102
    panel_bot = t2_y + 24
    g = [f'<rect x="{xs[3] - cw / 2 + 6:.1f}" y="{top - 18}" width="{cw - 12:.1f}" height="{panel_bot - top + 18:.1f}" rx="18" fill="{HI}"/>']
    for i, (t1, t2, base, band) in enumerate(cells):
        cx = xs[i]
        x = cx - sw_t / 2
        clip, body, _ = sleeve_side(x, top, base, band=band, uid=f"c{i}", w_top=sw_t, w_bot=sw_b, h=sh)
        defs += clip
        g.append(body)
        if i == 0:      # 정교: 수구 쪽 5푼(약 15mm) 1조 + 그 위 2푼(약 6mm) 3조
            rs = [(cuff - 72, 25)] + [(cuff - 90 - k * 18, 10) for k in range(3)]
            g.append(f'<g clip-path="url(#c{i}C)">' + "".join(
                f'<rect x="{x - 10}" y="{y0}" width="{sw_t + 20}" height="{hh}" fill="{RED_1897}"/>' for y0, hh in rs) + "</g>")
        elif i == 1:    # 광복군 사병 수장: 황색 바탕, 별(사관 표시) + 빨간 ∧ 3(정사), 소매 중간
            pw, ph = 96, 134
            px, py = cx - pw / 2, top + 70
            g.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="6" fill="{YELLOW_K}" stroke="{YELLOW_D}" stroke-width="2.2"/>')
            g.append(f'<path d="{star(cx, py + 29, 14, 5.9)}" fill="{RED_1897}" stroke="{RED_D}" stroke-width="1"/>')
            for k in range(3):
                g.append(_chev(cx, py + 62 + k * 22, 33, 19, 9, up=True, fill=RED_1897, stroke=RED_D))
        elif i == 3:    # 제안: 수장 바로 아래 홍색 선 1줄(약 2mm, 그림에서는 보이게 조금 굵게)
            g.append(f'<g clip-path="url(#c{i}C)"><rect x="{x - 10}" y="{band_bot + 4}" width="{sw_t + 20}" height="5" fill="{RED_LINE}"/></g>')
        # 소매 윗부분은 잘린 것: 바탕색으로 흐리게
        g.append(f'<rect x="{x - 4}" y="{top - 3}" width="{sw_t + 8}" height="50" fill="url(#{"cTopH" if i == 3 else "cTopW"})"/>')
        if i < 3:
            g.append(arrow_h(x + sw_t + 16, xs[i + 1] - sw_t / 2 - 16, top + sh * .44))
        g.append(text(cx, t1_y, t1, 32, 800, RED_LINE if i == 3 else INK, "middle"))
        if i == 1:      # '황색 바탕 ∧' — ∧는 도형으로
            wdt = tw(t2, 28, 600) + 10 + 26
            x0 = cx - wdt / 2
            g.append(text(round(x0, 1), t2_y, t2, 28, 600, MUTED, "start"))
            g.append(wedge_up(x0 + wdt - 26, t2_y - 1, 26, 19, 6.5))
        else:
            g.append(text(cx, t2_y, t2, 28, 600, MUTED, "middle"))
    ly = panel_bot + 22
    g.append(f'<path d="M24,{ly} L{W - 24},{ly}" stroke="{LINE}" stroke-width="1.6"/>')
    g.append(text(W / 2, ly + 46, "①② 옛 기록 그림 · 옷에 넣는 것은 ④뿐", 26, 600, MUTED, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 4D 정복 입는 날 의식 ─────────────────────────
def camera_icon(x, y, s=1.0, c=INK):
    """단순 카메라 아이콘. (x, y) = 몸통 왼쪽 위."""
    w, h = 80 * s, 54 * s
    return (f'<path d="M{x + 18 * s:.1f},{y:.1f} L{x + 26 * s:.1f},{y - 10 * s:.1f} L{x + 46 * s:.1f},{y - 10 * s:.1f} '
            f'L{x + 54 * s:.1f},{y:.1f} Z" fill="{c}"/>'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{9 * s:.1f}" fill="{c}"/>'
            f'<circle cx="{x + w / 2:.1f}" cy="{y + h / 2 + 2 * s:.1f}" r="{17 * s:.1f}" fill="#FFFFFF"/>'
            f'<circle cx="{x + w / 2:.1f}" cy="{y + h / 2 + 2 * s:.1f}" r="{11 * s:.1f}" fill="{c}"/>'
            f'<circle cx="{x + w - 13 * s:.1f}" cy="{y + 11 * s:.1f}" r="{4 * s:.1f}" fill="{GOLD_T}"/>')


def photo_frame(cx, top, k=1.0):
    """사진 틀(기준 196×236을 k배): 흰 여백 + 표준 구도 안내(모서리 금색 꺾쇠) + 정복 상반신 실루엣."""
    w, h, m = 196, 236, 12
    c0 = w / 2
    ix0, iy0, iw, ih = m, m, w - 2 * m, h - 2 * m
    g = [f'<rect x="0" y="0" width="{w}" height="{h}" rx="6" fill="#FFFFFF" stroke="{INK}" stroke-width="3"/>',
         f'<rect x="{ix0}" y="{iy0}" width="{iw}" height="{ih}" fill="#DCE2E4"/>']
    by = iy0 + ih                     # 사진 아래 끝
    sk = "#A7ABA5"
    # 상반신: 머리·목 + 정복 어깨(흑색) + 셔츠·넥타이 + 암록 칼라
    g.append(f'<ellipse cx="{c0}" cy="{iy0 + 70}" rx="31" ry="37" fill="{sk}"/>'
             f'<rect x="{c0 - 13}" y="{iy0 + 96}" width="26" height="30" fill="{sk}"/>')
    sh_y = iy0 + 128
    g.append(f'<path d="M{ix0},{by} L{ix0},{sh_y + 40} Q{ix0 + 4},{sh_y + 8} {c0 - 44},{sh_y} L{c0 - 15},{sh_y - 8} '
             f'L{c0},{sh_y + 14} L{c0 + 15},{sh_y - 8} L{c0 + 44},{sh_y} Q{ix0 + iw - 4},{sh_y + 8} {ix0 + iw},{sh_y + 40} '
             f'L{ix0 + iw},{by} Z" fill="{BLACK}"/>')
    g.append(f'<path d="M{c0 - 15},{sh_y - 8} L{c0},{sh_y + 40} L{c0 + 15},{sh_y - 8} Z" fill="{SHIRT}"/>'
             f'<path d="M{c0 - 5},{sh_y} L{c0 + 5},{sh_y} L{c0 + 7},{sh_y + 32} L{c0},{sh_y + 40} L{c0 - 7},{sh_y + 32} Z" fill="{TIE}"/>')
    for sg in (-1, 1):
        g.append(f'<path d="M{c0 + sg * 15},{sh_y - 8} L{c0 + sg * 34},{sh_y - 2} L{c0 + sg * 22},{sh_y + 18} L{c0 + sg * 4},{sh_y + 46} Z" '
                 f'fill="{AMROK}"/>')
        g.append(f'<path d="M{c0 + sg * 48},{sh_y + 3} L{c0 + sg * 72},{sh_y + 12}" stroke="{GOLD_T}" stroke-width="5" stroke-linecap="round"/>')
    g.append(f'<circle cx="{c0}" cy="{sh_y + 60}" r="5" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width=".8"/>')
    # 표준 구도 안내: 모서리 꺾쇠
    a, q = 24, 8
    for (ux, uy) in ((0, 0), (1, 0), (0, 1), (1, 1)):
        px_ = ix0 + q + ux * (iw - 2 * q)
        py_ = iy0 + q + uy * (ih - 2 * q)
        dx, dy = (1 if ux == 0 else -1) * a, (1 if uy == 0 else -1) * a
        g.append(f'<path d="M{px_ + dx},{py_} L{px_},{py_} L{px_},{py_ + dy}" fill="none" stroke="{GOLD_T}" stroke-width="4" stroke-linecap="round"/>')
    return f'<g transform="translate({cx - c0 * k:.1f},{top:.1f}) scale({k})">{"".join(g)}</g>', (w * k, h * k)


def garment_bag(x, y, c=INK):
    """보관 커버 아이콘. (x, y) = 고리 위 끝."""
    return (f'<path d="M{x + 6},{y + 10} Q{x + 6},{y} {x - 2},{y} Q{x - 10},{y} {x - 10},{y + 8}" fill="none" stroke="{c}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M{x + 6},{y + 10} L{x + 6},{y + 16}" stroke="{c}" stroke-width="3.2"/>'
            f'<rect x="{x - 18}" y="{y + 16}" width="48" height="66" rx="9" fill="#FFFFFF" stroke="{c}" stroke-width="3.2"/>'
            f'<path d="M{x - 10},{y + 30} L{x + 6},{y + 22} L{x + 22},{y + 30}" fill="none" stroke="{c}" stroke-width="2.6" stroke-linejoin="round"/>'
            f'<path d="M{x + 6},{y + 34} L{x + 6},{y + 76}" stroke="{c}" stroke-width="2" stroke-dasharray="4 3"/>')


def fig_4D_wear_day():
    defs = gold_grad() + fade_def("w1Fade", c=CARD)
    cw_, gap, ctop, ch_ = 368, 24, 24, 566
    xs = [24 + i * (cw_ + gap) for i in range(3)]
    mids = [x + cw_ / 2 for x in xs]
    note_y = ctop + 520
    g = []
    for i, title in enumerate(("① 임관", "② 근속 표지 수여", "③ 진급 신고")):
        g.append(f'<rect x="{xs[i]}" y="{ctop}" width="{cw_}" height="{ch_}" rx="20" fill="{CARD}"/>')
        g.append(text(mids[i], ctop + 58, title, 32, 800, INK, "middle"))

    # ① 임관: 정복 윗부분(흑색 + 암록 칼라·견장 + 금 테), 양 어깨 하사 계급장 + 가족이 달아 줄 계급장(확대)
    rm = rank_mark(1, False, .24)
    crop = (226, 84, 774, 476)
    s1 = (cw_ - 30) / (crop[2] - crop[0])
    d, jb, (jw, jh) = jacket_view("w1", crop, s1, BLACK, AMROK, collar_fill=AMROK, strap="accent", strap_edge=GOLD_T,
                                  cuff="none", strap_left=rm, strap_right=rm)
    defs += d
    JX, JY = mids[0] - jw / 2, ctop + 172
    g.append(f'<g transform="translate({JX:.1f},{JY:.1f})">{jb}</g>')
    g.append(f'<rect x="{JX - 2:.1f}" y="{JY + jh - 50:.1f}" width="{jw + 4:.1f}" height="52" fill="url(#w1Fade)"/>')
    # 화면 오른쪽 견장(착용자 왼쪽) 계급장 위치: 재킷 좌표 (633,160)
    sx, sy = JX + (633 - crop[0]) * s1, JY + (160 - crop[1]) * s1
    fx, fy = xs[0] + cw_ - 58, ctop + 112
    g.append(f'<g transform="translate({fx:.1f},{fy:.1f})">{rank_mark(1, False, .6)}</g>')
    ex, ey = sx + 6, sy - 16                        # 화살 끝(견장 계급장 바로 위)
    g.append(f'<path d="M{fx - 14:.1f},{fy + 34:.1f} Q{fx - 22:.1f},{ey - 22:.1f} {ex + 2:.1f},{ey - 9:.1f}" fill="none" '
             f'stroke="{GOLD_D}" stroke-width="3.4" stroke-dasharray="7 5" stroke-linecap="round"/>'
             f'<path d="M{ex:.1f},{ey:.1f} L{ex - 9:.1f},{ey - 14:.1f} L{ex + 8:.1f},{ey - 13:.1f} Z" fill="{GOLD_D}"/>')
    g.append(text(mids[0], note_y, "가족이 계급장", 28, 700, AMROK, "middle"))

    # ② 근속 표지 수여: 암록 견장(금 테) — 계급(중사) + 근속 6년(사선 막대 2)
    bw, bl, btop = 136, 346, ctop + 112
    ccy, btn = board_slots(btop, bw, bl)
    content = slide_content(2, 6, .8, 1.25, (btn + 78) - ccy, (btn + 162) - ccy)
    g.append(board(mids[1] - bw / 2, btop, w=bw, L=bl, base=AMROK, edge=GOLD_T, content=content))
    g.append(text(mids[1], note_y, "3년마다", 28, 700, AMROK, "middle"))

    # ③ 진급 신고: 표준 구도 사진 → 개인 기록
    fcx, ftop = mids[2] - 22, ctop + 142
    pf, (pw, ph) = photo_frame(fcx, ftop, 1.16)
    g.append(pf)
    g.append(camera_icon(fcx + pw / 2 - 30, ftop - 40, 1.08))
    g.append(text(mids[2], note_y - 19, "표준 구도 사진", 28, 700, AMROK, "middle"))
    g.append(text(mids[2], note_y + 19, "→ 개인 기록", 28, 700, AMROK, "middle"))

    # 아래 띠: 보관 커버 착용 기록 칸
    fy0, fh = ctop + ch_ + 22, 112
    g.append(f'<rect x="24" y="{fy0}" width="{W - 48}" height="{fh}" rx="18" fill="#E9EEE9"/>')
    g.append(garment_bag(70, fy0 + 14))
    bx = 124
    base_y = fy0 + fh / 2 + 11
    t0 = "보관 커버 착용 기록:"
    g.append(text(bx, base_y, t0, 30, 800, INK))
    x = bx + tw(t0, 30, 800) + 34
    for lab in ("날짜", "행사", "달아 준 사람"):
        g.append(text(round(x, 1), base_y, lab, 28, 700, MUTED))
        x += tw(lab, 28, 700) + 10
        g.append(f'<path d="M{x:.1f},{base_y + 4} L{x + 92:.1f},{base_y + 4}" stroke="{MUTED}" stroke-width="2.4"/>')
        x += 92 + 30
    return svg(W, H, "".join(g), defs, bg=PAPER)


def clean(svg_str):
    """공용 잎 관 부품이 남기는 빈 <text> 노드를 지운다(보이지 않지만 검사에 걸리지 않게)."""
    import re
    return re.sub(r'<text[^>]*></text>', '', svg_str)


FIGS = {
    "4A_accumulate": fig_4A_accumulate,
    "4B_heritage_label": fig_4B_heritage_label,
    "4C_lineage_cuff": fig_4C_lineage_cuff,
    "4D_wear_day": fig_4D_wear_day,
}

if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    for key in (sys.argv[1:] or list(FIGS)):
        p = os.path.join(OUT_DIR, key + ".svg")
        with open(p, "w", encoding="utf-8") as f:
            f.write(clean(FIGS[key]()))
        print("saved", os.path.normpath(os.path.relpath(p)))
