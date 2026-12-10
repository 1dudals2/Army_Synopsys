#!/usr/bin/env python3
"""개선 옵션 보고서 페이지 생성기(머리 글·목표·정한 것은 options.json의 meta·decisions에서).

  python3 proposal/v5_options/build_report.py
    읽음: proposal/v5_options/options.json, proposal/v5_options/img/<key>.(jpg|png)
    씀:   proposal/v5_options/site/index.html, site/img/<key>.webp  (아티팩트로 그대로 게시)

site/img에는 웹용 사본만 쓴다: 폭 1600px 이하(비율 유지), WebP(품질 88, method 6), 이름은 원본과 같은 stem.
원본 img/는 건드리지 않는다. Pillow나 WebP 지원이 없으면 원본을 그대로 복사한다.

페이지 순서: 머리 띠(meta.h1·ask) → 목표 띠(meta.goal 세 카드 + 부사관을 말하는 말 meta.phrases) → 옵션 지도
→ 차례 → 지금까지 정한 것(decisions + 남은 질문·확인해 주실 것) → 먼저 확인한 사실 → 부문 절 → 조합 → 제미나이 검토.
부문 절 순서: 지금은·문제는 → 원칙 상자(box, 자리 지도 그림 포함) → 분석 상자(analysis) → 옵션 카드 → 뺀 후보(dropped)
→ 함께 비교해 볼 그림 → 질문(대부분 정했으면 '남은 질문', 정한 줄은 차분하게) → 출처.
"""
import html
import json
import os
import re
import shutil
from datetime import date

try:  # 그림 비율·width/height 속성과 웹용 사본(WebP)용. 없으면 기본 틀과 원본 복사만 쓴다.
    from PIL import Image as _PIL, ImageOps as _PILOps, features as _PILF
except Exception:  # pragma: no cover
    _PIL = _PILOps = _PILF = None

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "site")
IMG_SRC = os.path.join(HERE, "img")
WEB_MAX_W = 1600  # site/img 사본의 최대 폭(px). 확대 보기 창(최대 1500px)에도 충분하다.
WEBP_Q = 88
WEBP_OK = bool(_PIL and _PILF and _PILF.check("webp"))

PROBLEMS = {
    1: "장교와 같은 옷 → 부사관다움",
    2: "근속이 안 보임",
    3: "색: 바탕 + 암록 포인트",
    4: "드물게 입는 옷",
    5: "남녀 표지 기준점",
}
VERDICT_CLS = {"사실": "v-yes", "일부 사실": "v-part", "사실 아님": "v-no", "확인 못 함": "v-unk"}
BY_CLS = {"제안자": "by-p", "참모(위임)": "by-s", "규정": "by-r"}  # 지금까지 정한 것: 누가 정했나
STALE = "고치기 전 그림"  # 그림 메모가 이 말로 시작하면 그림 위에 표시를 붙인다.
QRE = re.compile(r"^(Q\d+)\s+(.*)$", re.S)
CREF = re.compile(r"(?<![0-9A-Za-z#])(C\d{1,2})(?![0-9A-Za-z])")
FACT_IDS = set()  # build()에서 채움: 본문의 (C8) 같은 번호를 '먼저 확인한 사실'로 잇는다.


def e(t):
    return html.escape(str(t if t is not None else ""), quote=True)


def t(s):
    """본문 글: 이스케이프한 뒤 사실 번호(C1~)를 사실 목록 링크로 바꾼다."""
    out = e(s)
    if FACT_IDS:
        out = CREF.sub(lambda m: f'<a class="cref" href="#fact-{m.group(1)}">{m.group(1)}</a>'
                       if m.group(1) in FACT_IDS else m.group(1), out)
    return out


def short_name(name):
    """긴 옵션 이름은 ' — ' 앞까지만(지도·조합 표용)."""
    return str(name or "").split(" — ")[0]


def find_img(key):
    for ext in ("jpg", "png", "webp"):
        p = os.path.join(IMG_SRC, f"{key}.{ext}")
        if os.path.exists(p):
            return f"{key}.{ext}"
    return None


_DIM = {}


def img_dim(fn):
    """원본 그림의 (폭, 높이). EXIF 회전(5~8)이 있으면 바꿔서, 브라우저가 보이는 방향으로."""
    if fn not in _DIM:
        wh = None
        if _PIL is not None:
            try:
                with _PIL.open(os.path.join(IMG_SRC, fn)) as im:
                    wh = im.size[::-1] if im.getexif().get(0x0112) in (5, 6, 7, 8) else im.size
            except Exception:
                wh = None
        _DIM[fn] = wh
    return _DIM[fn]


def is_tall(fn):
    wh = img_dim(fn)
    return bool(wh) and wh[1] > wh[0] * 1.2


def web_name(fn):
    """site/img 안의 이름: WebP를 쓸 수 있으면 같은 stem의 .webp, 아니면 원본 이름."""
    return os.path.splitext(fn)[0] + ".webp" if WEBP_OK else fn


def web_src(fn):
    return f"img/{e(web_name(fn))}"


def fit_w(wh):
    """웹용 사본 크기: 폭이 WEB_MAX_W보다 크면 비율을 지켜 줄인다(원본 복사일 때는 그대로)."""
    w, h = wh
    if WEBP_OK and w > WEB_MAX_W:
        return WEB_MAX_W, max(1, round(h * WEB_MAX_W / w))
    return w, h


def wh_attr(fn):
    wh = img_dim(fn)
    if not wh:
        return ""
    w, h = fit_w(wh)
    return f' width="{w}" height="{h}"'


def write_web(fn, dst_dir):
    """img/<fn> → site/img/<web_name(fn)>: 폭을 줄이고(LANCZOS) WebP로 쓴다. 원본은 그대로 둔다."""
    src, dst = os.path.join(IMG_SRC, fn), os.path.join(dst_dir, web_name(fn))
    if not WEBP_OK:
        shutil.copy2(src, dst)
        return
    with _PIL.open(src) as im0:
        icc = im0.info.get("icc_profile")
        im = _PILOps.exif_transpose(im0)
        alpha = im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info
        im = im.convert("RGBA" if alpha else "RGB")
        size = fit_w(im.size)
        if size != im.size:
            im = im.resize(size, _PIL.Resampling.LANCZOS)
        im.save(dst, "WEBP", quality=WEBP_Q, method=6, **({"icc_profile": icc} if icc else {}))


def stars(n):
    n = max(0, min(3, int(n or 0)))
    return f'<span class="stars" aria-label="추천도 {n}/3">{"★" * n}<span class="off">{"★" * (3 - n)}</span></span>'


