import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from gen_options_v5 import *  # noqa: E401,E702,F403
from gen_options_v5 import _sleeve_quad  # noqa: E402  (밑줄 이름은 * 로 들어오지 않음)
from cat3new import jacket_view  # noqa: E402  (읽기만: 목 뒤 칼라 띠 색을 바꾸는 back_collar 지원)
from svc3y import jacket_cuff_3s, defs_3y  # noqa: E402  (읽기만: ③ 3S 근속 수장 — 3S·5B·1E·4A 그림과 같은 도안·자리)

"""① 정복 디자인 — 장교·부사관 비교 그림(1_officer_vs_nco). 캔버스 1200×750, 흰 바탕, 그림 안 제목 없음, 글자 26px 이상.

  python3 design/src/v5figs/base1.py [key ...]   → design/v5/<key>.svg

같은 자세의 남군 정복 앞판 셋(화면 왼쪽 = 착용자 오른쪽):
  ① 장교 · 지금: 흑녹 #1E2823, 위관 금 수장 1줄(지금 수장 자리), 견장대는 바탕색 + 은색 계급장(개념: 다이아몬드 3 = 대위).
  ② 부사관 · 1A: 흑색 #15171A, 위 칼라 암록 #2A5034 면(바깥 가장자리 금 테), 견장대 암록 면 + 금 테 + 금색 계급장(상사),
     소매는 ③ 3S 근속 수장(암록 띠 + 위아래 금 테 2mm + 잎 줄기 + 가운데 15년 근속 장식 = 금색 + 송이 2, 지금 수장 자리).
  ③ 부사관 · 1C: 바탕은 장교와 같게 그림(부제 "흑녹"; 1C 2단계의 검은빛 흑녹은 장교에게도 같이 쓰므로, 비교에서는 같은 바탕.
     흑녹과 검은빛 흑녹은 화면 근사 ΔE00 2.2라 그림에서 거의 같음), 위 칼라 바깥 금 파이핑, 견장대 암록 + 금 테, 소매 3S.
공용 부품(gen_options_v5·cat3new)은 읽기만 한다. 견장대는 칼라 금 테(파이핑) 위를 덮어야 하므로, 부사관 두 상의는
jacket_front()의 견장대를 바탕색으로 그리게 두고 같은 자리·같은 모양의 암록 견장대를 덧그린다(jacket_front와 같은 계산).
넥타이는 세 벌 모두 와인색(법령 선택지 '흑색 또는 와인색' 가운데 하나, ① Q7 참모 의견). 흑색 상의 + 흑색 넥타이의 상복 인상을 피한다.
3S 근속 수장은 ③ 담당 svc3y.jacket_cuff_3s(uid, 15)를 읽어 그린다(3S·5B·1E·4A 그림과 같은 도안·같은 자리, 3라운드 검토에서 바꿈).
아래 sleeve_3s()·ornament()는 옛 자리표시다. place5가 svc3y를 못 읽을 때만 쓰므로 지우지 않는다.
"""

W, H = 1200, 750
DEEP = COLORS["deepgreen"][1]          # 지금 흑녹 #1E2823(그림 값)
BLACK = COLORS["black"][1]             # 흑색 #15171A
AMROK = "#2A5034"                      # 육군 공식 상징색 암록색(RGB 42/80/52)
GOLD_P = "#C9A13E"                     # 무광 금(테·파이핑)
SIL, SIL_D = "#D9DDE0", "#8D949A"      # 장교 계급장 은색(개념)
BAND_BG = "#F4F6F3"                    # 아래 띠 바탕(1E 그림과 같음)
WINE = "#722F37"                       # 넥타이: 법령 선택지("흑색 또는 와인색") 가운데 와인색(조사 노트 23 표의 화면값)
SVC_YEARS = 15                         # 소매 근속 장식 예시: 15년 = 금색 + 송이 2(5B·1E 그림과 같음)
OUTDIR = os.path.join(os.path.dirname(__file__), "..", "..", "v5")
REPO = os.path.join(os.path.dirname(__file__), "..", "..", "..")

