import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E402,E702,F403
"""정복 표지 자리 지도(5A·5B)와 미군식 여군 정복(1E_women_us). 캔버스 1200×750, 흰 바탕, 그림 안 제목 없음, 글자 26px 이상.

  python3 design/src/v5figs/place5.py [key ...]   → design/v5/<key>.svg

5A_place_now  지금 정복(흑녹)에 제안자가 든 12가지 표지의 자리. 위 = 남군 가슴 확대, 아래 = 남군·여군 전체 앞면(작게).
              번호는 제안자 목록 순서(조사 노트 27 표 1-1과 같음): 1 대통령(표창) 수장 · 2 자격휘장 · 3 약장 · 4 태극기 ·
              5 부대 표지 · 6 지휘관 · 7 참모 · 8 주임원사 · 9 훈련부사관 · 10 최정예전투원 · 11 육군 휘장 · 12 근속 30년 휘장.
              공개 자료에서 자리 문구를 찾은 것은 금 점, 위키 서술뿐인 것은 점선 고리와 '?'(태극기는 언론 문구 '좌측 주머니').
              같은 자리를 나눠 쓰는 것(2·10, 11·12)은 한 줄에 함께 적는다. 7·8·9는 공개 자리 문구를 못 찾아(위키 서술도 없음, 노트 27 '자리 모름') 재킷에 점을 두지 않는다.
              여군 상의는 가슴 주머니가 없어 이름표(법령 그림의 같은 높이)만 그리고 나머지는 '?'.
5B_place_new  제안 자리(남군·여군 W1, 결정한 부사관 정복 1A). 새로: 3S 근속 수장(양 소매, 지금 수장 자리).
              옮김(글자색 = 범례 '옮김' 금갈색, 굽은 화살표 금색): 2B 가슴 핀(오른쪽 뚜껑 가운데 P1, 2B 원안 자리 = 이름표 위
              = 표창 수장 자리에서). 그대로(회색 제목): 표창 수장(회색 점)·육군 휘장(오른쪽 윗주머니 가운데)·왼쪽 가슴(약장과
              태극기를 세로 묶음선으로 함께 가리킴). 바뀌는 둘(근속 수장·2B 핀)만 색 글자로 띄운다(4라운드 제미나이 검토).
1E_women_us   남군 상의와 여군 W1 상의(여성 재단 그대로 + 남군과 같은 가슴 뚜껑 + 같은 넥타이), 둘 다 1A. 같은 뚜껑 윗선 기준선,
              같은 자리(이름표·약장·2B 핀·육군 휘장·근속 수장), 다른 것(재단·아래 주머니·하의 선택).
5B·1E 재킷은 4라운드에 결정한 부사관 정복 1A(흑색 바탕 + 암록 위 칼라 면 + 암록 견장대(금 테) + 금 계급장 + 와인색 넥타이)로
그린다. 1A 모습은 base1.nco_1a()를 읽어 1_officer_vs_nco와 똑같이 그린다. 5A(지금 정복)는 흑녹 그대로다.

재킷은 공용 jacket_front()를 읽기만 한다(cat3new.jacket_view로 창 자르기). 여군 W1 가슴 뚜껑은 jacket_front의 남군 뚜껑과 같은
모양·높이·단추 자리로 이 파일에서 덧그린다(chest='flap'의 뚜껑은 단추가 위에 있어 20mm 핀이 뚜껑 윗선과 단추 사이에 들어가지 않음).
소매 3S는 ③ 담당 svc3y.jacket_cuff_3s(uid, 15)(3S-가 통합형: 암록 띠 + 금 테 2mm + 잎 줄기 + 가운데 15년 근속 장식
= 금색 + 송이 2)를 읽어 쓴다. svc3y를 못 읽으면(작업 중 등) base1.sleeve_3s 자리표시로 그리고 stderr에 알린다.
2B 핀은 cat2.wreath_pillar_mark(지름 20mm = 재킷 좌표 15)를 읽어 쓴다. 육군 휘장 크기는 확인 못 함이라 그림 값이다.
계급장과 겹치는 모양(아래 V·가로 막대·마름모·맨 별·무궁화 꽃 하나)은 새로 그리지 않는다(육군 휘장의 별은 지금 휘장의 그림).
"""
import math  # noqa: E402

from gen_options_v5 import _sleeve_quad  # noqa: E402  (밑줄 이름은 * 로 안 들어옴)
from cat3new import jacket_view  # noqa: E402  (읽기만: 목 뒤 칼라 띠 색·덧그림 지원)
from cat1 import name_tag, ribbons, women_ribbon_tie  # noqa: E402  (읽기만: 1E 그림과 같은 이름표·약장·여군 리본 넥타이)
from cat2 import PIN_D, WP_SPAN, wreath_pillar_mark  # noqa: E402  (읽기만: 2B 마크 = 잎 관 + 팔각 기둥)

from base1 import BLACK, nco_1a, sleeve_3s  # noqa: E402  (읽기만: 1A 모습(nco_1a) · 옛 3S 자리표시 띠(svc3y를 못 읽을 때만))
try:                                                   # ③ 담당의 3S 근속 수장(양 소매 덧그림)
    from svc3y import jacket_cuff_3s, defs_3y  # noqa: E402
    HAVE_SVC3Y = True
except Exception as e:                                 # pragma: no cover
    print("place5: svc3y를 읽지 못해 base1 자리표시 띠를 씀:", e, file=sys.stderr)
    HAVE_SVC3Y = False

    def defs_3y():
        return gold_grad()
SVC_YEARS = 15                                         # 소매 장식 예시: 15년 = 금색 + 송이 2(svc3y 소매 그림과 같음)

