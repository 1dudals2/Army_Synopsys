# -*- coding: utf-8 -*-
"""v4 부문별 발표 자료 4종 생성기.

원고(proposal/v4/scripts/*.json) → 슬라이드 HTML(Slides 아티팩트 프로젝트 파일) + 로컬 미리보기(preview.html).

  python3 presentation/v4/build/build_decks.py [--blobs asset_blobs.json] [--only 1,3]

- 자산ID(P1·L1·V1 …) → 이미지 파일은 ASSETS 표에서 찾는다.
- --blobs 를 주면 아티팩트용 slides/*.html 은 /_blob/ 주소를, 미리보기는 늘 로컬 파일을 쓴다.
- 결과: presentation/v4/build/out/<slug>/{project/deck.json, project/deck.css, project/slides/*.html, preview.html}
"""
import argparse
import datetime
import html
import json
import os
import re
import subprocess

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SCRIPTS = os.path.join(REPO, "proposal", "v4", "scripts")

FILES = [
    ("1", "①", "정복 디자인", "1_정복디자인"),
    ("2", "②", "상징 마크", "2_상징마크"),
    ("3", "③", "수장·계급 표시", "3_수장계급"),
    ("4", "④", "역사와 전통 정체성·상징성", "4_역사전통"),
]

D4 = os.path.join(REPO, "design", "v4")
ASSETS = {
    # 사진(AI 콘셉트) — kind: photo(밝은 회색 배경), photo_dark(야외)
    "P1": ("photos/P1_jacket.jpg", "photo", "개선 정복 상의(깊은 흑녹색 재킷·연회색 셔츠·와인 넥타이)"),
    "P2a": ("photos/P2a_shirt_daily.jpg", "photo", "하계 셔츠 정복 평상 근무 차림"),
    "P2b": ("photos/P2b_shirt_ceremony.jpg", "photo", "하계 셔츠 정복 더운 날 의식 차림"),
    "P4": ("photos/P4_sleeve.jpg", "photo", "갈매기 수장 소매 클로즈업"),
    "P5": ("photos/P5_shoulder.jpg", "photo", "셔츠 어깨의 천 계급 슬라이드"),
    "P6": ("photos/P6_label.jpg", "photo_dark", "안주머니 헤리티지 라벨"),
    "P7": ("photos/P7_worn.jpg", "photo_dark", "개선 정복 실착 모습"),
    "P8": ("photos/P8_current_tone_sim.jpg", "photo", "현행형 색 비교용 시뮬레이션"),
    "P2a_up": ("photos/P2a_shirt_daily_upper.jpg", "photo", "하계 셔츠 정복 평상 근무 차림(상반신)"),
    "P2b_up": ("photos/P2b_shirt_ceremony_upper.jpg", "photo", "하계 셔츠 정복 더운 날 의식 차림(상반신)"),
    "P1_up": ("photos/P1_jacket_upper.jpg", "photo", "개선 정복 상의(상반신)"),
    "P8_up": ("photos/P8_current_tone_sim_upper.jpg", "photo", "현행형 색 비교용 시뮬레이션(상반신)"),
    # 법령 도형(흰 바탕 선화)
    "L1": ("law/law_army_jacket.png", "law", "육군 정복 상의 도형"),
    "L2": ("law/law_army_shirt_m.png", "law", "육군 와이셔츠(남군) 도형"),
    "L3": ("law/law_army_shirt_w.png", "law", "육군 와이셔츠(여군) 도형"),
    "L4": ("law/law_sleeve_table.png", "law", "육군 수장 3종 도형"),
    "L5": ("law/law_sleeve_wigwan.png", "law", "위관급 장교 이하 수장 도형"),
    # 벡터 도안(PNG 렌더)
    "V1": ("png/v1_sleeve_compare.png", "vector", "수장 비교 도안"),
    "V2": ("png/v2_service_compare.png", "vector", "근속수장 유무 비교 도안"),
    "V3": ("png/v3_rank_slides.png", "vector", "천 계급 슬라이드 4종 도안"),
    "V4": ("png/v4_heritage_label.png", "vector_dark", "헤리티지 라벨 도안"),
    "V5": ("png/v5_mark_full.png", "vector_mark", "중추 마크 정식형"),
    "V6": ("png/v6_mark_versions.png", "vector", "중추 마크 3종"),
    "V7": ("png/v7_mark_lockup.png", "vector", "워드마크 조합과 최소 여백"),
    "V8": ("png/v8_mark_construction.png", "vector_dark", "중추 마크 조형 분해"),
    "V9": ("png/v9_sleeve_roll.png", "vector", "소매 접기 도식"),
    "V10": ("png/v10_lineage_sleeves.png", "vector", "소매 위 부사관 표지 변천"),
    "V11": ("png/v11_mark_applications.png", "vector", "중추 마크 활용 목업"),
    "ICON_J": ("png/icon_jacket.png", "icon", "재킷"),
    "ICON_S": ("png/icon_shirt.png", "icon", "셔츠"),
}
LAW_SRC = {
    "L1": "출처: 군인복제령 [별도 2](2017. 9. 29.) 육군 동예복(=동정복) 상의 도형",
    "L2": "출처: 군인복제령 [별도 2](2017. 9. 29.) 육군 와이셔츠(남군) 도형",
    "L3": "출처: 군인복제령 [별도 2](2017. 9. 29.) 육군 와이셔츠(여군) 도형",
    "L4": "출처: 군인복제령 [별도 4](2024. 7. 9.) 4. 수장 — 육군",
    "L5": "출처: 군인복제령 [별도 4](2024. 7. 9.) 위관급 장교 이하 수장",
}
# 법령 도형 위 금색 고리 자리(가로·세로 비율 좌표). 범례 낱말이 맞으면 그 자리에 번호 고리를 얹는다.
LAW_MARKS = {
    "L1": [(("견장",), 0.301, 0.121), (("수장", "소매"), 0.371, 0.714), (("주머니",), 0.274, 0.357), (("단추",), 0.197, 0.514)],
}
CIRCLED = "①②③④⑤⑥⑦⑧⑨"
# 그림 위 고리 표시: 본문 번호(1·2·3)와 헷갈리지 않게 알파벳을 쓴다
MARK_LETTERS = "ABCDEFGHI"
_META = {}


