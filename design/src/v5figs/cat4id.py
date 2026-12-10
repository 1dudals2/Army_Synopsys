import os, sys, math  # noqa: E401
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_options_v5 import *  # noqa: E402,F401,F403
from cat3new import jacket_view  # noqa: E402  (읽기만: 창 자르기 + 목 뒤 칼라 띠 색 + 재킷 좌표 덧그림)
from base1 import nco_1a  # noqa: E402  (읽기만: 결정한 부사관 정복 1A 모습)
from place5 import men_new, P_PIN, P_ARMY  # noqa: E402  (읽기만: 가슴 표지 = 이름표·약장·태극기·육군 휘장·2B 핀)
from svc3y import (jacket_cuff_3s, defs_3y, ornament, band_3s, sleeve_close, old_stripes,  # noqa: E402  (읽기만)
                   SL_H, RING)
from cat2 import wreath_pillar_mark, WP_SPAN, PIN_D  # noqa: E402  (읽기만: 2B 마크 = 잎 관 + 다듬은 팔각 기둥)

"""④ 역사와 전통 정체성·상징성(4라운드 다시 짬) — 토론용 옵션 보고서의 벡터 도식 셋.

  python3 design/src/v5figs/cat4id.py [key ...]   → design/v5/<key>.svg

캔버스 1200×750, 흰 바탕, 그림 안 제목 없음, 글자 26px 이상. 화면 왼쪽 = 착용자 오른쪽.
4M_identity_map    정복 한 벌에 담은 부사관 정체성: 결정한 부사관 정복 1A 앞면(흑색 + 암록 위 칼라·견장대 + 금 계급장
                   + 와인색 넥타이, 가슴 = 이름표·약장·태극기·육군 휘장 + 2B 핀(오른쪽 뚜껑 가운데), 양 소매 = 3S 근속 수장
                   15년 정근장)에 '부분 · 뜻' 설명. 작은 2B 핀은 확대 원으로, 정근장 색 4단계는 작은 견본 넷으로 보인다.
4H_history         소매에 되살린 부사관의 역사: 1897 하사 홍색 줄(계급) → 1962~2017 정근표식·정근장(1983년부터 3년에 한 줄)
                   → 2017 육군 정근장 삭제(소매가 위관과 같음) → 제안(정근장 되살림, 3S). 옛 두 소매는 모양을 몰라 점선 테 +
                   '모양은 짐작'. 연표 문구는 조사 노트 29의 그림에 써도 되는 사실(○)만 쓴다.
4S_pillar_meaning  팔각 기둥의 뜻: 2B 마크(잎 관 + 다듬은 팔각 기둥, 금 하나)를 크게, 부분마다 뜻(제안 의미) + 아래 띠에
                   부대관리훈령 제16조의 네 책무.
뜻은 모두 '제안 의미'다. 공식인 것은 암록 = 육군 상징색(육군 누리집)과 '중추'라는 낱말(부대관리훈령 제16조)뿐이다.
부품은 모두 읽기만 한다(base1·place5·svc3y·cat2·cat3new·gen_options_v5). 새 계급장 닮은 모양은 그리지 않는다.
"""

W, H = 1200, 750
BLACK, DEEP, AMROK = "#15171A", "#1E2823", "#2A5034"
GOLD_P = "#C9A13E"
MEAN = AMROK                                # '뜻' 글자색(암록)
OLD_BG = "#26292E"                          # 1897 소매(색 모름, 짐작) — 1A 흑색과 구별되는 어두운 회색
BAND_BG = "#F4F6F3"
DASH = "#9AA09B"
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "v5")
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")


# ───────────────────────── 도우미 ─────────────────────────
def stack(x, y, a, b, anchor="start", size=28, gap=36):
    """설명 두 줄: 위 = 부분(검정), 아래 = 뜻(암록). y = 윗줄 기준선."""
    return text(x, y, a, size, 800, INK, anchor) + text(x, y + gap, b, size, 800, MEAN, anchor)


