#!/usr/bin/env python3
"""개선 옵션 보고서(토론용) 페이지 생성기.

  python3 proposal/v5_options/build_report.py
    읽음: proposal/v5_options/options.json, proposal/v5_options/img/<key>.(jpg|png)
    씀:   proposal/v5_options/site/index.html, site/img/*  (아티팩트로 그대로 게시)
"""
import html
import json
import os
import shutil
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "site")
IMG_SRC = os.path.join(HERE, "img")

PROBLEMS = {
    1: "장교와 같은 옷 → 부사관다움",
    2: "근속이 안 보임",
    3: "색: 바탕 + 암록 포인트",
    4: "드물게 입는 옷",
}
VERDICT_CLS = {"사실": "v-yes", "일부 사실": "v-part", "사실 아님": "v-no", "확인 못 함": "v-unk"}


def e(t):
    return html.escape(str(t if t is not None else ""), quote=True)


def find_img(key):
    for ext in ("jpg", "png", "webp"):
        p = os.path.join(IMG_SRC, f"{key}.{ext}")
        if os.path.exists(p):
            return f"{key}.{ext}"
    return None


def stars(n):
    n = max(0, min(3, int(n or 0)))
    return f'<span class="stars" aria-label="추천도 {n}/3">{"★" * n}<span class="off">{"★" * (3 - n)}</span></span>'


def img_block(im, used):
    fn = find_img(im.get("key", ""))
    cap = e(im.get("caption"))
    ai = im.get("kind") == "photo"
    if not fn:
        return f'<figure class="ph"><div class="noimg">이미지 준비 중</div><figcaption>{cap}</figcaption></figure>'
    used.add(fn)
    tag = '<span class="ai">AI 콘셉트 이미지</span>' if ai else ""
    cls = "photo" if ai else "vec"
    return (f'<figure class="{cls}"><button type="button" class="frame zoom" data-src="img/{e(fn)}" data-cap="{cap}" '
            f'aria-label="크게 보기: {cap}"><img src="img/{e(fn)}" alt="{cap}" loading="lazy">{tag}'
            f'<span class="zhint" aria-hidden="true">크게 보기</span></button>'
            f'<figcaption>{cap}</figcaption></figure>')


def option_card(o, used):
    imgs = "".join(img_block(im, used) for im in (o.get("images") or [])[:2])
    det = "".join(f"<li>{e(d)}</li>" for d in o.get("details") or [])
    pros = "".join(f"<li>{e(d)}</li>" for d in o.get("pros") or [])
    cons = "".join(f"<li>{e(d)}</li>" for d in o.get("cons") or [])
    solves = "".join(f'<span class="pb pb{int(s)}">문제 {int(s)} · {e(PROBLEMS.get(int(s), ""))}</span>'
                     for s in o.get("solves") or [] if str(s).isdigit() and int(s) in PROBLEMS)
    rec = '<span class="rec">추천</span>' if o.get("recommended") else ""
    return f'''<article class="opt" id="opt-{e(o.get("id"))}">
  {imgs}
  <div class="otext">
    <div class="ohead"><span class="oid">{e(o.get("id"))}</span><h3>{e(o.get("name"))}</h3>{rec}{stars(o.get("stars"))}</div>
    <p class="sum">{e(o.get("summary"))}</p>
    <div class="pbs">{solves}</div>
    <ul class="det">{det}</ul>
    <div class="pc"><div><h4>좋은 점</h4><ul>{pros}</ul></div><div><h4>걸리는 점</h4><ul>{cons}</ul></div></div>
    <p class="law"><b>법령</b> {e(o.get("law"))}</p>
  </div>
</article>'''


def compare_block(c, used):
    """부문 안 '함께 비교해 볼 사진' 줄: c["compare"] = [{key, caption, note?, kind?}]. 비율을 지키며 크게 보인다."""
    figs = []
    for im in c.get("compare") or []:
        fn = find_img(im.get("key", ""))
        if not fn:
            continue
        used.add(fn)
        cap, note = e(im.get("caption")), e(im.get("note"))
        tag = '<span class="ai">AI 콘셉트 이미지</span>' if im.get("kind", "photo") == "photo" else ""
        figs.append(f'<figure class="cf"><button type="button" class="frame zoom" data-src="img/{e(fn)}" data-cap="{cap}" '
                    f'aria-label="크게 보기: {cap}"><img src="img/{e(fn)}" alt="{cap}" loading="lazy">{tag}'
                    f'<span class="zhint" aria-hidden="true">크게 보기</span></button>'
                    f'<figcaption><b>{cap}</b>{"<span>" + note + "</span>" if note else ""}</figcaption></figure>')
    if not figs:
        return ""
    return f'<div class="cmp"><h4>함께 비교해 볼 사진</h4><div class="cmpg">{"".join(figs)}</div></div>'