S = 0.66                               # 재킷 배율
WIN = (226, 86, 774, 690)              # 재킷 좌표 창: 목 뒤 칼라 ~ 소매 끝(668) 아래. 몸판 아랫단은 자른다
TOP = 104                              # 창 위 끝의 화면 y
CX = (200, 600, 1000)                  # 세 패널 가운데 x


def officer_rank(n=3, s=0.55):
    """위관 계급장(개념): 은색 다이아몬드 n개를 견장대 방향으로. gen_options_v5.officer_board_content와 같은 모양."""
    return officer_board_content("dia", n, s)


def strap_over(side, fill, edge, content, ln, uid):
    """jacket_front()와 같은 자리·모양의 견장대를 덧그린다(재킷 좌표). 칼라 금 테 위를 덮게 하려고 쓴다."""
    p0 = (440, 136) if side < 0 else (560, 136)
    p1 = (314, 178) if side < 0 else (686, 178)
    ux, uy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(ux, uy)
    ux, uy = ux / L, uy / L
    nx, ny = uy, -ux
    h = 15
    pts = [(p0[0] - ux * 14, p0[1] - uy * 14), (p0[0] + nx * h, p0[1] + ny * h), (p1[0] + nx * h, p1[1] + ny * h),
           (p1[0] - nx * h, p1[1] - ny * h), (p0[0] - nx * h, p0[1] - ny * h)]
    g = [f'<path d="{path(pts)}" fill="{fill}" stroke="{ln}" stroke-width="2.2" stroke-linejoin="round"/>']
    if edge:
        g.append(f'<path d="{path(pts)}" fill="none" stroke="{edge}" stroke-width="2.6" stroke-linejoin="round"/>')
    g.append(f'<circle cx="{p0[0] + ux * 4:.1f}" cy="{p0[1] + uy * 4:.1f}" r="6.5" fill="url(#{uid}Gold)" stroke="{GOLD_D}" stroke-width="1"/>')
    if content:
        mx, my = p0[0] + ux * L * 0.58, p0[1] + uy * L * 0.58
        rot = math.degrees(math.atan2(-ux, uy))
        g.append(f'<g transform="translate({mx:.1f},{my:.1f}) rotate({rot:.1f})">{content}</g>')
    return "".join(g)


def ornament(r=6.6):
    """3S 자리표시의 '작은 금 장식'(0,0 가운데): 팔각 금 판 + 암록 안쪽 팔각 선(②의 팔각 기둥 가족 모양을 빌린 자리표시).
    가로로 긴 판은 병 계급장 막대처럼 읽힐 수 있어 가로·세로가 같은 팔각으로 둔다. 실제 근속 장식(색 4단계 + 송이)은 ③에서 정한다."""
    def octa(rr):
        k = rr * 0.4142                       # 정팔각형: 변 반 길이 = r·tan(22.5°)
        return [(-k, -rr), (k, -rr), (rr, -k), (rr, k), (k, rr), (-k, rr), (-rr, k), (-rr, -k)]
    return (f'<path d="{path(octa(r))}" fill="url(#gGold)" stroke="{GOLD_D}" stroke-width=".8" stroke-linejoin="round"/>'
            f'<path d="{path(octa(r * .55))}" fill="none" stroke="{AMROK}" stroke-width="1.3" stroke-linejoin="round"/>')


