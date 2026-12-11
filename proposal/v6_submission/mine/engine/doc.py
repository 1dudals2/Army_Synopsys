#!/usr/bin/env python3
"""doc.py - build one A4 portrait proposal document (PDF) from a content JSON.

    python3 doc.py <content.json> <outdir> [--preview-dir DIR]

Writes in <outdir>:
    <file_stem>.html   the page boxes (images by absolute file:// path)
    <file_stem>.pdf    A4 portrait, printed by Playwright Chromium (Node), Pretendard embedded
    <file_stem>.md     plain-text export of all page text in order (for proofreading)
and, with --preview-dir, page-NN.png (110 dpi, pdftoppm) and contact.png (all pages in one row).

Content schema (short; see the README of the workflow for the full contract):
  doc, category_no, category, file_stem, header, proposer,
  pages: [
    {kind: summary, title, opening, image{key, caption?, crop?, max_h_mm?, width?},
     table{cols, rows, emph_col?, widths?}, goal_line, note?},
    {kind: detail,  title, lead?, blocks[...], note?},
    {kind: closing, title, lead?, blocks[...], goals{head, items[{head, text}], honest},
     quote{text, by}, closing, note?} ]
  blocks: item{head, now?, proposal?, why?, text?} | image{key, caption?, crop?, width?, max_h_mm?}
          | table{cols, rows, emph_col?, widths?} | para{text} | bullets{items}
          (para, bullets, table and image also take an optional "head": a small sub-heading)
  page.kicker (optional) overrides the small label above the title; "" hides it.
  image.width: full (180 mm) | two-thirds (120 mm) | half-pair (87.5 mm, two in a row, 5 mm gutter)
  crop: [left, top, right, bottom] as fractions of the picture.  max_h_mm: height cap (aspect kept).
  default height caps (mm): summary 104, full 113, two-thirds 95, half-pair 90 (set max_h_mm to change).
  table.widths (optional): relative column widths; otherwise estimated from text length.
  inline: **bold** (sparingly); "\\n" is a line break.

Korean line breaking: word-based (word-break: keep-all; overflow-wrap: anywhere for long tokens).
One-syllable words are tied to their neighbour with a no-break space (금 테 3mm, 한 단계, 보관 중),
and '·' compounds (칼라·견장대) get word joiners so they do not split at the dot. Dates
('2026. 3. 26.') and short asides in brackets (up to 12 characters, e.g. '(뜻은 제안 의미입니다)')
are kept on one line. The .md export has no such characters; use it (not pdftotext) for proofreading.

Design: white page, text #1B1F1C, 암록 #2A5034, one gold #B8923A accent per page, grey #F3F4F2
boxes, footnotes #6B716D. Pretendard from /root/.fonts. Body 11 pt, tables 10.5 pt (header 10),
footnotes 8 pt. Margins 15 mm, content width 180 mm. Each content page is exactly one A4 page.

Checks printed after the build:
  IMG      which file each image key used (<key>_sub.png is preferred)
  WARNING  page overflow (mm), horizontal overflow, missing images, drawn figures shown at less than
           120 mm full-canvas width (a crop counts: width / crop fraction, so labels stay >= ~7.4 pt),
           PDF page count, fonts other than Pretendard in the PDF
  LINT     internal codes, source tags, AI-like / servile words, '!' or '?', fact guards,
           bold count, title length, quote not verbatim in options.json meta.phrases
  STYLE    long sentences (> 60 chars) and the proposer's five phrases used
  FIT      free height per page and rendered figure sizes (mm)
Note: Chromium embeds the CFF-based Pretendard OTFs as Type 3 fonts (vector, searchable); poppler may
print harmless 'Bad bounding box in Type 3 glyph' notes at high dpi. Print output is clean.
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

# --------------------------------------------------------------------------- paths
IMG_DIR = "/home/user/Army_Synopsys/proposal/v5_options/img"
OPTIONS_JSON = "/home/user/Army_Synopsys/proposal/v5_options/options.json"
FONT_DIR = "/root/.fonts"
NODE_PATHS = ["/usr/local/lib/node_modules_global", "/opt/node-tools/node_modules"]

# --------------------------------------------------------------------------- design
INK, GREEN, GOLD = "#1B1F1C", "#2A5034", "#B8923A"
BOX, MUTED, RULE = "#F3F4F2", "#6B716D", "#D5D9D6"

PAGE_W, PAGE_H = 210.0, 297.0
M_TOP, M_SIDE, M_BOTTOM = 15.0, 15.0, 18.0       # content box; footer sits in the bottom margin
CW = PAGE_W - 2 * M_SIDE                         # 180 mm
GUTTER = 5.0
WIDTH_MM = {"full": CW, "two-thirds": CW * 2 / 3, "half-pair": (CW - GUTTER) / 2}
DEFAULT_MAX_H = {"summary": 104.0, "full": 113.0, "two-thirds": 95.0, "half-pair": 90.0}
MIN_FIG_W = 120.0                                # drawn 1200-px figures: labels stay >= ~7.4 pt

KICKER = {"summary": "한눈에", "detail": "무엇을 어떻게 바꾸는가", "closing": "시작과 기대효과"}
LABEL_HEADS = {"", "구분", "항목", "부분", "자리"}

FONT_FACES = [(400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold"),
              (800, "ExtraBold"), (900, "Black")]

# --------------------------------------------------------------------------- lint lists
PROPOSER_PHRASES = ["군을 움직이는 핵심", "실무적인 핵심", "경험과 노하우를 이어가는 핵심축",
                    "부대 전투력을 좌우", "경험과 전문성을 이어주는 자산"]
AI_WORDS = ["이를 통해", "함으로써", "나아가", "결론적으로", "혁신적", "획기적", "극대화", "제고",
            "도모", "시너지", "패러다임", "다양한", "효과적으로", "핵심적인 역할을 수행",
            "감히", "외람되오나", "사료됩니다", "기대됩니다", "것으로 기대", "할 수 있을 것으로",
            "감사하겠습니다", "별점", "라운드"]
FACT_GUARDS = ["현행 규정 그대로", "뚜껑이 없는"]
CODE_RE = re.compile(r"(?<![A-Za-z0-9])(?:[1-5][A-Z]|W[1-9]|C\d{1,2}|Q\d{1,2})(?![A-Za-z0-9])")
TAG_RE = re.compile(r"\[(?:법령|법령사본|공공|언론|해외공식|2차|위키|추정)\]")


# =========================================================================== helpers
def esc(s):
    return html.escape(str(s), quote=True)


DOT_RE = re.compile(r"(?<=\S)([·ㆍ])(?=\S)")
CODE_HYPHEN_RE = re.compile(r"(?<=[0-9A-Za-z])-(?=[0-9])")   # '2025-02', '670-1': never split at the hyphen
HANGUL1 = re.compile(r"^[가-힣]$")
# one-syllable words that belong to the word BEFORE them (보관 중, 칼라 등, 3년 뒤); others bind forward (금 테, 한 단계)
BACK_SET = set("중등때뒤후전간뿐씩쯤번분개명곳줄")
EDGE = "*()[]'\"‘’“”「」"


def glue(s):
    """Replace the space around one-syllable Korean words with a no-break space, so a line
    never ends on '금' or starts with '중'. Only plain spaces are touched."""
    toks = s.split(" ")
    if len(toks) < 2:
        return s
    out = [toks[0]]
    for a, b in zip(toks, toks[1:]):
        b_core = b.strip(EDGE).rstrip(",.:;")
        a_core = a.strip(EDGE)
        if HANGUL1.match(b_core) and b_core in BACK_SET:
            sep = "\u00a0"
        elif HANGUL1.match(a_core) and a_core not in BACK_SET and a.rstrip("*")[-1:] == a_core:
            sep = "\u00a0"
        else:
            sep = " "
        out.append(sep + b)
    return "".join(out)


DATE_RE = re.compile(r"(?<!\d)(\d{4}\.) (\d{1,2}\.)(?: (\d{1,2}\.))?")
SHORT_PAREN_RE = re.compile(r"\(([^()\n]{1,12})\)")


def tie_units(s):
    """Keep '2026. 3. 26.' and short asides like '(뜻은 제안 의미입니다)' on one line."""
    s = DATE_RE.sub(lambda m: " ".join(g for g in m.groups() if g), s)
    return SHORT_PAREN_RE.sub(lambda m: "(" + m.group(1).replace(" ", " ") + ")", s)


def inline(s):
    """Escape text, keep one-syllable words with their neighbour, keep 칼라·견장대 together,
    keep dates and short asides whole, then **bold** -> <strong>, newline -> <br>."""
    s = html.escape(str(s), quote=False)
    s = glue(s)
    s = tie_units(s)
    s = DOT_RE.sub("\u2060\\1\u2060", s)          # word joiners: no break at '·' (emergency breaks still allowed)
    s = CODE_HYPHEN_RE.sub("-\u2060", s)          # word joiner: no break inside codes like '2025-02'
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return s.replace("\n", "<br>")


def plain(s):
    return re.sub(r"\*\*(.+?)\*\*", r"\1", str(s))


def mm(v):
    return f"{v:.2f}mm"


def resolve_image(key):
    """<key>_sub.png if it exists, else <key>.png, else <key>.jpg. Returns path or None."""
    if os.path.isabs(key) and os.path.exists(key):
        return key
    for name in (f"{key}_sub.png", f"{key}.png", f"{key}.jpg", f"{key}.jpeg"):
        p = os.path.join(IMG_DIR, name)
        if os.path.exists(p):
            return p
    return None


def is_photo(key, path):
    return key.startswith("photo_") or (path or "").lower().endswith((".jpg", ".jpeg"))


# =========================================================================== builder
class Builder:
    def __init__(self, content):
        self.c = content
        self.warn = []
        self.lint = []
        self.img_log = []
        self.n_pages = len(content.get("pages", []))

    # ---------------------------------------------------------------- images
    def image_html(self, img, page_no, default_width="full", box_w=None, fixed_h=None, summary=False):
        key = img.get("key", "")
        path = resolve_image(key)
        width_name = img.get("width", default_width)
        if width_name not in WIDTH_MM:
            self.warn.append(f"WARNING page {page_no}: unknown image width '{width_name}' for {key} (using full)")
            width_name = "full"
        box = box_w if box_w is not None else WIDTH_MM[width_name]
        if not path:
            self.warn.append(f"WARNING page {page_no}: image '{key}' not found in {IMG_DIR}")
            self.img_log.append(f"IMG page {page_no}: {key} -> MISSING")
            h = fixed_h or 60.0
            return (f'<figure class="fig" style="width:{mm(box)}"><div class="imgwrap missing" data-key="{esc(key)}" '
                    f'style="width:{mm(box)};height:{mm(h)}">그림 없음: {esc(key)}</div></figure>')
        used = os.path.basename(path)
        tag = "sub" if used.startswith(key + "_sub.") else "base"
        self.img_log.append(f"IMG page {page_no}: {key} -> {used} ({tag})")
        w, h = self.size_of(path)
        crop = img.get("crop")
        if crop:
            ok = (isinstance(crop, list) and len(crop) == 4 and all(isinstance(v, (int, float)) for v in crop)
                  and 0 <= crop[0] < crop[2] <= 1 and 0 <= crop[1] < crop[3] <= 1)
            if not ok:
                self.warn.append(f"WARNING page {page_no}: bad crop {crop} for {key} (ignored)")
                crop = None
        l, t, r, b = crop if crop else (0.0, 0.0, 1.0, 1.0)
        aspect = ((r - l) * w) / ((b - t) * h)
        max_h = img.get("max_h_mm", DEFAULT_MAX_H["summary" if summary else width_name])
        if fixed_h is not None:
            H = fixed_h
            W = H * aspect
        else:
            W = box
            H = W / aspect
            if max_h and H > max_h:
                H = float(max_h)
                W = H * aspect
        if W > box + 0.01:
            W = box
            H = W / aspect
        # label size follows the scale of the whole drawing: a cropped figure shown W mm wide
        # is drawn at W / (r - l) mm for the full 1200-px canvas
        eff_w = W / (r - l)
        if not is_photo(key, path) and eff_w < MIN_FIG_W - 0.5:
            label_pt = 26 / 1200 * eff_w * 72 / 25.4
            self.warn.append(f"WARNING page {page_no}: figure {key} is drawn at {eff_w:.0f} mm full-canvas width "
                             f"(< {MIN_FIG_W:.0f} mm); drawn labels ~{label_pt:.1f} pt")
        style = ("position:absolute;"
                 f"width:{100 / (r - l):.4f}%;height:{100 / (b - t):.4f}%;"
                 f"left:{-100 * l / (r - l):.4f}%;top:{-100 * t / (b - t):.4f}%;")
        cap = img.get("caption")
        cap_html = f'<figcaption style="max-width:{mm(max(W, min(box, 120)))}">{inline(cap)}</figcaption>' if cap else ""
        return (f'<figure class="fig" style="width:{mm(box)}">'
                f'<div class="imgwrap" data-key="{esc(key)}" data-photo="{int(is_photo(key, path))}" '
                f'style="width:{mm(W)};height:{mm(H)}">'
                f'<img src="{Path(path).as_uri()}" alt="{esc(plain(cap) if cap else '그림')}" style="{style}"></div>'
                f'{cap_html}</figure>')

    _sizes = {}

    def size_of(self, path):
        if path not in self._sizes:
            with Image.open(path) as im:
                self._sizes[path] = im.size
        return self._sizes[path]

    def pair_height(self, a, b):
        """Common height for two half-pair images so they line up."""
        hs = []
        for img in (a, b):
            path = resolve_image(img.get("key", ""))
            if not path:
                return None
            w, h = self.size_of(path)
            crop = img.get("crop") or [0, 0, 1, 1]
            aspect = ((crop[2] - crop[0]) * w) / ((crop[3] - crop[1]) * h)
            hh = WIDTH_MM["half-pair"] / aspect
            cap = min(img.get("max_h_mm", DEFAULT_MAX_H["half-pair"]), b.get("max_h_mm", 1e9), a.get("max_h_mm", 1e9))
            hs.append(min(hh, cap))
        return min(hs)

    # ---------------------------------------------------------------- tables
    def col_widths(self, cols, rows, widths=None):
        n = len(cols)
        if widths and len(widths) == n:
            tot = float(sum(widths))
            return [100.0 * x / tot for x in widths]
        label_first = n > 2 and str(cols[0]).strip() in LABEL_HEADS
        stats = []
        for j in range(n):
            cells = [str(r[j]) if j < len(r) else "" for r in rows]
            lines = [ln for c in cells + [str(cols[j])] for ln in plain(c).split("\n")]
            avg = sum(len(plain(c)) for c in cells) / max(1, len(cells))
            stats.append((avg, max((len(x) for x in lines), default=1)))
        out = [0.0] * n
        start = 0
        rest = CW
        if label_first:
            lw = min(max(stats[0][1] * 3.55 + 7.0, 20.0), 0.28 * CW)
            out[0] = lw
            rest -= lw
            start = 1
        weights = [max(stats[j][0], 5.0) ** 0.6 for j in range(start, n)]
        tot = sum(weights)
        for k, j in enumerate(range(start, n)):
            out[j] = rest * weights[k] / tot
        # no data column narrower than 16% of the table
        floor = 0.16 * CW
        for _ in range(3):
            short = [j for j in range(start, n) if out[j] < floor]
            if not short:
                break
            need = sum(floor - out[j] for j in short)
            big = [j for j in range(start, n) if j not in short]
            big_tot = sum(out[j] for j in big)
            for j in short:
                out[j] = floor
            for j in big:
                out[j] -= need * out[j] / big_tot
        return [100.0 * x / CW for x in out]

    def table_html(self, t, page_no, summary=False):
        cols = t.get("cols", [])
        rows = t.get("rows", [])
        n = len(cols)
        for i, r in enumerate(rows):
            if len(r) != n:
                self.warn.append(f"WARNING page {page_no}: table row {i + 1} has {len(r)} cells, header has {n}")
        emph = t.get("emph_col")
        if emph is None and "제안" in cols:
            emph = cols.index("제안")
        label_first = n > 2 and str(cols[0]).strip() in LABEL_HEADS
        widths = self.col_widths(cols, rows, t.get("widths"))
        cg = "".join(f'<col style="width:{w:.3f}%">' for w in widths)
        th = "".join(f"<th>{inline(c)}</th>" for c in cols)
        body = []
        for r in rows:
            tds = []
            for j in range(n):
                v = r[j] if j < len(r) else ""
                cls = []
                if j == 0 and label_first:
                    cls.append("rowhead")
                if emph is not None and j == emph:
                    cls.append("emph")
                c = f' class="{" ".join(cls)}"' if cls else ""
                tds.append(f"<td{c}>{inline(v)}</td>")
            body.append("<tr>" + "".join(tds) + "</tr>")
        klass = "tbl summary-tbl" if summary else "tbl"
        return (f'<table class="{klass}"><colgroup>{cg}</colgroup><thead><tr>{th}</tr></thead>'
                f'<tbody>{"".join(body)}</tbody></table>')

    # ---------------------------------------------------------------- blocks
    def sub_head(self, b):
        return f'<h3 class="sub">{inline(b["head"])}</h3>' if b.get("head") else ""

    def blocks_html(self, blocks, page_no):
        out = []
        i = 0
        while i < len(blocks):
            b = blocks[i]
            typ = b.get("type")
            if typ == "item":
                rows = []
                if b.get("now"):
                    rows.append(f'<div class="lab now">지금</div><div class="txt now">{inline(b["now"])}</div>')
                if b.get("proposal"):
                    rows.append(f'<div class="lab prop">제안</div><div class="txt prop">{inline(b["proposal"])}</div>')
                if b.get("why"):
                    rows.append(f'<div class="lab why">왜</div><div class="txt why">{inline(b["why"])}</div>')
                text = f'<p class="item-text">{inline(b["text"])}</p>' if b.get("text") else ""
                grid = f'<div class="item-grid">{"".join(rows)}</div>' if rows else ""
                head = f'<div class="item-head">{inline(b.get("head", ""))}</div>' if b.get("head") else ""
                if not (rows or text):
                    self.warn.append(f"WARNING page {page_no}: item '{b.get('head', '')}' has no now/proposal/text")
                out.append(f'<div class="blk item">{head}{text}{grid}</div>')
            elif typ == "image":
                if b.get("width") == "half-pair":
                    nxt = blocks[i + 1] if i + 1 < len(blocks) else None
                    if nxt and nxt.get("type") == "image" and nxt.get("width") == "half-pair":
                        hh = self.pair_height(b, nxt)
                        a = self.image_html(b, page_no, "half-pair", fixed_h=hh)
                        c = self.image_html(nxt, page_no, "half-pair", fixed_h=hh)
                        heads = self.sub_head(b) or self.sub_head(nxt)
                        out.append(f'<div class="blk pairblk">{heads}<div class="pair">{a}{c}</div></div>')
                        i += 2
                        continue
                    self.warn.append(f"WARNING page {page_no}: half-pair image {b.get('key')} has no partner")
                out.append(f'<div class="blk figblk">{self.sub_head(b)}{self.image_html(b, page_no, b.get("width", "full"))}</div>')
            elif typ == "table":
                out.append(f'<div class="blk tblblk">{self.sub_head(b)}{self.table_html(b, page_no)}</div>')
            elif typ == "para":
                txt = b.get("text", "")
                paras = txt if isinstance(txt, list) else [txt]
                ps = "".join(f"<p>{inline(p)}</p>" for p in paras)
                out.append(f'<div class="blk para">{self.sub_head(b)}{ps}</div>')
            elif typ == "bullets":
                lis = "".join(f"<li>{inline(x)}</li>" for x in b.get("items", []))
                out.append(f'<div class="blk bullets">{self.sub_head(b)}<ul>{lis}</ul></div>')
            else:
                self.warn.append(f"WARNING page {page_no}: unknown block type '{typ}' (skipped)")
            i += 1
        return "".join(out)

    # ---------------------------------------------------------------- pages
    def kicker_html(self, p):
        k = p.get("kicker", KICKER.get(p.get("kind"), ""))
        if not k or plain(k).strip() == plain(p.get("title", "")).strip():
            return ""
        return f'<div class="kicker">{inline(k)}</div>'

    def sn_html(self):
        """the proposer's service number (proposer_id, e.g. '군번 26-...'), set after the name on one line"""
        sn = self.c.get("proposer_id")
        return f'<span class="sn">{inline(sn)}</span>' if sn else ""

    def footer(self, n):
        return (f'<footer class="foot"><span class="fl">{inline(self.c.get("header", ""))}</span>'
                f'<span class="fr">{n} / {self.n_pages}</span></footer>')

    def note_html(self, p):
        note = p.get("note")
        if not note:
            return '<div class="spacer"></div>'
        return f'<div class="spacer"></div><div class="note">{inline(note)}</div>'

    def page_summary(self, p, n):
        parts = [f'<div class="runhead"><span class="rl">{inline(self.c.get("header", ""))}</span>'
                 f'<span class="rr">{inline(self.c.get("proposer", ""))}{self.sn_html()}</span></div>',
                 self.kicker_html(p),
                 f'<h1 class="title">{inline(p.get("title", ""))}</h1>']
        if p.get("opening"):
            parts.append(f'<p class="opening">{inline(p["opening"])}</p>')
        if p.get("image"):
            parts.append(f'<div class="sum-fig">{self.image_html(p["image"], n, "full", summary=True)}</div>')
        if p.get("table"):
            parts.append(f'<div class="sum-tbl">{self.table_html(p["table"], n, summary=True)}</div>')
        if p.get("goal_line"):
            parts.append(f'<div class="goal">{inline(p["goal_line"])}</div>')
        parts.append(self.note_html(p))
        return parts

    def page_detail(self, p, n):
        parts = [self.kicker_html(p), f'<h1 class="title">{inline(p.get("title", ""))}</h1>', '<div class="title-rule"></div>']
        if p.get("lead"):
            parts.append(f'<p class="lead">{inline(p["lead"])}</p>')
        parts.append(self.blocks_html(p.get("blocks", []), n))
        parts.append(self.note_html(p))
        return parts

    def page_closing(self, p, n):
        parts = [self.kicker_html(p), f'<h1 class="title">{inline(p.get("title", ""))}</h1>', '<div class="title-rule"></div>']
        if p.get("lead"):
            parts.append(f'<p class="lead">{inline(p["lead"])}</p>')
        parts.append(self.blocks_html(p.get("blocks", []), n))
        g = p.get("goals")
        if g:
            rows = "".join(f'<div class="g-row"><div class="g-head">{inline(it.get("head", ""))}</div>'
                           f'<div class="g-text">{inline(it.get("text", ""))}</div></div>'
                           for it in g.get("items", []))
            honest = f'<p class="honest">{inline(g["honest"])}</p>' if g.get("honest") else ""
            parts.append(f'<div class="blk goals"><h3 class="sub">{inline(g.get("head", "기대효과"))}</h3>'
                         f'<div class="g-grid">{rows}</div>{honest}</div>')
        q = p.get("quote")
        if q:
            by_txt = str(q.get("by", "")).strip()
            if by_txt and not by_txt.startswith(("—", "–", "-")):
                by_txt = "— " + by_txt
            by = f'<div class="q-by">{inline(by_txt)}</div>' if by_txt else ""
            parts.append(f'<blockquote class="blk quote"><p>{inline(q.get("text", ""))}</p>{by}</blockquote>')
        if p.get("closing"):
            parts.append(f'<div class="blk closing"><p>{inline(p["closing"])}</p>'
                         f'<div class="sign">{inline(self.c.get("proposer", ""))}{self.sn_html()}</div></div>')
        parts.append(self.note_html(p))
        return parts

    def build_html(self):
        pages = []
        for i, p in enumerate(self.c.get("pages", []), 1):
            kind = p.get("kind")
            if kind == "summary":
                parts = self.page_summary(p, i)
            elif kind == "detail":
                parts = self.page_detail(p, i)
            elif kind == "closing":
                parts = self.page_closing(p, i)
            else:
                self.warn.append(f"WARNING page {i}: unknown page kind '{kind}' (rendered as detail)")
                parts = self.page_detail(p, i)
            pages.append(f'<section class="page k-{esc(kind)}" data-n="{i}"><div class="body">{"".join(parts)}</div>'
                         f'{self.footer(i)}</section>')
        title = esc(self.c.get("file_stem", "document"))
        return (f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>{title}</title>'
                f'<style>{css()}</style></head><body>{"".join(pages)}</body></html>')

    # ---------------------------------------------------------------- lint
    def lint_all(self):
        c = self.c
        texts_by_page = []
        for i, p in enumerate(c.get("pages", []), 1):
            texts_by_page.append((i, page_texts(p)))
        all_main = []
        for i, items in texts_by_page:
            main = [t for k, t in items if k != "note"]
            notes = [t for k, t in items if k == "note"]
            joined = "\n".join(main)
            all_main.append(joined)
            for m in sorted(set(CODE_RE.findall(joined + "\n" + "\n".join(notes)))):
                self.lint.append(f"LINT page {i}: internal code '{m}'")
            for m in sorted(set(TAG_RE.findall(joined + "\n" + "\n".join(notes)))):
                self.lint.append(f"LINT page {i}: source tag '{m}'")
            for w in AI_WORDS + FACT_GUARDS:
                if w in joined:
                    self.lint.append(f"LINT page {i}: avoid '{w}'")
            if re.search(r"(^|[.\n]\s*)또한", joined):
                self.lint.append(f"LINT page {i}: sentence starts with '또한'")
            if "!" in joined:
                self.lint.append(f"LINT page {i}: exclamation mark")
            if "?" in joined:
                self.lint.append(f"LINT page {i}: question mark")
            nb = sum(len(re.findall(r"\*\*(.+?)\*\*", t)) for _, t in items)
            if nb > 2:
                self.lint.append(f"LINT page {i}: {nb} bold runs (max 2)")
            t = plain(c["pages"][i - 1].get("title", ""))
            if len(t) > 30:
                self.lint.append(f"LINT page {i}: title is {len(t)} chars (> 30)")
            for s in sentences(joined):
                if len(s) > 60:
                    self.lint.append(f"STYLE page {i}: long sentence ({len(s)}): {s[:48]}…")
        doc = "\n".join(all_main)
        n_jeo = len(re.findall(r"(?<![가-힣])저는", doc))
        if n_jeo > 3:
            self.lint.append(f"LINT doc: '저는' appears {n_jeo} times (opening + closing + at most one more)")
        for w in ("제안 의미", "가슴 뚜껑", "AI로", "콘셉트 이미지", "장교 정복은", "못했습니다", "확인이 필요한", "짐작", "못 찾", "확인되지", "확인 안", "추정"):   # wording the proposer asked to drop
            if w in doc:
                self.lint.append(f"LINT doc: '{w}' should not appear ({doc.count(w)} times)")
        used = [ph for ph in PROPOSER_PHRASES if ph in doc]
        self.lint.append(f"STYLE doc: proposer phrases used ({len(used)}): {' / '.join(used) if used else '-'}")
        if not 2 <= len(used) <= 3:
            self.lint.append(f"LINT doc: use 2-3 of the proposer's phrases (now {len(used)})")
        # quote verbatim in options.json meta.phrases
        phrases = []
        try:
            with open(OPTIONS_JSON, encoding="utf-8") as f:
                phrases = [x.get("text", "") for x in json.load(f).get("meta", {}).get("phrases", [])]
        except Exception as e:  # noqa: BLE001
            self.lint.append(f"LINT doc: could not read {OPTIONS_JSON}: {e}")
        for i, p in enumerate(c.get("pages", []), 1):
            q = p.get("quote")
            if q and phrases:
                qt = plain(q.get("text", "")).strip().strip("'\"‘’“”「」")
                if not any(qt == ph.strip().strip("'\"‘’“”「」") for ph in phrases):
                    self.lint.append(f"LINT page {i}: quote is not verbatim in options.json meta.phrases: {qt}")
            if p.get("kind") == "closing":
                g = p.get("goals") or {}
                if len(g.get("items", [])) != 3:
                    self.lint.append(f"LINT page {i}: goals should have the three big goals (now {len(g.get('items', []))})")
                if not g.get("honest"):
                    self.lint.append(f"LINT page {i}: goals.honest (no data on uniform -> applications) is missing")


