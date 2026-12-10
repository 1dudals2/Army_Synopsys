"""공모전 제출 덱용 그림 변형(<key>_sub.svg): 보고서 그림 안의 내부 부호를 뺀 판.

  python3 design/src/v5figs/sub_variants.py [key ...]   → design/v5/<key>_sub.svg
  (PNG: node render_many.js proposal/v5_options/img 2 design/v5/<key>_sub.svg ...)

보고서 그림에는 토론용 부호(1A·2B·2D·3S·W1, 옵션을 가리키는 ①②③, 결정/참고/원안, 바뀐 내력 표시)가 그려져 있다.
제출 덱(16:9)에는 이런 부호가 없어야 하므로, 원래 그림 함수(각 모듈의 FIGS[key])가 낸 SVG 문자열을 받아
  · 글자 바꾸기(T: '>옛 글<' → '>새 글<'),
  · 표시한 요소 지우기·속성 바꾸기(R: 정규식, 맞는 개수를 확인),
  · 글 폭이 바뀐 줄의 간격 다시 맞추기(함수 단계)
만 한다. 원래 모듈과 원래 SVG/PNG(design/v5/<key>.svg, proposal/v5_options/img/<key>.png)는 건드리지 않는다.
모든 바꾸기는 맞는 개수를 확인해서, 원래 그림이 바뀌어 자리가 어긋나면 조용히 넘어가지 않고 바로 멈춘다.
덱이 그림을 잘라(crop) 쓰므로 요소의 자리는 옮기지 않는다(글만 바꾸고, 지울 것만 지운다).
"""
import importlib
import io
import contextlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
OUTDIR = os.path.normpath(os.path.join(HERE, "..", "..", "v5"))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
SUFFIX = "_sub"

NEW_C = "#2A5034"          # '새로' 글자·꼬리표 색(place5.NEW_C, 암록)
OLD_GOLD = "#8A6A1E"       # place5 '옮김' 글자·꼬리표 색(GOLD_D)


# ───────────────────────── 바꾸기 단계 ─────────────────────────
def T(old, new, n=1):
    """글자 바꾸기: <text>·<tspan> 안의 글 '>old<' → '>new<'(정확히 n번)."""
    return ("re", ">" + re.escape(old) + "<", ">" + new.replace("\\", r"\\") + "<", n)


def R(pattern, repl, n=1):
    """정규식 바꾸기(정확히 n번). repl = '' 이면 지우기."""
    return ("re", pattern, repl, n)


def F(fn):
    """함수 단계: svg 문자열 → svg 문자열(글 폭에 맞춘 간격 조정 등)."""
    return ("fn", fn)


def apply_ops(svg, ops, key):
    for op in ops:
        if op[0] == "fn":
            svg = op[1](svg)
            continue
        _, pat, repl, n = op
        svg, k = re.subn(pat, repl, svg)
        if k != n:
            raise SystemExit(f"{key}: '{pat}' 가 {k}번 맞음(기대 {n}번) — 원래 그림이 바뀌었는지 확인")
    return svg


def text_el(svg, content):
    """글 content(정확히 같은 글)를 가진 <text> 요소 하나를 찾아 (요소 문자열) 반환."""
    ms = re.findall(r"<text [^>]*>" + re.escape(content) + "</text>", svg)
    if len(ms) != 1:
        raise SystemExit(f"'{content}' <text>가 {len(ms)}개")
    return ms[0]


def two_lines(content, first, second, dy):
    """한 줄 글을 두 줄로: 같은 속성의 <text>를 y+dy에 하나 더 둔다(가운데 맞춤 글용)."""
    def fn(svg):
        el = text_el(svg, content)
        y = float(re.search(r' y="([\d.]+)"', el).group(1))
        a = el.replace(">" + content + "<", ">" + first + "<")
        b = re.sub(r' y="[\d.]+"', f' y="{y + dy:g}"', a, count=1).replace(">" + first + "<", ">" + second + "<")
        return svg.replace(el, a + b, 1)
    return F(fn)


