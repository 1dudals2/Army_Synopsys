import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gen_options_v5 import *  # noqa: E402,F401,F403
from gen_options_v5 import _chev  # noqa: E402  (밑줄 이름은 * 로 들어오지 않는다)
from gen_assets import SERIF  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))     # 같은 폴더의 svcnew를 불러오려고
from svcnew import NAME_DASH, TAG, name_tag, silver_grad, svc_badge  # noqa: E402  (읽기만, svcnew.py는 고치지 않음)
from svcnew import jacket_view as jacket_win  # noqa: E402  (창 자르기 + 목 뒤 칼라 띠 색, 반환 J)

# ④ 역사와 전통(4A·4B·4C·4D) — 토론용 옵션 보고서의 벡터 도식.
#   python3 design/src/v5figs/cat4.py [key ...]   → design/v5/<key>.svg
# 캔버스 1200×750(보고서 카드 16:10), 흰 바탕, 글자 26px 이상, 그림 안에 제목을 넣지 않는다.
# 공용 부품(gen_options_v5 등)은 고치지 않고 가져다 쓰기만 한다. 3E 근속 휘장은 svcnew.svc_badge()를 그대로 쓴다.
# 재킷은 1A 모습(흑색 바탕 + 암록 위칼라, 목 뒤 칼라 띠까지)으로 그린다.

try:
    from PIL import ImageFont
except Exception:  # PIL이 없으면 글자 폭을 어림으로 잡는다
    ImageFont = None

W, H = 1200, 750
BLACK, DEEP, AMROK = "#15171A", "#1E2823", "#2A5034"   # 암록 = 육군 공식 상징색(RGB 42/80/52)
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