W, H = 1200, 750
DEEP = COLORS["deepgreen"][1]          # 지금 흑녹 #1E2823(그림 값)
AMROK = "#2A5034"                      # 육군 공식 상징색 암록색(RGB 42/80/52)
GOLD_P = "#C9A13E"                     # 무광 금(점선·테)
SIL, SIL_D = "#C9CED3", "#80878D"      # 은색(육군 휘장 무궁화 고리)
BAND_BG = "#F4F6F3"                    # 아래 띠 바탕(1E 그림과 같음)
Q_GRAY = "#9AA19C"                     # '?' 원·점선(1E 그림과 같음)
NEW_C = "#2A5034"                      # '새로' 글자색(암록)
OUTDIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")
REPO = os.path.join(os.path.dirname(__file__), "..", "..", "..")

# ───────────────────────── 표지 자리(재킷 좌표, 화면 왼쪽 = 착용자 오른쪽) ─────────────────────────
# jacket_front(): 가슴 뚜껑 윗선 y 340, 뚜껑 옆선 아래 368·뾰족한 끝 384, 뚜껑 단추 (400, 368)·(600, 368) r 7.5,
# 가슴 주머니 몸판 356~468(가운데 약 412), 라펠 바깥 선 TIP(364,240) → BREAK(500,428). 1cm ≈ 7.6.
TAG = (377, 326, 423, 338)             # 이름표: svc3e.TAG3(가운데 (400, 332), 46×12)와 같음 → 2B·3E·4A 그림과 같은 자리
RIB = (1000 - TAG[2], TAG[1], 1000 - TAG[0], TAG[3])   # 약장(좌우 대칭): 아랫줄이 이름표 아랫변과 같은 높이
P_AWARD = (397, 314)                   # 1 표창 수장: 이름표 위(법령 '오른쪽 가슴', 군 관행 '명찰 위')
P_QUAL = (603, 316)                    # 2·10 약장 위(위키 서술)
P_FLAG = (623, 352)                    # 4 태극기: 왼쪽 뚜껑의 바깥쪽(언론 '좌측 주머니', 위키 '뚜껑의 왼쪽')
P_UNIT = (577, 352)                    # 5 부대 표지: 왼쪽 뚜껑(위키 서술)
P_CMD = (600, 394)                     # 6 지휘관 휘장: 왼쪽 주머니 단추에 거는 금속 휘장(위키 서술)
P_ARMY = (400, 416)                    # 11·12 육군 휘장·30년 휘장: '상의 우측 윗주머니 중앙부'(1979)
P_PIN = (400, 350.25)                  # 2B 핀 P1: 오른쪽 뚜껑 가운데(뚜껑 윗선 340과 단추 윗끝 360.5의 가운데)
P_PIN_OLD = (400, 310.5)               # 2B 원안: 이름표 윗변 위 10mm(cat2.PIN) = 표창 수장 자리
FLAP_X0 = (362, 562)                   # jacket_front 가슴 주머니 x0(화면 왼쪽·오른쪽)

assert P_PIN[1] - PIN_D / 2 > 340 + 1 and P_PIN[1] + PIN_D / 2 < 368 - 7.5 - 1, "2B 핀이 뚜껑 윗선·단추에 닿음"
assert P_PIN[1] - PIN_D / 2 - TAG[3] >= 4, "2B 핀이 이름표에 닿음"


def lapel_x(y):
    """착용자 오른쪽 라펠 바깥 선(TIP → BREAK)의 x(재킷 좌표)."""
    return TIP[0] + (BREAK[0] - TIP[0]) * (y - TIP[1]) / (BREAK[1] - TIP[1])


# ───────────────────────── 작은 부품 ─────────────────────────
def army_badge(k=1.0):
    """육군 휘장(개념도, (0,0) 가운데, 재킷 좌표): 세로로 긴 타원 금 테 + 은색 무궁화 고리 + 가운데 금색 별.
    실제 휘장은 금검 34·흑검 34, 큰 금별, 은색 무궁화·잎(공유마당 원문). 크기는 확인 못 함(그림 값 15×20)."""
    rx, ry = 7.5 * k, 10.0 * k
    g = [f'<ellipse cx="0" cy="0" rx="{rx:.2f}" ry="{ry:.2f}" fill="#22262A" stroke="url(#gGold)" stroke-width="{2.2 * k:.2f}"/>',
         f'<ellipse cx="0" cy="0" rx="{rx * .62:.2f}" ry="{ry * .62:.2f}" fill="none" stroke="{SIL}" stroke-width="{1.4 * k:.2f}" '
         f'stroke-dasharray="{1.6 * k:.2f} {0.9 * k:.2f}"/>',
         f'<path d="{star(0, 0, 3.4 * k, 1.4 * k)}" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width="{.3 * k:.2f}"/>']
    return "".join(g)


def flag_badge(cx, cy):
    """태극기 배지(가로 2.5cm·세로 1.7cm ≈ 19×13, 재킷 좌표): 흰 바탕 + 가운데 태극(빨강·파랑) + 네 귀 검은 괘(점으로 줄임)."""
    w, h = 19, 13
    g = [f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w}" height="{h}" rx=".8" fill="#F5F5F2" stroke="#8C938D" stroke-width=".6"/>',
         f'<circle cx="{cx}" cy="{cy}" r="3.1" fill="#1F4E9C"/>',
         f'<path d="M{cx - 3.1},{cy} A3.1,3.1 0 0 1 {cx + 3.1},{cy} Z" fill="#C8102E"/>']
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        g.append(f'<rect x="{cx + sx * 6.4 - 1.3:.1f}" y="{cy + sy * 3.7 - .9:.1f}" width="2.6" height="1.8" fill="#222"/>')
    return "".join(g)


def pin_2b():
    """2B 가슴 핀(지름 20mm = 15, (0,0) 가운데)."""
    return wreath_pillar_mark(PIN_D / WP_SPAN)