def sleeve_3s(uid):
    """(옛 자리표시 — place5가 svc3y를 못 읽을 때만 씀) ③ 3S 근속 수장 자리표시(재킷 좌표, 양 소매): 지금 수장과 같은 자리(소매 끝에서 약 7cm)·같은 폭(약 2.8cm)에
    암록 띠 + 위아래 금 테(3mm, 띠 폭 2.8cm 기준 제안값) + 가운데 작은 금 장식. 반환 (defs, svg).
    금 테가 두꺼우면 멀리서 금 줄 두 개(영관 수장 2줄)처럼 읽힐 수 있어 3mm로 얇게 둔다."""
    t0, t1 = 0.112, 0.158                     # jacket_front()의 수장 구간과 같다
    d, g = "", []
    for side in (-1, 1):
        q = _sleeve_quad(t0, t1)
        q = q if side < 0 else mirror(q)
        cid = f"{uid}S3{'L' if side < 0 else 'R'}"
        d += f'<clipPath id="{cid}"><path d="{path(q)}"/></clipPath>'
        (ax, ay), (bx, by), (cx_, cy_), (dx, dy) = q
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        midx, midy = (ax + bx + cx_ + dx) / 4, (ay + by + cy_ + dy) / 4
        wlen = math.hypot(bx - ax, by - ay) + 20
        hh = math.hypot(dx - ax, dy - ay)
        gl = hh * 3 / 28                      # 금 테 3mm / 띠 폭 28mm
        band = (f'<rect x="{-wlen / 2:.1f}" y="{-hh / 2:.1f}" width="{wlen:.1f}" height="{hh:.1f}" fill="{AMROK}"/>'
                f'<rect x="{-wlen / 2:.1f}" y="{-hh / 2:.1f}" width="{wlen:.1f}" height="{gl:.1f}" fill="{GOLD_P}"/>'
                f'<rect x="{-wlen / 2:.1f}" y="{hh / 2 - gl:.1f}" width="{wlen:.1f}" height="{gl:.1f}" fill="{GOLD_P}"/>')
        g.append(f'<g clip-path="url(#{cid})"><g transform="translate({midx:.1f},{midy:.1f}) rotate({ang:.1f})">{band}'
                 f'{ornament()}</g></g>')
    return d, "".join(g)


def collar_edge(color, sw=4.0):
    """위 칼라 바깥 가장자리 금 테(재킷 좌표): jacket_front()의 'collar' 파이핑과 같은 선(GORGE → COLL → 목 쪽 끝)."""
    c = [GORGE, COLL, (432, 106)]
    g = []
    for pts in (c, mirror(c)):
        g.append(f'<path d="{path(pts, False)}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" '
                 f'stroke-linecap="round"/>')
    return "".join(g)


def panel(i, kind):
    """kind: 'officer' | '1A' | '1C'. 반환 (defs, body, J)."""
    uid = f"ov{i}"
    at = (CX[i] - (500 - WIN[0]) * S, TOP)
    if kind == "officer":
        d, b, J = jacket_view(uid, WIN, S, at, base=DEEP, cuff="mugung", strap="plain", tie=WINE,
                              strap_left=officer_rank(), strap_right=officer_rank())
        return d, b, J
    base = BLACK if kind == "1A" else DEEP
    ln = mix(base, "#FFFFFF", 0.30)
    rk = rank_mark(3, False, .18)
    sd, sg = jacket_cuff_3s(uid, SVC_YEARS)            # ③ 3S 근속 수장(svc3y): 5B·1E·4A 그림과 같은 도안
    # 칼라 금 테는 jacket_front()가 칼라를 그린 바로 뒤에 넣어야 견장대 밑으로 들어간다: 견장대는 바탕색으로 두고
    # (jacket_front가 그림) 그 위에 같은 모양의 암록 견장대를 덧그려 금 테의 겹친 부분을 덮는다.
    over = collar_edge(GOLD_P) + "".join(strap_over(s, AMROK, GOLD_P, rk, ln, uid) for s in (-1, 1)) + sg
    kw = dict(base=base, cuff="none", strap="plain", tie=WINE)
    if kind == "1A":
        kw.update(collar_fill=AMROK)
        d, b, J = jacket_view(uid, WIN, S, at, back_collar=AMROK, overlay=over, **kw)
    else:
        d, b, J = jacket_view(uid, WIN, S, at, overlay=over, **kw)
    return d + sd, b, J