def leader(x0, y0, x1, y1, dot=GOLD_L, r=5.5, via=None):
    """설명선: 흰 테두리를 깔아 어두운 원단 위에서도 보이게. (x0,y0) = 가리키는 부분. via = 꺾이는 점(없으면 곧은 선)."""
    mid = f" L{via[0]:.1f},{via[1]:.1f}" if via else ""
    d = f"M{x0:.1f},{y0:.1f}{mid} L{x1:.1f},{y1:.1f}"
    return (f'<path d="{d}" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
            f'<path d="{d}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round" fill="none"/>'
            f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="{r}" fill="{dot}" stroke="{INK}" stroke-width="{min(2, r * .4):.1f}"/>')


def wedge_up(x, y, w, h, t, c=RED_1897, stroke=RED_D):
    """글줄 안에 넣는 작은 ∧ 모양(글꼴에 ∧가 없어 도형으로). (x, y) = 왼쪽 아래."""
    return _chev(x + w / 2, y - h + t, w / 2, h - t, t, up=True, fill=c, stroke=stroke)


def svc_h(years, s=1.0):
    """svc_star_diag(years, s) 그림의 전체 높이(공용 svc_star_diag_h)."""
    return svc_star_diag_h(years, s=s)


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


BACK_COLLAR = 'd="M432,108 Q500,86 568,108 L560,122 Q500,104 440,122 Z" fill="'   # jacket_front()의 목 뒤 칼라 띠


def jacket_view(uid, crop, scale, base, accent=AMROK, extra="", back_collar=None, **kw):
    """jacket_front를 crop=(x0,y0,x1,y1)(재킷 좌표) 부분만 scale배로. extra는 재킷 좌표계에 덧그린다.
    back_collar: 목 뒤 칼라 띠 색(collar_fill은 앞 칼라 잎에만 칠해져 목 뒤에서 끊기므로 따로 칠한다, cat3new와 같은 방식).
    반환 (defs, body, (w, h)) — body의 (0,0)은 crop 왼쪽 위."""
    d, b = jacket_front(base, accent, uid=uid, **kw)
    if back_collar:
        i = b.find(BACK_COLLAR)
        assert i >= 0, "jacket_front()의 목 뒤 칼라 띠를 찾지 못함"
        j = b.find('"', i + len(BACK_COLLAR))
        b = b[:i + len(BACK_COLLAR)] + back_collar + b[j:]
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
    steps = [("임관", 0, 1, "가족이 달아 줌"), ("3년", 3, 1, ""), ("6년", 6, 2, ""),
             ("10년", 10, 2, "근속기장과 함께"), ("19년", 19, 3, "")]     # 계급 1·1·2·2·3 = 하사·하사·중사·중사·상사(예시)
    cw = (W - 48) / len(steps)
    dy = 20                               # 위아래 여백을 맞추려고 전체를 조금 내린다
    bw, bl, top = 164, 494, 32 + dy
    ccy, _ = board_slots(top, bw, bl)
    rank_abs, svc_abs = 236 + dy, 344 + dy    # 계급장 시각 중심, 근속 표지 윗선(절대 y)
    rank_s, svc_s = .95, 1.5              # 근속 표지를 조금 키워 보고서 크기에서도 잎 관이 보이게
    arr_y = 320 + dy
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


# ───────────────────────── 4A 정복 생애: 임관 → 10·20·30년(새 그림) ─────────────────────────
# 네 칸 모두 같은 재킷(1A: 흑색 + 암록 위칼라, 목 뒤 띠까지)의 착용자 오른쪽 어깨·가슴 확대(화면 왼쪽 = 착용자 오른쪽).
#   어깨: 암록 견장대 + 금 테, 그 위 금속 계급장(rank_mark, 예시: 하사 → 중사 → 상사 → 원사).
#   가슴: 이름표, 주머니 뚜껑(단추 jacket_front 그대로), 뚜껑 아래 주머니 몸판 가운데에 3E 근속 휘장 하나.
#         자리 규칙(결정)은 3E_service_badge 그림(svc3e.py)과 같다: 이름표 아랫변에서 같은 거리만큼 아래 가운데
#         (남군은 오른쪽 윗주머니 몸판 가운데, 여군도 같은 거리). 뚜껑 위는 뚜껑 단추와 겹쳐 쓰지 않는다.
#         임관 = 빈자리(흰 점선 원) → 10년 은·속 비움 → 20년 금·암록 → 30년 금·암록·바깥 테(지름 36/32배). 쌓지 않고 바꿔 단다.
#         네 단계 모두 가운데가 같은 자리(30년은 같은 가운데에서 한 단계 크게).
# 어깨와 이름표 사이(가슴 위쪽)는 비어 있어 한 창으로 자르면 계급장·휘장이 보고서 크기에서 너무 작다(첫 시안 1.6배).
# 그래서 한 칸을 어깨 조각과 가슴 조각으로 나눠 같은 배율로 키우고, 그 사이를 제도의 '생략' 물결선 띠로 이었다
# (두 장의 사진이 아니라 한 재킷의 위·아래라는 표시. 두 조각의 가로 폭은 같다). 촘촘한 톱니 띠는 두 그림을 붙인 것처럼
# 보인다는 검토가 있어 굴곡 1.5번의 가는 물결선으로 바꿨다. 화살표는 칸 아래 단계 이름 줄(임관 → 10년 → …)에 둔다.
# 배율: 가슴 조각이 뚜껑 아래 주머니 몸판(30년 휘장 아래 끝 429.25)까지 내려가야 해서 3.5 → 2.55로 줄였다(두 조각 같은 배율).
MS_STEPS = (("임관", 1, False, 0), ("10년", 2, False, 10), ("20년", 3, False, 20), ("30년", 3, True, 30))
MS_SC = 2.55                     # 재킷 배율(어깨·가슴 조각 같음): 칸 폭 261.5px = 재킷 약 102.5
MS_HALF = (W - 2 * 20 - 3 * 38) / 4 / MS_SC / 2    # 창 가로 반폭(재킷 좌표, 약 51.3). 20·38 = fig_4A_milestones의 M·G
MS_TOP = (115, 197)              # 어깨 조각(재킷 좌표 y): 견장대(창 안에서 약 124~190) + 위아래 여유
MS_BOT = (318, 440)              # 가슴 조각: 이름표(326~338) · 뚜껑(340~384, 단추 360.5~375.5) · 휘장(408~428, 30년 406.75~429.25)
MS_XC = 429 - MS_HALF            # 어깨 창 가운데 x(약 377.7). 창 오른쪽 끝(429)에 견장대 단추(x 429.7~442.7)가 금색 조각으로 걸리지 않게
# 가슴은 3E_service_badge(svc3e.py)와 같은 자리로 맞춘다: 이름표·뚜껑 단추·휘장을 주머니 가운데 한 세로축(x 400)에.
# 이름표는 svc3e TAG3 = (400, 332, 46, 12)(폭 46 = 라펠 선과 약 1.2 띄움), 휘장 가운데는 svc3e POCKET_CY = 418(주머니 몸판 가운데).
# 뚜껑 단추는 jacket_front 그대로(r 7.5, 가운데 (400, 368)): 휘장이 뚜껑 아래로 내려가 단추와 겹치지 않으므로 줄이지 않는다.
# 다만 보고서 크기(가로 660px)에서는 네 칸 모두 같은 금색 단추가 휘장(특히 은색 10년·임관 빈자리)보다 먼저 보여서(검토)
# 예전처럼 반투명 검정을 조금 덮어 휘장이 앞에 서게 한다(MS_BTN_DIM). 모양·크기·자리는 jacket_front 그대로.
# 가슴 창은 이 축(400)에 가운데를 맞추고, 어깨 창은 위 MS_XC 그대로 둔다(두 조각 사이는 '생략' 띠라 가로 어긋남은 보이지 않는다).
MS_TAG = (400, 332, 46, 12)      # svc3e.py TAG3와 같은 값(옮겨 적음)
MS_BADGE_CY = 418                # svc3e.py POCKET_CY와 같은 값(옮겨 적음): 휘장 가운데 y = 남군 오른쪽 윗주머니 몸판 가운데
MS_XC_C = MS_TAG[0]              # 가슴 창 가운데 x
MS_BREAK = 22                    # 생략 띠 높이(px)
MS_WAVE = (6, 1.5)               # 생략 물결선: 반 높이(px), 칸 폭 안 굴곡 수(주기)
MS_RANK = .21                    # 견장대 위 계급장 배율: 잎 끝까지 폭 약 25 < 견장대 안쪽 폭 약 27(30 - 금 테)
MS_RANK_T = (440 - MS_XC) * math.hypot(126, 42) / 126   # 계급장 자리: 견장대 칼라 쪽 끝에서 어깨 쪽으로(어깨 창 가운데)
MM = .76                         # 재킷 도식 1mm(px). jacket_front() 주석의 1cm ≈ 7.6px
MS_BADGE_D = 20                  # svc3e.py와 같은 값: 휘장 지름(재킷 좌표, 10·20년, 30년은 36/32배)
MS_BTN_RE = re.compile(r'<circle cx="400" cy="368" r="7\.5" ([^>]*)/>')   # jacket_front()의 착용자 오른쪽 가슴 뚜껑 단추
MS_BTN_DIM = .35                 # 단추 위 반투명 검정(위 설명)
# 맞주름(주머니 가운데 두 세로선, jacket_front x 392·408): 외곽선과 같은 밝기면 660px에서 휘장·점선 원이 세로 띠에 매달린
# 것처럼 보였다(제미나이 3차 1번). 자리·굵기는 그대로, 색만 옅게(재킷 검정에 흰색 15%, 외곽선은 30%). svc3e PLEAT_C와 같은 값
MS_PLEAT = '<path d="M392,360 L392,466 M408,360 L408,466" stroke="'
MS_PLEAT_C = mix(BLACK, "#FFFFFF", .15)
MS_WIN_BG = "#EEF1ED"            # 어깨 조각 바탕(어깨선 위 = 재킷 밖)
MS_BREAK_LINE = "#9AA09B"        # 생략 물결선(svc3e 화살표와 같은 회색)


def _wave(x0, x1, y, a, periods, n=48):
    """x0 → x1 물결선 점들(가운데 높이 y, 반 높이 a, 굴곡 수 periods). 방향과 관계없이 화면에서 같은 모양."""
    lo = min(x0, x1)
    return [(x, y + a * math.sin(2 * math.pi * periods * (x - lo) / abs(x1 - x0)))
            for x in (x0 + (x1 - x0) * i / n for i in range(n + 1))]


def _pts(pts):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def strap_rank(J, sc, n, star_, t=MS_RANK_T, s=MS_RANK):
    """착용자 오른쪽(화면 왼쪽) 견장대 위 계급장을 화면 좌표로. 견장대 축·회전은 jacket_front()와 같은 계산
    (내용의 위가 목 쪽), 자리만 t(칼라 쪽 끝에서의 거리)로 정한다."""
    p0, p1 = (440, 136), (314, 178)
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    x, y = J(p0[0] + ux * t, p0[1] + uy * t)
    rot = math.degrees(math.atan2(-ux, uy))
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({sc:.3f})">{rank_mark(n, star_, s)}</g>'


def fig_4A_milestones():
    """정복을 입는 날이 표지가 바뀌는 날: 임관 → 10년 → 20년 → 30년, 같은 재킷 확대 네 칸(계급은 예시)."""
    defs = gold_grad() + silver_grad()
    M, G = 20, 38                                   # 바깥 여백, 칸 사이(화살표 자리)
    CW = (W - 2 * M - 3 * G) / 4                    # 261.5
    WY = 30                                         # 위·아래 여백을 맞춤(칸 위 30, 아래 띠 밑 약 32)
    sc = MS_SC
    half = MS_HALF
    h1, h2 = (MS_TOP[1] - MS_TOP[0]) * sc, (MS_BOT[1] - MS_BOT[0]) * sc
    y1 = WY + h1                                    # 어깨 조각 아래(물결선 가운데 높이)
    y2 = y1 + MS_BREAK                              # 가슴 조각 위
    y3 = y2 + h2                                    # 칸 아래
    wa, wn = MS_WAVE
    ext = wa / sc                                   # 물결 높이만큼 재킷을 더 그려 둔다(재킷 좌표)
    lab_y = y3 + 48
    k = sc / 2.7                                    # svc3e 가슴 확대(2.7배 기준)의 이름표 선 굵기·이름 자리 선을 이 배율로
    jk = dict(back_collar=AMROK, base=BLACK, accent=AMROK, collar_fill=AMROK, strap="accent", strap_edge=GOLD_T, cuff="none")
    g = []
    for i, (lab, n, star_, yrs) in enumerate(MS_STEPS):
        x = M + i * (CW + G)
        uid = f"ms{i}"
        xa, xb = x, x + CW
        wt = _wave(xb, xa, y1, wa, wn)              # 어깨 조각 아래 끝(오른쪽 → 왼쪽)
        wb = _wave(xa, xb, y2, wa, wn)              # 가슴 조각 위 끝(왼쪽 → 오른쪽): wt와 나란한 모양
        frame = f'x="{x:.1f}" y="{WY}" width="{CW:.1f}" height="{y3 - WY:.1f}"'
        defs += (f'<clipPath id="{uid}F"><rect {frame} rx="14"/></clipPath>'
                 f'<clipPath id="{uid}S"><path d="M{xa:.1f},{WY - 1} L{xb:.1f},{WY - 1} L{_pts(wt)} Z"/></clipPath>'
                 f'<clipPath id="{uid}C"><path d="M{_pts(wb)} L{xb:.1f},{y3 + 1:.1f} L{xa:.1f},{y3 + 1:.1f} Z"/></clipPath>')
        # 어깨 조각: 암록 견장대 + 금 테 위 계급장(예시)
        d, body, Ja = jacket_win(uid + "a", (MS_XC - half, MS_TOP[0], MS_XC + half, MS_TOP[1] + ext), sc, (x, WY), **jk)
        defs += d
        top = (f'<g clip-path="url(#{uid}S)"><rect x="{x:.1f}" y="{WY}" width="{CW:.1f}" height="{h1 + wa + 1:.1f}" '
               f'fill="{MS_WIN_BG}"/>{body}{strap_rank(Ja, sc, n, star_)}</g>')
        # 가슴 조각: 이름표 + 뚜껑 + 주머니 몸판 위 3E 근속 휘장(검정 바탕: 팔과 몸판 사이 틈이 희게 보이지 않게).
        # 창은 주머니 가운데 축(400)에 맞춤. 뚜껑 단추는 jacket_front 그대로(r 7.5), 위에 반투명 검정만 덮는다
        d, body, J = jacket_win(uid + "b", (MS_XC_C - half, MS_BOT[0] - ext, MS_XC_C + half, MS_BOT[1]), sc, (x, y2 - wa), **jk)
        defs += d
        body, nb = MS_BTN_RE.subn(lambda m: m.group(0) + f'<circle cx="400" cy="368" r="8.1" fill="{BLACK}" '
                                            f'opacity="{MS_BTN_DIM}"/>', body)
        assert nb == 1, "jacket_front()의 착용자 오른쪽 가슴 뚜껑 단추를 찾지 못함"
        assert body.count(MS_PLEAT) == 1, "jacket_front()의 착용자 오른쪽 가슴 주머니 맞주름 선을 찾지 못함"
        ip = body.index(MS_PLEAT) + len(MS_PLEAT)
        body = body[:ip] + MS_PLEAT_C + body[body.index('"', ip):]
        inner = [body]
        tag, (tx0, ty0, tx1, ty1) = name_tag(J, *MS_TAG, sw=round(2 * k, 2))
        inner.append(tag)
        # 이름 자리: 글자 대신 짧은 회색 선 3개(svc3e 가슴 확대와 같은 표현, 배율만 맞춤)
        tcy, seg, gp, th = (ty0 + ty1) / 2, 24 * k, 13 * k, 5.8 * k
        sx = (tx0 + tx1) / 2 - (3 * seg + 2 * gp) / 2
        for q in range(3):
            inner.append(f'<rect x="{sx + q * (seg + gp):.1f}" y="{tcy - th / 2:.1f}" width="{seg:.1f}" height="{th:.1f}" '
                         f'rx="{th / 2:.1f}" fill="{NAME_DASH}"/>')
        bx, by = J(MS_TAG[0], MS_BADGE_CY)          # 이름표 아랫변에서 같은 거리 아래 가운데 = 주머니 몸판 가운데(모든 단계 같은 가운데)
        if yrs:
            dd = MS_BADGE_D * (36 / 32 if yrs == 30 else 1)                      # 30년은 한 단계 크게(36/32)
            inner.append(f'<g transform="translate({bx:.1f},{by:.1f})">{svc_badge(yrs, dd * sc)}</g>')
        else:                                       # 임관: 아직 빈자리. 휘장(32mm)과 같은 가운데·같은 크기의 흰 점선 원
            inner.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{MS_BADGE_D / 2 * sc:.1f}" fill="none" stroke="#FFFFFF" '
                         f'stroke-opacity=".85" stroke-width="{3 * k:.1f}" stroke-dasharray="{5 * k:.1f} {4.4 * k:.1f}"/>')
        bot = (f'<g clip-path="url(#{uid}C)"><rect x="{x:.1f}" y="{y2 - wa - 1:.1f}" width="{CW:.1f}" height="{h2 + wa + 2:.1f}" '
               f'fill="{BLACK}"/>{"".join(inner)}</g>')
        brk = "".join(f'<polyline points="{_pts(z)}" fill="none" stroke="{MS_BREAK_LINE}" stroke-width="2.4" '
                      f'stroke-linejoin="round"/>' for z in (wt, wb))
        g.append(f'<g clip-path="url(#{uid}F)"><rect {frame} fill="{PAPER}"/>{top}{bot}{brk}</g>'
                 f'<rect {frame} rx="14" fill="none" stroke="{LINE}" stroke-width="2"/>')
        if i < len(MS_STEPS) - 1:                   # 화살표: 단계 이름 줄에서 칸 사이(이름과 이름 사이 가운데)
            ax = x + CW + G / 2
            g.append(arrow_h(ax - 40, ax + 40, lab_y - 12, c=MUTED, sw=5, head=18))
        g.append(text(round(x + CW / 2, 1), round(lab_y, 1), lab, 34, 800, INK, "middle"))
    # 아래 띠: 한 줄 설명 + 작은 주의. 계급장이 칸마다 바뀌어 처음에는 '진급 그림'으로 읽히므로(검토), 두 표지가
    # 바뀌는 때를 함께 적는다(options.json 4A: 진급 때 계급장, 근속기장 받는 날 근속 휘장, 둘 다 가족이 달아 줌)
    by0, bh = round(lab_y + 28, 1), 70
    g.append(f'<rect x="{M}" y="{by0}" width="{W - 2 * M}" height="{bh}" rx="16" fill="#F4F6F3"/>')
    base_y = round(by0 + bh / 2 + 10, 1)
    g.append(text(M + 28, base_y, "계급장은 진급 때 · 근속 휘장은 근속기장 받는 날 · 가족이 달아 줌", 28, 700, INK))
    g.append(text(W - M - 28, base_y, "계급은 예시", 26, 700, "#3E4440", "end"))   # 보고서 크기에서 연해 보이지 않게(검토)
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 4B 안감 기록 라벨 ─────────────────────────
# 라벨 90×65mm(제안값, options.json 4B). 예전 그림(60×30mm, 근속 칸 3·6·9·…·30년 9칸)은 근속 표시를 다시 짜면서(노트 26)
# 3E 근속 휘장 수여 칸 3개(10·20·30년)로 바꿨다. 글: 대한민국 육군 부사관 / 부대전통 계승자(부대관리훈령 제16조 책무) /
# 계보 한 줄(선택, 점선 테) / 임관 ____년 __월 / 근속 휘장 칸 10·20·30. 마크는 지금 2B 마크(wreath_branch_mark).
LABEL_MM = (90, 65)
SVC_SLOTS = (10, 20, 30)
LINEAGE = "1897 정교 · 광복군 · 하사관 · 부사관"     # options.json 4B 계보 한 줄(선택). 1946년 계급 이름은 넣지 않음