def respace_row(words, size, weight):
    """한 <text> 안에 '낱말 tspan 여럿 + 가운데점 tspan'으로 된 줄(cat2 fig_2B 가족 띠)의 가운데점을,
    새 낱말 폭(Pretendard 실제 폭, cat4.tw)으로 다시 계산해 앞뒤 낱말 사이 빈칸 가운데에 둔다. 낱말 자리(x)는 그대로."""
    from cat4 import tw

    def fn(svg):
        xs = []
        for w in words:
            m = re.findall(r'<tspan x="([\d.]+)">' + re.escape(w) + "</tspan>", svg)
            if len(m) != 1:
                raise SystemExit(f"가족 띠 낱말 '{w}' tspan이 {len(m)}개")
            xs.append(float(m[0]))
        half = [tw(w, size, weight) / 2 for w in words]
        dots = re.findall(r'<tspan x="([\d.]+)"><tspan fill="[^"]+">·</tspan></tspan>', svg)
        if len(dots) != len(words) - 1:
            raise SystemExit(f"가운데점 tspan이 {len(dots)}개(기대 {len(words) - 1})")
        for i, old in enumerate(dots):
            new = (xs[i] + half[i] + xs[i + 1] - half[i + 1]) / 2
            svg = svg.replace(f'<tspan x="{old}"><tspan', f'<tspan x="{new:.1f}"><tspan', 1)
        return svg
    return F(fn)


def retitle_with_pill(old, new, size, weight, center, gap):
    """'제목 글 + 바로 뒤 꼬리표(rect + 가운데 글)' 묶음(svc3y fig_3S_how_swap 칸 제목)의 제목을 바꾸고,
    새 제목 폭(Pretendard 실제 폭, cat4.tw)으로 묶음 전체를 가로 가운데 center에 다시 둔다. y와 꼬리표 폭은 그대로.
    gap = 제목 끝과 꼬리표 사이 빈칸(원래 그림에서 실제로 보이는 간격에 맞춘다)."""
    from cat4 import tw

    def fn(svg):
        pat = (r'<text x="([\d.]+)"([^>]*)>' + re.escape(old) + r'</text>'
               r'<rect x="([\d.]+)"( y="[\d.]+" width="([\d.]+)"[^>]*)/>'
               r'<text x="([\d.]+)"([^>]*)>([^<]+)</text>')
        ms = list(re.finditer(pat, svg))
        if len(ms) != 1:
            raise SystemExit(f"제목+꼬리표 '{old}' 묶음이 {len(ms)}개")
        m = ms[0]
        hw, pw = tw(new, size, weight), float(m.group(5))
        x0 = center - (hw + gap + pw) / 2
        px = x0 + hw + gap
        rep = (f'<text x="{x0:.1f}"{m.group(2)}>{new}</text>'
               f'<rect x="{px:.1f}"{m.group(4)}/>'
               f'<text x="{px + pw / 2:.1f}"{m.group(7)}>{m.group(8)}</text>')
        return svg[:m.start()] + rep + svg[m.end():]
    return F(fn)