def flaps_like_men(base, uid, buttons=True, dim=0.0, dim_at=(400,)):
    """여군 W1 가슴 뚜껑(재킷 좌표): jacket_front의 남군 뚜껑과 같은 모양·높이(윗선 340, 옆선 368, 끝 384)·단추 자리((x0+38, 368) r 7.5).
    주머니 몸판은 그리지 않는다(뚜껑만 또는 속주머니 — 시제품으로 정함). dim = 단추 위 반투명 검정(작은 표지가 단추보다 먼저 보이게)."""
    over = mix(base, "#FFFFFF", 0.06)
    ln = mix(base, "#FFFFFF", 0.30)
    g = []
    for x0 in FLAP_X0:
        fl = [(x0 - 5, 340), (x0 + 81, 340), (x0 + 81, 368), (x0 + 38, 384), (x0 - 5, 368)]
        g.append(f'<path d="{path(fl)}" fill="{over}" stroke="{ln}" stroke-width="2.2" stroke-linejoin="round"/>')
        if buttons:
            g.append(f'<circle cx="{x0 + 38}" cy="368" r="7.5" fill="url(#{uid}Gold)" stroke="{GOLD_D}" stroke-width="1"/>')
            if dim and x0 + 38 in dim_at:
                g.append(f'<circle cx="{x0 + 38}" cy="368" r="8.1" fill="#000" opacity="{dim}"/>')
    return "".join(g)


def women_waist(base=DEEP, depth=11, y0=420, y1=None):
    """여군 상의 허리 맞춤(재킷 좌표 덧그림): jacket_front 몸판 옆선(UA → Q372,540 → 354,780)을 허리에서 안쪽으로
    최대 depth만큼(약 1.4cm) 들이고 엉덩이에서 다시 원래 선으로 돌아오게 그린다. 들인 부분은 흰 바탕으로 덮고 새 옆선을
    긋는다. 겨드랑이~가슴(y0 위)과 아랫단 끝은 원래 선 그대로(가슴 뚜껑·소매와 닿지 않음). 그림 값이며 실제 치수는 시제품."""
    y1 = y1 or HEM_Y - 12
    ln = mix(base, "#FFFFFF", 0.30)
    a, c, b = UA, (372, 540), (354, HEM_Y - 12)
    pts = []
    for i in range(241):
        t = i / 240
        x = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0]
        y = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]
        if y0 <= y <= y1:
            pts.append((x, y))
    inner = [(x + depth * math.sin(math.pi * (y - y0) / (y1 - y0)), y) for x, y in pts]
    wedge = [(x - 3.2, y) for x, y in pts] + inner[::-1]
    g = []
    for side in (-1, 1):
        wd = wedge if side < 0 else [(1000 - x, y) for x, y in wedge]
        il = inner if side < 0 else [(1000 - x, y) for x, y in inner]
        g.append(f'<path d="{path(wd)}" fill="{PAPER}"/>')
        g.append(f'<path d="{path(il, False)}" fill="none" stroke="{ln}" stroke-width="2.2" stroke-linecap="round"/>')
    return "".join(g)


def dim_men_button(x=400, dim=0.35):
    """남군 가슴 뚜껑 단추 위 반투명 검정(svc3e·cat3new와 같은 값): 금색 단추가 작은 2B 핀보다 먼저 보이지 않게."""
    return f'<circle cx="{x}" cy="368" r="8.1" fill="#000" opacity="{dim}"/>'


def band_3s(uid):
    """양 소매 3S 근속 수장(재킷 좌표, jacket_front(cuff='none')와 함께). 반환 (defs, svg)."""
    if HAVE_SVC3Y:
        return jacket_cuff_3s(uid, SVC_YEARS)
    return sleeve_3s(uid)


def cuff_pt(side=-1, f=0.22):
    """수장 띠 위 한 점(재킷 좌표). side=-1 화면 왼쪽 소매. f = 소매 바깥 선에서 안쪽 선 쪽 비율."""
    a, b, c, d = _sleeve_quad(0.112, 0.158)
    out = ((a[0] + d[0]) / 2, (a[1] + d[1]) / 2)
    inn = ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)
    x, y = out[0] + (inn[0] - out[0]) * f, out[1] + (inn[1] - out[1]) * f
    return (x, y) if side < 0 else (1000 - x, y)


# ───────────────────────── 글·설명선 ─────────────────────────
def num_badge(cx, cy, n, known=True, r=None, size=26):
    """번호 원(화면 좌표). known: 짙은 원 + 흰 숫자 / 못 찾음: 흰 원 + 회색 점선 테 + 짙은 숫자."""
    s = str(n)
    r = r or (17 if len(s) == 1 else 20)
    if known:
        return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{INK}"/>'
                + text(f"{cx:.1f}", f"{cy + size * .36:.1f}", s, size, 800, "#FFFFFF", "middle"))
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="#FFFFFF" stroke="{Q_GRAY}" stroke-width="2.6" stroke-dasharray="5 3.5"/>'
            + text(f"{cx:.1f}", f"{cy + size * .36:.1f}", s, size, 800, INK, "middle"))


def tw(s, size):
    """글 폭 어림(px): 한글 1.0em, 숫자·영문 0.6em, 공백 0.28em, 기호 0.35em."""
    w = 0.0
    for ch in s:
        o = ord(ch)
        if 0xAC00 <= o <= 0xD7A3:
            w += 1.0
        elif ch.isdigit() or ch.isascii() and ch.isalpha():
            w += 0.6
        elif ch == " ":
            w += 0.28
        else:
            w += 0.38
    return w * size