def heritage_label(mm=7):
    """90×65mm 직조 라벨을 mm(px/mm)배로. (0,0) = 라벨 왼쪽 위. 반환 (svg, (w, h)). 아래 수치는 7px/mm(630×455) 기준."""
    LW, LH = LABEL_MM[0] * mm, LABEL_MM[1] * mm
    k = mm / 7
    g = [f'<rect width="{LW}" height="{LH}" rx="{8 * k:.1f}" fill="{BLACK}"/>']
    g.append("".join(f'<line x1="0" y1="{y:.1f}" x2="{LW}" y2="{y:.1f}" stroke="#1F2226" stroke-width="{1.4 * k:.2f}"/>'
                     for y in [i * 5 * k for i in range(1, int(LH / (5 * k)))]))
    ins = 16 * k
    g.append(f'<rect x="{ins:.1f}" y="{ins:.1f}" width="{LW - 2 * ins:.1f}" height="{LH - 2 * ins:.1f}" rx="{6 * k:.1f}" '
             f'fill="none" stroke="{GOLD_T}" stroke-width="{3 * k:.1f}"/>')
    # 위: 2B 마크(왼쪽) + 이름 두 줄
    g.append(f'<g transform="translate({98 * k:.1f},{104 * k:.1f})">{wreath_branch_mark(r=52 * k)}</g>')
    tx = 178 * k
    g.append(stext(round(tx, 1), round(96 * k, 1), "대한민국 육군 부사관", max(30, round(38 * k)), 900, GOLD_T, ls=1))
    g.append(text(round(tx + 2 * k, 1), round(144 * k, 1), "부대전통 계승자", max(26, round(28 * k)), 700, GOLD_T))
    g.append(f'<path d="M{40 * k:.1f},{184 * k:.1f} L{LW - 40 * k:.1f},{184 * k:.1f}" stroke="{GOLD_T}" stroke-width="{2 * k:.1f}" opacity=".55"/>')
    # 아래: 기록 줄. 계보 줄은 고를 수 있는 줄이라 점선 테로 두른다
    x0 = 46 * k
    fs = max(26, round(26 * k))
    lw_ = tw(LINEAGE, fs, 700)
    g.append(f'<rect x="{x0 - 12 * k:.1f}" y="{204 * k:.1f}" width="{lw_ + 24 * k:.1f}" height="{44 * k:.1f}" rx="{6 * k:.1f}" '
             f'fill="none" stroke="{GOLD_T}" stroke-width="{1.8 * k:.1f}" stroke-dasharray="{6 * k:.1f} {5 * k:.1f}" opacity=".85"/>')
    g.append(text(round(x0, 1), round(235 * k, 1), LINEAGE, fs, 700, GOLD_T))
    fr = max(26, round(28 * k))
    g.append(text(round(x0, 1), round(298 * k, 1), "임관  ____년  __월", fr, 700, GOLD_T))
    # 근속 휘장 수여 칸 3개(10·20·30년): 숫자 아래 빈칸, 수여 때 자수 또는 각인
    head = "근속 휘장"
    g.append(text(round(x0, 1), round(397 * k, 1), head, fr, 700, GOLD_T))
    bx0, bx1 = x0 + tw(head, fr, 700) + 40 * k, LW - 40 * k
    bw, bh = 104 * k, 46 * k
    gap = (bx1 - bx0 - len(SVC_SLOTS) * bw) / (len(SVC_SLOTS) - 1)
    for j, yr in enumerate(SVC_SLOTS):
        bx = bx0 + j * (bw + gap)
        g.append(text(round(bx + bw / 2, 1), round(352 * k, 1), str(yr), fr, 700, GOLD_T, "middle"))
        g.append(f'<rect x="{bx:.1f}" y="{364 * k:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{4 * k:.1f}" '
                 f'fill="none" stroke="{GOLD_T}" stroke-width="{2.4 * k:.1f}"/>')
    return "".join(g), (LW, LH)