def thumb(o, used):
    ims = o.get("images") or []
    fn = find_img(ims[0]["key"]) if ims else None
    pic = f'<img src="img/{e(fn)}" alt="" loading="lazy">' if fn else '<span class="noimg">준비 중</span>'
    if fn:
        used.add(fn)
    rec = " is-rec" if o.get("recommended") else ""
    return (f'<a class="th{rec}" href="#opt-{e(o.get("id"))}"><span class="tpic">{pic}</span>'
            f'<span class="tcap"><b>{e(o.get("id"))}</b> {e(o.get("name"))}</span></a>')


def build():
    d = json.load(open(os.path.join(HERE, "options.json"), encoding="utf-8"))
    used = set()
    cats = d.get("categories") or []
    n_opts = sum(len(c.get("options") or []) for c in cats)

    omap = "".join(
        f'<div class="mrow"><a class="mcat" href="#cat-{e(c.get("n"))}"><span class="mk">{e(c.get("mark"))}</span>{e(c.get("name"))}</a>'
        f'<div class="mopts">{"".join(thumb(o, used) for o in c.get("options") or [])}</div></div>'
        for c in cats)

    verdicts = "".join(
        f'<li><span class="vb {VERDICT_CLS.get(v.get("verdict"), "v-unk")}">{e(v.get("verdict"))}</span>'
        f'<div><p class="vc">{e(v.get("claim"))}</p><p class="vs">{e(v.get("say"))}</p>'
        + ("<p class='vsrc'>" + " · ".join(f'<a href="{e(s.get("url"))}">{e(s.get("title") or s.get("url"))}</a>'
                                         for s in (v.get("sources") or [])[:3] if s.get("url")) + "</p>" if v.get("sources") else "")
        + "</div></li>"
        for v in d.get("verdicts") or [])

    principles = "".join(f'<li><b>{e(p.get("head"))}</b><span>{e(p.get("body"))}</span></li>' for p in d.get("principles") or [])

    sections = []
    for c in cats:
        qs = "".join(f"<li>{e(q)}</li>" for q in c.get("questions") or [])
        cards = "".join(option_card(o, used) for o in c.get("options") or [])
        sections.append(f'''<section class="band cat" id="cat-{e(c.get("n"))}"><div class="wrap">
  <h2><span class="mk">{e(c.get("mark"))}</span>{e(c.get("name"))}</h2>
  <div class="np"><div><h4>지금은</h4><p>{e(c.get("now"))}</p></div><div><h4>문제는</h4><p>{e(c.get("problem"))}</p></div></div>
  <div class="opts">{cards}</div>
  {compare_block(c, used)}
  <div class="qs"><h4>정해 주실 것</h4><ol>{qs}</ol></div>
</div></section>''')

    name_of = {o.get("id"): o.get("name") for c in cats for o in c.get("options") or []}
    combos = "".join(
        f'<tr><td class="cn">{e(cb.get("name"))}</td><td>{"<br>".join(e(p) + " " + e(name_of.get(p, "")) for p in cb.get("picks") or [])}</td>'
        f'<td>{e(cb.get("why"))}</td></tr>'
        for cb in d.get("combos") or [])

    g = d.get("gemini") or {}
    gacc = "".join(f"<li>{e(x)}</li>" for x in g.get("accepted") or [])
    grej = "".join(f'<li>{e(x.get("point"))} <span class="why">→ {e(x.get("why"))}</span></li>' for x in g.get("rejected") or [])

    nav = "".join(f'<a href="#cat-{e(c.get("n"))}">{e(c.get("mark"))} {e(c.get("name"))}</a>' for c in cats)
    today = date.today().strftime("%Y.%m.%d")

    page = f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>부사관 정복 개선 옵션</title>
<meta name="claude:search" content="육군 부사관 정복 디자인 공모전을 위한 토론용 개선 옵션 보고서. 정복 디자인, 상징 마크, 수장·계급 표시, 역사와 전통 네 부문마다 서너 개의 옵션을 이미지, 장단점, 법령 검토, 추천도와 함께 비교한다. 먼저 확인한 사실과 결정할 질문, 추천 조합이 함께 있다. 시안집, 옵션 비교표, 디자인 브리핑 문서.">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
/* VOICE work: 제안자와 함께 고르는 결정용 브리핑, 차분하고 정확하게
   IDEA 피복 시안집: 원단 견본 카드에 사양표가 붙은 군 피복 시안 묶음
   PICTURE 첫 화면의 옵션 지도: 부문 4줄 × 옵션 썸네일, 추천 옵션은 금색 테
   COLOUR 흰 바탕, 흑녹 머리 띠 #141C17, 암록 #34533F 작업색, 금 #B08A2E 강조
   TYPE Pretendard 하나로 굵기 대비, 제목 34~46px
   LAYOUT 랩톱: 머리 띠 아래 옵션 지도 전체 폭, 부문 절은 2열 카드 / 폰: 1열 */