def zcap(cap, photo):
    """확대 보기 창에 쓰는 설명(사진이면 'AI 콘셉트 이미지'를 앞에)."""
    return ("AI 콘셉트 이미지 · " if photo else "") + str(cap or "")


def zrow(fn, cap, photo):
    """그림 아래 작은 줄: AI 표시와 '크게 보기' 단추. 그림 위에는 아무것도 덮지 않는다."""
    zc = e(zcap(cap, photo))
    ai = '<span class="ai">AI 콘셉트 이미지</span>' if photo else ""
    return (f'<span class="zrow">{ai}<button type="button" class="zoom zlink" data-src="{web_src(fn)}" data-cap="{zc}" '
            f'aria-label="크게 보기: {e(cap)}">크게 보기</button></span>')


def img_block(im, used):
    fn = find_img(im.get("key", ""))
    cap = e(im.get("caption"))
    note = im.get("note") or ""
    stale = note.startswith(STALE)
    nt = f'<span class="inote{" is-stale" if stale else ""}">{t(note)}</span>' if note else ""
    ai = im.get("kind") == "photo"
    if not fn:
        return f'<figure class="ph"><div class="noimg">그림 준비 중</div><figcaption>{cap}{nt}</figcaption></figure>'
    used.add(fn)
    cls = ("photo" if ai else "vec") + (" tall" if is_tall(fn) else "")
    return (f'<figure class="{cls}"><button type="button" class="frame zoom" data-src="{web_src(fn)}" '
            f'data-cap="{e(zcap(im.get("caption"), ai))}" aria-label="크게 보기: {cap}">'
            f'<img src="{web_src(fn)}" alt="{cap}"{wh_attr(fn)} loading="lazy"></button>'
            f'<figcaption>{cap}{nt}{zrow(fn, im.get("caption"), ai)}</figcaption></figure>')


def src_parts(s):
    """옵션·부문 출처는 tag가 따로, 판정 출처는 제목 앞에 '[꼬리표]'가 붙어 있다."""
    tag, title = s.get("tag") or "", s.get("title") or ""
    if not tag and title.startswith("[") and "]" in title:
        tag, title = title[: title.index("]") + 1], title[title.index("]") + 1:].strip()
    return tag, title, s.get("url") or ""


def src_link(s):
    tag, title, url = src_parts(s)
    if url.startswith(("http://", "https://")):
        link = f'<a href="{e(url)}" rel="noopener">{e(title or url)}</a>'
    else:
        link = e(title or url)
    return (f'<span class="stag">{e(tag)}</span> ' if tag else "") + link


def sources_block(srcs, label):
    items = [f"<li>{src_link(s)}</li>" for s in srcs or [] if s.get("title") or s.get("url")]
    if not items:
        return ""
    return f'<details class="src"><summary>{e(label)} {len(items)}개</summary><ul>{"".join(items)}</ul></details>'


def option_card(o, used):
    ims = (o.get("images") or [])[:3]
    imgs = "".join(img_block(im, used) for im in ims)
    det = "".join(f"<li>{t(d)}</li>" for d in o.get("details") or [])
    pros = "".join(f"<li>{t(d)}</li>" for d in o.get("pros") or [])
    cons = "".join(f"<li>{t(d)}</li>" for d in o.get("cons") or [])
    solves = "".join(f'<span class="pb pb{int(s)}">문제 {int(s)} · {e(PROBLEMS.get(int(s), ""))}</span>'
                     for s in o.get("solves") or [] if str(s).isdigit() and int(s) in PROBLEMS)
    rec = '<span class="rec">추천</span>' if o.get("recommended") else ""
    two = " two" if len(ims) > 1 else ""  # 그림 두 장 카드는 2열 화면에서 두 줄을 차지(옆 카드 빈칸 방지)
    return f'''<article class="opt{two}" id="opt-{e(o.get("id"))}">
  <div class="ofigs n{len(ims)}">{imgs}</div>
  <div class="otext">
    <div class="ohead"><span class="oid">{e(o.get("id"))}</span><h3>{e(o.get("name"))}</h3>{rec}{stars(o.get("stars"))}</div>
    <p class="sum">{t(o.get("summary"))}</p>
    <div class="pbs">{solves}</div>
    <ul class="det">{det}</ul>
    <div class="pc"><div><h4>좋은 점</h4><ul>{pros}</ul></div><div><h4>걸리는 점</h4><ul>{cons}</ul></div></div>
    <p class="law"><b>법령</b> {t(o.get("law"))}</p>
    {sources_block(o.get("sources"), "출처")}
  </div>
</article>'''


def lead_label(s):
    """'3E 가슴: 자리는 …'처럼 짧은 머리말이 있으면 굵게."""
    s = str(s or "")
    i = s.find(": ")
    if 0 < i <= 16:
        return f"<b>{t(s[:i])}</b> {t(s[i + 2:])}"
    return t(s)


def box_block(c, used):
    """부문 원칙 상자: c["box"] = {title, items[], figures[]?}. 본문에서 '원칙 상자 2'처럼 번호로 부르므로 번호 목록.
    figures(자리 지도 등)는 목록 아래에 비교 그림과 같은 틀로 크게 보인다."""
    b = c.get("box") or {}
    items = "".join(f"<li>{lead_label(x)}</li>" for x in b.get("items") or [])
    if not items:
        return ""
    figs = "".join(cf_figure(im, used) for im in b.get("figures") or [])
    figs = f'<div class="cmpg bxf">{figs}</div>' if figs else ""
    return f'<div class="box"><h4>{e(b.get("title") or "원칙")}</h4><ol>{items}</ol>{figs}</div>'


def analysis_block(c):
    """부문 분석 상자: c["analysis"] = {title, items[]}. 제안자 질문에 답하는 짧은 분석('뜻: …'처럼 머리말 굵게)."""
    a = c.get("analysis") or {}
    items = "".join(f"<li>{lead_label(x)}</li>" for x in a.get("items") or [])
    if not items:
        return ""
    return f'<div class="box an"><h4>{e(a.get("title") or "분석")}</h4><ul>{items}</ul></div>'


def dropped_block(c):
    """후보에서 뺀 것: c["dropped"] = [{id, name, why}]. 접어 둔 짧은 목록."""
    rows = []
    for x in c.get("dropped") or []:
        rows.append(f'<li><span class="did">{e(x.get("id"))}</span> <b>{e(x.get("name"))}</b>'
                    f'<span class="dwhy">{t(x.get("why"))}</span></li>')
    if not rows:
        return ""
    return (f'<details class="drop"><summary>뺀 후보 {len(rows)}개 <span>(제안자 의견·검토 반영)</span></summary>'
            f'<ul>{"".join(rows)}</ul></details>')