LINING = "#9AA29B"        # 안감(개념색). 검정 라벨이 보이는 중간 밝기 회녹색(너무 밝으면 겉에 붙인 패치처럼 떠 보인다)
FLAP_W, FLAP_SK = 24, 6   # 젖힌 겉감 조각: 보이는 폭(재킷 좌표), 먼 끝이 위아래로 더 커 보이는 양(앞으로 열린 원근)
SHADE = "#0E100F"         # 창 안쪽 그늘·잘린 가장자리


def lining_window_defs(uid, win):
    x0, y0, x1, y1 = win
    return (f'<clipPath id="{uid}Win"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/></clipPath>'
            f'<linearGradient id="{uid}ShT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SHADE}" stop-opacity=".95"/>'
            f'<stop offset=".45" stop-color="{SHADE}" stop-opacity=".45"/><stop offset="1" stop-color="{SHADE}" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="{uid}ShL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{SHADE}" stop-opacity=".85"/>'
            f'<stop offset=".45" stop-color="{SHADE}" stop-opacity=".35"/><stop offset="1" stop-color="{SHADE}" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="{uid}Fl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2A2E32"/>'
            f'<stop offset="1" stop-color="#4A4F54"/></linearGradient>')


def lining_window(win, lbl, welt=None, uid="lw"):
    """재킷 좌표계에 그리는 '겉감을 잘라 열어 둔 자리': 곧게 자른 창(어두운 가장자리 + 위·왼쪽 안쪽 그늘 = 움푹 들어감)
    안에 안감 + 작은 라벨(+ 안주머니 입구, welt를 줄 때만), 창 오른쪽에는 잘라 낸 겉감 조각을 문처럼 젖혀 둔다(뒷면이 보임).
    win = (x0, y0, x1, y1), lbl·welt = (x, y, w, h). defs는 lining_window_defs()로.
    예전 시안(밝은 안감 + 물결 가장자리 + 밝은 테)은 검토(제미나이, 독립 검토)에서 '겉에 붙인 패치'로 읽혀
    안감을 어둡게 하고 밝은 테를 없앴으며, 젖힌 조각으로 '열어서 안을 본 것'을 보인다.
    4B는 안주머니에 기대지 않으므로(여군 상의 안주머니는 확인 못 함) welt 없이 그린다."""
    x0, y0, x1, y1 = win
    w, h = x1 - x0, y1 - y0
    g = [f'<g clip-path="url(#{uid}Win)">',
         f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{LINING}"/>']
    if welt:                                       # 안주머니 입구(바른 입술 주머니)
        wx, wy, ww, wh = welt
        g.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="2.5" fill="#59625A"/>'
                 f'<path d="M{wx + 2},{wy + wh / 2:.1f} L{wx + ww - 2},{wy + wh / 2:.1f}" stroke="{DEEP}" stroke-width="2.2"/>')
    lx, ly, lw, lh = lbl                           # 작은 라벨(90×65mm, 실제 비율): 큰 라벨과 같은 배치를 줄여 그림
    gl = [f'<rect x="{lx:.1f}" y="{ly:.1f}" width="{lw:.1f}" height="{lh:.1f}" rx="2" fill="{BLACK}"/>',
          f'<rect x="{lx + 2:.1f}" y="{ly + 2:.1f}" width="{lw - 4:.1f}" height="{lh - 4:.1f}" rx="1.5" fill="none" stroke="{GOLD_T}" stroke-width="1.2"/>',
          f'<circle cx="{lx + lw * .16:.1f}" cy="{ly + lh * .23:.1f}" r="{lh * .11:.1f}" fill="none" stroke="{GOLD_T}" stroke-width="1.3"/>']
    for f, a, e, sw in ((.2, .3, .85, 1.7), (.32, .3, .58, 1.2), (.55, .1, .62, 1.1), (.68, .1, .4, 1.2)):
        gl.append(f'<path d="M{lx + lw * a:.1f},{ly + lh * f:.1f} L{lx + lw * e:.1f},{ly + lh * f:.1f}" stroke="{GOLD_T}" stroke-width="{sw}"/>')
    gl.append(f'<path d="M{lx + lw * .08:.1f},{ly + lh * .42:.1f} L{lx + lw * .92:.1f},{ly + lh * .42:.1f}" stroke="{GOLD_T}" stroke-width=".7" opacity=".6"/>')
    for j in range(3):                             # 근속 휘장 칸 3개
        gl.append(f'<rect x="{lx + lw * (.36 + j * .2):.1f}" y="{ly + lh * .76:.1f}" width="{lw * .15:.1f}" height="{lh * .12:.1f}" '
                  f'fill="none" stroke="{GOLD_T}" stroke-width=".9"/>')
    g.append("".join(gl))
    # 안쪽 그늘: 겉감 두께가 위·왼쪽에서 그늘을 드리운다(구멍으로 들여다보는 느낌)
    g.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="14" fill="url(#{uid}ShT)"/>'
             f'<rect x="{x0}" y="{y0}" width="11" height="{h}" fill="url(#{uid}ShL)"/>')
    g.append('</g>')
    # 잘린 가장자리: 어두운 선만(밝은 테는 스티커 테두리처럼 보여 뺐다)
    g.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="{SHADE}" stroke-width="2.6"/>')
    # 젖힌 겉감 조각: 오른쪽 변을 경첩으로 앞쪽으로 열린 문. 뒷면(심지 쪽)이 보이고, 먼 끝이 조금 더 크다(원근).
    # 창 오른쪽 아래에서 진동둘레선(겨드랑이 선)에 조금 걸치지만 앞으로 들려 있으므로 그 위에 그린다
    # 먼 끝은 바깥으로 살짝 휘게(딱딱한 문이 아니라 천), 바깥 세 변은 밝은 선으로 소매선(어두운 선)과 구분(제미나이 2차)
    fx, ym = x1 + FLAP_W, (y0 + y1) / 2
    outer = f"M{x1},{y0} L{fx},{y0 - FLAP_SK} Q{fx + 5},{ym:.1f} {fx},{y1 + FLAP_SK} L{x1},{y1}"
    g.append(f'<path d="{outer} Z" fill="url(#{uid}Fl)"/>'
             f'<path d="{outer}" fill="none" stroke="#8A9096" stroke-width="1.8" stroke-linejoin="round"/>')
    return "".join(g)