def lead(pts, dot=True, r=5.5, dark=False):
    """설명선(화면 좌표 점들, 첫 점 = 가리키는 곳). 흰 테 + 검정 선 + 금 점. dark=True면 어두운 판 안에 쓰는 밝은 선."""
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    if dark:
        g = f'<path d="{d}" stroke="#E6E8E5" stroke-width="2.2" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
    else:
        g = (f'<path d="{d}" stroke="#FFFFFF" stroke-width="6" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
             f'<path d="{d}" stroke="{INK}" stroke-width="2.2" fill="none" stroke-linejoin="round"/>')
    if dot:
        x0, y0 = pts[0]
        g += f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="{r}" fill="{GOLD_L}" stroke="{INK}" stroke-width="2"/>'
    return g


def dot(x, y, r=5.5):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{GOLD_L}" stroke="{INK}" stroke-width="2"/>'


# ───────────────────────── 4M 정체성 지도 ─────────────────────────
S_M = 0.90
WIN_M = (226, 86, 774, 800)                 # 목 뒤 칼라 ~ 아랫단(792) 아래
TOP_M = 34
AT_M = (600 - (500 - WIN_M[0]) * S_M, TOP_M)
LX, RX = 318, 882                           # 왼쪽 글 오른쪽 끝, 오른쪽 글 왼쪽 끝