def cf_figure(im, used):
    """비교 그림·자리 지도 한 장: {key, caption, note?, kind?}. 그림이 없으면 빈 문자열."""
    fn = find_img(im.get("key", ""))
    if not fn:
        return ""
    used.add(fn)
    cap, note = e(im.get("caption")), im.get("note") or ""
    photo = im.get("kind", "photo") == "photo"
    return (f'<figure class="cf"><button type="button" class="frame zoom" data-src="{web_src(fn)}" '
            f'data-cap="{e(zcap(im.get("caption"), photo))}" aria-label="크게 보기: {cap}">'
            f'<img src="{web_src(fn)}" alt="{cap}"{wh_attr(fn)} loading="lazy"></button>'
            f'<figcaption><b>{cap}</b>{"<span>" + t(note) + "</span>" if note else ""}'
            f'{zrow(fn, im.get("caption"), photo)}</figcaption></figure>')


def compare_block(c, used):
    """부문 안 '함께 비교해 볼 사진' 줄: c["compare"] = [{key, caption, note?, kind?}]. 비율을 지키며 크게 보인다."""
    figs = [f for f in (cf_figure(im, used) for im in c.get("compare") or []) if f]
    if not figs:
        return ""
    return f'<div class="cmp"><h4>함께 비교해 볼 그림</h4><div class="cmpg">{"".join(figs)}</div></div>'


def question_li(q, done=False):
    """'Q1 바탕색 — 가) … 참모 의견: 나).' → 번호 · 본문 · 참모 의견 줄. done이면 정한 줄(차분하게, 의견 줄 없음)."""
    q = str(q or "")
    if done:
        m = QRE.match(q)
        qn, body = (m.group(1), m.group(2)) if m else ("", q)
        return f'<li class="qd"><b class="qn">{e(qn)}</b><div><span class="qb">{t(body)}</span></div></li>'
    m = QRE.match(q)
    qn, body = (m.group(1), m.group(2)) if m else ("", q)
    op = ""
    if "참모 의견:" in body:
        body, op = body.rsplit("참모 의견:", 1)
        body, op = body.rstrip(), op.strip()
    oph = f'<span class="qop"><b>참모 의견</b> {t(op)}</span>' if op else ""
    return f'<li><b class="qn">{e(qn)}</b><div><span class="qb">{t(body)}</span>{oph}</div></li>'


def is_open(q):
    """아직 답을 기다리는 질문: '참모 의견:'이 붙은 줄(정한 줄은 '결정(…)'·'참모 결정:'·'규정대로:'로 씀)."""
    return "참모 의견:" in str(q or "")


def q_head(q):
    """'Q1 4T(…)를 넣을지 — 가) …' → ('Q1', '4T(…)를 넣을지')."""
    q = str(q or "")
    m = QRE.match(q)
    qn, body = (m.group(1), m.group(2)) if m else ("", q)
    return qn, body.split(" — ")[0].strip()


def questions_block(c):
    """부문 질문 상자. 정한 줄이 절반을 넘으면 제목을 '남은 질문'으로 바꾸고, 정한 줄은 아래에 차분하게 둔다."""
    qs = [str(q) for q in c.get("questions") or []]
    if not qs:
        return ""
    open_q = [q for q in qs if is_open(q)]
    done = [q for q in qs if not is_open(q)]
    if len(done) * 2 <= len(qs):
        return f'<div class="qs"><h4>정해 주실 것</h4><ol class="ql">{"".join(question_li(q) for q in qs)}</ol></div>'
    dq = f'<ol class="ql qdone">{"".join(question_li(q, done=True) for q in done)}</ol>'
    if open_q:
        oq = "".join(question_li(q) for q in open_q)
        return (f'<div class="qs"><h4>남은 질문 {len(open_q)}개 · 나머지 {len(done)}개는 정함</h4><ol class="ql">{oq}</ol>'
                f'<p class="qdh">정한 것</p>{dq}</div>')
    return f'<div class="qs alldone"><h4>남은 질문 없음 · {len(done)}개 모두 정함</h4>{dq}</div>'


def phrases_block(meta):
    """부사관을 말하는 말: 제안자의 말을 먼저, 나머지는 출처를 작게. 조용한 칩."""
    ph = [p for p in meta.get("phrases") or [] if p.get("text")]
    if not ph:
        return ""
    ph = sorted(ph, key=lambda p: 0 if p.get("by") == "제안자" else 1)  # 안정 정렬: 같은 무리 안의 순서는 그대로
    chips = "".join(f'<li{" class=mine" if p.get("by") == "제안자" else ""}><span class="pt">{e(p.get("text"))}</span>'
                    f'<small>{e(p.get("by"))}</small></li>' for p in ph)
    note = f'<p class="pnote">{t(meta.get("phrases_note"))}</p>' if meta.get("phrases_note") else ""
    return f'<div class="phr"><h3>부사관을 말하는 말</h3><ul class="chips">{chips}</ul>{note}</div>'


def goal_block(meta):
    """목표 띠: 머리 띠 바로 아래. 머리말 · 본문 · 세 카드('뽑힘 — …') · 출처 · 부사관을 말하는 말."""
    g = meta.get("goal") or {}
    if not g.get("body"):
        return ""
    cards = []
    for p in g.get("points") or []:
        h, _, b = str(p).partition(" — ")
        if not b:
            h, b = "", str(p)
        cards.append(f'<li><b class="gh">{e(h)}</b><span>{t(b)}</span></li>')
    return (f'<section class="goal" id="goal" aria-label="{e(g.get("head") or "목표")}"><div class="wrap">'
            f'<p class="gk">{e(g.get("head") or "이 제안의 목표")}</p>'
            f'<p class="gbody">{t(g.get("body"))}</p>'
            f'<ol class="gpts">{"".join(cards)}</ol>'
            f'{sources_block(g.get("sources"), "목표 출처")}'
            f'{phrases_block(meta)}</div></section>')