def pointer(x0, y0, x1, y1):
    """설명선: (x0,y0) 가리키는 곳(점), (x1,y1) 글 쪽 끝. 어두운 원단 위에서도 보이게 흰 테."""
    return (f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="#FFFFFF" stroke-width="5.5" fill="none" stroke-linecap="round"/>'
            f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="{MUTED}" stroke-width="2.2" fill="none"/>'
            f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="6" fill="{GOLD_D}" stroke="#FFFFFF" stroke-width="2.2"/>')


def band_pt(side=-1, f=0.3):
    """수장 띠 위 한 점(재킷 좌표): 띠 높이 가운데, 소매 바깥 선에서 안쪽 선 쪽으로 f만큼. side=-1 화면 왼쪽 소매(착용자 오른쪽).
    가운데(f=0.5)의 근속 장식(지름 32mm, 띠보다 큼)을 설명선 점이 가리지 않게 바깥쪽(그림에서는 f=0.15)을 가리킨다."""
    a, b, c, d = _sleeve_quad(0.112, 0.158)          # a·d = 바깥 선, b·c = 안쪽 선
    out = ((a[0] + d[0]) / 2, (a[1] + d[1]) / 2)
    inn = ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)
    x, y = out[0] + (inn[0] - out[0]) * f, out[1] + (inn[1] - out[1]) * f
    return (x, y) if side < 0 else (1000 - x, y)


def fig_1_officer_vs_nco():
    defs = defs_3y()                                    # gGold + gSilver(근속 장식 부품이 쓰는 그라데이션)
    g = []
    heads = [("장교 · 지금", "흑녹 · 은색 계급장", "금 수장 1줄(위관)"),
             ("부사관 · 1A", "흑색 · 암록 칼라·견장대", "근속 수장(3S)"),
             ("부사관 · 1C", "흑녹 · 암록 견장대·칼라 금 테", "근속 수장(3S)")]
    for i, (kind, (title, sub, sleeve)) in enumerate(zip(("officer", "1A", "1C"), heads)):
        d, b, J = panel(i, kind)
        defs += d
        g.append(b)
        g.append(text(CX[i], 46, title, 30, 800, INK, "middle"))
        g.append(text(CX[i], 84, sub, 26, 700, MUTED, "middle"))
        # 소매 설명: 화면 왼쪽 소매(착용자 오른쪽) 수장 띠의 바깥쪽 점 → 곧게 아래로 → 글(소매 바깥 선 아래에서 시작)
        bx, by = J(*band_pt(-1, 0.15))                    # 점: 근속 장식과 겹치지 않는 띠 바깥쪽
        tx, _ = J(*band_pt(-1))                           # 글 시작 x는 지난 판(f=0.3)과 같게 둔다
        ly = 562
        g.append(pointer(bx, by, bx, ly - 32))
        g.append(text(tx - 24, ly, sleeve, 28, 800, INK, "start"))
    # 아래 띠: 부사관이 다른 곳 / 그대로 두는 곳
    by0, bh = 598, 134
    g.append(f'<rect x="15" y="{by0}" width="1170" height="{bh}" rx="16" fill="{BAND_BG}"/>')
    sep = f'  <tspan fill="#9AA19C" font-weight="400">|</tspan>  '
    g.append(text(600, by0 + 54, "부사관이 다른 곳: 칼라 · 견장대 · 소매 (1A는 바탕도)", 28, 800, INK, "middle"))
    g.append(text(600, by0 + 100, f"그대로: 옷 모양{sep}금색 단추 4개{sep}어깨 계급장 자리", 26, 700, MUTED, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


FIGS = {"1_officer_vs_nco": fig_1_officer_vs_nco}


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    keys = sys.argv[1:] or list(FIGS)
    for key in keys:
        pth = os.path.join(OUTDIR, key + ".svg")
        tmp = pth + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(FIGS[key]())
        os.replace(tmp, pth)
        print("saved", os.path.relpath(pth, REPO))