def item(x, y, parts, anchor="start", size=26, gap=8):
    """번호 원 + 이름이 이어진 한 줄(화면 좌표). parts = [(n, known), '글', (n, known), '글', ...].
    anchor 'start' = x에서 오른쪽으로, 'end' = x에서 끝나게. 반환 (svg, 왼쪽 x, 오른쪽 x)."""
    widths = []
    for p in parts:
        if isinstance(p, tuple):
            r = 17 if len(str(p[0])) == 1 else 20
            widths.append(2 * r)
        else:
            widths.append(tw(p, size))
    total = sum(widths) + gap * (len(parts) - 1)
    x0 = x if anchor == "start" else x - total
    g, cx = [], x0
    for p, wdt in zip(parts, widths):
        if isinstance(p, tuple):
            n, known = p
            g.append(num_badge(cx + wdt / 2, y - size * .36, n, known))
        else:
            known = not p.endswith("?")
            g.append(text(f"{cx:.1f}", f"{y:.1f}", p, size, 800 if known else 700, INK if known else MUTED))
        cx += wdt + gap
    return "".join(g), x0, x0 + total


def spot(x, y, known=True):
    """재킷 위 자리 표시(화면 좌표): 공개 문구 = 금 점(흰 테) / 못 찾음 = 흰 점선 고리."""
    if known:
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.2" fill="{GOLD_D}" stroke="#FFFFFF" stroke-width="2.2"/>'
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7.5" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-dasharray="3.2 2.4"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="#FFFFFF"/>')


def leader(pts, halo=True):
    """꺾인 설명선(화면 좌표 점 목록). 어두운 원단 위에서도 보이게 흰 테."""
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    g = ""
    if halo:
        g += f'<path d="{d}" stroke="#FFFFFF" stroke-width="5.5" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
    return g + f'<path d="{d}" stroke="{MUTED}" stroke-width="2.2" fill="none" stroke-linejoin="round"/>'


def qmark(cx, cy, r=17, size=26):
    """'?' 표지(화면 좌표): 회색 원 + 짙은 물음표(1E 그림과 같음)."""
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{Q_GRAY}" stroke="#FFFFFF" stroke-width="2"/>'
            + text(f"{cx:.1f}", f"{cy + size * .36:.1f}", "?", size, 800, INK, "middle"))


# ───────────────────────── 5A 지금 자리 지도 ─────────────────────────
# 위: 남군 가슴 확대(표지가 모인 곳). 아래: 남군·여군 전체 앞면(작게, 소매 수장과 여군 가슴 주머니 없음을 보임) + 글 상자.
WIN = (226, 86, 774, 700)              # 전체 앞면 창(재킷 좌표): 목 뒤 칼라 ~ 소매 끝(668) 아래. 몸판 아랫단은 자른다
ZWIN = (338, 290, 662, 440)            # 가슴 확대 창(재킷 좌표): 표창 수장 자리 위 ~ 주머니 가운데 아래
ZS, ZX, ZY = 1.85, 300, 64             # 확대 배율·화면 왼쪽 위 → 599×277
SS = 0.48                              # 아래 작은 앞면 배율 → 263×295
MX, MY = 150, 432                      # 남군 작은 앞면 왼쪽 위
WX, WY = 478, 432                      # 여군 작은 앞면 왼쪽 위


def men_marks():
    """남군 지금 가슴 표지(재킷 좌표 덧그림): 이름표·약장·태극기·육군 휘장."""
    return (name_tag(TAG[0], TAG[2], TAG[1], TAG[3]) + ribbons(RIB[0], RIB[2], RIB[1], RIB[3])
            + flag_badge(*P_FLAG) + f'<g transform="translate({P_ARMY[0]},{P_ARMY[1]})">{army_badge()}</g>')