def decisions_block(d):
    """지금까지 정한 것: 부문 · 질문 · 결정 · 누가 표와, 아직 남은 질문·확인해 주실 것."""
    rows = d.get("decisions") or []
    if not rows:
        return ""
    trs, prev, cnt = [], None, {}
    for r in rows:
        cat, by = str(r.get("cat") or ""), str(r.get("by") or "")
        cnt[by] = cnt.get(by, 0) + 1
        gs = ' class="gs"' if prev is not None and cat != prev else ""
        prev = cat
        trs.append(f'<tr{gs}><td class="dc">{e(cat)}</td><td class="dq">{e(r.get("q"))}</td>'
                   f'<td class="dp">{t(r.get("pick"))}</td>'
                   f'<td class="db"><span class="by {BY_CLS.get(by, "by-r")}">{e(by)}</span></td></tr>')
    tally = " · ".join(f"{e(k)} {v}" for k, v in cnt.items())
    left = []
    for c in d.get("categories") or []:
        for q in c.get("questions") or []:
            if is_open(q):
                qn, head = q_head(q)
                op = str(q).rsplit("참모 의견:", 1)[1].strip().split(" ")[0].rstrip(".")
                left.append(f'<li><a href="#cat-{e(c.get("n"))}"><b>{e(c.get("mark"))} {e(qn)}</b> {e(head)}</a>'
                            + (f' <span class="lop">참모 의견 {e(op)}</span>' if op else "") + "</li>")
    conf = "".join(f'<li><a href="{e(x.get("href") or "#")}">{e(x.get("text"))}</a></li>'
                   for x in (d.get("meta") or {}).get("confirm") or [] if x.get("text"))
    box = (f'<h3>남은 질문 {len(left)}개</h3><ul>{"".join(left)}</ul>' if left else "<h3>남은 질문 없음</h3>")
    box += f'<h3>확인해 주실 것</h3><ul>{conf}</ul>' if conf else ""
    return f'''<section class="band" id="decisions"><div class="wrap">
<h2>지금까지 정한 것</h2>
<p class="dsum">{len(rows)}줄 · {tally}. '참모(위임)'은 제안자가 맡겨 참모가 정한 것, '규정'은 지금 규정을 그대로 따른 것입니다.</p>
<div class="left">{box}</div>
<div class="scroll"><table class="dec"><thead><tr><th>부문</th><th>질문</th><th>결정</th><th>누가</th></tr></thead><tbody>{"".join(trs)}</tbody></table></div>
</div></section>'''


def thumb(o, used):
    ims = o.get("images") or []
    fn = find_img(ims[0]["key"]) if ims else None
    if fn:
        used.add(fn)
        tall = ' class="tall"' if is_tall(fn) else ""
        pic = f'<img src="{web_src(fn)}" alt=""{wh_attr(fn)}{tall} loading="lazy">'
    else:
        pic = '<span class="noimg">그림 준비 중</span>'
    rec = " is-rec" if o.get("recommended") else ""
    return (f'<a class="th{rec}" href="#opt-{e(o.get("id"))}"><span class="tpic">{pic}</span>'
            f'<span class="tcap"><b>{e(o.get("id"))}</b> {e(short_name(o.get("name")))}</span></a>')


def build():
    d = json.load(open(os.path.join(HERE, "options.json"), encoding="utf-8"))
    FACT_IDS.clear()
    FACT_IDS.update(str(v.get("id")) for v in d.get("verdicts") or [] if v.get("id"))
    used = set()
    cats = d.get("categories") or []
    n_opts = sum(len(c.get("options") or []) for c in cats)
    meta = d.get("meta") or {}

    omap = "".join(
        f'<div class="mrow"><a class="mcat" href="#cat-{e(c.get("n"))}"><span class="mk">{e(c.get("mark"))}</span>{e(c.get("name"))}</a>'
        f'<div class="mopts">{"".join(thumb(o, used) for o in c.get("options") or [])}</div></div>'
        for c in cats)

    verdicts = "".join(
        f'<li id="fact-{e(v.get("id"))}"><div class="vcol"><span class="vid">{e(v.get("id"))}</span>'
        f'<span class="vb {VERDICT_CLS.get(v.get("verdict"), "v-unk")}">{e(v.get("verdict"))}</span></div>'
        f'<div><p class="vc">{e(v.get("claim"))}</p><p class="vs">{t(v.get("say"))}</p>'
        + ("<p class='vsrc'>" + " · ".join(f'<a href="{e(s.get("url"))}" rel="noopener">{e(s.get("title") or s.get("url"))}</a>'
                                         for s in (v.get("sources") or [])[:3]
                                         if str(s.get("url") or "").startswith(("http://", "https://"))) + "</p>"
           if v.get("sources") else "")
        + "</div></li>"
        for v in d.get("verdicts") or [])

    principles = "".join(f'<li><b>{e(p.get("head"))}</b><span>{t(p.get("body"))}</span></li>' for p in d.get("principles") or [])
    legend = (f'<p class="legend"><b>출처 꼬리표</b> {e(meta.get("tags"))}</p>' if meta.get("tags") else "")

    sections = []
    for c in cats:
        cards = "".join(option_card(o, used) for o in c.get("options") or [])
        solo = " solo" if len(c.get("options") or []) == 2 else ""  # 2장뿐이면 2열 쌓기에 큰 빈칸이 생겨 한 줄에 한 장
        sections.append(f'''<section class="band cat" id="cat-{e(c.get("n"))}"><div class="wrap">
  <h2><span class="mk">{e(c.get("mark"))}</span>{e(c.get("name"))}</h2>
  <div class="np"><div><h4>지금은</h4><p>{t(c.get("now"))}</p></div><div><h4>문제는</h4><p>{t(c.get("problem"))}</p></div></div>
  {box_block(c, used)}
  {analysis_block(c)}
  <div class="opts{solo}">{cards}</div>
  {dropped_block(c)}
  {compare_block(c, used)}
  {questions_block(c)}
  {sources_block(c.get("sources"), "이 부문 출처")}
</div></section>''')

    name_of = {o.get("id"): short_name(o.get("name")) for c in cats for o in c.get("options") or []}
    combos = "".join(
        f'<tr><td class="cn">{e(cb.get("name"))}</td><td class="cp" data-l="고른 옵션">{"<br>".join("<b>" + e(p) + "</b> " + e(name_of.get(p, "")) for p in cb.get("picks") or [])}</td>'
        f'<td class="cw" data-l="이유">{t(cb.get("why"))}</td></tr>'
        for cb in d.get("combos") or [])

    g = d.get("gemini") or {}
    gacc = "".join(f"<li>{e(x)}</li>" for x in g.get("accepted") or [])
    grej = "".join(f'<li>{e(x.get("point"))} <span class="why">→ {e(x.get("why"))}</span></li>' for x in g.get("rejected") or [])
    n_acc, n_rej = len(g.get("accepted") or []), len(g.get("rejected") or [])

    nav = "".join(f'<a href="#cat-{e(c.get("n"))}">{e(c.get("mark"))} {e(c.get("name"))}</a>' for c in cats)
    today = date.today().strftime("%Y.%m.%d")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(meta.get("date") or "")):
        today = str(meta["date"]).replace("-", ".")
    combos_l = d.get("combos") or []
    final = combos_l[0] if combos_l and combos_l[0].get("name") == "최종안" else None
    combo_h = "최종안 조합" if final else "추천 조합"
    recs = {o.get("id") for c in cats for o in c.get("options") or [] if o.get("recommended")}
    rec_label = "최종안에 넣은 옵션" if final and recs == set(final.get("picks") or []) else "제가 추천하는 옵션"
    h1 = meta.get("h1") or "부사관 정복 개선 옵션 — 토론용 보고"
    ask = meta.get("ask") or (f"4개 부문마다 방향이 서로 다른 옵션을 {n_opts}개 모았습니다. 부문별로 마음에 드는 옵션(또는 섞을 조합)과 "
                              "아래 '정해 주실 것'에 답해 주시면, 그 결정으로 제출 자료를 만들겠습니다.")

    page = f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(short_name(h1))}</title>
