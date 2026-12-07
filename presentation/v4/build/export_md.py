# -*- coding: utf-8 -*-
"""원고 JSON → 부문별 제안서 글(마크다운). 슬라이드를 읽기 좋은 문서로 풀어 쓴다.

  python3 presentation/v4/build/export_md.py [--draft]
결과: proposal/v4/<n>_<부문>_제안서.md
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_decks import ASSETS, FILES, LAW_SRC, SCRIPTS, smart_quotes  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


def q(t):
    return smart_quotes(str(t or "")).strip()


def img_line(aid):
    if not aid or aid not in ASSETS:
        return ""
    rel, kind, alt = ASSETS[aid]
    path = os.path.relpath(os.path.join(REPO, "design", "v4", rel), os.path.join(REPO, "proposal", "v4"))
    tag = " (AI 콘셉트 이미지)" if kind.startswith("photo") else ""
    src = f" — {LAW_SRC[aid]}" if aid in LAW_SRC else ""
    return f"![{alt}]({path})\n*{alt}{tag}{src}*\n"


def slide_md(s):
    out = []
    step = q(s.get("step"))
    out.append(f"## {step} · {q(s.get('title'))}\n")
    if s.get("lead"):
        out.append(f"{q(s['lead'])}\n")
    L = s.get("layout")
    if L == "summary":
        if s.get("intro"):
            out.append(f"> {q(s['intro'])}\n")
        for r in s.get("rows") or []:
            out.append(f"- **{q(r.get('label'))}** — {q(r.get('text'))}")
        out.append("")
    if L == "compare":
        for side in ("left", "right"):
            d = s.get(side) or {}
            bits = [q(d.get("text")), q(d.get("caption"))]
            out.append(f"- **{q(d.get('label'))}** — " + " / ".join(b for b in bits if b))
        out.append("")
    if L == "bars":
        ch = s.get("chart") or {}
        out.append(f"**{q(ch.get('title'))}**\n")
        out.append("| 항목 | 값 | 비고 |\n|---|---|---|")
        for it in ch.get("items") or []:
            out.append(f"| {q(it.get('label'))} | {q(it.get('value'))} {q(ch.get('unit'))} | {q(it.get('note'))} |")
        if ch.get("source"):
            out.append(f"\n*{q(ch['source'])}*")
        out.append("")
    if L == "stats":
        for t in s.get("stats") or []:
            tag = f" ({q(t.get('tag'))})" if t.get("tag") else ""
            out.append(f"- **{q(t.get('value'))}{q(t.get('unit'))}** — {q(t.get('label'))}{tag}")
        out.append("")
    if L == "table":
        cols = s.get("columns") or []
        out.append("| " + " | ".join(q(c) for c in cols) + " |")
        out.append("|" + "---|" * len(cols))
        for r in s.get("rows") or []:
            out.append("| " + " | ".join(q(c) for c in r) + " |")
        out.append("")
    if L == "timeline":
        for e in s.get("events") or []:
            out.append(f"- **{q(e.get('year'))}** {q(e.get('title'))} — {q(e.get('text'))}")
        out.append("")
    if L == "roadmap":
        for st in s.get("steps") or []:
            out.append(f"{q(st.get('label'))}. **{q(st.get('title'))}** — {q(st.get('text'))}")
        out.append("")
    if L == "chips":
        for c in s.get("chips") or []:
            out.append(f"- **{q(c.get('name'))}** ({c.get('hex', '')}) — {q(c.get('note'))}")
        out.append("")
    if L == "closing":
        for i in s.get("items") or []:
            out.append(f"- **{q(i.get('head'))}** — {q(i.get('body'))}")
        if s.get("message"):
            out.append(f"\n> {q(s['message'])}")
        out.append("")
    for p in s.get("points") or []:
        out.append(f"- **{q(p.get('head'))}** — {q(p.get('body'))}")
    if s.get("points"):
        out.append("")
    for c in s.get("callouts") or []:
        out.append(f"- {q(c.get('label'))}: {q(c.get('text'))}")
    if s.get("callouts"):
        out.append("")
    for aid in [s.get("image"), (s.get("left") or {}).get("image"), (s.get("right") or {}).get("image")]:
        line = img_line(aid) if L != "cover" else ""
        if line:
            out.append(line)
    if s.get("footnote"):
        out.append(f"<sub>{q(s['footnote'])}</sub>\n")
    if s.get("notes"):
        out.append(f"**말씀드릴 내용** — {q(s['notes'])}\n")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draft", action="store_true")
    a = ap.parse_args()
    for n, mark, cat, slug in FILES:
        path = os.path.join(SCRIPTS, slug + (".draft.json" if a.draft else ".json"))
        if not os.path.exists(path):
            print("skip", path)
            continue
        d = json.load(open(path, encoding="utf-8"))
        head = [f"# {mark} {cat} 부문 — {q(d.get('deck_title'))}\n",
                f"**{q(d.get('deck_subtitle'))}**\n",
                f"제안자: [소속] 일병 [성명]\n",
                f"> {q(d.get('one_line_claim'))}\n",
                "발표 자료(PDF)와 같은 내용을 글로 풀어 쓴 문서입니다. 사진은 모두 AI 콘셉트 이미지입니다.\n",
                "---\n"]
        body = [slide_md(s) for s in d["slides"] if s.get("layout") != "cover"]
        out = os.path.join(REPO, "proposal", "v4", f"{n}_{slug.split('_', 1)[1]}_제안서.md")
        open(out, "w", encoding="utf-8").write("\n".join(head) + "\n" + "\n---\n\n".join(body))
        print(out)


if __name__ == "__main__":
    main()