:root{{color-scheme:light dark;--bg:light-dark(#FFFFFF,#0F1411);--ink:light-dark(#18201B,#E4E8E3);--mut:light-dark(#5A635C,#A3ACA5);--line:light-dark(#DCE0DB,#2A332D);--panel:light-dark(#F4F6F3,#161D19);--head:#141C17;--headink:#EEF1EC;--am:light-dark(#34533F,#7FA58C);--gold:light-dark(#9A7623,#D7B45C);--goldbg:light-dark(#F6EED8,#2B2615)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-padding-top:72px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Pretendard Variable",Pretendard,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;overflow-x:clip;word-break:keep-all}}
a{{color:inherit}}
img{{max-width:100%;display:block}}
.band{{padding:clamp(28px,4vw,56px) max(5vw,16px)}}
.wrap{{max-width:1240px;margin:0 auto}}
header.top{{background:var(--head);color:var(--headink);padding:clamp(28px,4vw,48px) max(5vw,16px) 28px}}
header.top h1{{font-size:clamp(32px,4.4vw,46px);line-height:1.1;letter-spacing:-.02em;margin:0 0 12px;font-weight:800;text-wrap:balance}}
header.top .ask{{font-size:17px;max-width:62ch;margin:0;color:#C9D1C8}}
header.top .meta{{margin-top:14px;font-size:14px;color:#9DA89F}}
.map{{background:var(--head);padding:4px max(5vw,16px) 36px}}
.mrow{{display:grid;grid-template-columns:200px minmax(0,1fr);gap:16px;align-items:stretch;padding:12px 0;border-top:1px solid #2C3830}}
.mcat{{color:var(--headink);text-decoration:none;font-weight:800;font-size:18px;display:flex;gap:10px;align-items:center}}
.mk{{color:#D7B45C;font-weight:800}}
.mopts{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}}
.th{{display:flex;flex-direction:column;background:#1D2721;border:1px solid #2F3B33;border-radius:10px;overflow:hidden;text-decoration:none;color:var(--headink)}}
.th.is-rec{{border-color:#D7B45C;box-shadow:0 0 0 1px #D7B45C inset}}
.tpic{{aspect-ratio:4/3;background:#EDEFEC;display:flex;align-items:center;justify-content:center}}
.tpic img{{width:100%;height:100%;object-fit:contain}}
.tcap{{padding:8px 10px;font-size:14px;line-height:1.35}}
.tcap b{{color:#D7B45C;margin-right:4px}}
nav.secs{{display:flex;gap:8px;flex-wrap:wrap;padding:12px max(5vw,16px);border-bottom:1px solid var(--line);background:var(--bg)}}
nav.secs a{{text-decoration:none;font-size:15px;padding:8px 12px;border:1px solid var(--line);border-radius:999px;min-height:40px;display:inline-flex;align-items:center}}
@media(min-width:900px){{nav.secs{{position:sticky;top:0;z-index:5}}}}
h2{{font-size:clamp(26px,3vw,34px);line-height:1.15;letter-spacing:-.02em;margin:0 0 18px;display:flex;gap:12px;align-items:baseline}}
h2 .mk{{color:var(--gold)}}
h3{{font-size:20px;margin:0;line-height:1.3}}
h4{{font-size:14px;margin:0 0 6px;color:var(--mut);font-weight:700}}
.facts{{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:40px}}
.vl{{list-style:none;margin:0;padding:0;display:grid;gap:14px}}
.vl li{{display:grid;grid-template-columns:88px minmax(0,1fr);gap:14px;padding-bottom:14px;border-bottom:1px solid var(--line)}}
.vb{{font-size:13px;font-weight:800;padding:4px 8px;border-radius:6px;text-align:center;align-self:start;white-space:nowrap}}
.v-yes{{background:light-dark(#E2EFE6,#1F3326);color:light-dark(#1E5A34,#9ED3AE)}}
.v-part{{background:var(--goldbg);color:var(--gold)}}
.v-no{{background:light-dark(#F6E1E0,#3A1D1C);color:light-dark(#9B2C27,#F0A39E)}}
.v-unk{{background:var(--panel);color:var(--mut)}}
.vc{{margin:0;font-weight:700}}
.vs{{margin:4px 0 0}}
.vsrc{{margin:6px 0 0;font-size:13px;color:var(--mut);overflow-wrap:anywhere}}
.pr{{list-style:none;margin:0;padding:0;display:grid;gap:12px}}
.pr li{{background:var(--panel);border-radius:10px;padding:14px 16px;display:grid;gap:4px}}
.pr b{{color:var(--am)}}
.cat{{border-top:1px solid var(--line)}}
.np{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px;margin-bottom:24px}}
.np p{{margin:0}}
.opts{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}}
.opt{{border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column;background:var(--bg)}}
.opt figure{{margin:0;border-bottom:1px solid var(--line)}}
.opt .frame{{position:relative;background:#EDEFEC;aspect-ratio:16/10;display:flex;align-items:center;justify-content:center}}
.opt figure.vec .frame{{background:#FFFFFF}}
.opt .frame img{{width:100%;height:100%;object-fit:contain}}
button.frame{{border:0;padding:0;margin:0;width:100%;cursor:zoom-in;font:inherit;color:inherit;display:flex}}
button.frame:focus-visible{{outline:3px solid var(--gold);outline-offset:-3px}}
.zhint{{position:absolute;left:10px;bottom:10px;font-size:12px;background:rgba(20,28,23,.78);color:#EEF1EC;padding:3px 8px;border-radius:5px}}
dialog.lb{{border:0;padding:0;background:#0F1411;color:#EEF1EC;max-width:min(1500px,98vw);width:98vw;border-radius:12px}}
dialog.lb::backdrop{{background:rgba(0,0,0,.82)}}
.lbbar{{display:flex;gap:12px;align-items:center;justify-content:space-between;padding:10px 14px}}
.lbbar p{{margin:0;font-size:15px}}
.lbbar button{{font:inherit;font-size:15px;min-height:44px;padding:0 16px;border-radius:8px;border:1px solid #3A463E;background:#1D2721;color:#EEF1EC;cursor:pointer;flex:none}}
.lbwrap{{overflow:auto;max-height:84vh;background:#FFFFFF}}
.lbwrap img{{width:max(100%,900px);height:auto}}
.ai{{position:absolute;right:10px;top:10px;font-size:12px;background:rgba(255,255,255,.88);color:#3B433D;padding:3px 8px;border-radius:5px}}
.opt figcaption{{font-size:13px;color:var(--mut);padding:8px 14px}}
.noimg{{color:var(--mut);font-size:14px;padding:30px}}
.cmp{{margin-top:26px}}
.cmpg{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:18px;margin-top:8px}}
.cf{{margin:0;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--bg)}}
.cf .frame{{position:relative;background:#F4F4F2;justify-content:center}}
.cf .frame img{{width:100%;height:auto;max-height:680px;object-fit:contain}}
.cf figcaption{{padding:10px 14px;font-size:15px;display:grid;gap:2px}}
.cf figcaption span{{color:var(--mut);font-size:14px}}
.otext{{padding:16px 18px 18px;display:flex;flex-direction:column;gap:10px}}
.ohead{{display:flex;gap:10px;align-items:center;flex-wrap:wrap}}
.oid{{font-weight:800;color:var(--gold);font-size:18px}}
.rec{{font-size:12px;font-weight:800;color:#1B140A;background:#D7B45C;padding:2px 8px;border-radius:999px}}
.stars{{margin-left:auto;color:var(--gold);letter-spacing:2px;white-space:nowrap}}
.stars .off{{color:var(--line)}}
.sum{{margin:0;font-weight:600}}
.pbs{{display:flex;gap:6px;flex-wrap:wrap}}
.pb{{font-size:12px;padding:3px 8px;border-radius:999px;border:1px solid var(--line);color:var(--mut)}}
.pb1,.pb2,.pb3,.pb4{{border-color:var(--am);color:var(--am)}}
.det{{margin:0;padding-left:18px}}
.det li{{margin:2px 0}}
.pc{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;background:var(--panel);border-radius:10px;padding:12px 14px}}
.pc ul{{margin:0;padding-left:16px;font-size:15px}}
.law{{margin:0;font-size:14px;color:var(--mut)}}
.law b{{color:var(--ink);margin-right:6px}}
.qs{{margin-top:26px;background:var(--goldbg);border-radius:12px;padding:16px 20px}}
.qs h4{{color:var(--gold)}}
.qs ol{{margin:0;padding-left:20px}}
.qs li{{margin:4px 0}}
.scroll{{overflow-x:auto}}
table{{border-collapse:collapse;width:100%;font-size:15px}}
th,td{{text-align:left;vertical-align:top;padding:10px 12px;border-bottom:1px solid var(--line)}}
th{{font-size:13px;color:var(--mut)}}
td.cn{{font-weight:800;white-space:nowrap}}
.why{{color:var(--mut)}}
.gm{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px}}
.gm ul{{margin:0;padding-left:18px}}
footer{{font-size:13px;color:var(--mut)}}
@media(max-width:900px){{.mopts{{grid-template-columns:repeat(2,minmax(0,1fr))}}.mrow{{grid-template-columns:1fr}}.opts,.facts{{grid-template-columns:1fr}}}}
@media(max-width:600px){{.np,.pc,.gm{{grid-template-columns:1fr}}.vl li{{grid-template-columns:1fr}}.vb{{justify-self:start}}table{{font-size:13px}}th,td{{padding:6px 4px}}}}
</style></head><body>
<header class="top"><div class="wrap">
<h1>부사관 정복 개선 옵션 — 토론용 보고</h1>
<p class="ask">4개 부문마다 방향이 서로 다른 옵션을 {n_opts}개 모았습니다. 부문별로 마음에 드는 옵션(또는 섞을 조합)과 아래 '정해 주실 것'에 답해 주시면, 그 결정으로 제출 자료를 만들겠습니다.</p>
<p class="meta">{today} · 금색 테 = 제가 추천하는 옵션 · 사진은 AI 콘셉트 이미지, 도식은 직접 그린 벡터</p>
</div></header>
<div class="map"><div class="wrap">{omap}</div></div>
<nav class="secs"><a href="#facts">먼저 확인한 사실</a>{nav}<a href="#combos">추천 조합</a><a href="#gemini">제미나이 검토</a></nav>
<section class="band" id="facts"><div class="wrap">
<h2>먼저 확인한 사실</h2>
<div class="facts"><ul class="vl">{verdicts}</ul>
<div><h4>드물게 입는 옷이라는 조건에서 나온 원칙</h4><ul class="pr">{principles}</ul></div></div>
</div></section>
{"".join(sections)}
<section class="band cat" id="combos"><div class="wrap">
<h2>추천 조합</h2>
<div class="scroll"><table><thead><tr><th>조합</th><th>고른 옵션</th><th>이유</th></tr></thead><tbody>{combos}</tbody></table></div>
</div></section>
<section class="band cat" id="gemini"><div class="wrap">
<h2>제미나이 검토에서 반영한 것과 뺀 것</h2>
<p>{e(g.get("summary"))}</p>
<div class="gm"><div><h4>반영</h4><ul>{gacc}</ul></div><div><h4>반영하지 않음</h4><ul>{grej}</ul></div></div>
</div></section>
<dialog class="lb" id="lb" aria-label="그림 크게 보기"><div class="lbbar"><p id="lbcap"></p><button type="button" id="lbx">닫기</button></div>
<div class="lbwrap"><img id="lbimg" alt=""></div></dialog>
<footer class="band"><div class="wrap">자료: 군인복제령(국가법령정보센터), 국방부·육군 공개 자료, 보도, 해외 군 공식 문서. 조사 노트는 저장소 research/v5, 옵션 원문은 proposal/v5_options에 있습니다. 사진은 생성형 AI로 만든 콘셉트 이미지이며 실제 사양이 아닙니다.</div></footer>
<script>{{
const lb=document.getElementById('lb'),im=document.getElementById('lbimg'),cp=document.getElementById('lbcap');
document.querySelectorAll('button.zoom').forEach(b=>b.addEventListener('click',()=>{{
  im.src=b.dataset.src;im.alt=b.dataset.cap||'';cp.textContent=b.dataset.cap||'';
  try{{lb.showModal()}}catch(err){{lb.setAttribute('open','')}}
}}));
document.getElementById('lbx').addEventListener('click',()=>lb.close());
lb.addEventListener('click',ev=>{{if(ev.target===lb)lb.close()}});
}}</script>
</body></html>'''
    os.makedirs(os.path.join(SITE, "img"), exist_ok=True)
    for fn in os.listdir(os.path.join(SITE, "img")):
        if fn not in used:
            os.remove(os.path.join(SITE, "img", fn))
    for fn in used:
        shutil.copy2(os.path.join(IMG_SRC, fn), os.path.join(SITE, "img", fn))
    open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(page)
    print("site:", os.path.join(SITE, "index.html"), "images:", len(used), "options:", n_opts)


if __name__ == "__main__":
    build()