<meta name="claude:search" content="육군 부사관 정복 개선 아이디어 공모를 위한 개선안 보고서(4라운드 결정 반영). 가장 큰 목표는 부사관 지원·선발 확대, 장교와의 차별화, 부사관의 정체성·역사·자부심이다. 정복 디자인, 상징 마크, 수장·계급 표시, 역사와 전통 정체성·상징성 네 부문의 옵션을 이미지, 장단점, 법령 검토와 함께 보인다. 흑색 부사관 정복과 암록 칼라·견장대, 팔각 기둥 가슴 핀, 양 소매 근속 수장과 3년마다 바꾸는 정근장, 미 육군식 여군 규칙, 부사관 정체성 지도·역사·상징·전통을 다룬다. 지금까지 정한 것, 먼저 확인한 사실, 최종안 조합이 함께 있다. 시안집, 결정 기록, 디자인 브리핑 문서.">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
/* VOICE work: 제안자와 함께 고르는 결정용 브리핑, 차분하고 정확하게
   IDEA 피복 시안집: 원단 견본 카드에 사양표가 붙은 군 피복 시안 묶음
   PICTURE 첫 화면: 머리 띠 → 목표 띠(세 카드, 금 윗줄·암록 머리말) → 옵션 지도(부문 4줄 × 썸네일, 최종안 옵션은 금색 테)
   COLOUR 흰 바탕, 흑녹 머리 띠 #141C17, 암록 #2A5034(육군 공식 상징색) 작업색, 금 #B08A2E 강조
   TYPE Pretendard 하나로 굵기 대비, 제목 34~46px
   LAYOUT 랩톱: 머리 띠 아래 옵션 지도 전체 폭, 부문 절은 2열 카드 / 폰: 1열 */