def zoom_frame(x, y, w, h, uid, body, fill=DEEP):
    """확대 창: 둥근 모서리로 자르고 회색 테. fill = 창 바탕(소매와 몸판 사이 틈에 보이는 색, 재킷 바탕색과 같게)."""
    cid = f"{uid}Z"
    return (f'<clipPath id="{cid}"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="16"/></clipPath>',
            f'<g clip-path="url(#{cid})"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>{body}</g>'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="16" fill="none" stroke="{LINE}" stroke-width="2"/>')


def fig_5A_place_now():
    defs = gold_grad()
    g = []
    # ── 위: 남군 가슴 확대 ──
    zd, zb, Z = jacket_view("z5a", ZWIN, ZS, (ZX, ZY), overlay=men_marks(), base=DEEP, cuff="mugung", strap="plain")
    zw, zh = (ZWIN[2] - ZWIN[0]) * ZS, (ZWIN[3] - ZWIN[1]) * ZS
    fd, fb = zoom_frame(ZX, ZY, zw, zh, "z5a", zb)
    defs += zd + fd
    g.append(fb)
    g.append(text(ZX + zw / 2, 44, "남군 지금 · 가슴", 30, 800, INK, "middle"))

    # 착용자 오른쪽(화면 왼쪽 글, 오른쪽 맞춤): 1 표창 수장 · 이름표 · 11 육군 휘장 / 12 30년 휘장
    LX = ZX - 16
    left = [(P_AWARD, 100, [(1, True), "대통령표창 수장"], True),
            ((TAG[0] + 4, (TAG[1] + TAG[3]) / 2), 160, ["이름표"], None),
            ((P_ARMY[0] - 13, P_ARMY[1]), 270, [(11, True), "육군 휘장"], True)]
    for (px, py), ly, parts, known in left:
        sx, sy = Z(px, py)
        s, x0, x1 = item(LX, ly, parts, "end")
        if ly == 270:                                   # 11·12는 같은 자리: 두 줄을 묶는 괄호에서 설명선
            bx = LX + 9
            g.append(f'<path d="M{LX + 2},{ly - 22} L{bx},{ly - 22} L{bx},{ly + 40} L{LX + 2},{ly + 40}" fill="none" '
                     f'stroke="{MUTED}" stroke-width="2.4" stroke-linejoin="round"/>')
            g.append(leader([(sx, sy), (bx, ly + 9)]))
        else:
            g.append(leader([(sx, sy), (LX + 10, ly - 9)]))
        if known is not None:
            g.append(spot(sx, sy, known))
        g.append(s)
    s, _, _ = item(LX, 312, [(12, True), "30년 휘장"], "end")
    g.append(s)
    # 착용자 왼쪽(화면 오른쪽 글, 왼쪽 맞춤): 2·10 · 3 · 4 · 5 · 6
    RX = ZX + zw + 16
    right = [(P_QUAL, 92, [(2, False), (10, False), "자격·최정예 ?"], False),
             ((RIB[2] + 5, (RIB[1] + RIB[3]) / 2), 142, [(3, True), "약장"], True),
             ((P_FLAG[0] + 13.5, P_FLAG[1]), 192, [(4, True), "태극기"], True),
             (P_UNIT, 242, [(5, False), "부대 표지 ?"], False),
             (P_CMD, 292, [(6, False), "지휘관 휘장 ?"], False)]
    for (px, py), ly, parts, known in right:
        sx, sy = Z(px, py)
        s, x0, x1 = item(RX, ly, parts, "start")
        g.append(leader([(sx, sy), (RX - 10, ly - 9)]))
        g.append(spot(sx, sy, known))
        g.append(s)

    # ── 아래: 작은 전체 앞면 둘 ──
    md, mb, J = jacket_view("m5a", WIN, SS, (MX, MY), overlay=men_marks(), base=DEEP, cuff="mugung", strap="plain")
    wd, wb, K = jacket_view("w5a", WIN, SS, (WX, WY), overlay=women_waist() + women_ribbon_tie() + name_tag(TAG[0], TAG[2], TAG[1], TAG[3]),
                            base=DEEP, cuff="mugung", strap="plain", chest="none", lower="slant", seams=True)
    defs += md + wd
    g += [mb, wb]
    # 확대한 곳 표시(남군 작은 앞면 위 금 점선 네모)
    (ax, ay), (bx, by) = J(ZWIN[0], ZWIN[1]), J(ZWIN[2], ZWIN[3])
    g.append(f'<rect x="{ax:.1f}" y="{ay:.1f}" width="{bx - ax:.1f}" height="{by - ay:.1f}" fill="none" stroke="{GOLD_P}" '
             f'stroke-width="2.6" stroke-dasharray="7 5"/>')
    g.append(text(J(500, 0)[0], MY - 14, "남군 지금", 28, 800, INK, "middle"))
    g.append(text(K(500, 0)[0], WY - 14, "여군 지금", 28, 800, INK, "middle"))
    # 수장(양 소매): 남군 작은 앞면 화면 왼쪽 소매 띠 → 왼쪽 글
    cx, cy = J(*cuff_pt(-1, .25))
    g.append(leader([(cx, cy), (MX - 8, cy)]))
    g.append(spot(cx, cy, True))
    g.append(text(MX - 16, cy - 10, "수장", 26, 800, INK, "end"))
    g.append(text(MX - 16, cy + 26, "(양 소매)", 26, 700, MUTED, "end"))
    # 여군: 가슴 '?' (가슴 주머니 없음 → 주머니 기준 문구를 못 씀)
    for qx, qy in ((400, 398), (600, 360)):
        g.append(qmark(*K(qx, qy)))

    # ── 오른쪽 아래 글 상자 ──
    bx0, by0, bw, bh = 770, 404, 415, 330
    g.append(f'<rect x="{bx0}" y="{by0}" width="{bw}" height="{bh}" rx="16" fill="{BAND_BG}"/>')
    tx = bx0 + 24
    s, _, _ = item(tx, by0 + 52, [(7, False), (8, False), (9, False), "자리 모름"], "start")
    g.append(s)
    g.append(text(tx, by0 + 92, "참모·주임원사·훈련부사관", 26, 700, MUTED))
    g.append(f'<circle cx="{tx + 10}" cy="{by0 + 150}" r="7" fill="{GOLD_D}"/>')
    g.append(text(tx + 30, by0 + 159, "공개 자리 문구 있음", 26, 700, INK))
    g.append(f'<circle cx="{tx + 10}" cy="{by0 + 196}" r="8.5" fill="#FFFFFF" stroke="{Q_GRAY}" stroke-width="2.6" stroke-dasharray="4 3"/>')
    g.append(text(tx + 30, by0 + 205, "못 찾음(위키 서술뿐)", 26, 700, MUTED))
    g.append(text(tx, by0 + 262, "여군: 이름표만 같은 높이", 26, 800, INK))
    g.append(text(tx, by0 + 300, "(법령 그림), 나머지 ?", 26, 700, MUTED))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 5B 제안 자리 ─────────────────────────
KEEP_C = "#8C938D"                     # '그대로' 점·상자 색(회색)


def badge_at(xy, inner):
    return f'<g transform="translate({xy[0]},{xy[1]})">{inner}</g>'


def marks_new(flag=True):
    """제안 가슴(재킷 좌표 덧그림, 남녀 공통): 이름표·약장·(태극기)·육군 휘장(그대로) + 2B 핀(오른쪽 뚜껑 가운데, 새로)."""
    return (name_tag(TAG[0], TAG[2], TAG[1], TAG[3]) + ribbons(RIB[0], RIB[2], RIB[1], RIB[3])
            + (flag_badge(*P_FLAG) if flag else "") + badge_at(P_ARMY, army_badge()) + badge_at(P_PIN, pin_2b()))


def men_new(uid, flag=True):
    """남군 제안 덧그림: 오른쪽 뚜껑 단추 흐리게 + 공통 표지."""
    return dim_men_button(400) + marks_new(flag)


def women_w1(uid, flag=True, base=DEEP, marks=True):
    """여군 W1 덧그림: 허리 맞춤 옆선 + 남군과 같은 가슴 뚜껑(단추 포함, 표지가 있으면 오른쪽 단추 흐리게) + 공통 표지.
    base = 재킷 바탕색(1A는 흑색). marks=False면 표지 없이 재단·뚜껑만(3S_sleeve_view)."""
    if not marks:
        return women_waist(base) + flaps_like_men(base, uid)
    return women_waist(base) + flaps_like_men(base, uid, dim=0.35) + marks_new(flag)


def tag(x, y, s, fill, fg="#FFFFFF", size=26, dashed=False, w=None):
    """작은 꼬리표(화면 좌표, y = 글 기준선, x = 왼쪽 끝). w = 꼬리표 폭(없으면 글 폭 + 24). 반환 (svg, 오른쪽 끝 x)."""
    w = w or tw(s, size) + 24
    cy = y - size * .36
    st = (f'fill="#FFFFFF" stroke="{fill}" stroke-width="2.4" stroke-dasharray="6 4"' if dashed else f'fill="{fill}"')
    return (f'<rect x="{x:.1f}" y="{cy - 19:.1f}" width="{w:.1f}" height="38" rx="10" {st}/>'
            + text(f"{x + w / 2:.1f}", f"{y:.1f}", s, size, 800, fg, "middle")), x + w


def arrow_curve(p0, c, p1, col="#FFFFFF"):
    """굽은 화살표(화면 좌표): p0 → p1, 조절점 c. 어두운 테 + 흰 선 + 끝 삼각형."""
    d = f"M{p0[0]:.1f},{p0[1]:.1f} Q{c[0]:.1f},{c[1]:.1f} {p1[0]:.1f},{p1[1]:.1f}"
    ux, uy = p1[0] - c[0], p1[1] - c[1]
    L = math.hypot(ux, uy)
    ux, uy = ux / L, uy / L
    hl, hw = 13, 7.5
    bx, by = p1[0] - ux * hl, p1[1] - uy * hl
    tri = [(p1[0], p1[1]), (bx - uy * hw, by + ux * hw), (bx + uy * hw, by - ux * hw)]
    td = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in tri) + " Z"
    return (f'<path d="{d}" stroke="#0B0E0C" stroke-opacity=".55" stroke-width="7" fill="none" stroke-linecap="round"/>'
            f'<path d="{td}" fill="#0B0E0C" fill-opacity=".55" stroke="#0B0E0C" stroke-opacity=".55" stroke-width="3" '
            f'stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="{col}" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
            f'<path d="{td}" fill="{col}"/>')