# ───────────────────────── 그림마다 바꿀 것 ─────────────────────────
# (모듈, 바꿀 단계들). 글은 짧고 쉬운 우리말, 자리는 그대로.
VARIANTS = {
    # ① 장교·부사관 비교: 칸 제목의 '1A', 소매 설명의 '(3S)'
    "1_officer_vs_nco": ("base1", [
        T("부사관 · 1A", "부사관 · 제안"),
        T("근속 수장(3S)", "근속 수장"),
        # 아래 상자 첫 줄: 정모 윗부분·가슴 핀도 장교와 다르므로(덱 '장교와 다른 6곳') 이 줄은 '상의'의 차이로 좁힌다.
        #   같은 <text> 안 tspan(구분선) 앞 글만 바꾼다. 가운데 맞춤이라 줄 전체가 다시 가운데로(575px, 상자 1170px 안)
        T("부사관이 다른 곳: 바탕  ", "부사관 상의가 다른 곳: 바탕  "),
    ]),
    # ① 미군식 여군 정복: 머리 '여군(W1안)', 왼쪽 설명 '2B 핀'. 머리 둘을 '남군 제안 · 여군 제안'으로 나란히(5B와 같은 말)
    "1E_women_us": ("place5", [
        T("남군", "남군 제안"),
        T("여군(W1안)", "여군 제안"),
        T("2B 핀", "가슴 핀"),
        # 아래 띠 끝 문장: '문장대로'는 '紋章(휘장)'으로도 읽혀 '기준대로'로(글 폭 같음)
        T("미군 새 정복(AGSU)처럼 여군 상의에도 가슴 뚜껑을 두고 남군 문장대로 단다(체형 조정 허용)",
          "미군 새 정복(AGSU)처럼 여군 상의에도 가슴 뚜껑을 두고 남군 기준대로 단다(체형 조정 허용)"),
    ]),
    # ③ 어깨는 계급장만: 소매 칸 글 '(3S)'
    "3B_shoulder_both": ("cat3new", [
        T("근속은 소매(3S)", "근속은 소매로"),
        # 아래 알약: '작은 견장'은 어느 견장인지 안 보임 → 법령 치수의 주인인 '여군 견장'(예장 견장 여 115×50mm).
        #   글자 수·폭이 같다(465px, 알약 540px 그대로)
        T("남녀 한 치수(작은 견장 115×50mm 이하)", "남녀 한 치수(여군 견장 115×50mm 이하)"),
    ]),
    # ② 상징 마크: 재킷 칸 '(1A)', 가족 띠 '2B 마크 · ③ 정근장' → 낱말 폭이 바뀌므로 가운데점 자리를 다시 맞춘다
    "2B_wreath_mark": ("cat2", [
        T("부사관 정복(1A)", "부사관 정복(제안)"),
        T("바깥 핀 20mm", "가슴 핀 20mm"),                 # 토론 때 쓰던 '바깥 핀' → 덱·다른 그림과 같은 '가슴 핀'(글 폭 같음)
        T("2B 마크", "상징 마크"),
        T("③ 정근장", "소매 정근장"),
        respace_row(["상징 마크", "소매 정근장", "근속기장(개념도)"], 28, 700),
    ]),
    # ② 자리 지도(제안): 바뀐 내력 표시를 모두 뺀 '표지마다 어디에 다는가' 지도
    #  - 2B 원안 자리 점선 고리와 거기서 새 자리로 가는 굽은 금색 화살표(테 2 + 선 1 + 삼각형 1) 지움
    #  - '(2B 원안 자리)' 줄은 표창 수장의 자리 설명 '이름표 위'로(왼쪽 글 셋이 모두 두 줄이 되게)
    #  - '2B 핀 새 자리'(옮김 금갈색) → '가슴 핀'(새로 암록), 범례 '옮김' 꼬리표 → '새로'(암록), 글 '가슴 핀(오른쪽 뚜껑)'
    #  - 'W1' 지움
    "5B_place_new": ("place5", [
        R(r'<circle cx="[\d.]+" cy="[\d.]+" r="[\d.]+" fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-dasharray="5 4"/>', ""),
        R(r'<path d="M[\d.,]+ Q[\d.,]+ [\d.,]+" stroke="#0B0E0C" stroke-opacity="\.55" stroke-width="7"[^>]*/>'
          r'<path d="[^"]+" fill="#0B0E0C" fill-opacity="\.55"[^>]*/>'
          r'<path d="M[\d.,]+ Q[\d.,]+ [\d.,]+" stroke="#C9A13E" stroke-width="3\.4"[^>]*/>'
          r'<path d="[^"]+" fill="#C9A13E"/>', ""),
        T("(2B 원안 자리)", "이름표 위"),
        R(r'fill="' + OLD_GOLD + r'" text-anchor="end" letter-spacing="0">2B 핀 새 자리<',
          f'fill="{NEW_C}" text-anchor="end" letter-spacing="0">가슴 핀<'),
        R(r'rx="10" fill="' + OLD_GOLD + r'"/>(<text [^>]*>)옮김<', f'rx="10" fill="{NEW_C}"/>\\1새로<'),
        T("2B 핀 → 오른쪽 뚜껑", "가슴 핀(오른쪽 뚜껑)"),
        T("여군 제안(W1)", "여군 제안"),
        T("여군 W1도 같은 자리", "여군도 같은 자리"),
        # '30년 휘장 규칙도 같음'은 무슨 규칙인지 안 보임 → 근속 30년 기념휘장(육군 휘장 자리에 우선해 닮)도 지금대로.
        #   오른쪽 끝(x=284) 맞춤이라 글이 왼쪽으로 늘어난다: 덱 자르기 왼쪽 끝 x=42(0.035×1200) 안에 들어야 해
        #   '…기념휘장도 그대로'(248px → 시작 36, 잘림) 대신 '…기념휘장 그대로'(225.5px → 시작 58.5)
        T("30년 휘장 규칙도 같음", "30년 기념휘장 그대로"),
    ]),
    # ② 색 코드: 소매 칸 글 '(3S)'
    "2C_color_code": ("cat2", [
        T("소매 띠(3S)", "소매 띠"),
    ]),
    # ② 네 책무 방패: 열 아래 결론 '2D는 …', '겉 핀은 2B' → 두 줄(왼쪽 열 두 줄과 같은 줄 간격 38).
    #   이름은 1E·5B·2B 그림과 덱 본문이 쓰는 '가슴 핀'으로 맞춘다(한 줄로는 왼쪽 열 글과 겹치고 캔버스를 넘음)
    "2D_four_duties": ("cat2", [
        T("2D는 행사·증서용", "행사·증서용"),
        two_lines("겉 핀은 2B", "정복에 다는 것은", "가슴 핀", 38),
    ]),
    # ③ 근속 표시 바꾸는 법: 꼬리표 '결정' → '제안', '참고' → '비교'(같은 두 글자라 꼬리표 폭 그대로).
    #   왼쪽 제목 '통합형'은 보고서 안의 옵션 이름이라 제출 덱에서는 뜻이 안 보인다 → 오른쪽 '띠 교체형'과 짝인
    #   '정근장 교체형'(3년마다 정근장만 바꿈). 제목이 길어지므로 제목+꼬리표 묶음을 왼쪽 칸 가운데(389)에 다시 둔다
    #   (간격 28 = 원래 두 칸 제목에서 보이는 간격). 덱 자르기 상자(y ≥ 97)에는 제목 줄이 들어가지 않는다.
    "3S_how_swap": ("svc3y", [
        T("결정", "제안"),
        T("참고", "비교"),
        retitle_with_pill("통합형", "정근장 교체형", 32, 800, 389, 28),
        # 알약 '30년: 띠 1번 · 정근장 10개'는 '띠를 평생 한 번' 박는 것처럼 읽힌다(띠는 상의마다 한 번, 30년이면 상의가 여러 벌).
        #   덱 본문 '30년 동안 정근장만 10번 … 바꿉니다'와 같은 말로. 267px < 알약 347.6px, 가운데(570) 그대로
        T("30년: 띠 1번 · 정근장 10개", "30년: 정근장만 10번 교체"),
    ]),
    # ③ 근속 표지 변천(덱 c3 2쪽, 송이를 설명하기 전에 나옴):
    #  - '9년 = 은색 + 송이 3' → 덱 표('은색 테 · 흑색 바탕')와 3S_ladder·m3('무궁화 송이')의 말로 풀어 쓴다.
    #    318.5px, 가운데 1000 → 840.7~1159.3(캔버스 1200 안, 옆 칸 글과 떨어짐)
    #  - 제안 칸 부제 '근속 수장 + 정근장'은 근속 수장(띠+정근장)과 정근장을 따로 셈 → 덱 표지 부제와 같은 '암록 띠 + 정근장'
    "3S_history": ("svc3y", [
        T("9년 = 은색 + 송이 3", "9년 = 은색 테 · 무궁화 3송이"),
        T("근속 수장 + 정근장", "암록 띠 + 정근장"),
    ]),
}