:root{{color-scheme:light dark;--bg:light-dark(#FFFFFF,#0F1411);--ink:light-dark(#18201B,#E4E8E3);--mut:light-dark(#5A635C,#A3ACA5);--line:light-dark(#DCE0DB,#2A332D);--panel:light-dark(#F4F6F3,#161D19);--head:#141C17;--headink:#EEF1EC;--am:light-dark(#2A5034,#7FA58C);--gold:light-dark(#9A7623,#D7B45C);--goldbg:light-dark(#F6EED8,#2B2615)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-padding-top:72px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Pretendard Variable",Pretendard,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;overflow-x:clip;word-break:keep-all;overflow-wrap:break-word}}
a{{color:inherit}}
img{{max-width:100%;display:block}}
.band{{padding:clamp(28px,4vw,56px) max(5vw,16px)}}
.wrap{{max-width:1240px;margin:0 auto}}
header.top{{background:var(--head);color:var(--headink);padding:clamp(28px,4vw,48px) max(5vw,16px) 28px}}
header.top h1{{font-size:clamp(32px,4.4vw,46px);line-height:1.1;letter-spacing:-.02em;margin:0 0 12px;font-weight:800;text-wrap:balance}}
header.top .ask{{font-size:17px;max-width:62ch;margin:0;color:#C9D1C8}}
header.top .meta{{margin-top:14px;font-size:14px;color:#9DA89F}}
.map{{background:var(--head);padding:4px max(5vw,16px) 36px}}
.mlab{{margin:0;padding:18px 0 8px;color:#C9D1C8;font-size:14px;font-weight:700}}
.goal{{background:light-dark(#EEF3EF,#1A271F);border-bottom:1px solid var(--line);padding:clamp(24px,3.4vw,44px) max(5vw,16px)}}
.gk{{margin:0 0 6px;font-size:14px;font-weight:800;letter-spacing:.04em;color:var(--gold)}}
.gbody{{margin:0;font-size:clamp(19px,2.1vw,23px);line-height:1.55;font-weight:650;max-width:60ch;text-wrap:pretty}}
.gpts{{list-style:none;margin:20px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}}
.gpts li{{background:var(--bg);border:1px solid var(--line);border-top:4px solid var(--gold);border-radius:12px;padding:14px 16px 16px;display:grid;gap:6px;align-content:start}}
.gh{{font-size:21px;font-weight:800;color:var(--am);line-height:1.2}}
.gpts span{{font-size:15px}}
.goal details.src{{margin-top:10px}}
.phr{{margin-top:20px;padding-top:16px;border-top:1px solid var(--line)}}
.phr h3{{font-size:16px;color:var(--am);margin:0 0 10px}}
.chips{{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:8px}}
.chips li{{display:inline-flex;flex-direction:column;border:1px solid var(--line);background:var(--bg);border-radius:10px;padding:6px 12px 7px;max-width:100%}}
.chips li.mine{{border-color:color-mix(in srgb,var(--gold) 60%,var(--line))}}
.chips .pt{{font-weight:700;font-size:15px;line-height:1.4}}
.chips small{{font-size:12px;line-height:1.4;color:var(--mut)}}
.pnote{{margin:10px 0 0;font-size:13px;color:var(--mut)}}
.dsum{{margin:0 0 14px;color:var(--mut);font-size:15px}}
.left{{background:var(--goldbg);border-radius:12px;padding:14px 18px;margin:0 0 18px;display:grid;gap:6px}}
.left h3{{font-size:15px;color:var(--gold);margin:4px 0 0}}
.left ul{{margin:0;padding-left:18px;display:grid;gap:4px}}
.left a{{text-decoration:none;border-bottom:1px solid color-mix(in srgb,currentColor 35%,transparent)}}
.left b{{color:var(--gold);margin-right:4px}}
.lop{{font-size:14px;color:var(--am);font-weight:700}}
table.dec td.dc{{white-space:nowrap;font-weight:800;color:var(--gold);width:3.2em;font-size:17px;line-height:1.4}}
table.dec td.dq{{font-weight:700;width:13em}}
table.dec td.db{{white-space:nowrap;width:7.5em}}
table.dec tr.gs td{{border-top:2px solid var(--line)}}
.by{{display:inline-block;font-size:13px;font-weight:800;padding:2px 9px;border-radius:999px;white-space:nowrap}}
.by-p{{background:var(--goldbg);color:var(--gold)}}
.by-s{{background:light-dark(#E2EFE6,#1F3326);color:var(--am)}}
.by-r{{background:var(--panel);color:var(--mut);border:1px solid var(--line)}}
.qdh{{margin:14px 0 6px;font-size:14px;font-weight:700;color:var(--mut)}}
.qs.alldone{{background:var(--panel)}}
.qs.alldone h4{{color:var(--am)}}
.qdone li{{font-size:15px}}
.qdone .qn{{color:var(--mut)}}
.mrow{{display:grid;grid-template-columns:180px minmax(0,1fr);gap:16px;align-items:stretch;padding:12px 0;border-top:1px solid #2C3830}}
.mcat{{color:var(--headink);text-decoration:none;font-weight:800;font-size:18px;display:flex;gap:10px;align-items:center}}
.mk{{color:#D7B45C;font-weight:800}}
.mopts{{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:12px}}
.th{{display:flex;flex-direction:column;background:#1D2721;border:1px solid #2F3B33;border-radius:10px;overflow:hidden;text-decoration:none;color:var(--headink)}}
.th.is-rec{{border-color:#D7B45C;box-shadow:0 0 0 1px #D7B45C inset}}
.tpic{{aspect-ratio:4/3;background:#EDEFEC;display:flex;align-items:center;justify-content:center;overflow:hidden}}
.tpic img{{width:100%;height:100%;object-fit:contain}}
.tpic img.tall{{object-fit:cover;object-position:50% 25%}}
.tpic .noimg{{padding:10px;font-size:13px;color:#5A635C}}
.tcap{{padding:8px 10px;font-size:14px;line-height:1.35;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}}
.tcap b{{color:#D7B45C;margin-right:4px}}
nav.secs{{display:flex;gap:8px;flex-wrap:wrap;padding:12px max(5vw,16px);border-bottom:1px solid var(--line);background:var(--bg)}}
nav.secs a{{text-decoration:none;font-size:15px;padding:8px 12px;border:1px solid var(--line);border-radius:999px;min-height:40px;display:inline-flex;align-items:center}}
@media(min-width:900px){{nav.secs{{position:sticky;top:0;z-index:5}}}}
h2{{font-size:clamp(26px,3vw,34px);line-height:1.15;letter-spacing:-.02em;margin:0 0 18px;display:flex;gap:12px;align-items:baseline}}
h2 .mk{{color:var(--gold)}}
h3{{font-size:20px;margin:0;line-height:1.3}}
h4{{font-size:14px;margin:0 0 6px;color:var(--mut);font-weight:700}}
.facts{{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:40px}}
.legend{{margin:0 0 18px;font-size:14px;color:var(--mut)}}
.legend b{{color:var(--ink);margin-right:6px}}
.vl{{list-style:none;margin:0;padding:0;display:grid;gap:14px}}
.vl li{{display:grid;grid-template-columns:88px minmax(0,1fr);gap:14px;padding-bottom:14px;border-bottom:1px solid var(--line)}}
.vcol{{display:flex;flex-direction:column;gap:6px;align-items:stretch}}
.vid{{font-weight:800;color:var(--gold);font-size:15px;line-height:1.2}}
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
a.cref{{color:var(--am);font-weight:700;text-decoration:none;border-bottom:1px dotted currentColor}}
.cat{{border-top:1px solid var(--line)}}
.np{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px;margin-bottom:24px}}
.np p{{margin:0}}
.box{{margin:0 0 24px;border:1px solid var(--line);border-left:4px solid var(--am);border-radius:12px;padding:14px 18px 16px;background:var(--panel)}}
.box h4{{color:var(--am);font-size:15px;margin-bottom:8px}}
.box ol{{margin:0;padding-left:22px;display:grid;gap:8px}}
.box li::marker{{color:var(--am);font-weight:800}}
.box li b{{margin-right:4px}}
.opts.mas{{grid-auto-rows:4px;row-gap:0;align-items:start}}
.opts.mas>.opt{{margin-bottom:22px}}
.box ul{{margin:0;padding-left:20px;display:grid;gap:8px}}
.box .bxf{{margin-top:16px}}
.box.an{{border-left-color:var(--gold)}}
.box.an h4{{color:var(--gold)}}
.box.an li::marker{{color:var(--gold)}}
.opts{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}}
.opt.two{{grid-row:span 2}}
.ofigs{{display:contents}}
.opts.solo{{grid-template-columns:minmax(0,1fr)}}
.opts.solo>.opt.two{{grid-row:auto}}
.opts.solo .ofigs{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border-bottom:1px solid var(--line)}}
.opts.solo .ofigs.n1{{grid-template-columns:minmax(0,620px);justify-content:center}}
.opts.solo .ofigs.n2{{grid-template-columns:repeat(2,minmax(0,1fr))}}
.opts.solo .ofigs figure{{border-bottom:0;border-right:1px solid var(--line)}}
.opts.solo .ofigs figure:last-child{{border-right:0}}
.opts.solo .otext{{padding:18px 22px 22px}}
.opts.solo .det{{columns:2;column-gap:36px}}
.opts.solo .det li{{break-inside:avoid}}
.opt{{border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column;background:var(--bg)}}
.opt figure{{margin:0;border-bottom:1px solid var(--line)}}
.opt .frame{{position:relative;background:#EDEFEC;aspect-ratio:16/10;display:flex;align-items:center;justify-content:center}}
.opt figure.vec .frame{{background:#FFFFFF}}
.opt figure.tall .frame{{aspect-ratio:4/5}}
.opt .frame img{{width:100%;height:100%;object-fit:contain}}
button.frame{{border:0;padding:0;margin:0;width:100%;cursor:zoom-in;font:inherit;color:inherit;display:flex}}
button.frame:focus-visible{{outline:3px solid var(--gold);outline-offset:-3px}}
dialog.lb{{border:0;padding:0;background:#0F1411;color:#EEF1EC;max-width:min(1500px,98vw);width:98vw;border-radius:12px}}
dialog.lb[open]{{display:flex;flex-direction:column}}
dialog.lb::backdrop{{background:rgba(0,0,0,.82)}}
.lbbar{{display:flex;gap:12px;align-items:center;justify-content:space-between;padding:10px 14px;flex:none}}
.lbbar p{{margin:0;font-size:15px}}
.lbbar button{{font:inherit;font-size:15px;min-height:44px;padding:0 16px;border-radius:8px;border:1px solid #3A463E;background:#1D2721;color:#EEF1EC;cursor:pointer;flex:none}}
.lbwrap{{overflow:auto;flex:1 1 auto;min-height:0;max-height:90vh;background:#FFFFFF}}
.lbwrap img{{width:auto;max-width:max(100%,900px);height:auto;margin:0 auto}}
.zrow{{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:6px}}
.ai{{font-size:13px;background:var(--panel);color:var(--mut);padding:2px 8px;border-radius:5px;border:1px solid var(--line)}}
.zlink{{font:inherit;font-size:13px;font-weight:600;color:var(--am);background:transparent;border:1px solid var(--line);border-radius:999px;padding:2px 12px;min-height:28px;cursor:zoom-in}}
.zlink:hover{{border-color:var(--am)}}
.zlink:focus-visible{{outline:3px solid var(--gold);outline-offset:1px}}
.opt figcaption{{font-size:14px;color:var(--mut);padding:8px 14px 10px}}
.inote{{display:block;margin-top:4px;font-size:13px;line-height:1.5}}
.inote.is-stale{{color:var(--gold);font-weight:600}}
.noimg{{color:var(--mut);font-size:14px;padding:30px}}
.cmp{{margin-top:26px}}
.cmpg{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,460px),1fr));gap:18px;margin-top:8px;align-items:start}}
.cf{{margin:0;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--bg)}}
.cf .frame{{position:relative;background:#F4F4F2;justify-content:center}}
.cf .frame img{{width:100%;height:auto;max-height:680px;object-fit:contain}}
.cf figcaption{{padding:10px 14px 12px;font-size:15px;display:grid;gap:2px}}
.cf figcaption span{{color:var(--mut);font-size:14px}}
.otext{{padding:16px 18px 18px;display:flex;flex-direction:column;gap:10px}}
.ohead{{display:flex;gap:10px;align-items:center;flex-wrap:wrap}}
.oid{{font-weight:800;color:var(--gold);font-size:18px}}
.ohead h3{{flex:1 1 12em;min-width:0}}
.rec{{font-size:13px;font-weight:800;color:#1B140A;background:#D7B45C;padding:2px 8px;border-radius:999px}}
.stars{{margin-left:auto;color:var(--gold);letter-spacing:2px;white-space:nowrap}}
.stars .off{{color:var(--line)}}
.sum{{margin:0;font-weight:600}}
.pbs{{display:flex;gap:6px;flex-wrap:wrap}}
.pb{{font-size:13px;padding:3px 8px;border-radius:999px;border:1px solid var(--line);color:var(--mut)}}
.pb1,.pb2,.pb3,.pb4,.pb5{{border-color:var(--am);color:var(--am)}}
.det{{margin:0;padding-left:18px}}
.det li{{margin:2px 0}}
.pc{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;background:var(--panel);border-radius:10px;padding:12px 14px}}
.pc ul{{margin:0;padding-left:16px;font-size:15px}}
.law{{margin:0;font-size:14px;color:var(--mut)}}
.law b{{color:var(--ink);margin-right:6px}}
details.src{{font-size:14px;color:var(--mut)}}
details.src summary{{cursor:pointer;min-height:36px;display:inline-flex;align-items:center;font-weight:700}}
details.src ul{{margin:4px 0 0;padding-left:18px;display:grid;gap:4px;overflow-wrap:anywhere}}
details.src a{{color:var(--ink)}}
.stag{{color:var(--am);font-weight:700}}
.cat > .wrap > details.src{{margin-top:18px}}
details.drop{{margin-top:18px;border:1px dashed var(--line);border-radius:12px;padding:0 16px}}
details.drop summary{{cursor:pointer;min-height:46px;display:flex;align-items:center;gap:6px;font-weight:700}}
details.drop summary span{{color:var(--mut);font-weight:500}}
details.drop ul{{list-style:none;margin:0 0 14px;padding:0;display:grid;gap:12px}}
details.drop li{{padding-top:12px;border-top:1px solid var(--line)}}
.did{{display:inline-block;font-size:13px;font-weight:800;color:var(--mut);border:1px solid var(--line);border-radius:6px;padding:1px 7px;margin-right:4px;text-decoration:line-through;text-decoration-color:var(--mut)}}
.dwhy{{display:block;margin-top:4px;color:var(--mut);font-size:15px}}
.qs{{margin-top:26px;background:var(--goldbg);border-radius:12px;padding:16px 20px}}
.qs h4{{color:var(--gold)}}
.ql{{list-style:none;margin:0;padding:0;display:grid;gap:12px}}
.ql li{{display:grid;grid-template-columns:2.6em minmax(0,1fr);gap:8px;align-items:baseline}}
.qn{{color:var(--gold);font-weight:800}}
.qop{{display:block;margin-top:4px;font-size:15px}}
.qop b{{color:var(--am);margin-right:6px}}
.scroll{{overflow-x:auto}}
table{{border-collapse:collapse;width:100%;font-size:15px}}
th,td{{text-align:left;vertical-align:top;padding:10px 12px;border-bottom:1px solid var(--line)}}
th{{font-size:13px;color:var(--mut)}}
td.cn{{font-weight:800;min-width:7em}}
td.cp{{white-space:nowrap}}
td.cp b{{color:var(--gold)}}
.why{{color:var(--mut)}}
.gm{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px}}
.gm ul{{margin:0;padding-left:18px}}
details.gd summary{{cursor:pointer;min-height:44px;display:flex;align-items:center;font-weight:700;color:var(--am)}}
footer{{font-size:13px;color:var(--mut)}}
@media(max-width:900px){{.mrow{{grid-template-columns:1fr}}.opts,.facts,.gpts{{grid-template-columns:1fr}}.opt.two{{grid-row:auto}}.opts.solo .ofigs{{display:block}}.opts.solo .ofigs figure{{border-right:0;border-bottom:1px solid var(--line)}}.opts.solo .det{{columns:auto}}.opts.solo .otext{{padding:16px 18px 18px}}}}
@media(max-width:600px){{.mopts{{grid-template-columns:repeat(2,minmax(0,1fr))}}.np,.pc,.gm{{grid-template-columns:1fr}}.vl li{{grid-template-columns:1fr}}.vcol{{flex-direction:row;align-items:center}}.vb{{justify-self:start}}table{{font-size:14px}}th,td{{padding:8px 6px}}table.combo,table.combo tbody,table.combo tr,table.combo td{{display:block;width:auto}}table.combo thead{{display:none}}table.combo tr{{border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:0 0 12px;background:var(--panel)}}table.combo td{{border:0;padding:4px 0;min-width:0}}table.combo td.cn{{font-size:16px}}table.combo td[data-l]::before{{content:attr(data-l);display:block;font-size:13px;font-weight:700;color:var(--mut);margin:4px 0 2px}}.box{{padding:12px 14px 14px}}.qs{{padding:14px 16px}}table.dec,table.dec tbody,table.dec tr,table.dec td{{display:block;width:auto}}table.dec thead{{display:none}}table.dec tr{{border:1px solid var(--line);border-radius:10px;padding:8px 12px;margin:0 0 8px;background:var(--panel)}}table.dec tr.gs td{{border-top:0}}table.dec td{{border:0;padding:2px 0}}table.dec td.dc,table.dec td.dq{{display:inline;width:auto;margin-right:6px}}table.dec td.db{{width:auto}}.left{{padding:12px 14px}}}}
</style></head><body>
<header class="top"><div class="wrap">
<h1>{e(h1)}</h1>
<p class="ask">{t(ask)}</p>
<p class="meta">{today} · 금색 테 = {rec_label} · 사진은 AI 콘셉트 이미지, 도식은 직접 그린 벡터</p>
</div></header>
{goal_block(meta)}
<div class="map"><div class="wrap"><p class="mlab">옵션 지도 · 누르면 그 옵션으로 갑니다 · 금색 테 = {rec_label}</p>{omap}</div></div>
<nav class="secs">{'<a href="#goal">목표</a>' if (meta.get("goal") or {}).get("body") else ""}{'<a href="#decisions">정한 것</a>' if d.get("decisions") else ""}<a href="#facts">먼저 확인한 사실</a>{nav}<a href="#combos">{combo_h}</a><a href="#gemini">제미나이 검토</a></nav>
{decisions_block(d)}
<section class="band" id="facts"><div class="wrap">
<h2>먼저 확인한 사실</h2>
{legend}
<div class="facts"><ul class="vl">{verdicts}</ul>
<div><h4>모든 부문에 쓰는 원칙</h4><ul class="pr">{principles}</ul></div></div>
</div></section>
{"".join(sections)}
<section class="band cat" id="combos"><div class="wrap">
<h2>{combo_h}</h2>
<div class="scroll"><table class="combo"><thead><tr><th>조합</th><th>고른 옵션</th><th>이유</th></tr></thead><tbody>{combos}</tbody></table></div>
</div></section>
<section class="band cat" id="gemini"><div class="wrap">
<h2>제미나이 검토에서 반영한 것과 뺀 것</h2>
<p>{e(g.get("summary"))}</p>
<details class="gd"><summary>검토 기록 펼치기(반영 {n_acc}건 · 반영하지 않음 {n_rej}건)</summary>
<div class="gm"><div><h4>반영</h4><ul>{gacc}</ul></div><div><h4>반영하지 않음</h4><ul>{grej}</ul></div></div>
</details>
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
}}
// 옵션 카드 2열 쌓기: 카드마다 실제 높이만큼 줄을 차지해 키 큰 카드 옆에 빈 카드 공간이 생기지 않게 한다(1열이면 끔).
// 차례대로 놓았을 때 두 열 끝이 크게 어긋나면, 앞쪽 몇 장은 왼쪽 열·나머지는 오른쪽 열로(읽는 차례 그대로) 가장 고르게 나눈다.
(function(){{
  const GAP=22,UNIT=4,grids=Array.from(document.querySelectorAll('.opts'));let busy=false;
  const span=h=>Math.max(1,Math.ceil(h/UNIT));
  function lay(){{
    busy=false;
    grids.forEach(g=>{{
      const on=getComputedStyle(g).gridTemplateColumns.split(' ').filter(Boolean).length>1;
      g.classList.toggle('mas',on);
      const cs=Array.from(g.children);
      for(const c of cs){{c.style.gridColumn='';c.style.gridRow=''}}
      if(!on)return;
      const hs=cs.map(c=>c.getBoundingClientRect().height+GAP);
      cs.forEach((c,i)=>{{c.style.gridRow='span '+span(hs[i])}});
      const bot={{}};
      for(const c of cs){{const r=c.getBoundingClientRect(),k=Math.round(r.left);bot[k]=Math.max(bot[k]||0,r.bottom)}}
      const b=Object.values(bot),seq=b.length>1?Math.max(...b)-Math.min(...b):0;
      let best=null;
      for(let k=1;k<cs.length;k++){{
        const a=hs.slice(0,k).reduce((x,y)=>x+y,0),z=hs.slice(k).reduce((x,y)=>x+y,0),dd=Math.abs(a-z);
        if(!best||dd<best.d)best={{k:k,d:dd}};
      }}
      if(!best||best.d>=seq-100)return;
      let r1=1,r2=1;
      cs.forEach((c,i)=>{{
        const n=span(hs[i]);
        if(i<best.k){{c.style.gridColumn='1';c.style.gridRow=r1+' / span '+n;r1+=n}}
        else{{c.style.gridColumn='2';c.style.gridRow=r2+' / span '+n;r2+=n}}
      }});
    }});
  }}
  function req(){{if(!busy){{busy=true;requestAnimationFrame(lay)}}}}
  if('ResizeObserver' in window){{const ro=new ResizeObserver(req);grids.forEach(g=>{{for(const c of g.children)ro.observe(c)}})}}
  addEventListener('resize',req);addEventListener('load',req);
  lay();
}})();
</script>
</body></html>'''
    site_img = os.path.join(SITE, "img")
    os.makedirs(site_img, exist_ok=True)
    keep = {web_name(fn) for fn in used}
    for fn in os.listdir(site_img):  # 쓰지 않는 그림과 예전 원본 사본(.png/.jpg)을 지운다.
        if fn not in keep:
            os.remove(os.path.join(site_img, fn))
    for fn in sorted(used):
        write_web(fn, site_img)
    open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(page)
    n_bytes = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(SITE) for f in fs)
    print("site:", os.path.join(SITE, "index.html"), "images:", len(used),
          "(webp)" if WEBP_OK else "(원본 복사)", "options:", n_opts, f"· site {n_bytes / 1e6:.2f} MB")


if __name__ == "__main__":
    build()