def keep_dot(x, y):
    """'그대로' 자리 점(화면 좌표): 회색 점 + 흰 테."""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.2" fill="{KEEP_C}" stroke="#FFFFFF" stroke-width="2.2"/>'


def fig_5B_place_new():
    defs = defs_3y()
    g = []
    # ── 위: 남군 가슴 확대(제안, 1A) ──
    kz, oz = nco_1a("z5b")
    zd, zb, Z = jacket_view("z5b", ZWIN, ZS, (ZX, ZY), overlay=men_new("z5b") + oz, **kz)
    zw, zh = (ZWIN[2] - ZWIN[0]) * ZS, (ZWIN[3] - ZWIN[1]) * ZS
    fd, fb = zoom_frame(ZX, ZY, zw, zh, "z5b", zb, BLACK)
    defs += zd + fd
    g.append(fb)
    g.append(text(ZX + zw / 2, 44, "남군 제안 · 가슴", 30, 800, INK, "middle"))
    # 2B 원안 자리(이름표 위 = 표창 수장 자리): 점선 고리 + 표창 수장 회색 점 → 굽은 화살표 → 새 자리(오른쪽 뚜껑 가운데)
    r = PIN_D / 2 * ZS
    ox, oy = Z(*P_PIN_OLD)
    px, py = Z(*P_PIN)
    ax, ay = Z(*P_AWARD)
    g.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{r:.1f}" fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-dasharray="5 4"/>')
    k0, k1 = math.radians(200), math.radians(160)
    p0 = (ox + r * math.cos(k0), oy - r * math.sin(k0))
    p1 = (px + (r + 3) * math.cos(k1), py - (r + 3) * math.sin(k1))
    g.append(arrow_curve(p0, (ZX + 22, (oy + py) / 2), p1, GOLD_P))   # 범례 '옮김'(금색)과 같은 색 계열(4라운드 제미나이 검토)
    # 왼쪽 글(착용자 오른쪽 가슴)
    LX = ZX - 16
    g.append(leader([(ax, ay), (LX + 10, 96 - 9)]))
    g.append(keep_dot(ax, ay))
    g.append(text(LX, 96, "표창 수장 그대로", 26, 800, MUTED, "end"))   # '그대로' 셋은 회색 제목(바뀌는 둘만 색 글자)
    g.append(text(LX, 128, "(2B 원안 자리)", 26, 700, MUTED, "end"))
    g.append(leader([(px - r * .77, py + r * .64), (LX + 10, 204 - 9)]))
    g.append(text(LX, 204, "2B 핀 새 자리", 26, 800, GOLD_D, "end"))   # 범례 '옮김'과 같은 색(3라운드 검토: 지난 판은 '새로' 색)
    g.append(text(LX, 236, "오른쪽 뚜껑 가운데", 26, 700, MUTED, "end"))
    bxl, byl = Z(P_ARMY[0] - 11, P_ARMY[1])
    g.append(leader([(bxl, byl), (LX + 10, 296 - 9)]))
    g.append(text(LX, 296, "육군 휘장 그대로", 26, 800, MUTED, "end"))
    g.append(text(LX, 328, "30년 휘장 규칙도 같음", 26, 700, MUTED, "end"))
    # 오른쪽 글(착용자 왼쪽 가슴): 왼쪽 글 셋의 가운데 줄('2B 핀 새 자리')과 같은 높이에 두어 좌우 무게를 맞춘다.
    # 설명선은 약장과 태극기를 함께 묶는 세로 묶음선(약장 위끝 ~ 태극기 아래끝, 태극기 오른쪽 끝에서 4.5 바깥)의 가운데에서 낸다
    # (4라운드 제미나이 검토: 태극기만 가리키면 약장은 빠진 것처럼 보임)
    RX = ZX + zw + 16
    xb = P_FLAG[0] + 9.5 + 4.5
    (b0x, b0y), (b1x, b1y) = Z(xb, RIB[1]), Z(xb, P_FLAG[1] + 6.5)
    tk = 4 * ZS
    g.append(leader([(b0x - tk, b0y), (b0x, b0y), (b1x, b1y), (b1x - tk, b1y)]))
    g.append(leader([(b0x, (b0y + b1y) / 2), (RX - 10, 204 - 9)]))
    g.append(text(RX, 204, "왼쪽 가슴 그대로", 26, 800, MUTED))
    g.append(text(RX, 236, "약장·태극기 등", 26, 700, MUTED))

    # ── 아래: 작은 전체 앞면 둘(남군·여군 W1) ──
    sdm, sgm = band_3s("m5b")
    sdw, sgw = band_3s("w5b")
    km, om = nco_1a("m5b")
    kw, ow = nco_1a("w5b")
    md, mb, J = jacket_view("m5b", WIN, SS, (MX, MY), overlay=men_new("m5b") + sgm + om, **km)
    wd, wb, K = jacket_view("w5b", WIN, SS, (WX, WY), overlay=women_w1("w5b", base=BLACK) + sgw + ow,
                            chest="none", lower="slant", seams=True, **kw)
    defs += md + wd + sdm + sdw
    g += [mb, wb]
    (qx, qy), (rx2, ry2) = J(ZWIN[0], ZWIN[1]), J(ZWIN[2], ZWIN[3])
    g.append(f'<rect x="{qx:.1f}" y="{qy:.1f}" width="{rx2 - qx:.1f}" height="{ry2 - qy:.1f}" fill="none" stroke="{GOLD_P}" '
             f'stroke-width="2.6" stroke-dasharray="7 5"/>')
    g.append(text(J(500, 0)[0], MY - 14, "남군 제안", 28, 800, INK, "middle"))
    g.append(text(K(500, 0)[0], WY - 14, "여군 제안(W1)", 28, 800, INK, "middle"))
    # 근속 수장 확대 원(소매 띠 모양이 작은 앞면에서 안 보여서): 화면 왼쪽 소매(착용자 오른쪽) 띠 가운데를 2.6배로
    icx, icy, ir, isc = 74, 596, 60, 2.6
    bcx, bcy = cuff_pt(-1, .5)
    hw = ir / isc
    sdi, sgi = band_3s("i5b")
    idf, ibd, _ = jacket_view("i5b", (bcx - hw, bcy - hw, bcx + hw, bcy + hw), isc, (icx - ir, icy - ir),
                              overlay=sgi, base=BLACK, cuff="none", strap="plain")
    defs += idf + sdi + f'<clipPath id="i5bC"><circle cx="{icx}" cy="{icy}" r="{ir}"/></clipPath>'
    cx, cy = J(*cuff_pt(-1, .12))
    ex_, ey_ = icx + ir * .62, icy + ir * .78
    g.append(leader([(cx, cy), (ex_, ey_)]))
    g.append(f'<g clip-path="url(#i5bC)"><rect x="{icx - ir}" y="{icy - ir}" width="{2 * ir}" height="{2 * ir}" fill="#FFFFFF"/>{ibd}</g>')
    g.append(f'<circle cx="{icx}" cy="{icy}" r="{ir}" fill="none" stroke="{GOLD_P}" stroke-width="2.6"/>')
    g.append(text(icx, icy - ir - 44, "근속 수장", 26, 800, NEW_C, "middle"))
    g.append(text(icx, icy - ir - 12, "(양 소매)", 26, 700, MUTED, "middle"))

    # ── 오른쪽 아래 글 상자 ──
    bx0, by0, bw, bh = 770, 404, 415, 330
    g.append(f'<rect x="{bx0}" y="{by0}" width="{bw}" height="{bh}" rx="16" fill="{BAND_BG}"/>')
    tx = bx0 + 22
    rows = [("새로", NEW_C, "근속 수장(양 소매)"),
            ("옮김", GOLD_D, "2B 핀 → 오른쪽 뚜껑"),
            ("그대로", KEEP_C, "육군 휘장·나머지")]
    cw = max(tw(lab, 26) for lab, _, _ in rows) + 24                # 꼬리표 셋은 같은 폭(가장 넓은 '그대로'), 설명 글은 한 줄로
    for k, (lab, fill, body) in enumerate(rows):
        y = by0 + 66 + k * 72
        t, xe = tag(tx, y, lab, fill, w=cw)
        g.append(t)
        g.append(text(xe + 12, y, body, 26, 800, INK))
    g.append(f'<path d="M{tx},{by0 + 252} L{bx0 + bw - 22},{by0 + 252}" stroke="#DCDCD6" stroke-width="1.6"/>')   # 범례 / 적용 안내 구분
    g.append(text(tx, by0 + bh - 36, "여군 W1도 같은 자리", 26, 800, INK))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 1E 미군식 여군 정복(W1) ─────────────────────────
