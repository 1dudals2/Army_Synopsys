#!/usr/bin/env python3
"""옵션 보고서(마크다운) 생성기.

  python3 proposal/v5_options/build_md.py

읽음: proposal/v5_options/options.json, proposal/v5_options/img/<key>.(jpg|png|webp)
씀:   proposal/v5_options/개선옵션_보고서.md

순서: 제목·메타·요청 → 목표(세 줄 + 부사관을 말하는 말) → 지금까지 정한 것(표 · 남은 질문 · 확인해 주실 것)
      → 읽는 법 → 부문별(지금은 · 문제는 · 원칙 상자 · 옵션 한눈에 · 옵션
      (한 줄 · 내용 · 좋은 점/걸리는 점 · 법령 · 그림 · 출처) · 함께 비교해 볼 그림 · 후보에서 뺀 것 · 질문)
      → 조합(최종안) → 원칙 → 먼저 확인한 사실 → 제미나이 비평 반영 → 부록(그림 목록 · 앞선 자료 정정 · 출처).
질문은 정한 줄이 절반을 넘으면 '남은 질문'(아직 '참모 의견:'으로 답을 기다리는 줄)과 '정한 것'으로 나눈다.
그림 파일이 img/에 있으면 마크다운 그림 링크로, 없으면 '그림 준비 중' 줄로 쓴다.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "options.json")
IMG_DIR = os.path.join(HERE, "img")
OUT = os.path.join(HERE, "개선옵션_보고서.md")
EXTS = (".jpg", ".png", ".webp")
PLAB = {1: "부사관다움", 2: "근속", 3: "색", 4: "드물게 입음", 5: "남녀 기준점"}


def find_img(key):
    for ext in EXTS:
        if os.path.exists(os.path.join(IMG_DIR, f"{key}{ext}")):
            return f"{key}{ext}"
    return None


def cell(t):
    """표 칸 안전 문자열(세로줄·줄바꿈 처리)."""
    return str(t if t is not None else "").replace("|", "\\|").replace("\n", " ")


def stars(n):
    n = max(0, min(3, int(n or 0)))
    return "★" * n + "☆" * (3 - n)


def alt(t):
    return str(t or "").replace("[", "(").replace("]", ")").replace("\n", " ")


def esc_link_text(t):
    return str(t or "").replace("[", "\\[").replace("]", "\\]")


def src_parts(s):
    """옵션·부문 출처는 tag가 따로, 판정 출처는 제목 앞에 '[꼬리표]'가 붙어 있다."""
    tag, title = s.get("tag") or "", s.get("title") or ""
    if not tag and title.startswith("[") and "]" in title:
        tag, title = title[: title.index("]") + 1], title[title.index("]") + 1:].strip()
    return tag, title, s.get("url") or ""


def src_link(s):
    tag, title, url = src_parts(s)
    link = f"[{esc_link_text(title)}](<{url}>)" if url else esc_link_text(title)
    return f"{tag} {link}".strip()


def kind_label(kind):
    return "사진" if kind == "photo" else "도식"


def figure(im, default_kind):
    """그림 한 장: 있으면 그림 링크 + 설명 줄, 없으면 '그림 준비 중' 줄."""
    key = im.get("key", "")
    kind = im.get("kind") or default_kind
    cap = im.get("caption") or ""
    note = im.get("note")
    fn = find_img(key)
    out = []
    if fn:
        out.append(f"![{alt(cap)}](img/{fn})")
        out.append("")
        tag = "AI 콘셉트 이미지 · " if kind == "photo" else ""
        line = f"*{tag}{cap}*"
        if note:
            line += f" — {note}"
        out.append(f"{line} `{key}`")
    else:
        line = f"> 그림 준비 중({kind_label(kind)}): `{key}` — {cap}"
        if note:
            line += f" ({note})"
        out.append(line)
    out.append("")
    return out


def solves_text(o):
    return ", ".join(f"{int(s)} {PLAB.get(int(s), '')}".strip() for s in o.get("solves") or [])


def option_block(o):
    L = []
    rec = " · 추천" if o.get("recommended") else ""
    L.append(f"### {o['id']} {o['name']} — {stars(o.get('stars'))}{rec}")
    L.append("")
    L.append(o.get("summary", ""))
    L.append("")
    sv = ", ".join(f"문제 {int(s)} {PLAB.get(int(s), '')}".strip() for s in o.get("solves") or [])
    if sv:
        L.append(f"- 푸는 문제: {sv}")
    for x in o.get("details") or []:
        L.append(f"- {x}")
    L.append("")
    pros, cons = o.get("pros") or [], o.get("cons") or []
    if pros or cons:
        L.append("| 좋은 점 | 걸리는 점 |")
        L.append("|---|---|")
        for i in range(max(len(pros), len(cons))):
            p = cell(pros[i]) if i < len(pros) else ""
            c = cell(cons[i]) if i < len(cons) else ""
            L.append(f"| {p} | {c} |")
        L.append("")
    if o.get("law"):
        L.append(f"**법령** — {o['law']}")
        L.append("")
    for im in o.get("images") or []:
        L += figure(im, "vector")
    if o.get("sources"):
        L.append("<sub>출처: " + " · ".join(src_link(s) for s in o["sources"]) + "</sub>")
        L.append("")
    return L


def category_block(c):
    L = [f"## {c['mark']} {c['name']}", ""]
    L.append(f"**지금은** — {c.get('now', '')}")
    L.append("")
    L.append(f"**문제는** — {c.get('problem', '')}")
    L.append("")
    box = c.get("box")
    if box:
        L.append(f"### {box.get('title', '원칙')}")
        L.append("")
        for i, it in enumerate(box.get("items") or [], 1):
            L.append(f"{i}. {it}")
        L.append("")
        for im in box.get("figures") or []:
            L += figure(im, "vector")
    an = c.get("analysis")
    if an and an.get("items"):
        L.append(f"### {an.get('title', '분석')}")
        L.append("")
        for it in an["items"]:
            L.append(f"- {it}")
        L.append("")
    opts = c.get("options") or []
    if opts:
        L.append("### 옵션 한눈에")
        L.append("")
        L.append("| ID | 이름 | 한 줄 | 푸는 문제 | 추천도 |")
        L.append("|---|---|---|---|---|")
        for o in opts:
            r = stars(o.get("stars")) + (" · **추천**" if o.get("recommended") else "")
            L.append(f"| {cell(o['id'])} | {cell(o['name'])} | {cell(o.get('summary'))} | {cell(solves_text(o))} | {r} |")
        L.append("")
        for o in opts:
            L += option_block(o)
    if c.get("compare"):
        L.append("### 함께 비교해 볼 그림")
        L.append("")
        for im in c["compare"]:
            L += figure(im, "photo")
    if c.get("dropped"):
        L.append("### 후보에서 뺀 것")
        L.append("")
        L.append("| ID | 이름 | 뺀 이유 |")
        L.append("|---|---|---|")
        for x in c["dropped"]:
            L.append(f"| {cell(x.get('id'))} | {cell(x.get('name'))} | {cell(x.get('why'))} |")
        L.append("")
    L += questions_md(c)
    if c.get("sources"):
        L.append("<sub>이 부문 출처: " + " · ".join(src_link(s) for s in c["sources"]) + "</sub>")
        L.append("")
    return L


def is_open(q):
    """아직 답을 기다리는 질문: '참모 의견:'이 붙은 줄."""
    return "참모 의견:" in str(q or "")


def questions_md(c):
    qs = [str(q) for q in c.get("questions") or []]
    if not qs:
        return []
    open_q = [q for q in qs if is_open(q)]
    done = [q for q in qs if not is_open(q)]
    if len(done) * 2 <= len(qs):
        return ["### 정해 주실 것", ""] + [f"- {q}" for q in qs] + [""]
    if open_q:
        L = [f"### 남은 질문 {len(open_q)}개 · 나머지 {len(done)}개는 정함", ""] + [f"- {q}" for q in open_q] + [""]
        L += ["**정한 것**", ""]
    else:
        L = [f"### 남은 질문 없음 · {len(done)}개 모두 정함", ""]
    return L + [f"- {q}" for q in done] + [""]


def goal_md(m):
    """목표 · 세 줄 · 부사관을 말하는 말(제안자의 말을 먼저)."""
    g = m.get("goal") or {}
    if not g.get("body"):
        return []
    L = [f"## {g.get('head') or '이 제안의 목표'}", "", g["body"], ""]
    for p in g.get("points") or []:
        h, _, b = str(p).partition(" — ")
        L.append(f"- **{h}** — {b}" if b else f"- {p}")
    L.append("")
    if g.get("sources"):
        L += ["<sub>목표 출처: " + " · ".join(src_link(s) for s in g["sources"]) + "</sub>", ""]
    ph = [p for p in m.get("phrases") or [] if p.get("text")]
    if ph:
        mine = [p["text"] for p in ph if p.get("by") == "제안자"]
        rest = [p for p in ph if p.get("by") != "제안자"]
        L += ["### 부사관을 말하는 말", ""]
        if mine:
            L.append("- **제안자**: " + " · ".join(mine))
        for p in rest:
            L.append(f"- {p['text']} <sub>{p.get('by', '')}</sub>")
        L.append("")
        if m.get("phrases_note"):
            L += [m["phrases_note"], ""]
    return L


def decisions_md(d):
    rows = d.get("decisions") or []
    if not rows:
        return []
    cnt = {}
    for r in rows:
        cnt[r.get("by")] = cnt.get(r.get("by"), 0) + 1
    L = ["## 지금까지 정한 것", "",
         f"{len(rows)}줄 · " + " · ".join(f"{k} {v}" for k, v in cnt.items())
         + ". '참모(위임)'은 제안자가 맡겨 참모가 정한 것, '규정'은 지금 규정을 그대로 따른 것입니다.", "",
         "| 부문 | 질문 | 결정 | 누가 |", "|---|---|---|---|"]
    for r in rows:
        L.append(f"| {cell(r.get('cat'))} | {cell(r.get('q'))} | {cell(r.get('pick'))} | {cell(r.get('by'))} |")
    L.append("")
    left = [f"{c['mark']} {q}" for c in d.get("categories") or [] for q in c.get("questions") or [] if is_open(q)]
    L += [f"**남은 질문 {len(left)}개**" if left else "**남은 질문 없음**", ""] + [f"- {x}" for x in left] + ([""] if left else [])
    conf = [x.get("text") for x in (d.get("meta") or {}).get("confirm") or [] if x.get("text")]
    if conf:
        L += ["**확인해 주실 것**", ""] + [f"- {x}" for x in conf] + [""]
    return L


def all_images(d):
    """(키, 종류, 자리, 캡션) — 원칙 상자 그림·옵션 그림·비교 그림 모두, 처음 나온 자리 순서."""
    rows, seen = [], set()
    for c in d.get("categories") or []:
        for im in (c.get("box") or {}).get("figures") or []:
            rows.append((im["key"], im.get("kind") or "vector", f"{c['mark']} 원칙 상자", im.get("caption", "")))
        for o in c.get("options") or []:
            for im in o.get("images") or []:
                rows.append((im["key"], im.get("kind") or "vector", f"{c['mark']} {o['id']}", im.get("caption", "")))
        for im in c.get("compare") or []:
            rows.append((im["key"], im.get("kind") or "photo", f"{c['mark']} 비교", im.get("caption", "")))
    out = []
    for r in rows:
        if r[0] in seen:
            continue
        seen.add(r[0])
        where = ", ".join(x[2] for x in rows if x[0] == r[0])
        out.append((r[0], r[1], where, r[3]))
    return out


def all_sources(d):
    """부문·옵션·판정의 출처를 주소 기준으로 한 번씩."""
    out, seen = [], set()

    def add(s):
        tag, title, url = src_parts(s)
        k = url or title
        if k and k not in seen:
            seen.add(k)
            out.append((tag, title, url))

    for c in d.get("categories") or []:
        for s in c.get("sources") or []:
            add(s)
        for o in c.get("options") or []:
            for s in o.get("sources") or []:
                add(s)
    for v in d.get("verdicts") or []:
        for s in v.get("sources") or []:
            add(s)
    return out


def build(d):
    m = d.get("meta") or {}
    L = [f"# {m.get('title', '')}", ""]
    L.append(f"> 작성 {m.get('date', '')} · {m.get('author', '')} · 상태: {m.get('status', '')}")
    L.append("> 기계용 같은 내용: `proposal/v5_options/options.json` · 이 문서는 `python3 proposal/v5_options/build_md.py`로 만듭니다(손으로 고치지 않음).")
    L.append("")
    if m.get("ask"):
        L += [f"**요청** — {m['ask']}", ""]
    L += goal_md(m)
    L += decisions_md(d)
    combos = d.get("combos") or []
    final = combos[0] if combos and combos[0].get("name") == "최종안" else None
    recs = {o["id"] for c in d.get("categories") or [] for o in c.get("options") or [] if o.get("recommended")}
    L.append("## 읽는 법")
    L.append("")
    probs = m.get("problems") or {}
    L.append("- **문제 번호**(제안자 말씀): " + " · ".join(f"문제 {k} {v}" for k, v in probs.items()) + ".")
    if m.get("tags"):
        L.append(f"- **출처 꼬리표**: {m['tags']}. 원문 주소는 각 옵션 아래와 맨 아래 '출처'에 있습니다.")
    if final and recs == set(final.get("picks") or []):
        L.append("- **추천도** ★ 3개 만점. '추천'은 최종안에 넣은 옵션입니다(아래 '최종안 조합'). 크기 등 '제안값'은 시제품으로 다듬을 값입니다.")
    else:
        L.append("- **추천도** ★ 3개 만점. '추천'은 참모 의견입니다. 크기 등 '제안값'은 시제품으로 다듬을 값입니다.")
    L.append("- **그림**: 'AI 콘셉트 이미지'는 AI로 만든 사진이라 색·단추·주머니가 근사입니다. 나머지는 도식입니다. "
             "'그림 준비 중'은 그림 파일이 아직 없다는 뜻입니다(그림 키는 `img/<키>`).")
    L.append("")
    for c in d.get("categories") or []:
        L += category_block(c)

    names = {o["id"]: o["name"] for c in d.get("categories") or [] for o in c.get("options") or []}
    if d.get("combos"):
        L.append("## 최종안 조합" if final else "## 추천 조합")
        L.append("")
        L.append("| 조합 | 고른 옵션 | 이유 |")
        L.append("|---|---|---|")
        for cb in d["combos"]:
            picks = "<br>".join(cell(f"{p} {names.get(p, '(없는 옵션)')}") for p in cb.get("picks") or [])
            L.append(f"| **{cell(cb.get('name'))}** | {picks} | {cell(cb.get('why'))} |")
        L.append("")
    if d.get("principles"):
        L.append("## 원칙(모든 부문 공통)")
        L.append("")
        L.append("| 원칙 | 내용 |")
        L.append("|---|---|")
        for p in d["principles"]:
            L.append(f"| **{cell(p.get('head'))}** | {cell(p.get('body'))} |")
        L.append("")
    if d.get("verdicts"):
        L.append("## 먼저 확인한 사실")
        L.append("")
        L.append("| # | 주장 | 판정 | 보고서에 쓸 말 | 출처 |")
        L.append("|---|---|---|---|---|")
        for v in d["verdicts"]:
            srcs = " · ".join(src_link(s) for s in v.get("sources") or [])
            L.append(f"| {cell(v.get('id'))} | {cell(v.get('claim'))} | **{cell(v.get('verdict'))}** | {cell(v.get('say'))} | {cell(srcs)} |")
        L.append("")
    g = d.get("gemini") or {}
    if g:
        L.append("## 제미나이 비평 반영")
        L.append("")
        if g.get("summary"):
            L.append(g["summary"])
            L.append("")
        acc = g.get("accepted") or []
        if acc:
            L.append(f"### 받아들인 것({len(acc)}건)")
            L.append("")
            for i, a in enumerate(acc, 1):
                L.append(f"{i}. {a}")
            L.append("")
        rej = g.get("rejected") or []
        if rej:
            L.append(f"### 받아들이지 않은 것({len(rej)}건)")
            L.append("")
            L.append("| # | 제미나이 지적 | 받아들이지 않은 이유 |")
            L.append("|---|---|---|")
            for i, r in enumerate(rej, 1):
                L.append(f"| {i} | {cell(r.get('point'))} | {cell(r.get('why'))} |")
            L.append("")

    imgs = all_images(d)
    if imgs:
        L.append("## 부록 1. 그림 목록")
        L.append("")
        L.append("| 키 | 종류 | 쓰는 곳 | 파일 | 캡션 |")
        L.append("|---|---|---|---|---|")
        for key, kind, where, cap in imgs:
            fn = find_img(key)
            L.append(f"| `{key}` | {kind_label(kind)} | {cell(where)} | {cell(fn or '준비 중')} | {cell(cap)} |")
        L.append("")
    if d.get("fix_old"):
        L.append("## 부록 2. 앞선 자료 정정 목록(v4·조사 노트)")
        L.append("")
        L.append("| 파일(행) | 지금 문구 | 고칠 문구 |")
        L.append("|---|---|---|")
        for f in d["fix_old"]:
            L.append(f"| `{cell(f.get('file'))}` | {cell(f.get('old'))} | {cell(f.get('new'))} |")
        L.append("")
    srcs = all_sources(d)
    if srcs:
        L.append("## 부록 3. 출처")
        L.append("")
        for tag, title, url in srcs:
            L.append(f"- {tag} {title}: {url}".replace("  ", " "))
        L.append("")
    return "\n".join(L).rstrip() + "\n"


def main():
    with open(SRC, encoding="utf-8") as f:
        d = json.load(f)
    md = build(d)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(md)
    n_opt = sum(len(c.get("options") or []) for c in d.get("categories") or [])
    n_img = len(all_images(d))
    n_have = sum(1 for k, *_ in all_images(d) if find_img(k))
    print(f"md: {OUT} · options {n_opt} · images {n_have}/{n_img} found · {len(md.encode('utf-8'))} bytes")


if __name__ == "__main__":
    main()