def pin_lens(cx, cy, R, uid, k=8.0, c0=(400, 351)):
    """2B 핀 확대 원(화면 (cx, cy), 반지름 R): 흑색 옷감 + 가슴 뚜껑 윗선 + 2B 핀(재킷 좌표 c0 둘레를 k배).
    뚜껑 단추는 원 아래 끝에 조금만 걸려 빼고 그린다(핀만 크게 보이는 부분 그림)."""
    def P(x, y):
        return cx + (x - c0[0]) * k, cy + (y - c0[1]) * k
    clip = f'<clipPath id="{uid}"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>'
    over = mix(BLACK, "#FFFFFF", .06)
    ln = mix(BLACK, "#FFFFFF", .30)
    _, fy0 = P(0, 340)
    px, py = P(*P_PIN)
    g = [f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{BLACK}"/>', f'<g clip-path="url(#{uid})">',
         f'<rect x="{cx - R - 2}" y="{fy0:.1f}" width="{2 * R + 4}" height="{cy + R - fy0 + 2:.1f}" fill="{over}"/>',
         f'<path d="M{cx - R - 2},{fy0:.1f} L{cx + R + 2},{fy0:.1f}" stroke="{ln}" stroke-width="3"/>',
         f'<g transform="translate({px:.1f},{py:.1f})">{wreath_pillar_mark(PIN_D / WP_SPAN * k)}</g>',
         '</g>',
         f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{LINE}" stroke-width="3"/>']
    return clip, "".join(g)


def fig_4M_identity_map():
    defs = defs_3y()
    g = []
    kw, over = nco_1a("m4")
    sd, sg = jacket_cuff_3s("m4", 15)
    d, body, J = jacket_view("m4", WIN_M, S_M, AT_M, overlay=men_new("m4") + sg + over, **kw)
    defs += d + sd
    g.append(body)

    # 왼쪽 위: 암록 칼라·견장대(육군 상징색) → 화면 왼쪽 견장대 바깥쪽 빈 암록 면(계급장보다 어깨 끝 쪽 —
    # 계급장 위에 점이 앉으면 오른쪽 '금색 계급장'과 같은 것을 가리키는 것처럼 보임: 검토)
    sx, sy = J(341, 169)
    g.append(lead([(sx, sy), (LX + 12, 92 - 10)]))
    g.append(stack(LX, 80, "암록 칼라·견장대", "육군 상징색", "end"))

    # 왼쪽 가운데: 2B 핀 확대 원 + 두 줄
    lcx, lcy, lr = 172, 300, 96
    px, py = J(*P_PIN)
    rr = PIN_D / 2 * S_M + 3.5                # 핀 둘레 흰 원(이름표에 닿지 않게)
    ang = math.atan2(lcy - py, lcx - px)
    g.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rr:.1f}" fill="none" stroke="#FFFFFF" stroke-width="2.4"/>')
    e0 = (px + rr * math.cos(ang), py + rr * math.sin(ang))
    e1 = (lcx - lr * math.cos(ang), lcy - lr * math.sin(ang))
    g.append(lead([e0, e1], dot=False))
    c, b = pin_lens(lcx, lcy, lr, "m4L")
    defs += c
    g.append(b)
    g.append(stack(lcx, lcy + lr + 46, "팔각 기둥", "군의 중추", "middle"))
    g.append(stack(lcx, lcy + lr + 142, "무궁화 잎 관", "쌓인 시간", "middle"))   # 두 묶음 사이를 줄 사이보다 넓게

    # 오른쪽 위: 금색 계급장·테(명예) → 화면 오른쪽 견장대 계급장 바로 옆 윗금 테(점이 계급장을 덮지 않게: 검토)
    gx, gy = J(657.7, 152.8)
    g.append(lead([(gx, gy), (RX - 12, 92 - 10)]))
    g.append(stack(RX, 80, "금색 계급장·테", "명예"))

    # 오른쪽: 정근장(쌓인 경험) → 화면 오른쪽 소매 정근장
    mx, my = J(719.25, 602.38)
    ty = 318
    g.append(lead([(mx + 12, my - 6), (RX - 12, ty - 10)]))
    g.append(stack(RX, ty - 8, "정근장", "쌓인 경험"))
    # 색 4단계 견본(3·12·21·30년) + 두 줄
    D = 58
    xs = [RX + 30 + i * 74 for i in range(4)]
    yc = 420
    g.append(f'<rect x="{RX - 6}" y="{yc - 46}" width="{xs[-1] - RX + 42:.0f}" height="92" rx="14" fill="{BLACK}"/>')
    for x, yr in zip(xs, (3, 12, 21, 30)):
        g.append(f'<g transform="translate({x},{yc})">{ornament(yr, D)}</g>')
        g.append(text(x, yc + 84, f"{yr}년", 26, 700, MUTED, "middle"))
    g.append(stack(RX, 560, "색 4단계", "깊어지는 전문성"))

    # 왼쪽 아래: 흑색 바탕(장교와 구별) → 몸판
    bx, by = J(440, 770)                     # 몸판 아래(소매 끝보다 아래라 설명선이 소매를 지나지 않음)
    g.append(lead([(bx, by), (LX + 12, by)]))
    g.append(stack(LX, by - 8, "흑색 바탕", "장교와 구별", "end"))

    g.append(text(600, 728, "뜻은 제안 의미 · 암록은 육군 공식 상징색 · ‘중추’는 부대관리훈령 낱말", 26, 700, MUTED, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 4H 소매에 되살린 부사관의 역사 ─────────────────────────
K_H = 1.25
XS_H = (165, 455, 745, 1035)
AX_Y = 84
SLH_H = 250                                 # 소매 확대 높이(sleeve_side 단위)


def red_band(yc, bh, cuff=SLH_H):
    """1897 하사(정교) 소매 홍색 일자 수장. 백과 서술 '수구 쪽으로 5푼 규격 1조와 그 위로 2푼 규격 3조'를
    cat4 4C와 같은 그림법으로 그린다(1px ≈ 0.6mm: 5푼 ≈ 15mm → 25, 2푼 ≈ 6mm → 10). 색·자리·사이는 짐작."""
    rs = [(cuff - 72, 25)] + [(cuff - 90 - k * 18, 10) for k in range(3)]
    return "".join(f'<rect x="-10" y="{y0}" width="220" height="{hh}" fill="#B3262B"/>' for y0, hh in rs)


def old_bars(yc, n=3, mm=1.66):
    """옛 육군 정근장(모양·색은 짐작, svc3y.old_stripes와 같은 치수의 가로 금 줄 n개 — 안쪽 점선 틀은 빼고 바깥 테로 짐작 표시)."""
    wl, lt, gp = 50 * mm, 8 * mm, 2 * mm
    tot = n * lt + (n - 1) * gp
    y = yc - tot / 2
    g = []
    for _ in range(n):
        g.append(f'<rect x="{100 - wl / 2:.2f}" y="{y:.2f}" width="{wl:.2f}" height="{lt:.2f}" fill="{GOLD_P}" stroke="{GOLD_D}" stroke-width=".6"/>')
        y += lt + gp
    return "".join(g)


def fig_4H_history():
    defs = defs_3y()
    g = []
    yrs = ("1897", "1962~2017", "2017~지금", "제안")
    lines1 = ("하사 홍색 줄", "정근표식·정근장", "정근장 삭제", "정근장 되살림")
    lines2 = ("계급 표시", "근속 표시", "소매가 위관과 같음", "")   # 1897 줄(계급)과 정근장(근속)의 성격 차이를 글로 가름
    contents = [red_band,
                lambda yc, bh: old_bars(yc),
                lambda yc, bh: band_mugung(-10, 210, yc, bh, "url(#gGold)", GOLD_D, .5),
                lambda yc, bh: band_3s(-10, 210, yc, bh, 9, cx=100)]
    bases = (OLD_BG, DEEP, DEEP, BLACK)
    # 시간 축: 지난 일은 실선, 제안은 점선
    g.append(f'<path d="M{XS_H[0]},{AX_Y} L{XS_H[2]},{AX_Y}" stroke="{LINE}" stroke-width="4" stroke-linecap="round"/>')
    g.append(f'<path d="M{XS_H[2]},{AX_Y} L{XS_H[3]},{AX_Y}" stroke="{LINE}" stroke-width="4" stroke-dasharray="10 8"/>')
    top = AX_Y + 34
    bot = top + (SLH_H + 8) * K_H
    for i, cx in enumerate(XS_H):
        g.append(f'<circle cx="{cx}" cy="{AX_Y}" r="10" fill="{AMROK if i == 3 else "#FFFFFF"}" stroke="{AMROK if i == 3 else MUTED}" stroke-width="3"/>')
        g.append(text(cx, AX_Y - 26, yrs[i], 30, 800, AMROK if i == 3 else INK, "middle"))
        clip, body, (yc, bh) = sleeve_close(f"h4{i}", cx - 100 * K_H, top, K_H, contents[i], base=bases[i], h=SLH_H)
        defs += clip
        g.append(body)
        if i < 2:                                   # 모양 모름: 점선 테
            g.append(f'<rect x="{cx - 100 * K_H - 12:.1f}" y="{top - 12:.1f}" width="{200 * K_H + 24:.1f}" '
                     f'height="{bot - top + 20:.1f}" rx="14" fill="none" stroke="{DASH}" stroke-width="2.4" stroke-dasharray="8 6"/>')
        g.append(text(cx, bot + 54, lines1[i], 28, 800, AMROK if i == 3 else INK, "middle"))
        if lines2[i]:
            g.append(text(cx, bot + 90, lines2[i], 26, 700, MUTED, "middle"))
    g.append(note((XS_H[0] + XS_H[1]) / 2, bot + 148, "점선 = 모양은 짐작"))
    # 아래 띠: 1983년 군인복제령 원문 한 줄
    by0, bh = 636, 84
    g.append(f'<rect x="24" y="{by0}" width="1152" height="{bh}" rx="16" fill="{BAND_BG}"/>')
    g.append(text(600, by0 + 53, "“정근장은 3년에 한줄씩 평형으로 부착한다” <tspan fill=\"#5E655F\" font-weight=\"700\" font-size=\"26\">1983년 군인복제령</tspan>",
                  28, 800, INK, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


# ───────────────────────── 4S 팔각 기둥의 뜻 ─────────────────────────
MC = (600, 262)                             # 마크 가운데
MR = 168                                    # 마크 r(지름 약 2.31r = 388)


def fig_4S_pillar_meaning():
    defs = defs_3y()
    g = []
    cx, cy = MC
    r = MR
    t0, t1 = (cx - 228, 34), (cx + 228, 490)
    g.append(f'<rect x="{t0[0]}" y="{t0[1]}" width="{t1[0] - t0[0]}" height="{t1[1] - t0[1]}" rx="28" fill="{BLACK}"/>')
    # 설명선(마크 밑에 깔아 잎 관 뒤로 지나가게): 판 안 = 밝은 선, 판 밖 = 검정 선
    # '팔각 면/구석구석 살핌'은 '팔각 기둥'과 같은 높이·같은 몸통을 가리켜 겹쳐 보여 그림에서 뺐다(뜻은 글에 남김: 검토).
    items = [  # (가리키는 점, 글 쪽, 윗줄, 아랫줄, 판 밖 설명선 높이 — None이면 점 높이)
        ((cx + .27 * r, cy - .585 * r), 1, "머리 판", "부대를 떠받침", None),
        ((cx + .20 * r, cy - .12 * r), 1, "팔각 기둥", "군의 중추", None),
        ((cx + .34 * r, cy + .565 * r), 1, "받침 2단", "경험과 노하우", None),
        ((cx, cy - .97 * r), -1, "위가 열린 관", "이어 가는 전통", cy - .85 * r + 4),   # 점 = 위 두 잎 사이 열린 곳
        ((cx - .848 * r, cy + .53 * r), -1, "무궁화 잎 관", "쌓인 시간", None),
    ]
    under, top_dots, labels = [], [], []
    for (px, py), side, a, b, ly in items:
        ly = py if ly is None else ly
        ex = t1[0] if side > 0 else t0[0]
        tx = 872 if side > 0 else 328
        under.append(lead([(px, py), (ex, ly)], dot=False, dark=True))
        labels.append(lead([(ex, ly), (tx - 12 * side, ly)], dot=False))
        top_dots.append(dot(px, py))
        labels.append(stack(tx, ly - 8, a, b, "start" if side > 0 else "end"))
    # 초록 글(뜻)이 제안 의미라는 말은 마크 옆에(아래 공식 훈령 상자 안에 두면 네 책무까지 제안처럼 읽힘: 검토)
    labels.append(text(872, 466, "초록 글씨는 제안 의미", 26, 700, MUTED))
    g += under
    g.append(f'<g transform="translate({cx},{cy})">{wreath_pillar_mark(r)}</g>')
    g += top_dots + labels
    # 아래 띠: 부대관리훈령 제16조 — 중추의 네 책무
    by0, bh = 528, 190
    g.append(f'<rect x="24" y="{by0}" width="1152" height="{bh}" rx="18" fill="{BAND_BG}"/>')
    g.append(text(56, by0 + 56, "중추의 네 책무", 30, 800, INK) + text(282, by0 + 56, "부대관리훈령 제16조", 26, 700, MUTED))
    chips = ("전투지휘자", "전투기술자", "기능분야 전문가", "부대전통 계승자")
    cw, gap = 258, 18
    x0 = 600 - (4 * cw + 3 * gap) / 2
    for i, s in enumerate(chips):
        x = x0 + i * (cw + gap)
        g.append(f'<rect x="{x:.1f}" y="{by0 + 92}" width="{cw}" height="64" rx="32" fill="#FFFFFF" stroke="{AMROK}" stroke-width="2.6"/>')
        g.append(text(round(x + cw / 2, 1), by0 + 135, s, 28, 800, AMROK, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


from cat3new import note  # noqa: E402  (읽기만: 옅은 회색 알약 메모)
from gen_options_v5 import band_mugung  # noqa: E402,F811  (지금 수장: 무궁화잎과 꽃 1줄, 위관과 같음)

FIGS = {"4M_identity_map": fig_4M_identity_map, "4H_history": fig_4H_history, "4S_pillar_meaning": fig_4S_pillar_meaning}


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    for key in sys.argv[1:] or list(FIGS):
        pth = os.path.join(OUTDIR, key + ".svg")
        tmp = pth + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(FIGS[key]())
        os.replace(tmp, pth)
        print("saved", os.path.relpath(pth, REPO))