# 부호가 남지 않았는지 마지막 검사(그림 안 모든 <text>·<tspan> 글)
CODE_RE = re.compile(r"[0-9][A-Z](?![a-z])|W[0-9]|[①-⑩]|결정|참고|원안|새 자리|옮김")


def visible_text(svg):
    return " ".join(re.sub(r"<[^>]+>", "", m) for m in re.findall(r"<text[^>]*>(.*?)</text>", svg, re.S))


def original_svg(module, key):
    with contextlib.redirect_stdout(io.StringIO()):
        m = importlib.import_module(module)
    s = m.FIGS[key]()
    if module == "cat4":
        s = m.clean(s)
    return s


def build(key):
    module, ops = VARIANTS[key]
    src = original_svg(module, key)
    with open(os.path.join(OUTDIR, key + ".svg"), encoding="utf-8") as f:
        if f.read() != src:
            raise SystemExit(f"{key}: 모듈이 낸 SVG가 design/v5/{key}.svg와 다름 — 원래 그림을 먼저 맞출 것")
    out = apply_ops(src, ops, key)
    left = CODE_RE.findall(visible_text(out))
    if left:
        raise SystemExit(f"{key}: 부호가 남음 {left}")
    pth = os.path.join(OUTDIR, key + SUFFIX + ".svg")
    tmp = pth + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(out)
    os.replace(tmp, pth)
    print("saved", os.path.relpath(pth, REPO))
    return pth


if __name__ == "__main__":
    for k in sys.argv[1:] or list(VARIANTS):
        build(k)