# 라벨 자리(재킷 좌표, 1mm = MM px): 안쪽 왼쪽 안감(착용자 왼쪽 = 화면 오른쪽), 목둘레선 아래 180mm(제안값).
# 목둘레선은 목옆점(NP, y 118)으로 잡아 라벨 위 끝 = 118 + 180mm. 가로는 왼쪽 앞판 안쪽 가운데(라펠 뒤, 가슴 주머니 위쪽).
# 남녀 같은 자리이고 안주머니 위치에 기대지 않는다(여군 상의 안주머니는 확인 못 함).
LBL_TOP = NP[1] + 180 * MM
LBL_W, LBL_H = LABEL_MM[0] * MM, LABEL_MM[1] * MM
LBL_X = 590 - LBL_W / 2


def fig_4B_heritage_label():
    """왼쪽: 라벨 7배 확대(90×65mm → 630×455px) + 실제 크기. 오른쪽: 상의(1A: 흑색 + 암록 칼라) 착용자 왼가슴 안쪽 —
    겉감을 잘라 낸 창으로 안감과 라벨(실제 비율)을 보인다."""
    defs = gold_grad() + fade_def("lbFade")
    lab, (LW, LH) = heritage_label(7)
    note_gap = 56                                  # 라벨 아래 끝 → '실제 크기' 글 기준선
    LX, LY = 24, (H - (LH + note_gap)) / 2 - 4
    note_y = round(LY + LH + note_gap, 1)
    g = [f'<g transform="translate({LX},{LY:.1f})">{lab}</g>',
         text(LX + 12, note_y, "실제 크기 90 × 65mm", 28, 600, MUTED),
         # 계보 줄은 넣어도 빼도 되는 줄: 라벨 안 점선 테가 무슨 뜻인지 라벨 밖에 한 줄로(라벨에 찍힌 글로 읽히지 않게)
         text(LX + LW - 12, note_y, "점선 줄은 선택", 28, 600, MUTED, "end")]
    lbl = (LBL_X, LBL_TOP, LBL_W, LBL_H)
    m = 15                                         # 창 = 라벨 둘레 15px(약 2cm) 여유
    win = (round(LBL_X - m), round(LBL_TOP - m), round(LBL_X + LBL_W + m), round(LBL_TOP + LBL_H + m))
    crop = (240, 84, 760, 500)                     # 어깨 위 ~ 첫 단추 아래: 라벨이 있는 윗몸판을 크게
    jx0 = LX + LW + 30
    s = (W - 24 - jx0) / (crop[2] - crop[0])
    # 1A 모습: 위 칼라·목 뒤 띠와 견장대까지 암록 + 금 테(options.json 1A, cat2 jacket_badged·4A·4D ①과 같게). 계급장은 넣지 않음
    d, jb, (jw, jh) = jacket_view("lb", crop, s, BLACK, AMROK, collar_fill=AMROK, back_collar=AMROK,
                                  strap="accent", strap_edge=GOLD_T,
                                  extra=lining_window(win, lbl, None, "lw"), cuff="none")
    defs += d + lining_window_defs("lw", win)
    ty_gap, sub_gap = 62, 40                        # 재킷 아래 끝 → 설명 글 기준선, 설명 글 → 작은 글
    JX = jx0
    JY = note_y - sub_gap - ty_gap - jh             # 작은 글 기준선을 왼쪽 '실제 크기' 글과 맞춤
    g.append(f'<g transform="translate({JX:.1f},{JY:.1f})">{jb}</g>')
    g.append(f'<rect x="{JX - 2:.1f}" y="{JY + jh - 30:.1f}" width="{jw + 4:.1f}" height="32" fill="url(#lbFade)"/>')

    def J(x, y):
        return JX + (x - crop[0]) * s, JY + (y - crop[1]) * s
    # 설명선: 라벨 아래 테(왼쪽 끝 가까이)에서 왼쪽 아래로 비스듬히 내려온 뒤 곧게 아래로.
    # 세로 줄 x 530: 라펠 면 위를 지나 라펠 끝선(BREAK→피크 끝, y 약 386)을 비스듬히 건너고, 왼가슴 주머니 뚜껑(왼끝 557)과
    # 27 떨어진다. 예전 x 551은 뚜껑 왼끝과 6만 떨어져 나란히 달려 보고서 크기에서 한 줄로 겹쳐 보였다(검토)
    px, py = J(559, LBL_TOP + LBL_H)
    qx, qy = J(530, LBL_TOP + LBL_H + 26)
    ty = JY + jh + ty_gap
    g.append(leader(px, py, qx, ty - 38, r=3.8, via=(qx, qy)))   # 점을 작게: 작은 라벨 테를 가리지 않게
    g.append(text(round(qx, 1), round(ty, 1), "안쪽 왼쪽 안감", 32, 800, INK, "middle"))
    g.append(text(round(qx, 1), round(ty + sub_gap, 1), "목둘레선 아래 180mm", 26, 600, MUTED, "middle"))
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
    cells = [("① 1897년 하사", "홍색 줄", BLACK, "none"),
             ("② 광복군", "황색 바탕", KHAKI, "none"),
             ("③ 지금", "장교와 같은 수장", DEEP, "mugung"),
             ("④ 제안", "수장 + 홍색 선", BLACK, "mugung")]
    xs = [24 + cw * (i + .5) for i in range(4)]
    t1_y, t2_y = cuff + 60, cuff + 102
    panel_bot = t2_y + 24
    px0, pw_ = xs[3] - sw_t / 2 - 16, sw_t + 32      # ④ 강조 바탕: 소매 ± 16 (③→④ 화살표가 바탕 밖에서 끝나게)
    g = [f'<rect x="{px0:.1f}" y="{top - 18}" width="{pw_:.1f}" height="{panel_bot - top + 18:.1f}" rx="18" fill="{HI}"/>']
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
        elif i == 3:    # 제안: 수장 바로 아래 홍색 선 1줄(실물 약 2mm, 보고서 크기에서 보이게 6px ≈ 3.6mm로 굵게)
            g.append(f'<g clip-path="url(#c{i}C)"><rect x="{x - 10}" y="{band_bot + 4}" width="{sw_t + 20}" height="6" fill="{RED_LINE}"/></g>')
        # 소매 윗부분은 잘린 것: 바탕색으로 흐리게
        g.append(f'<rect x="{x - 4}" y="{top - 3}" width="{sw_t + 8}" height="50" fill="url(#{"cTopH" if i == 3 else "cTopW"})"/>')
        if i < 3:       # 소매 사이 가운데에 짧은 화살표(길이 36)
            gc = (xs[i] + xs[i + 1]) / 2
            g.append(arrow_h(gc - 18, gc + 18, top + sh * .44))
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
    g.append(text(W / 2, ly + 47, "①② 옛 기록 그림 · 옷에 넣는 것은 ④뿐", 28, 600, MUTED, "middle"))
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
    # 상반신: 머리·목 + 정복 어깨(흑색) + 셔츠·넥타이 + 암록 위칼라·검정 라펠 + 암록 견장(금 테)
    g.append(f'<ellipse cx="{c0}" cy="{iy0 + 70}" rx="31" ry="37" fill="{sk}"/>'
             f'<rect x="{c0 - 13}" y="{iy0 + 96}" width="26" height="30" fill="{sk}"/>')
    sh_y = iy0 + 128
    g.append(f'<path d="M{ix0},{by} L{ix0},{sh_y + 40} Q{ix0 + 4},{sh_y + 8} {c0 - 44},{sh_y} L{c0 - 15},{sh_y - 8} '
             f'L{c0},{sh_y + 14} L{c0 + 15},{sh_y - 8} L{c0 + 44},{sh_y} Q{ix0 + iw - 4},{sh_y + 8} {ix0 + iw},{sh_y + 40} '
             f'L{ix0 + iw},{by} Z" fill="{BLACK}"/>')
    g.append(f'<path d="M{c0 - 15},{sh_y - 8} L{c0},{sh_y + 40} L{c0 + 15},{sh_y - 8} Z" fill="{SHIRT}"/>'
             f'<path d="M{c0 - 5},{sh_y} L{c0 + 5},{sh_y} L{c0 + 7},{sh_y + 32} L{c0},{sh_y + 40} L{c0 - 7},{sh_y + 32} Z" fill="{TIE}"/>')
    lapel, lap_ln = mix(BLACK, "#FFFFFF", .07), mix(BLACK, "#FFFFFF", .32)
    for sg in (-1, 1):
        # 라펠(검정, 겉감보다 아주 조금 밝게) — 피크 끝이 바깥 위로
        g.append(f'<path d="M{c0 + sg * 13},{sh_y + 6} L{c0 + sg * 40},{sh_y + 14} L{c0 + sg * 30},{sh_y + 24} L{c0 + sg * 4},{sh_y + 48} Z" '
                 f'fill="{lapel}" stroke="{lap_ln}" stroke-width="1.4" stroke-linejoin="round"/>')
        # 위칼라(암록) — 목에서 라펠 위까지
        g.append(f'<path d="M{c0 + sg * 15},{sh_y - 8} L{c0 + sg * 31},{sh_y - 3} L{c0 + sg * 26},{sh_y + 12} L{c0 + sg * 13},{sh_y + 6} Z" '
                 f'fill="{AMROK}" stroke="{lap_ln}" stroke-width="1.2" stroke-linejoin="round"/>')
        # 견장(암록 + 금 테)
        g.append(f'<path d="M{c0 + sg * 47},{sh_y + 3} L{c0 + sg * 73},{sh_y + 12}" stroke="{GOLD_T}" stroke-width="9" stroke-linecap="round"/>'
                 f'<path d="M{c0 + sg * 47},{sh_y + 3} L{c0 + sg * 73},{sh_y + 12}" stroke="{AMROK}" stroke-width="5" stroke-linecap="round"/>')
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