def sentences(text):
    out = []
    for line in text.split("\n"):
        for s in re.split(r"(?<=[.。])\s+", line):
            s = plain(s).strip()
            if s:
                out.append(s)
    return out


def page_texts(p):
    """(kind, text) pairs of all visible text of one page, in order."""
    out = []

    def add(k, v):
        if v:
            if isinstance(v, list):
                for x in v:
                    out.append((k, str(x)))
            else:
                out.append((k, str(v)))

    add("kicker", p.get("kicker"))
    add("title", p.get("title"))
    add("opening", p.get("opening"))
    add("lead", p.get("lead"))
    if p.get("image"):
        add("caption", p["image"].get("caption"))
    if p.get("table"):
        add("table", p["table"].get("cols"))
        for r in p["table"].get("rows", []):
            add("table", r)
    add("goal_line", p.get("goal_line"))
    for b in p.get("blocks", []):
        add("head", b.get("head"))
        add("text", b.get("text"))
        add("now", b.get("now"))
        add("proposal", b.get("proposal"))
        add("why", b.get("why"))
        add("caption", b.get("caption"))
        add("bullets", b.get("items"))
        if b.get("type") == "table":
            add("table", b.get("cols"))
            for r in b.get("rows", []):
                add("table", r)
    g = p.get("goals")
    if g:
        add("head", g.get("head"))
        for it in g.get("items", []):
            add("goal", it.get("head"))
            add("goal", it.get("text"))
        add("honest", g.get("honest"))
    if p.get("quote"):
        add("quote", p["quote"].get("text"))
        add("quote_by", p["quote"].get("by"))
    add("closing", p.get("closing"))
    add("note", p.get("note"))
    return out