def meta(aid):
    """자산의 가로세로비와 테두리 평균색(사진 상자 배경을 사진 배경과 이어지게)."""
    if aid in _META:
        return _META[aid]
    from PIL import Image
    rel, kind, _ = ASSETS[aid]
    im = Image.open(os.path.join(D4, rel)).convert("RGBA")
    w, h = im.size
    px = im.load()
    pts = [(x, y) for x in range(0, w, max(1, w // 40)) for y in (2, h - 3)] + [(x, y) for y in range(0, h, max(1, h // 40)) for x in (2, w - 3)]
    cols = [px[x, y] for x, y in pts if px[x, y][3] > 200]
    if cols:
        r, g, b = (sorted(c[i] for c in cols)[len(cols) // 2] for i in range(3))
        border = f"#{r:02X}{g:02X}{b:02X}"
    else:
        border = None
    _META[aid] = (w / h, border)
    return _META[aid]


# 비교 장(compare)에서는 전신 사진 대신 상반신 크롭을 써서 넥타이·소매·견장대가 보이게 한다
CROP_FOR_COMPARE = {"P2a": "P2a_up", "P2b": "P2b_up"}
# 색 비교(chips) 장의 사진 두 장은 상반신만 크게
CROP_FOR_PAIR = {"P1": "P1_up", "P8": "P8_up"}
ENTITY_WORDS = {"육군", "해군", "공군", "해병대", "미군", "미 육군", "영국", "영국 육군", "미국", "일본", "캐나다", "호주", "프랑스", "독일"}
_AI_PREFIX = re.compile(r"^\s*(?:사진\s*[:：]\s*)?AI 콘셉트 이미지\s*(?:[·:：]\s*|$)")


def text_box_w(t, size, pad, maxw):
    """한 줄 글 상자 폭 추정(한글 1em, 영문·숫자 0.56em, 공백 0.3em) + 여유 8%. 넘치면 maxw(두 줄로 감김)."""
    w = 0.0
    for ch in smart_quotes(str(t)):
        o = ord(ch)
        if ch == " ":
            w += 0.3
        elif o >= 0x1100:
            w += 1.0
        else:
            w += 0.56
    return int(min(maxw, w * size * 1.08 + pad + 4))


def cover_title(t, width, size):
    """표지 제목: 'A, B' 꼴이면 쉼표 뒤에서 줄을 나눈다. 나눈 두 줄이 모두 폭 안에 들 때만."""
    t = str(t or "")
    if ", " in t:
        a, b = t.split(", ", 1)
        a += ","
        if text_box_w(a, size, 0, 10 ** 6) <= width and text_box_w(b, size, 0, 10 ** 6) <= width:
            return esc(a) + "<br>" + esc(b)
    return esc(t)


def strip_ai(t):
    """사진에 이미 'AI 콘셉트 이미지' 표시가 붙어 있을 때, 캡션·각주 앞머리의 같은 말을 지운다."""
    return _AI_PREFIX.sub("", str(t or ""), count=1).strip()


PANEL_BG = {"photo": "#EBEBEA", "photo_dark": "#1E2823", "law": "#FFFFFF", "vector": "#FFFFFF",
            "vector_dark": "#1E2823", "vector_mark": "#1E2823", "icon": "transparent"}

CSS = r"""body { font-family: 'Pretendard Variable', Arial, sans-serif; font-size: 28px; line-height: 1.45; color: #2B322E; }
section { counter-increment: page; background: #F4F4F2; padding: 128px 128px 160px; display: flex; flex-direction: column; }
section.dk { background: #1E2823; color: #D5DAD3; }
h1 { font-family: 'Noto Serif KR', Georgia, serif; font-size: 84px; font-weight: 700; line-height: 1.15; letter-spacing: -1px; color: #F4F4F2; }
h2 { font-size: 50px; font-weight: 800; line-height: 1.28; letter-spacing: -1px; color: #1E2823; }
.dk h2 { color: #F4F4F2; }
h3 { font-size: 32px; font-weight: 800; line-height: 1.3; color: #1E2823; }
.dk h3 { color: #F4F4F2; }
p { font-size: 28px; }
.top { display: flex; align-items: center; justify-content: space-between; gap: 24px; margin-bottom: 22px; }
.chip { display: flex; align-items: center; align-self: flex-start; height: 44px; padding: 0 20px; border-radius: 22px; font-size: 24px; font-weight: 800; letter-spacing: 1px; line-height: 1; white-space: nowrap; }
.c-now { background: #E1E5E0; color: #3E4741; }
.c-prob { background: #F4E2E4; color: #8E2A36; }
.c-fix { background: #1E2823; color: #E9D9A6; }
.c-eff { background: #F1E6C6; color: #6E5310; }
.c-run { background: #DCE4EA; color: #2C4458; }
.c-sum { background: #C9A13E; color: #1E2823; }
.track { display: flex; align-items: center; gap: 14px; }
.track p { font-size: 24px; font-weight: 600; color: #A3AAA4; white-space: nowrap; line-height: 1.2; }
.track .on { color: #1E2823; font-weight: 800; }
.track .ar { color: #C4C9C3; }
.lead { font-size: 30px; line-height: 1.45; color: #4A534D; margin-top: 14px; }
.dk .lead { color: #B9C2B8; }
.body { flex: 1; display: flex; gap: 48px; margin-top: 36px; min-height: 0; }
.col { display: flex; flex-direction: column; min-height: 0; }
.fig { position: relative; flex: 1; min-height: 0; width: 100%; box-sizing: border-box; display: flex; align-items: center; justify-content: center; }
.txtbox { background: #FFFFFF; padding: 28px; box-sizing: border-box; }
.toks { display: flex; align-items: center; justify-content: center; gap: 18px; flex-wrap: wrap; }
.tok { display: flex; flex-direction: column; align-items: center; gap: 10px; }
.tok p { font-size: 28px; font-weight: 800; color: #1E2823; line-height: 1.3; text-align: center; }
.plus { font-size: 48px; font-weight: 300; color: #A3AAA4; }
.big { font-size: 36px; font-weight: 800; line-height: 1.4; color: #1E2823; text-align: center; }
.txthd { font-family: 'Noto Serif KR', Georgia, serif; font-size: 52px; font-weight: 700; line-height: 1.1; color: #1E2823; text-align: center; }
.txthd.gd { color: #9A7520; }
.fn { font-size: 24px; line-height: 1.35; color: #6E756F; margin-top: 18px; }
.dk .fn { color: #9CA69B; }
.foot { position: absolute; left: 128px; bottom: 64px; width: 1664px; display: flex; justify-content: space-between; gap: 48px; font-size: 24px; line-height: 1.3; color: #8A918B; }
.foot p { font-size: 24px; }
.dk .foot { color: #8F9A8E; }
.pg::after { content: counter(page); }
.panel { position: absolute; top: 0; right: 0; height: 1080px; display: flex; align-items: center; justify-content: center; overflow: hidden; }
.panel img { width: 100%; height: 100%; }
.ai { position: absolute; right: 28px; bottom: 22px; font-size: 24px; line-height: 1.2; color: rgba(30,40,35,.62); background: rgba(244,244,242,.78); padding: 4px 12px; border-radius: 8px; }
.ai.lt { color: rgba(244,244,242,.85); background: rgba(20,27,23,.55); }
.src { position: absolute; left: 28px; bottom: 22px; right: 28px; font-size: 24px; line-height: 1.3; color: #5E655F; }
.ai.top { top: 22px; bottom: auto; }
.pcap { position: absolute; left: 28px; bottom: 24px; box-sizing: border-box; font-size: 24px; line-height: 1.35; color: #2B322E; background: rgba(244,244,242,.88); padding: 8px 16px; border-radius: 10px; }
.pcap.lt { color: #E9ECE7; background: rgba(20,27,23,.72); }
.pts { display: flex; flex-direction: column; gap: 22px; }
.pt { display: flex; gap: 20px; align-items: flex-start; }
.pt .no { flex: 0 0 48px; width: 48px; height: 48px; border-radius: 24px; background: #1E2823; color: #E9D9A6; font-size: 24px; font-weight: 800; line-height: 48px; text-align: center; }
.pt .tx { display: flex; flex-direction: column; gap: 4px; }
.pt .hd { font-size: 30px; font-weight: 800; line-height: 1.3; color: #1E2823; }
.pt .bd { font-size: 26px; line-height: 1.45; color: #4A534D; }
.dk .pt .hd { color: #F4F4F2; } .dk .pt .bd { color: #B9C2B8; }
.row3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 28px; }
.mini { border-top: 4px solid #C9A13E; padding-top: 14px; display: flex; flex-direction: column; gap: 6px; }
.mini .hd { font-size: 28px; font-weight: 800; line-height: 1.3; color: #1E2823; }
.mini .bd { font-size: 24px; line-height: 1.4; color: #4A534D; }
.box { border-radius: 16px; overflow: hidden; display: flex; align-items: center; justify-content: center; }
.cap { font-size: 24px; line-height: 1.35; color: #5E655F; }
.cmp { flex: 1; min-height: 0; display: grid; grid-template-columns: 1fr 72px 1fr; grid-template-rows: minmax(0, 1fr); gap: 0; align-items: stretch; width: 100%; }
.cmp .side { display: flex; flex-direction: column; gap: 14px; min-width: 0; min-height: 0; }
.cmp .mid { display: flex; align-items: center; justify-content: center; }
.cmp .mid p { font-size: 56px; color: #C9A13E; font-weight: 300; line-height: 1; }
.cmp .txt { font-size: 28px; line-height: 1.45; color: #2B322E; background: #FFFFFF; border-radius: 16px; padding: 28px 32px; }
.sum-intro { font-size: 30px; line-height: 1.55; color: #3B443E; border-left: 6px solid #C9A13E; padding: 6px 0 6px 28px; }
.sum-rows { display: flex; flex-direction: column; gap: 20px; }
.sum-row { display: grid; grid-template-columns: 150px 1fr; gap: 32px; align-items: center; background: #FFFFFF; border-radius: 16px; padding: 30px 36px; }
.sum-row .lb { height: 56px; border-radius: 28px; font-size: 28px; font-weight: 800; display: flex; align-items: center; justify-content: center; align-self: center; padding: 0 12px; }
.sum-row .tx { font-size: 32px; line-height: 1.42; color: #1E2823; font-weight: 700; }
.sum-strip .sum-row { padding: 18px 32px; } .sum-strip .sum-row .tx { font-size: 30px; } .sum-strip .sum-rows { gap: 14px; }
.stat { background: #FFFFFF; border-radius: 16px; padding: 30px 32px; display: flex; flex-direction: column; gap: 8px; }
.stat .vv { display: flex; align-items: baseline; gap: 4px; }
.stat .v { font-family: 'Noto Serif KR', Georgia, serif; font-size: 84px; font-weight: 700; line-height: 1; color: #1E2823; white-space: nowrap; }
.stat .u { font-size: 36px; font-weight: 800; color: #1E2823; line-height: 1; white-space: nowrap; }
.stat .lb { font-size: 28px; font-weight: 700; line-height: 1.35; color: #2B322E; }
.stat .sl { font-size: 24px; font-weight: 500; line-height: 1.35; color: #4A534D; }
.stat .tg { font-size: 24px; color: #6E5310; }
.bars { display: flex; flex-direction: column; gap: 26px; }
.bar { display: grid; grid-template-columns: 300px 1fr; gap: 24px; align-items: center; }
.bar .lbw { display: flex; flex-direction: column; gap: 2px; }
.bar .lb { font-size: 26px; line-height: 1.3; color: #2B322E; font-weight: 600; }
.bar .nt { font-size: 24px; line-height: 1.3; color: #6E756F; font-weight: 500; }
.bar .tr { display: flex; align-items: center; gap: 14px; height: 56px; }
.bar .fill { height: 56px; border-radius: 0 4px 4px 0; background: #B9C0B9; }
.bar.hi .fill { background: #1E2823; }
.bar .val { font-size: 30px; font-weight: 800; color: #1E2823; line-height: 40px; white-space: nowrap; }
.bar.hi .val { font-size: 36px; }
.bar.hi .lb { color: #1E2823; font-weight: 800; }
.ctitle { font-size: 28px; font-weight: 800; color: #1E2823; }
table.t { width: 100%; font-size: 26px; line-height: 1.35; color: #2B322E; border-collapse: collapse; }
table.t tr.h { background: #1E2823; }
table.t tr.r { background: #FFFFFF; }
table.t th { color: #F4F4F2; text-align: left; font-weight: 700; padding: 16px 22px; }
table.t td { padding: 16px 22px; border-top: 1px solid #E3E6E2; }
table.t th.hi { color: #E9C46A; }
table.t td.hi { color: #1E2823; }
table.t.hl td { color: #6E756F; }
table.t.hl td.k { color: #2B322E; }
table.t.hl td.hi { color: #1E2823; }
table.t tr.hl { background: #F1E6C6; }
table.t tr.hl td { color: #1E2823; }
.tl { position: relative; display: grid; gap: 24px; width: 100%; }
.tl .ev { display: flex; flex-direction: column; gap: 10px; border-top: 6px solid #B9C0B9; padding-top: 20px; }
.tl .ev.hi { border-top-color: #C9A13E; }
.tl .yr { font-family: 'Noto Serif KR', Georgia, serif; font-size: 52px; font-weight: 700; line-height: 1; color: #1E2823; }
.tl .et { font-size: 28px; font-weight: 800; line-height: 1.3; color: #1E2823; }
.tl .ex { font-size: 24px; line-height: 1.4; color: #4A534D; }
.rm { display: grid; grid-template-columns: 1fr 56px 1fr 56px 1fr; align-items: stretch; width: 100%; }
.rm .st { background: #FFFFFF; border-radius: 16px; padding: 30px; display: flex; flex-direction: column; gap: 10px; }
.rm .st .lb { font-size: 24px; font-weight: 800; color: #6E5310; letter-spacing: 1px; }
.rm .st .nrow { display: flex; align-items: center; gap: 16px; }
.rm .st .no { flex: 0 0 60px; width: 60px; height: 60px; border-radius: 30px; background: #1E2823; color: #E9D9A6; font-family: 'Noto Serif KR', Georgia, serif; font-size: 32px; font-weight: 700; line-height: 60px; text-align: center; }
.rm .st .tt { font-size: 32px; font-weight: 800; line-height: 1.3; color: #1E2823; }
.rm .st .tx { font-size: 26px; line-height: 1.45; color: #4A534D; }
.rm .ar { display: flex; align-items: center; justify-content: center; }
.rm .ar p { font-size: 44px; color: #C9A13E; line-height: 1; }
.chips { display: flex; flex-direction: column; gap: 16px; }
.chipc { display: grid; grid-template-columns: 96px 1fr; gap: 22px; align-items: center; }
.chipc .sw { width: 96px; height: 64px; border-radius: 10px; border: 1px solid rgba(0,0,0,.08); }
.chipc .nm { font-size: 28px; font-weight: 800; color: #1E2823; line-height: 1.3; }
.chipc .nt { font-size: 24px; color: #5E655F; line-height: 1.35; }
.cl-items { display: grid; grid-template-columns: repeat(3, 1fr); gap: 32px; }
.cl-item { background: #26332C; border-radius: 16px; padding: 36px; display: flex; flex-direction: column; gap: 12px; }
.cl-item .hd { font-size: 32px; font-weight: 800; color: #E9D9A6; line-height: 1.3; }
.cl-item .bd { font-size: 26px; line-height: 1.45; color: #C9D0C8; }
.cl-msg { font-size: 34px; line-height: 1.5; color: #F4F4F2; font-weight: 600; }
.cv-cat { font-size: 26px; font-weight: 700; letter-spacing: 2px; color: #C9A13E; }
.cv-sub { font-size: 34px; line-height: 1.45; color: #C9D0C8; }
.cv-by { font-size: 28px; color: #E9E6DC; }
.cv-claim { font-size: 30px; line-height: 1.5; color: #C9D0C8; }
.rule { width: 72px; height: 4px; background: #C9A13E; }
.legend { display: flex; flex-direction: column; gap: 10px; border-top: 1px solid #D5D9D4; padding-top: 18px; }
.legend p { font-size: 24px; line-height: 1.35; color: #3E4741; }
.legend b { color: #1E2823; }
"""

STEP_CLASS = [("현재", "c-now", 0), ("문제", "c-prob", 1), ("개선", "c-fix", 2), ("완성", "c-fix", 2),
              ("기대", "c-eff", 3), ("실행", "c-run", 4), ("연계", "c-run", 4), ("마무리", "c-run", 4), ("요약", "c-sum", -1)]
TRACK = ["현재", "문제", "개선", "기대효과", "실행"]


def smart_quotes(t):
    """곧은 따옴표를 문장 부호용 굽은 따옴표로(‘ ’ “ ”). 영어 낱말 속 아포스트로피는 ’."""
    out = []
    for i, ch in enumerate(t):
        if ch in "'\"":
            prev = t[i - 1] if i else " "
            opening = prev.isspace() or prev in "([{<·—–-/:" or i == 0
            if ch == "'":
                out.append("‘" if opening else "’")
            else:
                out.append("“" if opening else "”")
        else:
            out.append(ch)
    return "".join(out)


def esc(s):
    return html.escape(smart_quotes(str(s or "")), quote=False)


def step_info(step):
    for key, cls, idx in STEP_CLASS:
        if str(step).startswith(key):
            return cls, idx
    return "c-now", -1


class Deck:
    def __init__(self, meta_, data, blobs):
        self.n, self.mark, self.cat, self.slug = meta_
        self.d = data
        self.blobs = blobs or {}
        self.mode = "local"
        self.sizes = None   # {slide_id: [[w, h], ...]} — 1차 미리보기에서 잰 그림 상자 크기
        self.cur = None
        self.fig_i = 0
        self.has_photo = False
        self.used = []      # 렌더 중 실제로 쓴 자산ID(업로드 목록용)

    # ── 자산 ──
    def src(self, aid):
        rel = ASSETS[aid][0]
        if aid not in self.used:
            self.used.append(aid)
        if self.mode == "blob" and aid in self.blobs:
            return self.blobs[aid]
        return "file://" + os.path.join(D4, rel)

    def kind(self, aid):
        return ASSETS[aid][1] if aid in ASSETS else "vector"

    def ratio(self, aid):
        return meta(aid)[0] if aid in ASSETS else 1.0

    def bg(self, aid):
        kind = self.kind(aid)
        if kind == "law":
            return "#FFFFFF"
        if kind.startswith("photo"):
            return meta(aid)[1] or PANEL_BG.get(kind)
        return PANEL_BG.get(kind, "#F3F3F1")

    def tag(self, aid, inset=12):
        kind = self.kind(aid)
        if kind.startswith("photo"):
            return f'<p class="ai{" lt" if kind == "photo_dark" else ""}" style="right:{inset}px;top:{inset}px;bottom:auto">AI 콘셉트 이미지</p>'
        return ""

    def cap_text(self, aid, text):
        """사진 캡션이면 앞머리의 'AI 콘셉트 이미지 ·'를 지운다(사진 위 표시와 중복)."""
        return strip_ai(text) if self.kind(aid).startswith("photo") else str(text or "")

    @staticmethod
    def slide_assets(s):
        ids = [s.get("image")]
        for k in ("left", "right"):
            ids.append((s.get(k) or {}).get("image"))
        pair = s.get("image_pair") or {}
        ids += [pair.get("left"), pair.get("right")]
        return [i for i in ids if i]

    def next_size(self):
        """2차 렌더: 1차 미리보기에서 잰 그림 상자 크기(px)를 순서대로 꺼낸다."""
        lst = (self.sizes or {}).get(self.cur, [])
        i = self.fig_i
        self.fig_i += 1
        return lst[i] if i < len(lst) else None

    def marks_for(self, aid, callouts):
        """범례 순서대로 표시점을 찾는다(먼저 이름표, 없으면 설명 글) → [(범례 순번, x비율, y비율)]."""
        out, used = [], set()
        for i, c in enumerate(callouts or []):
            label = str(c.get("label", ""))
            both = label + " " + str(c.get("text", ""))
            for hay in (label, both):
                hit = next(((nx, ny) for keys, nx, ny in LAW_MARKS.get(aid, [])
                            if (nx, ny) not in used and any(k in hay for k in keys)), None)
                if hit:
                    used.add(hit)
                    out.append((i + 1, hit[0], hit[1]))
                    break
        return out

    def fig(self, aid, style="", pad=None, fit="contain", inner=None, marks=None, tag=True):
        """남는 높이를 채우는 그림 상자. 1차(측정)에는 flex:1, 2차에는 잰 크기를 px 로 고정해
        뷰어가 크기를 아는 상자 안에서만 이미지·라벨을 배치하게 한다."""
        sz = self.next_size()
        if sz:
            W, H = sz
            dim = f"flex:none;width:{W}px;height:{H}px;"
        else:
            W = H = None
            dim = ""
        if inner is not None:  # 글 조각 상자(아이콘 등식)
            return f'<div class="box fig txtbox" style="{dim}{style}">{inner}</div>'
        if not aid or aid not in ASSETS:
            return f'<div class="box fig" style="background:#E6E8E5;{dim}{style}"><p class="cap">[이미지 {esc(aid)}]</p></div>'
        kind = self.kind(aid)
        if W and kind.startswith("photo"):
            # 사진 상자를 사진 비율에 꼭 맞춘다: 남는 쪽에 생기던 다른 톤의 띠(사각형 경계)를 없앤다
            r0 = self.ratio(aid)
            if W / H > r0 * 1.01:
                W = int(round(H * r0))
            elif W / H < r0 / 1.01:
                H = int(round(W / r0))
            dim = f"flex:none;width:{W}px;height:{H}px;"
        if pad is None:
            pad = 0 if kind.startswith("photo") else (28 if kind in ("law", "vector_mark", "vector_dark") else 16)
        if W:
            iw, ih = max(10, W - 2 * pad), max(10, H - 2 * pad)
            isz = f"width:{iw}px;height:{ih}px;"
        else:
            isz = "width:100%;height:100%;"
        ring = ""
        if marks and W:
            iw, ih = W - 2 * pad, H - 2 * pad
            r = self.ratio(aid)
            if iw / ih > r:
                dh, dw = ih, ih * r
            else:
                dw, dh = iw, iw / r
            ox, oy = pad + (iw - dw) / 2, pad + (ih - dh) / 2
            d = int(max(64, dw * 0.1))
            for k, (no, nx, ny) in enumerate(marks):
                no = MARK_LETTERS[k]
                cx, cy = ox + nx * dw, oy + ny * dh
                ring += (f'<div style="position:absolute;left:{cx - d / 2:.0f}px;top:{cy - d / 2:.0f}px;width:{d}px;height:{d}px;'
                         f'border:5px solid #C9A13E;border-radius:{d // 2}px;box-sizing:border-box"></div>'
                         f'<p style="position:absolute;left:{cx + d * 0.28:.0f}px;top:{cy - d * 0.78:.0f}px;width:40px;height:40px;'
                         f'border-radius:20px;background:#C9A13E;color:#1E2823;font-size:24px;font-weight:800;line-height:40px;'
                         f'text-align:center">{no}</p>')
        return (f'<div class="box fig" style="background:{self.bg(aid)};padding:{pad}px;{dim}{style}">'
                f'<img src="{self.src(aid)}" alt="{esc(ASSETS[aid][2])}" style="{isz}object-fit:{fit}">{ring}{self.tag(aid) if tag else ""}</div>')

    # ── 공통 머리·꼬리 ──
    def top(self, s):
        cls, idx = step_info(s.get("step", ""))
        chip = f'<p class="chip {cls}">{esc(s.get("step", ""))}</p>'
        if idx < 0:
            return f'<div class="top">{chip}</div>'
        tr = []
        for i, t in enumerate(TRACK):
            tr.append(f'<p class="{"on" if i == idx else ""}">{t}</p>')
            if i < len(TRACK) - 1:
                tr.append('<p class="ar">›</p>')
        return f'<div class="top">{chip}<div class="track">{"".join(tr)}</div></div>'

    def head(self, s, h2size=None, track=True):
        st = f' style="font-size:{h2size}px"' if h2size else ""
        lead = f'<p class="lead">{esc(s["lead"])}</p>' if s.get("lead") else ""
        top = self.top(s) if track else f'<div class="top"><p class="chip {step_info(s.get("step", ""))[0]}">{esc(s.get("step", ""))}</p></div>'
        return top + f'<h2{st}>{esc(s.get("title", ""))}</h2>' + lead

    def foot(self, width=1664):
        return (f'<div class="foot" style="width:{width}px"><p>{self.mark} {esc(self.cat)} 부문 · 육군 부사관 정복 개선 제안</p>'
                f'<p class="pg"></p></div>')

    def fn(self, s):
        t = s.get("footnote") or ""
        if self.has_photo:
            t = strip_ai(t)
        return f'<p class="fn">{esc(t)}</p>' if t else ""

    def aside(self, s):
        return f'<aside>{esc(s.get("notes", ""))}</aside>'

    def points(self, pts, numbered=True):
        out = []
        for i, p in enumerate((pts or [])[:3]):
            no = f'<p class="no">{i + 1}</p>' if numbered else ""
            out.append(f'<div class="pt">{no}<div class="tx"><p class="hd">{esc(p.get("head"))}</p>'
                       f'<p class="bd">{esc(p.get("body"))}</p></div></div>')
        return f'<div class="pts">{"".join(out)}</div>' if out else ""

    def minis(self, pts):
        if not pts:
            return ""
        items = "".join(f'<div class="mini"><p class="hd">{esc(p.get("head"))}</p><p class="bd">{esc(p.get("body"))}</p></div>'
                        for p in pts[:3])
        return f'<div class="row3" style="grid-template-columns:repeat({min(3, len(pts))},1fr)">{items}</div>'

    def legend(self, callouts, horizontal=False, marks=None):
        """그림 아래 범례. marks 가 있으면 그림 위 고리와 같은 알파벳(A·B…)을 그 줄 앞에 붙인다."""
        if not callouts:
            return ""
        letter = {no: MARK_LETTERS[k] for k, (no, _x, _y) in enumerate(marks or [])}
        st = f' style="display:grid;grid-template-columns:repeat({min(3, len(callouts))},1fr);gap:8px 24px"' if horizontal else ""
        rows = []
        for i, c in enumerate(callouts[:5]):
            pre = f'<span style="color:#9A7520">{letter[i + 1]}</span> ' if (i + 1) in letter else ""
            rows.append(f'<p><b>{pre}{esc(c.get("label"))}</b> · {esc(c.get("text"))}</p>')
        return f'<div class="legend"{st}>' + "".join(rows) + '</div>'

    def panel(self, aid, width, src_note=None, caption=None):
        """오른쪽 전면 패널. 캡션·출처는 패널 아래쪽 띠에, AI 라벨은 오른쪽 위에 얹는다."""
        if aid not in ASSETS:
            return f'<div class="panel" style="width:{width}px;background:#E6E8E5"><p class="cap">[이미지 {esc(aid)}]</p></div>'
        kind = self.kind(aid)
        fit = "cover" if kind.startswith("photo") else "contain"
        pad = 0 if kind.startswith("photo") else 72
        dark = kind in ("photo_dark", "vector_dark", "vector_mark")
        tag = ""
        if kind.startswith("photo"):
            tag = f'<p class="ai top{" lt" if dark else ""}">AI 콘셉트 이미지</p>'
        cap_txt = " · ".join(t for t in [self.cap_text(aid, caption).strip(), str(src_note or "").strip()] if t)
        if cap_txt:
            tag += f'<p class="pcap{" lt" if dark else ""}" style="width:{text_box_w(cap_txt, 24, 32, width - 56)}px">{esc(cap_txt)}</p>'
        bottom_pad = 72 + (60 if cap_txt and pad else 0)
        padcss = f"padding:{pad}px {pad}px {bottom_pad}px" if pad else "padding:0"
        return (f'<div class="panel" style="width:{width}px;background:{self.bg(aid)};{padcss};box-sizing:border-box">'
                f'<img src="{self.src(aid)}" alt="{esc(ASSETS[aid][2])}" style="object-fit:{fit}">{tag}</div>')

    def wide_figure(self, aid, caption=None, callouts=None, footnote="", points=None):
        """오른쪽 그림 칸: 그림 상자(flex:1) + 범례 + 캡션 + 법령 출처(각주에 이미 있으면 생략)."""
        caption = self.cap_text(aid, caption)
        cap = f'<p class="cap">{esc(caption)}</p>' if caption else ""
        note = None if "별도" in str(footnote or "") else LAW_SRC.get(aid)
        src = f'<p class="cap" style="color:#7C837D">{esc(note)}</p>' if note else ""
        marks = self.marks_for(aid, callouts)
        leg = self.legend(callouts, horizontal=True, marks=marks)
        if callouts and not marks and points:
            heads = [str(p.get("head", "")) for p in points]
            dup = sum(1 for c in callouts if any(str(c.get("label", "")) and (str(c.get("label")) in h or h in str(c.get("label"))) for h in heads if h))
            if dup >= max(1, len(callouts) - 1):
                leg = ""  # 왼쪽 요점과 같은 말이면 그림을 크게 두고 범례는 뺀다
        return (f'<div class="col" style="flex:1;min-width:0;gap:12px">{self.fig(aid, marks=marks)}'
                f'{leg}{cap}{src}</div>')

    # ── 레이아웃 ──
    def L_cover(self, s):
        aid = s.get("image") or "P1"
        kind = self.kind(aid)
        pw = 780
        if kind in ("vector_mark", "vector_dark"):
            panel = (f'<div class="panel" style="width:{pw}px;background:#17201B;padding:150px;box-sizing:border-box">'
                     f'<img src="{self.src(aid)}" alt="{esc(ASSETS[aid][2])}" style="object-fit:contain"></div>')
        else:
            panel = self.panel(aid, pw)
        claim = self.d.get("one_line_claim", "")
        sub = str(self.d.get("deck_subtitle", "") or "")
        if "공모전" in sub or "부문" in sub:
            sub = ""
        sub_html = f'<p class="cv-sub">{esc(sub)}</p>' if sub else ""
        return (f'<section id="{s["id"]}" class="dk">{panel}'
                f'<div style="width:{1664 - pw - 56}px;height:100%;display:flex;flex-direction:column;justify-content:center;gap:26px">'
                f'<p class="cv-cat">육군 부사관 정복 디자인 제안 공모전 · {self.mark} {esc(self.cat)} 부문</p>'
                f'<h1 style="font-size:76px">{cover_title(self.d.get("deck_title") or s.get("title", ""), 1664 - pw - 56, 76)}</h1>'
                f'{sub_html}'
                f'<div class="rule"></div>'
                f'<p class="cv-claim">{esc(claim)}</p>'
                f'<p class="cv-by">제안자 · [소속] 일병 [성명]</p></div>'
                + self.aside(s) + '</section>')

    def summary_rows(self, s, big=True):
        lab = {"지금": "c-now", "현재": "c-now", "문제": "c-prob", "개선": "c-fix", "제안": "c-fix", "효과": "c-eff", "기대효과": "c-eff"}
        rows = []
        for r in (s.get("rows") or [])[:4]:
            cls = lab.get(str(r.get("label", "")).strip(), "c-fix")
            shown = "현재" if str(r.get("label", "")).strip() == "지금" else r.get("label")
            rows.append(f'<div class="sum-row"><p class="lb chip {cls}">{esc(shown)}</p>'
                        f'<p class="tx">{esc(r.get("text"))}</p></div>')
        return f'<div class="sum-rows">{"".join(rows)}</div>'

    def L_summary(self, s):
        intro = f'<p class="sum-intro">{esc(s["intro"])}</p>' if s.get("intro") else ""
        img = s.get("image")
        if img and img in ASSETS:
            if self.ratio(img) < 1.2:
                pw = 640
                lw = 1920 - 128 - pw - 72
                return (f'<section id="{s["id"]}">{self.panel(img, pw)}'
                        f'<div class="col" style="width:{lw}px;height:100%">' + self.head(s, 46, track=False)
                        + f'<div class="col" style="flex:1;justify-content:center;gap:30px">{intro}{self.summary_rows(s)}</div>'
                        + self.fn(s) + '</div>' + self.foot(lw) + self.aside(s) + '</section>')
            return (f'<section id="{s["id"]}" class="sum-strip">' + self.head(s, track=False)
                    + f'<div class="body col" style="gap:26px;margin-top:28px">{intro}'
                    f'<div style="flex:1;min-height:0;display:flex;gap:40px"><div class="col" style="flex:0 0 1000px;justify-content:center">{self.summary_rows(s)}</div>'
                    f'<div class="col" style="flex:1;min-width:0;gap:12px">{self.fig(img)}'
                    + (f'<p class="cap">{esc(self.cap_text(img, s.get("image_caption")))}</p>' if self.cap_text(img, s.get("image_caption")) else "") + '</div></div></div>'
                    + self.fn(s) + self.foot() + self.aside(s) + '</section>')
        return (f'<section id="{s["id"]}">' + self.head(s, track=False)
                + f'<div class="body col" style="justify-content:center;gap:34px">{intro}{self.summary_rows(s)}</div>'
                + self.fn(s) + self.foot() + self.aside(s) + '</section>')

    def L_image_points(self, s):
        aid = s.get("image")
        kind = self.kind(aid)
        r = self.ratio(aid)
        cap = f'<p class="cap">{esc(s["image_caption"])}</p>' if s.get("image_caption") else ""
        # 가로로 긴 그림·법령 도형 → 제목은 전체 폭, 아래를 글(왼쪽)과 그림(오른쪽)으로 나눈다
        if aid in ASSETS and (r >= 1.15 or not kind.startswith("photo")):
            lw = 860 if r < 1.15 else (700 if r < 1.9 else 640)
            return (f'<section id="{s["id"]}">' + self.head(s)
                    + f'<div class="body"><div class="col" style="flex:0 0 {lw}px;gap:26px">{self.points(s.get("points"))}</div>'
                    + self.wide_figure(aid, s.get("image_caption"), s.get("callouts"), s.get("footnote"), s.get("points")) + '</div>'
                    + self.fn(s) + self.foot() + self.aside(s) + '</section>')
        # 세로 사진·도안 → 오른쪽 전면 패널
        pw = 800 if kind.startswith("photo") else 820
        lw = 1920 - 128 - pw - 72
        src_note = None if "별도" in str(s.get("footnote") or "") else LAW_SRC.get(aid)
        return (f'<section id="{s["id"]}">{self.panel(aid, pw, src_note, s.get("image_caption"))}'
                f'<div class="col" style="width:{lw}px;height:100%">' + self.head(s, 46, track=False)
                + f'<div class="col" style="gap:26px;margin-top:34px">{self.points(s.get("points"))}{self.legend(s.get("callouts"))}</div>'
                + '<div style="flex:1"></div>' + self.fn(s) + '</div>'
                + self.foot(lw) + self.aside(s) + '</section>')

    def tokens(self, text, isz=120):
        """'동재킷 + 하재킷 + 받침 셔츠' → 아이콘이 붙은 낱말 조각들."""
        parts = [t.strip() for t in str(text).split("+") if t.strip()]
        if len(parts) < 2:
            return f'<p class="big">{esc(text)}</p>'
        out = []
        for i, t in enumerate(parts):
            icon = "ICON_J" if "재킷" in t else ("ICON_S" if "셔츠" in t else None)
            ic = f'<img src="{self.src(icon)}" alt="" style="width:{isz}px;height:{isz}px">' if icon else ""
            out.append(f'<div class="tok">{ic}<p>{esc(t)}</p></div>')
            if i < len(parts) - 1:
                out.append('<p class="plus">+</p>')
        return f'<div class="toks">{"".join(out)}</div>'

    def L_compare(self, s):
        L, R = s.get("left") or {}, s.get("right") or {}

        def side(d, cls, tag=True):
            lb = f'<p class="chip {cls}" style="align-self:flex-start">{esc(d.get("label"))}</p>'
            img = CROP_FOR_COMPARE.get(d.get("image"), d.get("image"))
            if img:
                body = self.fig(img, tag=tag)
                capt = self.cap_text(img, d.get("caption"))
                cap = f'<p class="cap">{esc(capt)}</p>' if capt else ""
            else:
                hd = str(d.get("caption") or "").strip()
                # 짧은 제목(상의 3종)은 크게, 문장형 제목은 두 줄 안에 들도록 줄이고 아이콘도 줄인다
                n = len(hd.replace(" ", ""))
                fs, isz, gap = (52, 120, 30) if n <= 10 else ((44, 104, 24) if n <= 16 else (38, 96, 20))
                hdh = f'<p class="txthd{" gd" if cls == "c-fix" else ""}" style="font-size:{fs}px;line-height:1.25">{esc(hd)}</p>' if hd else ""
                body = self.fig(None, inner=f'<div class="col" style="gap:{gap}px;align-items:center;padding:24px 32px">{hdh}{self.tokens(d.get("text", ""), isz)}</div>')
                cap = ""
            if img and d.get("text"):
                cap = f'<p class="cap" style="color:#2B322E">{esc(d.get("text"))}</p>' + cap
            note = None if "별도" in str(s.get("footnote") or "") else LAW_SRC.get(img)
            if note:
                cap += f'<p class="cap" style="color:#7C837D">{esc(note)}</p>'
            return f'<div class="side">{lb}{body}{cap}</div>'
        lcls = "c-prob" if str(L.get("label", "")).startswith("문제") else "c-now"
        li = CROP_FOR_COMPARE.get(L.get("image"), L.get("image"))
        ri = CROP_FOR_COMPARE.get(R.get("image"), R.get("image"))
        both_img = bool(li) and bool(ri)
        # 사진 두 장이면 왼쪽 사진의 AI 표시는 빼고 오른쪽 위에 한 번만
        ltag = not (both_img and self.kind(li).startswith("photo") and self.kind(ri).startswith("photo"))
        if both_img and not (self.ratio(li) >= 2.2 and self.ratio(ri) >= 2.2):
            fl = max(0.62, min(1.7, self.ratio(li) * 1.08))
            fr = max(0.62, min(1.7, self.ratio(ri) * 1.08))
            pts = s.get("points")
            cols = f"{fl:.2f}fr 64px {fr:.2f}fr" + (" 560px" if pts else "")
            ptcol = f'<div class="col" style="justify-content:center;padding-left:40px">{self.points(pts)}</div>' if pts else ""
            return (f'<section id="{s["id"]}">' + self.head(s)
                    + f'<div class="body col"><div class="cmp" style="grid-template-columns:{cols}">{side(L, lcls, ltag)}<div class="mid"><p>→</p></div>{side(R, "c-fix")}{ptcol}</div></div>'
                    + self.fn(s) + self.foot() + self.aside(s) + '</section>')
        return (f'<section id="{s["id"]}">' + self.head(s)
                + f'<div class="body col" style="gap:30px">'
                f'<div class="cmp">{side(L, lcls, ltag)}<div class="mid"><p>→</p></div>{side(R, "c-fix")}</div>'
                + self.minis(s.get("points")) + '</div>'
                + self.fn(s) + self.foot() + self.aside(s) + '</section>')

    def L_bars(self, s):
        ch = s.get("chart") or {}
        items = ch.get("items") or []
        vals = []
        for i in items:
            try:
                vals.append(float(i.get("value", 0) or 0))
            except (TypeError, ValueError):
                vals.append(0.0)
        vmax = max(vals + [1e-9])
        rows = []
        for it, v in zip(items, vals):
            pct = max(3, v / vmax * 72)
            nt = f'<p class="nt">{esc(it.get("note"))}</p>' if it.get("note") else ""
            rows.append(f'<div class="bar{" hi" if it.get("highlight") else ""}"><div class="lbw"><p class="lb">{esc(it.get("label"))}</p>{nt}</div>'
                        f'<div class="tr"><div class="fill" style="width:{pct:.1f}%"></div>'
                        f'<p class="val">{esc(it.get("value"))} {esc(ch.get("unit", ""))}</p></div></div>')
        chart = (f'<div class="col" style="flex:1.3;gap:24px;min-width:0">'
                 f'<p class="ctitle">{esc(ch.get("title"))}</p><div class="bars">{"".join(rows)}</div>'
                 + (f'<p class="cap">{esc(ch.get("source"))}</p>' if ch.get("source") else "") + '</div>')
        pts = f'<div style="flex:1;min-width:0">{self.points(s.get("points"))}</div>' if s.get("points") else ""
        return (f'<section id="{s["id"]}">' + self.head(s) + f'<div class="body">{chart}{pts}</div>'
                + self.fn(s) + self.foot() + self.aside(s) + '</section>')

    def L_stats(self, s):
        sts = (s.get("stats") or [])[:4]
        img = s.get("image")
        foot_has_src = "출처" in str(s.get("footnote") or "")

        def lab(t):
            lb = str(t.get("label") or "")
            m = re.match(r"^(.{2,}?)\s*(\([^()]+\))\s*$", lb)
            if m:
                return f'<p class="lb">{esc(m.group(1))}</p><p class="sl">{esc(m.group(2))}</p>'
            return f'<p class="lb">{esc(lb)}</p>'

        def tg(t):
            g = str(t.get("tag") or "")
            if not g or (foot_has_src and g.startswith("출처")):
                return ""
            return f'<p class="tg">{esc(g)}</p>'
        tiles = "".join(
            f'<div class="stat"><div class="vv"><p class="v">{esc(t.get("value"))}</p><p class="u">{esc(t.get("unit"))}</p></div>'
            + lab(t) + tg(t) + '</div>'
            for t in sts)
        if img and img in ASSETS:
            grid = f'<div style="display:grid;grid-template-columns:repeat({min(2, max(1, len(sts)))},1fr);gap:24px">{tiles}</div>'
            if self.ratio(img) < 1.15:
                pw = 720
                lw = 1920 - 128 - pw - 72
                return (f'<section id="{s["id"]}">{self.panel(img, pw, LAW_SRC.get(img))}'
                        f'<div class="col" style="width:{lw}px;height:100%">' + self.head(s, 46, track=False)
                        + f'<div class="col" style="gap:28px;margin-top:34px">{grid}{self.points(s.get("points"))}</div>'
                        + '<div style="flex:1"></div>' + self.fn(s) + '</div>' + self.foot(lw) + self.aside(s) + '</section>')
            return (f'<section id="{s["id"]}">' + self.head(s)
                    + f'<div class="body"><div class="col" style="flex:0 0 820px;gap:28px">{grid}{self.points(s.get("points"))}</div>'
                    + self.wide_figure(img, s.get("image_caption")) + '</div>'
                    + self.fn(s) + self.foot() + self.aside(s) + '</section>')
        grid = f'<div style="display:grid;grid-template-columns:repeat({max(1, len(sts))},1fr);gap:28px">{tiles}</div>'
        return (f'<section id="{s["id"]}">' + self.head(s)
                + f'<div class="body col" style="gap:40px;justify-content:center">{grid}{self.minis(s.get("points"))}</div>'
                + self.fn(s) + self.foot() + self.aside(s) + '</section>')

    def L_table(self, s):
        cols = list(s.get("columns") or [])
        rows = [list(r) for r in (s.get("rows") or [])]
        hi = s.get("highlight_col")
        entity = sum(1 for c in cols[1:] if str(c).strip() in ENTITY_WORDS) >= 2
        if isinstance(hi, int) and hi >= 1 and entity and len(rows) <= 4:
            head = [cols[0]] + [r[0] if r else "" for r in rows]
            body = [[cols[j]] + [(r[j] if j < len(r) else "") for r in rows] for j in range(1, len(cols))]
            th = "".join(f'<th>{esc(c)}</th>' for c in head)
            trs = "".join(f'<tr class="r{" hl" if j == hi - 1 else ""}">' + "".join(f'<td>{esc(c)}</td>' for c in r) + "</tr>"
                          for j, r in enumerate(body))
            table = f'<table class="t"><tr class="h">{th}</tr>{trs}</table>'
        else:
            has_hi = isinstance(hi, int)

            def tdc(i):
                if has_hi and hi == i:
                    return ' class="hi"'
                return ' class="k"' if (has_hi and i == 0) else ""
            th = "".join(f'<th class="{"hi" if hi == i else ""}">{esc(c)}</th>' for i, c in enumerate(cols))
            trs = "".join('<tr class="r">' + "".join(f'<td{tdc(i)}>{esc(c)}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows)
            table = f'<table class="t{" hl" if has_hi else ""}"><tr class="h">{th}</tr>{trs}</table>'
        return (f'<section id="{s["id"]}">' + self.head(s)
                + f'<div class="body col" style="gap:34px">{table}'
                + self.minis(s.get("points")) + '</div>' + self.fn(s) + self.foot() + self.aside(s) + '</section>')

    def L_timeline(self, s):
        evs = (s.get("events") or [])[:6]
        hi = s.get("highlight_index")
        img = s.get("image")
        items = "".join(f'<div class="ev{" hi" if hi == i else ""}"><p class="yr">{esc(e.get("year"))}</p>'
                        f'<p class="et">{esc(e.get("title"))}</p><p class="ex">{esc(e.get("text"))}</p></div>'
                        for i, e in enumerate(evs))
        if img and img in ASSETS:
            if self.ratio(img) >= 1.15:
                tl = f'<div class="tl" style="grid-template-columns:repeat({max(1, len(evs))},1fr)">{items}</div>'
                return (f'<section id="{s["id"]}">' + self.head(s)
                        + f'<div class="body col" style="gap:28px">{self.fig(img)}{tl}</div>'
                        + self.fn(s) + self.foot() + self.aside(s) + '</section>')
            pw = 620
            lw = 1920 - 128 - pw - 72
            tl = f'<div class="tl" style="grid-template-columns:repeat({min(3, max(1, len(evs)))},1fr)">{items}</div>'
            return (f'<section id="{s["id"]}">{self.panel(img, pw)}<div class="col" style="width:{lw}px;height:100%">'
                    + self.head(s, 46, track=False) + f'<div style="margin-top:36px">{tl}</div><div style="flex:1"></div>' + self.fn(s) + '</div>'
                    + self.foot(lw) + self.aside(s) + '</section>')
        tl = f'<div class="tl" style="grid-template-columns:repeat({max(1, len(evs))},1fr)">{items}</div>'
        return (f'<section id="{s["id"]}">' + self.head(s) + f'<div class="body col" style="justify-content:center">{tl}</div>'
                + self.fn(s) + self.foot() + self.aside(s) + '</section>')

    def L_roadmap(self, s):
        sts = (s.get("steps") or [])[:4]
        parts = []
        for i, st in enumerate(sts):
            lb = str(st.get("label") or "")
            m = re.match(r"^\s*(\d+)\s*단계\s*[·:\-–—]?\s*(.*)$", lb)
            num, rest = (m.group(1), m.group(2)) if m else (str(i + 1), lb)
            sub = f'<p class="lb">{esc(rest)}</p>' if rest else ""
            parts.append(f'<div class="st"><div class="nrow"><p class="no">{esc(num)}</p><p class="tt">{esc(st.get("title"))}</p></div>'
                         f'{sub}<p class="tx">{esc(st.get("text"))}</p></div>')
            if i < len(sts) - 1:
                parts.append('<div class="ar"><p>→</p></div>')
        cols = " 56px ".join(["1fr"] * max(1, len(sts)))
        return (f'<section id="{s["id"]}">' + self.head(s)
                + f'<div class="body col" style="gap:36px;justify-content:center"><div class="rm" style="grid-template-columns:{cols}">{"".join(parts)}</div>'
                + self.minis(s.get("points")) + '</div>' + self.fn(s) + self.foot() + self.aside(s) + '</section>')

    def L_chips(self, s):
        chips = "".join(f'<div class="chipc"><div class="sw" style="background:{esc(c.get("hex", "#888"))}"></div>'
                        f'<div><p class="nm">{esc(c.get("name"))}</p><p class="nt">{esc(c.get("note"))}</p></div></div>'
                        for c in (s.get("chips") or [])[:5])
        pair = s.get("image_pair")
        if pair:
            right = (f'<div style="flex:1;display:grid;grid-template-columns:1fr 1fr;gap:24px;min-width:0">'
                     f'<div class="col" style="gap:12px">{self.fig(CROP_FOR_PAIR.get(pair.get("left"), pair.get("left")), tag=False)}'
                     f'<p class="cap" style="text-align:center">{esc(pair.get("left_label"))}</p></div>'
                     f'<div class="col" style="gap:12px">{self.fig(CROP_FOR_PAIR.get(pair.get("right"), pair.get("right")))}'
                     f'<p class="cap" style="text-align:center;color:#1E2823;font-weight:700">{esc(pair.get("right_label"))}</p></div></div>')
            left = f'<div class="col" style="flex:0 0 560px;gap:18px;min-width:0;justify-content:center"><div class="chips">{chips}</div></div>'
            return (f'<section id="{s["id"]}">' + self.head(s) + f'<div class="body">{left}{right}</div>'
                    + (f'<div style="margin-top:28px">{self.minis(s.get("points"))}</div>' if s.get("points") else "")
                    + self.fn(s) + self.foot() + self.aside(s) + '</section>')
        left = f'<div class="col" style="flex:1;gap:22px;min-width:0"><div class="chips">{chips}</div></div>'
        right = f'<div style="flex:1;min-width:0">{self.points(s.get("points"))}</div>'
        return (f'<section id="{s["id"]}">' + self.head(s) + f'<div class="body">{left}{right}</div>'
                + self.fn(s) + self.foot() + self.aside(s) + '</section>')

    def L_closing(self, s):
        items = "".join(f'<div class="cl-item"><p class="hd">{esc(i.get("head"))}</p><p class="bd">{esc(i.get("body"))}</p></div>'
                        for i in (s.get("items") or [])[:3])
        return (f'<section id="{s["id"]}" class="dk">' + self.head(s, track=False)
                + f'<div class="body col" style="gap:44px;justify-content:center"><div class="cl-items">{items}</div>'
                f'<p class="cl-msg">{esc(s.get("message"))}</p></div>' + self.fn(s) + self.foot() + self.aside(s) + '</section>')

    def render(self, s):
        fn = getattr(self, "L_" + s.get("layout", "image_points"), None)
        if fn is None:
            fn = self.L_image_points
        return fn(s)

    def slides(self, mode, sizes=None):
        self.mode = mode
        self.sizes = sizes
        out = []
        for s in self.d["slides"]:
            self.cur, self.fig_i = s["id"], 0
            self.has_photo = any(self.kind(i).startswith("photo") for i in self.slide_assets(s) if i in ASSETS)
            out.append((s["id"], self.render(s)))
        return out


def preview_html(sections):
    # 미리보기는 시스템에 설치된 Pretendard·Noto Serif KR 로 렌더한다(아티팩트에서는 deck.json faces 가 웹 글꼴을 불러온다).
    return f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<style>{CSS}</style>
<style>body {{ font-family: 'Pretendard Variable', Pretendard, Arial, sans-serif; }} html, body {{ margin: 0; }} * {{ box-sizing: content-box; }} section {{ position: relative; width: 1920px; height: 1080px; box-sizing: border-box; overflow: hidden; word-break: keep-all; }} p, h1, h2, h3 {{ margin: 0; }} ul {{ margin: 0; }} aside {{ display: none; }}</style>
</head><body>{"".join(sections)}</body></html>'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blobs", action="store_true", help="blobs/blobs_<n>.json(자산ID → /_blob/ 주소)로 아티팩트용 파일도 쓴다")
    ap.add_argument("--only", help="1,2,3,4 중 일부")
    ap.add_argument("--draft", action="store_true", help="최종본 대신 .draft.json 사용")
    ap.add_argument("--script", help="시험용: 이 원고 JSON 하나를 --only 로 고른 부문 자리에 넣어 렌더")
    a = ap.parse_args()
    blob_dir = os.path.join(HERE, "blobs")
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for meta in FILES:
        n, mark, cat, slug = meta
        if a.only and n not in a.only.split(","):
            continue
        path = a.script or os.path.join(SCRIPTS, slug + (".draft.json" if a.draft else ".json"))
        if not os.path.exists(path):
            print("skip (no script):", path)
            continue
        data = json.load(open(path, encoding="utf-8"))
        bpath = os.path.join(blob_dir, f"blobs_{n}.json")
        blobs = json.load(open(bpath, encoding="utf-8")) if (a.blobs and os.path.exists(bpath)) else {}
        deck = Deck(meta, data, blobs)
        od = os.path.join(OUT, slug)
        os.makedirs(os.path.join(od, "project", "slides"), exist_ok=True)
        # 1차: 그림 상자를 flex 로 두고 렌더 → 브라우저에서 크기를 잰다
        first = deck.slides("local")
        mpath = os.path.join(od, "measure.html")
        open(mpath, "w", encoding="utf-8").write(preview_html([h for _, h in first]))
        res = subprocess.run(["node", os.path.join(HERE, "measure.js"), mpath], capture_output=True, text=True, check=True)
        sizes = json.loads(res.stdout)
        os.remove(mpath)
        json.dump(sizes, open(os.path.join(od, "fig_sizes.json"), "w"), ensure_ascii=False)
        # 2차: 잰 크기를 px 로 고정해 다시 렌더(미리보기와 아티팩트가 같은 값을 쓴다)
        local = deck.slides("local", sizes)
        open(os.path.join(od, "preview.html"), "w", encoding="utf-8").write(preview_html([h for _, h in local]))
        if blobs:
            for f in os.listdir(os.path.join(od, "project", "slides")):
                os.remove(os.path.join(od, "project", "slides", f))
            sl = deck.slides("blob", sizes)
            for sid, h in sl:
                open(os.path.join(od, "project", "slides", sid + ".html"), "w", encoding="utf-8").write(h)
            open(os.path.join(od, "project", "deck.css"), "w", encoding="utf-8").write(CSS)
            order = [sid for sid, _ in sl]
            dj = {
                "v": 5, "createdOnFiles": {"v": 1, "at": now}, "lists": "css",
                "format": {"v": 1, "shared": ["project/deck.css"]},
                "title": f"{mark} {cat} 부문 — 육군 부사관 정복 개선 제안",
                "cover": order[0], "order": order,
                "sections": sections_for(data),
                "faces": {
                    "noto-serif-kr": {"family": "Noto Serif KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@600;700;900&display=swap"},
                    "pretendard-variable": {"family": "Pretendard Variable", "src": blobs.get("FONT_PRETENDARD", "")},
                },
                "designSystems": [],
            }
            open(os.path.join(od, "project", "deck.json"), "w", encoding="utf-8").write(json.dumps(dj, ensure_ascii=False, indent=1))
        print(f"{mark} {cat}: {len(local)} slides → {od}")


def sections_for(data):
    groups = [("intro", "표지와 한 장 요약", ("표지", "요약")), ("now", "현재 모습과 문제", ("현재", "문제")),
              ("fix", "개선 방안", ("개선", "완성")), ("end", "기대효과와 실행 방안", ("기대", "실행", "연계", "마무리"))]
    out = {}
    for key, desc, prefixes in groups:
        for s in data["slides"]:
            if str(s.get("step", "")).startswith(prefixes):
                out[key] = {"description": desc, "start": s["id"]}
                break
    return out


if __name__ == "__main__":
    main()