def fabric_tile(x, y, s, rx=20):
    """검정 원단 견본 칸(아주 옅은 능직 결, defs에 TWILL 필요). 3_svc_new·3D의 견본 칸과 같은 모습."""
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="{rx}" fill="{BLACK}"/>'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="{rx}" fill="url(#twill)"/>')


def fig_4D_wear_day():
    defs = gold_grad() + fade_def("w1Fade", c=CARD) + TWILL
    cw_, gap, ctop, ch_ = 368, 24, 24, 566
    xs = [24 + i * (cw_ + gap) for i in range(3)]
    mids = [x + cw_ / 2 for x in xs]
    note_y = ctop + 520
    g = []
    for i, title in enumerate(("① 임관", "② 근속 휘장 수여", "③ 진급 신고")):
        g.append(f'<rect x="{xs[i]}" y="{ctop}" width="{cw_}" height="{ch_}" rx="20" fill="{CARD}"/>')
        g.append(text(mids[i], ctop + 58, title, 32, 800, INK, "middle"))

    # ① 임관: 정복 윗부분(흑색 + 암록 칼라·견장 + 금 테). 착용자 오른쪽 견장(화면 왼쪽)에는 이미 하사 계급장,
    #    착용자 왼쪽 견장(화면 오른쪽)은 비어 있고 가족이 달아 줄 계급장(확대)이 점선 화살표로 그 자리에 온다.
    rm = rank_mark(1, False, .17)                    # 견장대 위 계급장: 명세·3B와 같은 크기(견장 폭 안에 들어가게)
    crop = (240, 84, 760, 440)                       # 첫 단추(y 445~467) 위에서 자른다(흐림 속에 반쯤 남지 않게)
    s1 = (cw_ - 30) / (crop[2] - crop[0])
    d, jb, (jw, jh) = jacket_view("w1", crop, s1, BLACK, AMROK, collar_fill=AMROK, strap="accent", strap_edge=GOLD_T,
                                  cuff="none", strap_left=rm, strap_right=None, back_collar=AMROK)   # 1A: 목 뒤 칼라 띠도 암록
    defs += d
    JX, JY = mids[0] - jw / 2, ctop + 212
    g.append(f'<g transform="translate({JX:.1f},{JY:.1f})">{jb}</g>')
    g.append(f'<rect x="{JX - 2:.1f}" y="{JY + jh - 46:.1f}" width="{jw + 4:.1f}" height="48" fill="url(#w1Fade)"/>')
    # 화면 오른쪽 견장(착용자 왼쪽)의 계급장 자리: 재킷 좌표 (633,160)
    tx_, ty_ = JX + (633 - crop[0]) * s1, JY + (160 - crop[1]) * s1
    fx, fy = xs[0] + cw_ - 70, ctop + 130
    g.append(f'<g transform="translate({fx:.1f},{fy:.1f})">{rank_mark(1, False, .6)}</g>')
    sx0, sy0 = fx - 12, fy + 34                      # 화살 시작(확대 계급장 아래)
    cx_, cy_ = fx - 6, ty_ - 58                      # 곡선 조절점
    dx_, dy_ = tx_ - cx_, ty_ - cy_
    dl = math.hypot(dx_, dy_)
    dx_, dy_ = dx_ / dl, dy_ / dl
    ex, ey = tx_ - dx_ * 15, ty_ - dy_ * 15          # 점선 끝 = 화살촉 밑변 가운데, 화살촉 끝 = 견장 위 계급장 자리
    nx_, ny_ = -dy_, dx_
    g.append(f'<path d="M{sx0:.1f},{sy0:.1f} Q{cx_:.1f},{cy_:.1f} {ex:.1f},{ey:.1f}" fill="none" '
             f'stroke="{GOLD_D}" stroke-width="3.4" stroke-dasharray="7 5" stroke-linecap="round"/>'
             f'<path d="M{tx_:.1f},{ty_:.1f} L{ex + nx_ * 8:.1f},{ey + ny_ * 8:.1f} L{ex - nx_ * 8:.1f},{ey - ny_ * 8:.1f} Z" '
             f'fill="{GOLD_D}" stroke="#FFFFFF" stroke-width="1.2" stroke-linejoin="round"/>')
    g.append(text(mids[0], note_y, "가족이 달아 줌", 28, 700, AMROK, "middle"))

    # ② 근속 휘장 수여: ③ 3E 20년 휘장(금 잎 관·암록 바탕·안쪽 금 테·금 무궁화 2송이)을 검정 원단 칸 가운데에 크게.
    #    예전 그림의 암록 견장(계급 + 사선 막대 2, 3년 단위 근속 표지)은 근속 표시를 다시 짜면서(노트 26) 뺐다.
    ts = 264                                         # 칸 위아래를 ③ 사진 틀(ctop+142 ~ +416)과 비슷하게
    tx0, ty0 = mids[1] - ts / 2, ctop + 146
    g.append(fabric_tile(tx0, ty0, ts))
    g.append(f'<g transform="translate({mids[1]:.1f},{ty0 + ts / 2:.1f})">{svc_badge(20, 204)}</g>')
    g.append(text(mids[1], note_y, "10·20·30년", 28, 700, AMROK, "middle"))

    # ③ 진급 신고: 표준 구도 사진 → 개인 기록
    fcx, ftop = mids[2] - 22, ctop + 142
    pf, (pw, ph) = photo_frame(fcx, ftop, 1.16)
    g.append(pf)
    g.append(camera_icon(fcx + pw / 2 - 30, ftop - 40, 1.08))
    g.append(text(mids[2], note_y, "표준 구도 사진 → 개인 기록", 28, 700, AMROK, "middle"))

    # 아래 띠: 보관 커버 착용 기록 칸
    fy0, fh = ctop + ch_ + 22, 112
    g.append(f'<rect x="24" y="{fy0}" width="{W - 48}" height="{fh}" rx="18" fill="#E9EEE9"/>')
    g.append(garment_bag(70, fy0 + 14))
    bx = 124
    base_y = fy0 + fh / 2 + 11
    t0 = "보관 커버 착용 기록:"
    g.append(text(bx, base_y, t0, 30, 800, INK))
    labs = ("날짜", "행사", "달아 준 사람")
    x = bx + tw(t0, 30, 800) + 36
    x_end = W - 24 - 34                              # 띠 오른쪽 안쪽 끝
    lab_w = [tw(lab, 28, 700) for lab in labs]
    gap_l, gap_f = 12, 34                            # 이름 → 빈칸, 칸 → 다음 칸
    line = (x_end - x - sum(lab_w) - gap_l * 3 - gap_f * 2) / 3     # 빈칸 길이를 띠 끝까지 고르게
    for lab, lw_ in zip(labs, lab_w):
        g.append(text(round(x, 1), base_y, lab, 28, 700, "#454C46"))
        x += lw_ + gap_l
        g.append(f'<path d="M{x:.1f},{base_y + 4} L{x + line:.1f},{base_y + 4}" stroke="{MUTED}" stroke-width="2.4"/>')
        x += line + gap_f
    return svg(W, H, "".join(g), defs, bg=PAPER)


def clean(svg_str):
    """공용 잎 관 부품이 남기는 빈 <text> 노드를 지운다(보이지 않지만 검사에 걸리지 않게)."""
    import re
    return re.sub(r'<text[^>]*></text>', '', svg_str)


FIGS = {
    "4A_accumulate": fig_4A_accumulate,          # 옛 그림(근속 표지 3년 단위, 바뀐 안) — 예전 렌더를 다시 만들 수 있게 남겨 둠
    "4A_milestones": fig_4A_milestones,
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