# =========================================================================== markdown export
def to_md(c):
    who = " ".join(plain(c.get(k, "")) for k in ("proposer", "proposer_id") if c.get(k))
    L = [f"# {plain(c.get('header', ''))}", who, ""]
    n = len(c.get("pages", []))

    def img_line(img):
        # no image key or file name here: keys carry internal option codes (the build log's IMG
        # lines say which file each picture used); the .md is a clean text export of the pages.
        cap = plain(img.get("caption", "")) if img.get("caption") else ""
        return f"[그림] {cap}".rstrip()

    def table_lines(t):
        cols = [plain(x).replace("\n", " / ") for x in t.get("cols", [])]
        out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
        for r in t.get("rows", []):
            out.append("| " + " | ".join(plain(x).replace("\n", " / ") for x in r) + " |")
        return out

    for i, p in enumerate(c.get("pages", []), 1):
        kind = p.get("kind")
        L.append(f"---------------------------------------------------------------- {i} / {n} ({kind})")
        k = p.get("kicker", KICKER.get(kind, ""))
        if k:
            L.append(f"[{plain(k)}]")
        L.append(f"## {plain(p.get('title', ''))}")
        L.append("")
        for key in ("opening", "lead"):
            if p.get(key):
                L += [plain(p[key]), ""]
        if p.get("image"):
            L += [img_line(p["image"]), ""]
        if p.get("table"):
            L += table_lines(p["table"]) + [""]
        if p.get("goal_line"):
            L += [f"목표: {plain(p['goal_line'])}", ""]
        for b in p.get("blocks", []):
            t = b.get("type")
            if b.get("head") and t != "item":
                L.append(f"### {plain(b['head'])}")
            if t == "item":
                if b.get("head"):
                    L.append(f"### {plain(b['head'])}")
                if b.get("text"):
                    L.append(plain(b["text"]))
                for lab, key in (("지금", "now"), ("제안", "proposal"), ("왜", "why")):
                    if b.get(key):
                        L.append(f"- {lab}: {plain(b[key])}")
            elif t == "image":
                L.append(img_line(b))
            elif t == "table":
                L += table_lines(b)
            elif t == "para":
                txt = b.get("text", "")
                for x in (txt if isinstance(txt, list) else [txt]):
                    L.append(plain(x))
            elif t == "bullets":
                for x in b.get("items", []):
                    L.append(f"- {plain(x)}")
            L.append("")
        g = p.get("goals")
        if g:
            L.append(f"### {plain(g.get('head', '기대효과'))}")
            for it in g.get("items", []):
                L.append(f"- {plain(it.get('head', ''))}: {plain(it.get('text', ''))}")
            if g.get("honest"):
                L.append(plain(g["honest"]))
            L.append("")
        q = p.get("quote")
        if q:
            L += [f"> {plain(q.get('text', ''))}", f"> — {plain(q.get('by', ''))}", ""]
        if p.get("closing"):
            L += [plain(p["closing"]), who, ""]
        if p.get("note"):
            L += [plain(p["note"]), ""]
        L.append(f"(쪽 아래: {plain(c.get('header', ''))} · {i} / {n})")
        L.append("")
    return "\n".join(L).rstrip() + "\n"