SJ = 0.62                              # 재킷 배율
WIN_E = (226, 86, 774, 800)            # 재킷 좌표 창: 목 뒤 칼라 ~ 아랫단(792) 아래
EY = 78                                # 창 위 끝 화면 y
EMX, EWX = 185, 675                    # 남군·여군 창 왼쪽 화면 x


def fig_1E_women_us():
    defs = defs_3y()
    g = []
    sdm, sgm = band_3s("m1e")
    sdw, sgw = band_3s("w1e")
    km, om = nco_1a("m1e")
    kw, ow = nco_1a("w1e")
    md, mb, J = jacket_view("m1e", WIN_E, SJ, (EMX, EY), overlay=men_new("m1e") + sgm + om, **km)
    wd, wb, K = jacket_view("w1e", WIN_E, SJ, (EWX, EY), overlay=women_w1("w1e", base=BLACK) + sgw + ow,
                            chest="none", lower="slant", seams=True, **kw)
    defs += md + wd + sdm + sdw
    g += [mb, wb]
    g.append(text(J(500, 0)[0], 52, "남군", 30, 800, INK, "middle"))
    g.append(text(K(500, 0)[0], 52, "여군(W1안)", 30, 800, INK, "middle"))

    # 같은 높이 기준선: 가슴 뚜껑 윗선(재킷 y 340)을 두 상의에 걸쳐
    ys = J(0, 340)[1]
    xa, xb = J(330, 0)[0], K(670, 0)[0]
    g.append(f'<path d="M{xa:.1f},{ys:.1f} L{xb:.1f},{ys:.1f}" stroke="{GOLD_D}" stroke-width="2.6" fill="none" '
             f'stroke-dasharray="10 6"/>')
    gx = (J(774, 0)[0] + K(226, 0)[0]) / 2
    g.append(text(gx, ys - 14, "뚜껑 윗선", 26, 800, INK, "middle"))
    g.append(text(gx, ys + 36, "같은 기준선", 26, 700, MUTED, "middle"))
    # 약장·이름표: 가운데 위 글에서 남군 약장(가까운 쪽)과 여군 이름표(가까운 쪽)로 설명선 둘 = 같은 문장, 같은 자리.
    # 글 순서를 선 방향(왼쪽 선 = 약장, 오른쪽 선 = 이름표)에 맞춘다(4라운드 검토·제미나이: '이름표·약장'은 순서가 엇갈려 읽힘)
    my_ = (TAG[1] + TAG[3]) / 2
    g.append(leader([(gx - 44, 170), J(RIB[2] + 5, my_)]))
    g.append(leader([(gx + 44, 170), K(TAG[0] - 5, my_)]))
    g.append(text(gx, 124, "약장·이름표", 26, 800, INK, "middle"))
    g.append(text(gx, 156, "뚜껑 위 3mm", 26, 700, MUTED, "middle"))

    # 왼쪽 글: 남녀 같은 자리(남군 상의를 가리킴)
    LX = EMX - 13
    rows_l = [((P_PIN[0] - 13, P_PIN[1] + 3), 236, "2B 핀", "뚜껑 가운데", NEW_C),
              ((P_ARMY[0] - 12, P_ARMY[1]), 336, "육군 휘장", "뚜껑 아래", INK),
              (cuff_pt(-1, .12), 446, "근속 수장", "소매 끝 7cm", NEW_C)]
    for (px, py), ly, a, b, col in rows_l:
        sx, sy = J(px, py)
        g.append(leader([(sx, sy), (LX + 8, ly - 9)]))
        g.append(text(LX, ly, a, 26, 800, col, "end"))
        g.append(text(LX, ly + 32, b, 26, 700, MUTED, "end"))
    # 오른쪽 글: 여군에서 바뀌거나 다른 것(여군 상의를 가리킴)
    RX = K(774, 0)[0] + 13
    rows_r = [((641, 362), 160, "가슴 뚜껑", "남군과 같게", NEW_C),
              ((615, 500), 300, "솔기·허리", "여성 맞춤", INK),
              ((585, 630), 440, "아래 주머니", "비스듬히", INK)]
    for (px, py), ly, a, b, col in rows_r:
        sx, sy = K(px, py)
        g.append(leader([(sx, sy), (RX - 8, ly - 9)]))
        g.append(text(RX, ly, a, 26, 800, col))
        g.append(text(RX, ly + 32, b, 26, 700, MUTED))

    # 아래 띠: 같은 것 / 다른 것
    by0 = 548
    g.append(f'<rect x="16" y="{by0}" width="{W - 32}" height="{H - by0 - 14}" rx="16" fill="{BAND_BG}"/>')
    t, xe = tag(44, by0 + 54, "같은 것", INK)
    g.append(t)
    g.append(text(xe + 14, by0 + 54, "가슴 뚜껑 · 표지 자리 · 근속 수장 · 넥타이", 26, 800, INK))
    t, xe = tag(44, by0 + 112, "다른 것", GOLD_D)
    g.append(t)
    g.append(text(xe + 14, by0 + 112, "재단(가슴·허리) · 아래 주머니 · 하의(바지·치마)", 26, 800, INK))
    g.append(text(44, by0 + 166, "미군 새 정복(AGSU)처럼 여군 상의에도 가슴 뚜껑을 두고 남군 문장대로 단다(체형 조정 허용)", 26, 700, MUTED))
    return svg(W, H, "".join(g), defs, bg=PAPER)


FIGS = {
    "5A_place_now": fig_5A_place_now,
    "5B_place_new": fig_5B_place_new,
    "1E_women_us": fig_1E_women_us,
}


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    for key in sys.argv[1:] or list(FIGS):
        pth = os.path.join(OUTDIR, key + ".svg")
        tmp = pth + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(FIGS[key]())
        os.replace(tmp, pth)
        print("saved", os.path.relpath(os.path.normpath(pth), os.path.normpath(REPO)))