# =========================================================================== CSS
def css():
    faces = "".join(
        f"@font-face{{font-family:'PD';src:url('{Path(FONT_DIR, f'Pretendard-{name}.otf').as_uri()}') format('opentype');"
        f"font-weight:{w};font-style:normal;font-display:block;}}"
        for w, name in FONT_FACES)
    return faces + f"""
@page {{ size: 210mm 297mm; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{
  font-family: 'PD', 'Pretendard', sans-serif; color: {INK}; background: #fff;
  font-size: 11pt; line-height: 1.62; letter-spacing: -0.003em;
  word-break: keep-all; overflow-wrap: anywhere; line-break: strict; hyphens: none;
  font-kerning: normal; text-rendering: geometricPrecision;
}}
@media screen {{
  body {{ background: #E4E6E4; padding: 8mm 0; }}
  .page {{ margin: 0 auto 8mm; outline: 0.3mm solid #C9CDCA; }}
}}
strong {{ font-weight: 700; }}
p, .txt, td, li, .g-text, figcaption {{ text-wrap: pretty; }}

/* ---------------------------------------------------------------- page box */
.page {{ position: relative; width: 210mm; height: 297mm; overflow: hidden; background: #fff;
         break-after: page; page-break-after: always; }}
.page:last-child {{ break-after: auto; page-break-after: auto; }}
.body {{ position: absolute; top: {M_TOP}mm; left: {M_SIDE}mm; right: {M_SIDE}mm; bottom: {M_BOTTOM}mm;
         display: flex; flex-direction: column; }}
.body > * {{ flex-shrink: 0; }}
.spacer {{ flex: 1 0 3mm; }}
.foot {{ position: absolute; left: {M_SIDE}mm; right: {M_SIDE}mm; bottom: 9mm;
         display: flex; justify-content: space-between; align-items: baseline;
         font-size: 8pt; line-height: 1.3; color: {MUTED}; border-top: 0.4pt solid {RULE}; padding-top: 1.8mm; }}
.foot .fr {{ font-variant-numeric: tabular-nums; letter-spacing: 0.02em; }}

/* ---------------------------------------------------------------- headings */
.runhead {{ position: relative; display: flex; justify-content: space-between; align-items: baseline;
            font-size: 9.5pt; line-height: 1.3; padding-bottom: 2.4mm; border-bottom: 0.7pt solid {GREEN}; }}
.runhead .rl {{ color: {GREEN}; font-weight: 600; letter-spacing: 0.005em; }}
.runhead .rr {{ color: {INK}; font-weight: 500; }}
.runhead .sn, .closing .sign .sn {{ margin-left: 2.4mm; color: {MUTED}; font-weight: 500; font-variant-numeric: tabular-nums; }}
.runhead::after {{ content: ''; position: absolute; left: 0; bottom: -1.45pt; width: 16mm; height: 2.2pt; background: {GOLD}; }}
.kicker {{ font-size: 9.5pt; line-height: 1.3; font-weight: 600; color: {GREEN}; letter-spacing: 0.02em; }}
.k-summary .kicker {{ margin-top: 9mm; }}
.title {{ font-weight: 700; color: {INK}; letter-spacing: -0.022em; text-wrap: balance; }}
.k-summary .title {{ font-size: 21pt; line-height: 1.32; margin-top: 2mm; }}
.k-detail .title, .k-closing .title {{ font-size: 19.5pt; line-height: 1.32; margin-top: 1.6mm; }}
.title-rule {{ height: 0; border-top: 0.5pt solid {RULE}; margin-top: 3.6mm; }}
.opening {{ font-size: 11.5pt; line-height: 1.72; margin-top: 4.5mm; }}
.lead {{ font-size: 11pt; line-height: 1.68; margin-top: 4mm; }}
h3.sub {{ font-size: 12pt; line-height: 1.35; font-weight: 700; color: {INK}; margin-bottom: 2mm; letter-spacing: -0.01em; }}

/* ---------------------------------------------------------------- blocks */
.blk {{ margin-top: 5mm; }}
.para p + p {{ margin-top: 2mm; }}
.bullets ul {{ list-style: none; }}
.bullets li {{ position: relative; padding-left: 4.6mm; }}
.bullets li + li {{ margin-top: 1.2mm; }}
.bullets li::before {{ content: ''; position: absolute; left: 0.6mm; top: 0.68em; width: 1.5mm; height: 1.5mm; background: {GREEN}; }}

.item + .item {{ margin-top: 3.2mm; border-top: 0.5pt solid {RULE}; padding-top: 3.2mm; }}
.item-head {{ font-size: 12pt; line-height: 1.35; font-weight: 700; margin-bottom: 1.8mm; letter-spacing: -0.01em; }}
.item-text {{ margin-bottom: 1mm; }}
.item-grid {{ display: grid; grid-template-columns: 11mm 1fr; column-gap: 2.5mm; row-gap: 1.1mm; align-items: baseline; }}
.item-grid .lab {{ font-size: 9.5pt; line-height: 1.4; font-weight: 600; letter-spacing: 0.02em; }}
.item-grid .lab.now {{ color: {MUTED}; }}
.item-grid .lab.prop {{ color: {GREEN}; }}
.item-grid .lab.why {{ color: {MUTED}; }}
.item-grid .txt {{ font-size: 11pt; line-height: 1.6; }}
.item-grid .txt.prop {{ color: {GREEN}; font-weight: 600; }}
.item-grid .txt.why {{ color: {MUTED}; font-size: 10.5pt; }}

/* ---------------------------------------------------------------- figures */
.fig {{ display: flex; flex-direction: column; align-items: center; margin: 0 auto; }}
.imgwrap {{ position: relative; overflow: hidden; }}
.imgwrap img {{ display: block; object-fit: contain; }}
.imgwrap.missing {{ display: flex; align-items: center; justify-content: center; background: {BOX}; color: {MUTED}; font-size: 9pt; }}
figcaption {{ font-size: 9.5pt; line-height: 1.45; color: {MUTED}; margin-top: 2mm; text-align: center; }}
.pair {{ display: flex; justify-content: space-between; gap: {GUTTER}mm; }}
.sum-fig {{ margin-top: 6mm; }}

/* ---------------------------------------------------------------- tables */
.tbl {{ width: 100%; table-layout: fixed; border-collapse: collapse; font-size: 10.5pt; line-height: 1.48; }}
.tbl th {{ background: {GREEN}; color: #fff; font-weight: 600; font-size: 10pt; text-align: left;
           padding: 1.7mm 3mm 1.6mm; line-height: 1.35; letter-spacing: 0.01em; }}
.tbl td {{ padding: 2.1mm 3mm 2.2mm; vertical-align: top; border-bottom: 0.5pt solid {RULE}; }}
.tbl tbody tr:nth-child(even) td {{ background: {BOX}; }}
.tbl td.rowhead {{ font-weight: 600; }}
.tbl td.emph {{ color: {GREEN}; font-weight: 600; }}
.sum-tbl {{ margin-top: 6.5mm; }}

/* ---------------------------------------------------------------- summary bits */
.goal {{ margin-top: 4.5mm; background: {BOX}; border-left: 0.9mm solid {GREEN};
         padding: 2.8mm 4.5mm 2.9mm; font-size: 10.5pt; line-height: 1.55; font-weight: 500; }}

/* ---------------------------------------------------------------- closing bits */
.goals .g-grid {{ border-top: 0.7pt solid {GREEN}; }}
.goals .g-row {{ display: grid; grid-template-columns: 50mm 1fr; column-gap: 4mm; align-items: baseline;
                 padding: 1.9mm 0 2mm; border-bottom: 0.5pt solid {RULE}; }}
.goals .g-head {{ font-size: 10.5pt; line-height: 1.5; font-weight: 700; color: {GREEN}; }}
.goals .g-text {{ font-size: 11pt; line-height: 1.6; }}
.goals .honest {{ margin-top: 1.8mm; font-size: 10pt; line-height: 1.55; color: {MUTED}; }}
.quote {{ border-left: 2pt solid {GOLD}; padding: 0.4mm 0 0.6mm 5mm; margin-top: 6mm; }}
.quote p {{ font-size: 12.5pt; line-height: 1.5; font-weight: 600; letter-spacing: -0.012em; }}
.quote .q-by {{ margin-top: 1.4mm; font-size: 9.5pt; line-height: 1.4; color: {MUTED}; }}
.closing {{ margin-top: 5mm; }}
.closing p {{ font-size: 11.5pt; line-height: 1.75; }}
.closing .sign {{ margin-top: 1mm; text-align: right; font-size: 10.5pt; font-weight: 600; letter-spacing: 0.02em; }}

/* ---------------------------------------------------------------- footnote */
.note {{ position: relative; font-size: 8pt; line-height: 1.5; color: {MUTED}; padding-top: 2.4mm; }}
.note::before {{ content: ''; position: absolute; left: 0; top: 0; width: 28mm; border-top: 0.5pt solid {MUTED}; }}
"""


# =========================================================================== render (Node + Playwright)
RENDER_JS = r"""
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [htmlUrl, pdfPath, reportPath] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 794, height: 1123 } });
  await page.emulateMedia({ media: 'print' });
  await page.goto(htmlUrl, { waitUntil: 'load' });
  await page.evaluate(async () => {
    const ws = [400, 500, 600, 700, 800];
    await Promise.all(ws.map(w => document.fonts.load(`${w} 12px PD`, '가A1')));
    await document.fonts.ready;
    await Promise.all([...document.images].map(im => im.complete ? 0 :
      new Promise(r => { im.onload = im.onerror = r; })));
  });
  const report = await page.evaluate(() => {
    const PX = 96 / 25.4;
    const out = { pages: [], fonts: [], images: [] };
    document.fonts.forEach(f => out.fonts.push(`${f.family} ${f.weight} ${f.status}`));
    document.querySelectorAll('img').forEach(im => out.images.push({
      src: im.getAttribute('src'), ok: im.complete && im.naturalWidth > 0 }));
    document.querySelectorAll('.page').forEach((pg, idx) => {
      const body = pg.querySelector('.body');
      const b = body.getBoundingClientRect();
      let maxBottom = b.top, worst = '';
      const wide = [];
      body.querySelectorAll('*').forEach(el => {
        if (el.closest('.imgwrap') && !el.classList.contains('imgwrap')) return;  // cropped picture: the wrapper clips
        const r = el.getBoundingClientRect();
        if (r.width === 0 && r.height === 0) return;
        if (r.bottom > maxBottom) { maxBottom = r.bottom; worst = el.className || el.tagName; }
        if (r.right > b.right + 1 || r.left < b.left - 1)
          wide.push(`${el.tagName.toLowerCase()}.${el.className}: ${(el.textContent || '').trim().slice(0, 30)}`);
        if (['P', 'TD', 'TH', 'LI', 'DIV', 'FIGCAPTION', 'H1', 'H3'].includes(el.tagName) &&
            el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflow !== 'hidden')
          wide.push(`${el.tagName.toLowerCase()} scrollWidth: ${(el.textContent || '').trim().slice(0, 30)}`);
      });
      const spacer = body.querySelector(':scope > .spacer');
      const free = spacer ? spacer.getBoundingClientRect().height / PX - 3 : null;
      const figs = [...pg.querySelectorAll('.imgwrap')].map(w => ({
        key: w.dataset.key, wmm: w.getBoundingClientRect().width / PX, hmm: w.getBoundingClientRect().height / PX }));
      out.pages.push({
        n: idx + 1,
        overflow_mm: Math.max(0, (maxBottom - b.bottom) / PX),
        worst, free_mm: free, body_h_mm: b.height / PX,
        wide: [...new Set(wide)].slice(0, 6), figs });
    });
    return out;
  });
  await page.pdf({ path: pdfPath, format: 'A4', printBackground: true, preferCSSPageSize: true });
  fs.writeFileSync(reportPath, JSON.stringify(report));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


def node_env():
    env = dict(os.environ)
    paths = [p for p in env.get("NODE_PATH", "").split(":") if p]
    try:
        root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True, timeout=20).stdout.strip()
        if root:
            paths.append(root)
    except Exception:  # noqa: BLE001
        pass
    paths += NODE_PATHS
    env["NODE_PATH"] = ":".join(dict.fromkeys(p for p in paths if os.path.isdir(p)))
    return env


def render_pdf(html_path, pdf_path):
    with tempfile.TemporaryDirectory(prefix="docpy_") as td:
        js = os.path.join(td, "render.js")
        rep = os.path.join(td, "report.json")
        with open(js, "w", encoding="utf-8") as f:
            f.write(RENDER_JS)
        proc = subprocess.run(["node", js, Path(html_path).resolve().as_uri(), str(pdf_path), rep],
                              capture_output=True, text=True, env=node_env(), timeout=300)
        if proc.returncode != 0:
            sys.stderr.write(proc.stdout + proc.stderr)
            raise SystemExit("ERROR: Chromium render failed")
        with open(rep, encoding="utf-8") as f:
            return json.load(f)


# =========================================================================== previews
def previews(pdf, pdir, dpi=110):
    os.makedirs(pdir, exist_ok=True)
    for f in os.listdir(pdir):
        if re.match(r"page-\d+\.png$", f) or f == "contact.png" or f.startswith("_raw"):
            os.remove(os.path.join(pdir, f))
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", str(pdf), os.path.join(pdir, "_raw")], check=True)
    raws = sorted((f for f in os.listdir(pdir) if f.startswith("_raw")),
                  key=lambda s: int(re.search(r"(\d+)\.png$", s).group(1)))
    outs = []
    for k, f in enumerate(raws, 1):
        dst = os.path.join(pdir, f"page-{k:02d}.png")
        os.replace(os.path.join(pdir, f), dst)
        outs.append(dst)
    if outs:
        ims = [Image.open(p).convert("RGB") for p in outs]
        gap, pad = 28, 28
        w, h = ims[0].size
        total_w = pad * 2 + len(ims) * w + (len(ims) - 1) * gap
        sheet = Image.new("RGB", (total_w, h + 2 * pad), (228, 230, 228))
        for k, im in enumerate(ims):
            x = pad + k * (w + gap)
            sheet.paste(im, (x, pad))
            # hairline frame so white pages read as pages
            for dx in range(w):
                sheet.putpixel((x + dx, pad - 1), (200, 204, 201))
                sheet.putpixel((x + dx, pad + h), (200, 204, 201))
            for dy in range(-1, h + 1):
                sheet.putpixel((x - 1, pad + dy), (200, 204, 201))
                sheet.putpixel((x + w, pad + dy), (200, 204, 201))
        if sheet.width > 2400:
            r = 2400 / sheet.width
            sheet = sheet.resize((2400, round(sheet.height * r)), Image.LANCZOS)
        sheet.save(os.path.join(pdir, "contact.png"), optimize=True)
    return outs


# =========================================================================== main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("content")
    ap.add_argument("outdir")
    ap.add_argument("--preview-dir")
    args = ap.parse_args()

    with open(args.content, encoding="utf-8") as f:
        c = json.load(f)
    stem = c.get("file_stem") or Path(args.content).stem
    os.makedirs(args.outdir, exist_ok=True)
    html_path = Path(args.outdir, stem + ".html").resolve()
    pdf_path = Path(args.outdir, stem + ".pdf").resolve()
    md_path = Path(args.outdir, stem + ".md").resolve()

    bld = Builder(c)
    doc = bld.build_html()
    bld.lint_all()
    html_path.write_text(doc, encoding="utf-8")
    md_path.write_text(to_md(c), encoding="utf-8")

    rep = render_pdf(html_path, pdf_path)

    for line in bld.img_log:
        print(line)
    msgs = list(bld.warn)
    for im in rep["images"]:
        if not im["ok"]:
            msgs.append(f"WARNING image failed to load in Chromium: {im['src']}")
    not_loaded = [f for f in rep["fonts"] if not f.endswith("loaded") and f.split()[0] == "PD"
                  and f.split()[1] in ("400", "500", "600", "700")]
    if not_loaded:
        msgs.append(f"WARNING fonts not loaded: {', '.join(not_loaded)}")
    for pg in rep["pages"]:
        if pg["overflow_mm"] > 0.2:
            msgs.append(f"WARNING overflow page {pg['n']} by {pg['overflow_mm']:.1f} mm (lowest: {pg['worst']})")
        for w in pg["wide"]:
            msgs.append(f"WARNING page {pg['n']} horizontal overflow: {w}")
    # PDF checks
    try:
        info = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True).stdout
        m = re.search(r"Pages:\s+(\d+)", info)
        npdf = int(m.group(1)) if m else -1
        if npdf != bld.n_pages:
            msgs.append(f"WARNING PDF has {npdf} pages, content has {bld.n_pages}")
        psize = re.search(r"Page size:\s+([\d.]+) x ([\d.]+)", info)
        if psize and (abs(float(psize.group(1)) - 595.28) > 1.5 or abs(float(psize.group(2)) - 841.89) > 1.5):
            msgs.append(f"WARNING PDF page size {psize.group(1)} x {psize.group(2)} pt is not A4")
        fonts = subprocess.run(["pdffonts", str(pdf_path)], capture_output=True, text=True).stdout.splitlines()[2:]
        names = sorted({ln.split()[0].split("+")[-1] for ln in fonts if ln.strip()})
        other = [n for n in names if not n.startswith("Pretendard")]
        if other:
            msgs.append(f"WARNING PDF uses fonts other than Pretendard: {', '.join(other)}")
        print(f"PDF  {npdf} pages, fonts: {', '.join(names)}")
    except FileNotFoundError:
        pass
    for pg in rep["pages"]:
        free = pg["free_mm"]
        kind = c["pages"][pg["n"] - 1].get("kind")
        free_s = f"{free:.1f} mm free" if free is not None and pg["overflow_mm"] <= 0.2 else "FULL"
        figs = ", ".join(f"{f.get('key', '?')} {f['wmm']:.0f}x{f['hmm']:.0f}" for f in pg["figs"])
        print(f"FIT  page {pg['n']} ({kind}): {free_s}" + (f"; figures(mm) {figs}" if figs else ""))
    for line in msgs:
        print(line)
    for line in bld.lint:
        print(line)

    print(f"OUT  {pdf_path}")
    print(f"OUT  {html_path}")
    print(f"OUT  {md_path}")
    if args.preview_dir:
        outs = previews(pdf_path, args.preview_dir)
        print(f"OUT  {len(outs)} previews + contact.png in {os.path.abspath(args.preview_dir)}")
    n_warn = sum(1 for m in msgs if m.startswith("WARNING"))
    print(f"DONE {stem}: {bld.n_pages} pages, {n_warn} warnings, "
          f"{sum(1 for x in bld.lint if x.startswith('LINT'))} lint")


if __name__ == "__main__":
    main()
