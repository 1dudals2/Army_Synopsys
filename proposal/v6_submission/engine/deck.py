#!/usr/bin/env python3
"""deck.py - build one 16:9 proposal deck from a content JSON.

    python3 deck.py <content.json> <outdir> [--preview-dir DIR] [--no-pdf]

Writes <outdir>/<file_stem>.pptx, .pdf (LibreOffice) and .md (plain-text export),
then PNG previews <preview-dir>/slide-NN.png and <preview-dir>/contact.png.

Design: white page, near-black text, accent 암록 #2A5034, gold #B8923A only.
Fonts: Pretendard for latin and east-asian runs. Body never below 14 pt.

Content schema (short):
  deck, category_no, category, file_stem, title, footer,
  slides: [ {kind: cover, title, subtitle, lead, proposer, images:[{key, crop?}]},
            {kind: content, stage, title, lead?, layout, blocks:[...], images:[...], note?,
             text_ratio?} ]
  layouts: text-left | text-top | image-large | two-images | text-only
           text_ratio = share of the content width for text (text-left 0.52, image-large 0.33)
  blocks : para{text: str | [str, ...]} | bullets{items} | callouts{items:[{label,text}]} |
           table{head, rows, widths?} | quote{text, by} | goals{title?, items:[{head,text}]}
  images : {key, caption?, crop?: [l, t, r, b] fractions, alt?}; read from IMG_DIR at build time
  inline : **굵게** marks bold text; a no-break space (U+00A0) keeps two words on one line.

Notes:
  * Images keep their aspect ratio; several images form one justified row, a stack or a grid,
    whichever gives the largest even pictures. Captions sit under each image.
  * Cover: a full-height panel on the right in the studio backdrop colour on every deck.
    Studio photos are merged into it seamlessly; other images (a close-up photo, a mark on
    its own tile) sit on it as cards with rounded corners and a soft shadow.
  * Straight single quotes are drawn as typographic ones (‘ ’), as in the figures.
  * Text is measured with the real Pretendard outlines. Body text shrinks 16 -> 15 -> 14 pt
    only; if it still does not fit, a WARNING names the slide. LINT lines flag internal codes,
    source tags, AI-like or over-polite words and a few decided wording rules.
  * The .pptx keeps normal wrapping (PowerPoint wraps Korean by word, eaLnBrk=0). The PDF is
    made from a copy with our own line breaks, and LibreOffice's Asian/Latin auto-spacing is
    switched off through UNO, so '2009년' or '제13조' are never split or spaced.
"""
import argparse
import datetime
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import time

import io

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.shapes import PP_PLACEHOLDER
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt
from lxml import etree

# --------------------------------------------------------------------------- paths
IMG_DIR = "/home/user/Army_Synopsys/proposal/v5_options/img"
FONT_DIR = "/root/.fonts"
SCRATCH = "/tmp/claude-0/s/989344684159/scratchpad/v6"
LO_PROFILE = SCRATCH + "/lo_profile"

# --------------------------------------------------------------------------- design
SW, SH = 13.333, 7.5                 # slide size (in)
MX = 0.62                            # left/right margin
CW = SW - 2 * MX                     # content width
INK, INK2, MUTED, RULE = "1A1A1A", "5A5A5A", "8C8C8C", "D9D9D9"
GREEN, GOLD, WHITE = "2A5034", "B8923A", "FFFFFF"
LABEL_COLOR = {"현재": INK2, "문제": GOLD, "아쉬운 점": GOLD, "제안": GREEN}

FONT_NAME = {"regular": "Pretendard", "bold": "Pretendard", "serif": "Noto Serif KR",
             "semibold": "Pretendard SemiBold", "medium": "Pretendard Medium"}
FONT_FILE = {"regular": "Pretendard-Regular.otf", "bold": "Pretendard-Bold.otf",
             "semibold": "Pretendard-SemiBold.otf", "medium": "Pretendard-Medium.otf"}

# vertical rhythm of content slides (in)
TOPBAR_Y = 0.40
TITLE_Y = 0.94
FOOT_RULE_Y = 6.98
FOOT_TEXT_Y = 7.06
BLOCK_GAP = 0.24

# size ladders: index 1 = preferred, last = floor (body never < 14).
# index 0 is a roomy step used only on text-only slides that would otherwise leave much
# of the page empty (e.g. a 현재/문제/제안 slide without a picture).
LADDER = {
    "body": [17, 16, 15, 14],
    "card": [17, 15, 14.5, 14],
    "table": [16, 15, 14.5, 14],
    "quote": [24, 22, 20, 18],
    "goal_head": [18, 17, 16, 15],
}
LV_ROOMY, LV_START, LV_FLOOR = 0, 1, 3
TITLE_SIZES = [28, 26, 24]
LEAD_SIZES = [19, 18]
CAPTION_PT = 11.5
NOTE_PT = 11
FOOT_PT = 11

WARNINGS = []
CFG = {"hard_breaks": False}   # True while building the copy that LibreOffice turns into the PDF


def warn(msg):
    if msg in WARNINGS:
        return
    WARNINGS.append(msg)
    print("WARNING: " + msg, file=sys.stderr)


# --------------------------------------------------------------------------- measuring
class Meter:
    """Text width/wrap estimate with the real Pretendard outlines."""

    BASE = 200

    def __init__(self):
        self.fonts = {}
        for w, f in FONT_FILE.items():
            path = os.path.join(FONT_DIR, f)
            self.fonts[w] = ImageFont.truetype(path, self.BASE) if os.path.exists(path) else None

    def width(self, text, pt, weight="regular"):
        f = self.fonts.get(weight) or self.fonts["regular"]
        if f is None:
            return len(text) * pt * 0.9 / 72
        return f.getlength(text) * pt / self.BASE / 72.0

    def wrap(self, runs, pt, width_in):
        """runs: [(text, weight)] for one paragraph (may hold '\n').
        Returns list of lines, each a list of (text, weight). Breaks at spaces only
        (the way LibreOffice and PowerPoint wrap Korean with eaLnBrk=0)."""
        width_in *= 0.965                      # safety for kerning/renderer drift
        lines, cur, cur_w = [], [], 0.0
        # split into atoms: words with their weights, spaces, hard breaks
        atoms = []
        for text, wt in runs:
            for part in re.split(r"(\n| )", text):
                if part == "":
                    continue
                atoms.append((part, wt))
        # merge consecutive non-space atoms into words (a word may mix weights)
        words, buf = [], []
        for a in atoms:
            if a[0] in (" ", "\n"):
                if buf:
                    words.append(buf)
                    buf = []
                words.append(a[0])
            else:
                buf.append(a)
        if buf:
            words.append(buf)
        space_w = self.width(" ", pt)
        pending_space = False
        for wd in words:
            if wd == "\n":
                lines.append(cur)
                cur, cur_w, pending_space = [], 0.0, False
                continue
            if wd == " ":
                pending_space = bool(cur)
                continue
            ww = sum(self.width(t, pt, w) for t, w in wd)
            add = ww + (space_w if pending_space else 0)
            if cur and cur_w + add > width_in:
                lines.append(cur)
                cur, cur_w = [], 0.0
                pending_space = False
                add = ww
            if not cur and ww > width_in:      # a single word longer than the line
                for t, w in wd:
                    for ch in t:
                        cw = self.width(ch, pt, w)
                        if cur and cur_w + cw > width_in:
                            lines.append(cur)
                            cur, cur_w = [], 0.0
                        cur.append((ch, w))
                        cur_w += cw
                pending_space = False
                continue
            if pending_space:
                cur.append((" ", "regular"))
            cur.extend(wd)
            cur_w += add
            pending_space = False
        if cur or not lines:
            lines.append(cur)
        return lines

    def n_lines(self, runs, pt, width_in):
        return len(self.wrap(runs, pt, width_in))


M = Meter()


NBSP = " "
# one-syllable words that belong to the NEXT word (미 육군, 그 경험, 한 번, 안 맞다 ...)
GLUE_FWD = set("미 그 이 저 약 총 각 매 새 옛 첫 양 한 두 세 네 안 못 및 전".split())
# one-syllable words that belong to the PREVIOUS word (3군 중, 행사 때, 알 수, 전역 후 ...)
GLUE_BACK = set("중 때 수 등 것 뒤 후 뿐 듯 간".split())
_PUNCT_TAIL = re.compile(r"[\)\]'’”,.:;!?]+$")
# a short quoted term ('3년에 한 줄씩', '육군 상징색') stays on one line
_QUOTED = re.compile(r"'[^'\n]*'")
QUOTE_GLUE_MAX = 8                      # longer terms may wrap: a rigid chunk leaves ragged lines in narrow boxes


def _glue_quoted(m):
    q = m.group(0)
    return q.replace(" ", NBSP) if len(q) - 2 <= QUOTE_GLUE_MAX else q


def curly(text):
    """typographic single quotes: '중추' -> ‘중추’ (the figures already use them)"""
    return _QUOTED.sub(lambda m: "‘" + m.group(0)[1:-1] + "’", text or "")


def glue(text, quotes=True):
    """Line-breaking hints, applied only to what is drawn (the JSON keeps plain
    spaces): a no-break space ties a one-syllable Korean word to its neighbour, and ties
    the last two words of every paragraph so no word ever stands alone on the last line,
    and (quotes=True) keeps a short quoted term ('3년에 한 줄씩') on one line.
    Straight single quotes are drawn as typographic ones (‘ ’).
    Works the same in PowerPoint (which wraps the .pptx itself) and in our PDF line breaks."""
    if not text:
        return text
    out = []
    for line in text.split("\n"):
        if quotes:
            line = _QUOTED.sub(_glue_quoted, line)
        line = curly(line)
        toks = line.split(" ")
        if len(toks) < 2:
            out.append(line)
            continue
        seps = [" "] * (len(toks) - 1)
        for i, t in enumerate(toks):
            bare = t.replace("**", "")
            if i < len(toks) - 1 and bare in GLUE_FWD:
                seps[i] = NBSP
            if i > 0 and _PUNCT_TAIL.sub("", bare) in GLUE_BACK:
                seps[i - 1] = NBSP
        if len(toks) >= 3 and len(toks[-1].replace("**", "")) <= 12:
            seps[-1] = NBSP                      # no widow on the last line
        out.append("".join(t + s for t, s in zip(toks, seps + [""])))
    return "\n".join(out)


def parse_inline(text, base="regular", strong="bold", quotes=True):
    """'**굵게**' -> [(text, weight)] (with line-breaking glue, see glue())"""
    out = []
    for i, part in enumerate(re.split(r"\*\*", glue(text or "", quotes))):
        if part:
            out.append((part, strong if i % 2 else base))
    return out or [("", base)]


def balanced_width(runs, pt, width):
    """narrowest width that keeps the same number of lines -> even lines, no orphan word"""
    n = M.n_lines(runs, pt, width)
    if n <= 1:
        return width
    lo, hi = width * 0.45, width
    for _ in range(14):
        mid = (lo + hi) / 2
        if M.n_lines(runs, pt, mid) <= n:
            hi = mid
        else:
            lo = mid
    return min(width, hi + 0.04)


def line_h(pt, ratio):
    return pt * ratio / 72.0


# --------------------------------------------------------------------------- xml helpers
def _srgb(parent, color):
    sf = etree.SubElement(parent, qn("a:solidFill"))
    c = etree.SubElement(sf, qn("a:srgbClr"))
    c.set("val", color)
    return sf


def _set_run(r, text, size, weight, color, spacing=None):
    r.text = text
    rPr = r._r.get_or_add_rPr()
    for ch in list(rPr):
        rPr.remove(ch)
    rPr.set("lang", "ko-KR")
    rPr.set("altLang", "en-US")
    rPr.set("sz", str(int(round(size * 100))))
    rPr.set("b", "1" if weight in ("bold", "serif") else "0")
    rPr.set("dirty", "0")
    if spacing is not None:
        rPr.set("spc", str(int(spacing * 100)))
    _srgb(rPr, color)
    face = FONT_NAME.get(weight, "Pretendard")
    lat = etree.SubElement(rPr, qn("a:latin"))
    lat.set("typeface", face)
    lat.set("pitchFamily", "34")
    lat.set("charset", "0")
    ea = etree.SubElement(rPr, qn("a:ea"))
    ea.set("typeface", face)
    ea.set("pitchFamily", "34")
    ea.set("charset", "-127")
    cs = etree.SubElement(rPr, qn("a:cs"))
    cs.set("typeface", face)


def _set_ppr(p, align="l", line_pt=None, before=0, after=0, bullet=None, mar_l=0, indent=0):
    pPr = p._p.get_or_add_pPr()
    for ch in list(pPr):
        pPr.remove(ch)
    pPr.set("algn", align)
    pPr.set("eaLnBrk", "0")
    pPr.set("latinLnBrk", "0")
    pPr.set("hangingPunct", "1")
    if mar_l:
        pPr.set("marL", str(int(Emu(Inches(mar_l)))))
    if indent:
        pPr.set("indent", str(int(Emu(Inches(indent)))))
    if line_pt:
        ln = etree.SubElement(pPr, qn("a:lnSpc"))
        etree.SubElement(ln, qn("a:spcPts")).set("val", str(int(round(line_pt * 100))))
    sb = etree.SubElement(pPr, qn("a:spcBef"))
    etree.SubElement(sb, qn("a:spcPts")).set("val", str(int(round(before * 100))))
    sa = etree.SubElement(pPr, qn("a:spcAft"))
    etree.SubElement(sa, qn("a:spcPts")).set("val", str(int(round(after * 100))))
    if bullet:
        bc = etree.SubElement(pPr, qn("a:buClr"))
        etree.SubElement(bc, qn("a:srgbClr")).set("val", bullet.get("color", GOLD))
        etree.SubElement(pPr, qn("a:buSzPct")).set("val", str(int(bullet.get("size_pct", 100) * 1000)))
        bf = etree.SubElement(pPr, qn("a:buFont"))
        bf.set("typeface", "Pretendard")
        etree.SubElement(pPr, qn("a:buChar")).set("char", bullet.get("char", "•"))
    else:
        etree.SubElement(pPr, qn("a:buNone"))


def _hard_wrap(runs, size, width):
    """Break lines ourselves (at spaces, as PowerPoint does for Korean) and mark them
    with '\n'. Used only for the PDF copy: LibreOffice would otherwise break
    '2009' | '년' or '제13' | '조' because it allows breaks between digits/brackets and Hangul."""
    out = []
    for k, ln in enumerate(M.wrap(runs, size, width)):
        merged = []
        for t, w in ln:
            if merged and merged[-1][1] == w:
                merged[-1][0] += t
            else:
                merged.append([t, w])
        if not merged:
            merged = [["", "regular"]]
        if k > 0:
            merged[0][0] = "\n" + merged[0][0]
        out += [tuple(m) for m in merged]
    return out


def textbox(slide, x, y, w, h, paras, anchor="t", name=None, wrap=True, target=None):
    """paras: list of dict(runs=[(text, weight)], size, color, align, ratio,
    before, after, bullet, mar_l, indent, colors={weight: color}).
    target: an existing shape (the slide's title placeholder) to fill instead of a new box."""
    if target is not None:
        tb = target
        tb.left, tb.top, tb.width, tb.height = Inches(x), Inches(y), Inches(w), Inches(h)
        tb.text_frame.clear()
        for extra in tb.text_frame._txBody.findall(qn("a:p"))[1:]:
            tb.text_frame._txBody.remove(extra)
    else:
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    bp = tf._txBody.find(qn("a:bodyPr"))
    for k in ("lIns", "tIns", "rIns", "bIns"):
        bp.set(k, "0")
    bp.set("anchor", anchor)
    bp.set("wrap", "square")
    for i, pd in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        for ch in list(p._p):          # start clean (placeholder may hold an empty run)
            if ch.tag != qn("a:pPr"):
                p._p.remove(ch)
        size = pd["size"]
        ratio = pd.get("ratio", 1.45)
        _set_ppr(p, pd.get("align", "l"), size * ratio, pd.get("before", 0), pd.get("after", 0),
                 pd.get("bullet"), pd.get("mar_l", 0), pd.get("indent", 0))
        colors = pd.get("colors", {})
        runs = pd["runs"]
        if CFG["hard_breaks"] and wrap:
            runs = _hard_wrap(runs, size, w - pd.get("mar_l", 0))
        for text, wt in runs:
            pieces = text.split("\n")
            for j, piece in enumerate(pieces):
                if j > 0:
                    p._p.append(etree.Element(qn("a:br")))
                    # a:br must carry rPr to keep size; add minimal
                    br = p._p[-1]
                    brp = etree.SubElement(br, qn("a:rPr"))
                    brp.set("lang", "ko-KR")
                    brp.set("sz", str(int(round(size * 100))))
                if piece == "":
                    continue
                r = p.add_run()
                _set_run(r, piece, size, wt, colors.get(wt, pd.get("color", INK)), pd.get("spc"))
        # end paragraph run props keep line height stable for empty paragraphs
        end = etree.SubElement(p._p, qn("a:endParaRPr"))
        end.set("lang", "ko-KR")
        end.set("sz", str(int(round(size * 100))))
    return tb


def rect(slide, x, y, w, h, fill=None, line=None, line_w=0.75, shape=MSO_SHAPE.RECTANGLE,
         radius=None, name=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        s.name = name
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = _rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = _rgb(line)
        s.line.width = Pt(line_w)
    else:
        s.line.fill.background()
    _plain(s)
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    # no text in decorative shapes
    return s


def _plain(shape):
    """drop the theme style reference (LibreOffice draws its effectRef as a shadow)
    and any default text formatting on decorative shapes"""
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)
    spPr = shape._element.spPr
    if spPr.find(qn("a:effectLst")) is None:
        etree.SubElement(spPr, qn("a:effectLst"))


def hline(slide, x, y, w, color=RULE, weight=0.75):
    return rect(slide, x, y - weight / 144.0, w, weight / 72.0, fill=color)


def vline(slide, x, y, h, color=RULE, weight=0.75):
    return rect(slide, x - weight / 144.0, y, weight / 72.0, h, fill=color)


def _rgb(hexs):
    from pptx.dml.color import RGBColor
    return RGBColor.from_string(hexs)


# --------------------------------------------------------------------------- images
SUB_SUFFIX = "_sub"     # submission variant of a figure: same drawing, internal codes removed


def resolve_image(key, exact=False):
    """IMG_DIR/<key>.png|jpg. A submission variant <key>_sub (same positions, no internal
    codes such as 1A/2B/3S/W1) is preferred when it exists, unless exact=True."""
    if not key:
        return None
    if os.path.isabs(key) and os.path.exists(key):
        return key
    names = [key] if (exact or key.endswith(SUB_SUFFIX)) else [key + SUB_SUFFIX, key]
    for name in names:
        for ext in ("", ".png", ".jpg", ".jpeg"):
            p = os.path.join(IMG_DIR, name + ext)
            if os.path.exists(p):
                return p
    return None


def image_info(img):
    """returns (path, aspect w/h after crop, crop tuple) or None"""
    path = resolve_image(img.get("key"), exact=bool(img.get("exact")))
    if not path:
        warn("image not found: %s" % img.get("key"))
        return None
    with Image.open(path) as im:
        w, h = im.size
    crop = img.get("crop") or [0, 0, 1, 1]
    l, t, r, b = [float(v) for v in crop]
    cw, ch = w * (r - l), h * (b - t)
    return path, cw / ch, (l, t, r, b)


def caption_height(text, width, pt=CAPTION_PT, check=False):
    """check=True only for a caption that is drawn (plan_images also measures layouts it drops)"""
    if not text:
        return 0.0
    n = M.n_lines(parse_inline(text), pt, width)
    if check and n > 2:
        warn("caption wraps to %d lines: %s" % (n, text[:40]))
    return 0.08 + n * line_h(pt, 1.35)


def plan_images(imgs, bx, by, bw, bh, gap=0.3, prefer=None):
    """Pick the arrangement that gives the largest, most even images:
    row  = one justified row (equal heights, captions on one line),
    col  = one stack (equal widths), grid = 2 columns (3+ images).
    Returns [img, (path, aspect, crop), x, y, w, h] per image (caption goes below)."""
    infos = [(im, image_info(im)) for im in imgs]
    infos = [(im, inf) for im, inf in infos if inf]
    n = len(infos)
    if n == 0:
        return []
    asps = [inf[1] for _, inf in infos]
    caps = [im.get("caption") for im, _ in infos]

    def cap_h(i, w):
        return caption_height(caps[i], w) if caps[i] else 0.0

    def row():
        h = bh
        for _ in range(3):                       # caption height depends on width
            ws = [a * h for a in asps]
            ch = max(cap_h(i, w) for i, w in enumerate(ws))
            h = min(bh - ch, (bw - gap * (n - 1)) / sum(asps))
        if h <= 0.3:
            return None
        ws = [a * h for a in asps]
        x = bx + (bw - sum(ws) - gap * (n - 1)) / 2
        out = []
        for (im, inf), w in zip(infos, ws):
            out.append([im, inf, x, by, w, h])
            x += w + gap
        return out

    def col():
        w = bw
        for _ in range(3):
            chs = sum(cap_h(i, w) for i in range(n))
            w = min(bw, (bh - chs - gap * (n - 1)) / sum(1.0 / a for a in asps))
        if w <= 0.3:
            return None
        out, y = [], by
        for i, (im, inf) in enumerate(infos):
            h = w / asps[i]
            out.append([im, inf, bx + (bw - w) / 2, y, w, h])
            y += h + cap_h(i, w) + gap
        return out

    def grid():
        c, r = 2, (n + 1) // 2
        cw, chh = (bw - gap) / c, (bh - gap * (r - 1)) / r
        out = []
        for i, (im, inf) in enumerate(infos):
            ci, ri = i % c, i // c
            w = min(cw, max(0.01, chh - cap_h(i, cw)) * asps[i])
            h = w / asps[i]
            out.append([im, inf, bx + ci * (cw + gap) + (cw - w) / 2, by + ri * (chh + gap), w, h])
        return out

    cands = {"row": row, "col": col}
    if n >= 3:
        cands["grid"] = grid
    if prefer in cands and n > 1:
        cands = {prefer: cands[prefer]}
    best, best_score = None, -1.0
    for name, fn in cands.items():
        res = fn()
        if not res:
            continue
        areas = [p[4] * p[5] for p in res]
        score = sum(areas) * (min(areas) / max(areas)) ** 0.3
        if score > best_score:
            best, best_score = res, score
    if best is None:
        warn("images do not fit box %.2fx%.2f" % (bw, bh))
        return []
    return best


def img_alt(im):
    """alt text / text-export line for an image: its 'alt', else its caption, else plain '그림'.
    File names are never used (they carry internal option codes)."""
    return (im.get("alt") or im.get("caption") or "").strip()


def put_image(slide, path, crop, x, y, w, h, alt=None):
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    pic._element.nvPicPr.cNvPr.set("descr", alt or "그림")
    l, t, r, b = crop
    if (l, t, r, b) != (0, 0, 1, 1):
        pic.crop_left, pic.crop_top = l, t
        pic.crop_right, pic.crop_bottom = 1 - r, 1 - b
    return pic


def draw_images(slide, placed, valign="top", box=None):
    """placed from plan_images; draws pictures + captions. valign top|center within box."""
    if not placed:
        return 0
    dy = 0.0
    if valign == "center" and box:
        bx, by, bw, bh = box
        bottom = max(p[3] + p[5] + caption_height(p[0].get("caption"), p[4]) for p in placed)
        top = min(p[3] for p in placed)
        dy = max(0.0, (bh - (bottom - top)) / 2) + (by - top)
    for im, (path, asp, crop), x, y, w, h in placed:
        put_image(slide, path, crop, x, y + dy, w, h, alt=img_alt(im))
        cap = im.get("caption")
        if cap:
            ch = caption_height(cap, w, check=True)
            textbox(slide, x, y + dy + h + 0.08, w, ch,
                    [dict(runs=parse_inline(cap, "regular", "semibold"), size=CAPTION_PT,
                          color=INK2, ratio=1.35, align="ctr")])
    return max(p[3] + p[5] + caption_height(p[0].get("caption"), p[4]) for p in placed) + dy


# --------------------------------------------------------------------------- blocks
class Block:
    """Each block can measure(width, lvl) and draw(slide, x, y, width, lvl)."""

    def __init__(self, d):
        self.d = d

    def measure(self, width, lvl):
        return self.draw(None, 0, 0, width, lvl)


def _para_dicts(text, size, color=INK, after=None, bullet=False, strong_color=None):
    runs = parse_inline(text)
    d = dict(runs=runs, size=size, color=color, ratio=1.5,
             after=size * 0.5 if after is None else after)
    if strong_color:
        d["colors"] = {"bold": strong_color}
    return d


MAX_TEXT_W = 11.0   # running text never wider than this (in), cards/tables may be


class Para(Block):
    def draw(self, slide, x, y, width, lvl):
        size = LADDER["body"][lvl]
        width = min(width, MAX_TEXT_W)
        texts = self.d["text"] if isinstance(self.d["text"], list) else [self.d["text"]]
        paras, h = [], 0.0
        for i, t in enumerate(texts):
            n = M.n_lines(parse_inline(t), size, width)
            after = size * 0.55 if i < len(texts) - 1 else 0
            h += n * line_h(size, 1.5) + after / 72
            paras.append(_para_dicts(t, size, after=after))
        if slide is not None:
            textbox(slide, x, y, width, h + 0.05, paras)
        return h


class Bullets(Block):
    IND = 0.26

    def draw(self, slide, x, y, width, lvl):
        size = LADDER["body"][lvl]
        width = min(width, MAX_TEXT_W)
        items = self.d.get("items", [])
        paras, h = [], 0.0
        for i, t in enumerate(items):
            n = M.n_lines(parse_inline(t), size, width - self.IND)
            after = size * 0.45 if i < len(items) - 1 else 0
            h += n * line_h(size, 1.5) + after / 72
            pd = _para_dicts(t, size, after=after)
            pd.update(bullet=dict(char="•", color=GOLD, size_pct=100), mar_l=self.IND, indent=-self.IND)
            paras.append(pd)
        if slide is not None:
            textbox(slide, x, y, width, h + 0.05, paras)
        return h


class Callouts(Block):
    """현재 / 문제 / 제안 labelled boxes. Horizontal if wide, stacked if narrow."""

    PAD = 0.18

    def draw(self, slide, x, y, width, lvl):
        items = self.d.get("items", [])
        size = LADDER["card"][lvl]
        if width >= 9.0 and len(items) <= 3:
            return self._horizontal(slide, x, y, width, size, items)
        return self._stacked(slide, x, y, width, size, items)

    def _label(self, slide, x, y, label, w=0.8):
        col = LABEL_COLOR.get(label, GREEN)
        h = 0.32
        if slide is not None:
            rect(slide, x, y, w, h, fill=col, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
            textbox(slide, x, y + 0.005, w, h, [dict(runs=[(label, "bold")], size=13, color=WHITE,
                                                     ratio=1.2, align="ctr")], anchor="ctr")
        return h

    def _stacked(self, slide, x, y, width, size, items):
        lab_w, gap = 0.8, 0.22
        tw = width - lab_w - gap - self.PAD * 2
        cy = y
        for i, it in enumerate(items):
            runs = parse_inline(it.get("text", ""))
            n = M.n_lines(runs, size, tw)
            th = n * line_h(size, 1.45)
            ch = max(th, 0.32) + self.PAD * 2
            label = it.get("label", "")
            if slide is not None:
                strong = label == "제안"
                rect(slide, x, cy, width, ch, fill=None, line=GREEN if strong else RULE,
                     line_w=1.25 if strong else 0.75, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
                self._label(slide, x + self.PAD, cy + self.PAD + (0 if th > 0.4 else (th - 0.32) / 2), label)
                textbox(slide, x + self.PAD + lab_w + gap, cy + self.PAD, tw, th + 0.04,
                        [dict(runs=runs, size=size, color=INK, ratio=1.45,
                              colors={"bold": GREEN if strong else INK})])
            cy += ch + (0.12 if i < len(items) - 1 else 0)
        return cy - y

    def _horizontal(self, slide, x, y, width, size, items):
        n = len(items)
        arrow = 0.34
        cw = (width - arrow * (n - 1)) / n
        tw = cw - self.PAD * 2
        th = max(M.n_lines(parse_inline(it.get("text", "")), size, tw) for it in items) * line_h(size, 1.45)
        ch = self.PAD + 0.32 + 0.16 + th + self.PAD
        if slide is not None:
            for i, it in enumerate(items):
                cx = x + i * (cw + arrow)
                label = it.get("label", "")
                strong = label == "제안"
                rect(slide, cx, y, cw, ch, fill=None, line=GREEN if strong else RULE,
                     line_w=1.25 if strong else 0.75, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
                self._label(slide, cx + self.PAD, y + self.PAD, label)
                textbox(slide, cx + self.PAD, y + self.PAD + 0.32 + 0.16, tw, th + 0.04,
                        [dict(runs=parse_inline(it.get("text", "")), size=size, color=INK, ratio=1.45,
                              colors={"bold": GREEN if strong else INK})])
                if i < n - 1:
                    ax = cx + cw + arrow / 2 - 0.07
                    tri = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(ax), Inches(y + ch / 2 - 0.11),
                                                 Inches(0.14), Inches(0.22))
                    tri.fill.solid()
                    tri.fill.fore_color.rgb = _rgb(GOLD)
                    tri.line.fill.background()
                    _plain(tri)
        return ch


class Table(Block):
    PADX, PADY = 0.14, 0.11

    def _widths(self, width, size):
        head = self.d.get("head") or []
        rows = self.d.get("rows") or []
        ncol = max([len(head)] + [len(r) for r in rows]) if (head or rows) else 1
        if self.d.get("widths"):
            fr = self.d["widths"]
            s = sum(fr)
            return [width * f / s for f in fr]
        need = []
        for c in range(ncol):
            cells = ([head[c]] if c < len(head) else []) + [r[c] for r in rows if c < len(r)]
            longest = max((M.width(re.sub(r"\*\*", "", t), size) for t in cells), default=1)
            need.append(min(longest, width * 0.6) + 2 * self.PADX)
        s = sum(need)
        ws = [width * n / s for n in need]
        # keep the first (label) column from getting too narrow or too wide
        if ncol >= 2:
            ws[0] = max(min(ws[0], width * 0.34), width * 0.2)
            rest = width - ws[0]
            tail = sum(ws[1:])
            ws[1:] = [rest * w / tail for w in ws[1:]]
        return ws

    def draw(self, slide, x, y, width, lvl):
        size = LADDER["table"][lvl]
        head = self.d.get("head") or []
        rows = self.d.get("rows") or []
        ws = self._widths(width, size)
        cy = y
        all_rows = ([("head", head)] if head else []) + [("row", r) for r in rows]
        for ri, (kind, row) in enumerate(all_rows):
            heights = []
            for c, cell in enumerate(row):
                tw = ws[c] - 2 * self.PADX
                heights.append(M.n_lines(parse_inline(cell), size, tw) * line_h(size, 1.4))
            rh = max(heights + [line_h(size, 1.4)]) + 2 * self.PADY
            if slide is not None:
                cx = x
                for c, cell in enumerate(row):
                    if kind == "head":
                        runs, col, colors = [(glue(re.sub(r"\*\*", "", cell)), "bold")], GREEN, {}
                    else:
                        base = "semibold" if c == 0 else "regular"
                        runs = parse_inline(cell, base, "bold")
                        col, colors = INK, {"bold": GREEN}
                    textbox(slide, cx + self.PADX, cy + self.PADY, ws[c] - 2 * self.PADX, rh - 2 * self.PADY,
                            [dict(runs=runs, size=size, color=col, ratio=1.4, colors=colors)])
                    cx += ws[c]
                if kind == "head":
                    hline(slide, x, cy + rh, width, GREEN, 1.5)
                elif ri < len(all_rows) - 1:
                    hline(slide, x, cy + rh, width, RULE, 0.75)
                else:
                    hline(slide, x, cy + rh, width, GREEN, 0.75)
            cy += rh
        if slide is not None and not head:
            hline(slide, x, y, width, GREEN, 1.5)
        return cy - y


class Quote(Block):
    def draw(self, slide, x, y, width, lvl):
        size = LADDER["quote"][lvl]
        qw = 0.55
        tw = min(width - qw, 10.5)
        runs = parse_inline(self.d.get("text", ""), "semibold", "bold")
        th = M.n_lines(runs, size, tw) * line_h(size, 1.38)
        by = self.d.get("by", "")
        bh = (0.12 + line_h(13, 1.35)) if by else 0
        y += 0.14                                   # room for the gold quote mark
        if slide is not None:
            textbox(slide, x - 0.02, y - 0.1, qw, 0.8, [dict(runs=[("\u201C", "serif")], size=50, color=GOLD,
                                                             ratio=1.0)], wrap=False)
            textbox(slide, x + qw, y, tw, th + 0.05,
                    [dict(runs=runs, size=size, color=INK, ratio=1.38, colors={"bold": GREEN})])
            if by:
                textbox(slide, x + qw, y + th + 0.12, tw, line_h(13, 1.35) + 0.04,
                        [dict(runs=[("— " + by, "regular")], size=13, color=INK2, ratio=1.35)])
        return 0.14 + th + bh


class Goals(Block):
    """three cards: number, head, text"""

    PAD = 0.22

    def draw(self, slide, x, y, width, lvl):
        items = self.d.get("items", [])
        hs = LADDER["goal_head"][lvl]
        ts = LADDER["card"][lvl]
        title = self.d.get("title")
        cy = y
        if title:
            if slide is not None:
                textbox(slide, x, cy, width, 0.3, [dict(runs=[(glue(title), "bold")], size=14, color=GOLD, ratio=1.3)])
            cy += line_h(14, 1.3) + 0.12
        n = max(1, len(items))
        if width >= 9.0:
            gap, numw = 0.24, 0.46
            cw = (width - gap * (n - 1)) / n
            tw = cw - 2 * self.PAD
            hh = max(M.n_lines(parse_inline(it.get("head", ""), "bold"), hs, tw - numw) for it in items) * line_h(hs, 1.35)
            th = max(M.n_lines(parse_inline(it.get("text", "")), ts, tw) for it in items) * line_h(ts, 1.45)
            ch = self.PAD + hh + 0.12 + th + self.PAD
            if slide is not None:
                for i, it in enumerate(items):
                    cx = x + i * (cw + gap)
                    rect(slide, cx, cy, cw, ch, line=RULE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
                    # the number sits on the first head line (same baseline area, smaller gold figure)
                    textbox(slide, cx + self.PAD, cy + self.PAD + (line_h(hs, 1.35) - line_h(14, 1.3)) / 2 + 0.01,
                            numw, 0.28, [dict(runs=[("%02d" % (i + 1), "bold")], size=14, color=GOLD, ratio=1.3)])
                    textbox(slide, cx + self.PAD + numw, cy + self.PAD, tw - numw, hh + 0.04,
                            [dict(runs=parse_inline(it.get("head", ""), "bold"), size=hs, color=GREEN, ratio=1.35)])
                    textbox(slide, cx + self.PAD, cy + self.PAD + hh + 0.12, tw, th + 0.04,
                            [dict(runs=parse_inline(it.get("text", "")), size=ts, color=INK, ratio=1.45)])
            return cy + ch - y
        # stacked rows
        numw = 0.5
        tw = width - numw - 2 * self.PAD
        for i, it in enumerate(items):
            hh = M.n_lines(parse_inline(it.get("head", ""), "bold"), hs, tw) * line_h(hs, 1.35)
            th = M.n_lines(parse_inline(it.get("text", "")), ts, tw) * line_h(ts, 1.45)
            ch = self.PAD + hh + 0.06 + th + self.PAD
            if slide is not None:
                rect(slide, x, cy, width, ch, line=RULE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
                textbox(slide, x + self.PAD, cy + self.PAD + 0.02, numw, 0.3,
                        [dict(runs=[("%02d" % (i + 1), "bold")], size=14, color=GOLD, ratio=1.3)])
                textbox(slide, x + self.PAD + numw, cy + self.PAD, tw, hh + 0.04,
                        [dict(runs=parse_inline(it.get("head", ""), "bold"), size=hs, color=GREEN, ratio=1.35)])
                textbox(slide, x + self.PAD + numw, cy + self.PAD + hh + 0.06, tw, th + 0.04,
                        [dict(runs=parse_inline(it.get("text", "")), size=ts, color=INK, ratio=1.45)])
            cy += ch + (0.14 if i < len(items) - 1 else 0)
        return cy - y


BLOCKS = {"para": Para, "bullets": Bullets, "callouts": Callouts, "table": Table,
          "quote": Quote, "goals": Goals}


def make_blocks(slide_d):
    out = []
    for b in slide_d.get("blocks", []):
        cls = BLOCKS.get(b.get("type"))
        if not cls:
            warn("unknown block type %r" % b.get("type"))
            continue
        out.append(cls(b))
    return out


def stack_height(blocks, width, lvl):
    if not blocks:
        return 0.0
    return sum(b.measure(width, lvl) for b in blocks) + BLOCK_GAP * (len(blocks) - 1)


def fit_level(blocks, width, avail, where):
    for lvl in range(LV_START, LV_FLOOR + 1):
        h = stack_height(blocks, width, lvl)
        if h <= avail:
            return lvl, h
    warn("%s: text needs %.2f in but has %.2f in at the 14 pt floor - cut words" % (where, h, avail))
    return LV_FLOOR, h


def draw_stack(slide, blocks, x, y, width, lvl):
    cy = y
    for i, b in enumerate(blocks):
        h = b.draw(slide, x, cy, width, lvl)
        cy += h + (BLOCK_GAP if i < len(blocks) - 1 else 0)
    return cy


# --------------------------------------------------------------------------- frame
def code_band(slide, x, y, w, h):
    """부사관 색 코드: 암록 띠 + 위아래 금 줄"""
    rect(slide, x, y, w, h, fill=GOLD)
    t = max(h * 0.2, 0.018)
    rect(slide, x, y + t, w, h - 2 * t, fill=GREEN)


def top_bar(slide, deck, stage):
    code_band(slide, MX, TOPBAR_Y + 0.085, 0.34, 0.11)
    textbox(slide, MX + 0.46, TOPBAR_Y, 5.5, 0.3,
            [dict(runs=[(deck.get("category_no", "") + " ", "bold"), (deck.get("category", ""), "semibold")],
                  size=12.5, color=GREEN, ratio=1.25, colors={"bold": GOLD})], anchor="ctr")
    stages = ["현재 모습", "개선 제안", "기대효과"]
    if not stage:
        return
    if stage not in stages:
        stages = [stage]
    # right aligned pills
    pw, gap = 1.12, 0.08
    x = SW - MX - len(stages) * pw - (len(stages) - 1) * gap
    for s in stages:
        on = (s == stage)
        if on:
            rect(slide, x, TOPBAR_Y, pw, 0.3, fill=GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        else:
            rect(slide, x, TOPBAR_Y, pw, 0.3, line=RULE, line_w=0.75, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        textbox(slide, x, TOPBAR_Y, pw, 0.3,
                [dict(runs=[(s, "bold" if on else "medium")], size=11, color=WHITE if on else MUTED,
                      ratio=1.2, align="ctr")], anchor="ctr")
        x += pw + gap


def footer(slide, deck, n, total):
    hline(slide, MX, FOOT_RULE_Y, CW, RULE, 0.75)
    textbox(slide, MX, FOOT_TEXT_Y, CW - 1.2, 0.25,
            [dict(runs=[(deck.get("footer", ""), "regular")], size=FOOT_PT, color=MUTED, ratio=1.3)])
    textbox(slide, SW - MX - 1.2, FOOT_TEXT_Y, 1.2, 0.25,
            [dict(runs=[(str(n), "bold"), (" / %d" % total, "regular")], size=FOOT_PT, color=MUTED,
                  ratio=1.3, align="r", colors={"bold": INK})])


def title_block(slide, sd, width=CW):
    """draws title, gold rule, lead; returns y where body may start"""
    title = glue(sd.get("title", ""))
    for ts in TITLE_SIZES:
        n = M.n_lines([(title, "bold")], ts, width)
        if n <= 1 or ts == TITLE_SIZES[-1]:
            break
    if n > 2:
        warn("title wraps to %d lines: %s" % (n, title))
    th = n * line_h(ts, 1.28)
    tw = balanced_width([(title, "bold")], ts, width)
    textbox(slide, MX, TITLE_Y, tw, th + 0.05, target=slide.shapes.title,
            paras=[dict(runs=[(title, "bold")], size=ts, color=INK, ratio=1.28, spc=-0.02 * ts)])
    y = TITLE_Y + th + 0.14
    rect(slide, MX, y, 0.62, 0.04, fill=GOLD)
    y += 0.04
    lead = sd.get("lead")
    if lead:
        y += 0.2
        runs = parse_inline(lead, "semibold", "bold")
        for ls in LEAD_SIZES:
            nl = M.n_lines(runs, ls, width)
            if nl <= 2:
                break
        if nl > 2:
            warn("lead wraps to %d lines: %s" % (nl, lead[:40]))
        lh = nl * line_h(ls, 1.42)
        textbox(slide, MX, y, balanced_width(runs, ls, width), lh + 0.05,
                [dict(runs=runs, size=ls, color=GREEN, ratio=1.42)])
        y += lh
        return y + 0.34
    return y + 0.36


def note_block(slide, sd):
    """footnote above the footer rule; returns its top y"""
    note = sd.get("note")
    if not note:
        return FOOT_RULE_Y - 0.26
    n = M.n_lines([(note, "regular")], NOTE_PT, CW)
    if n > 1:
        warn("note wraps to %d lines: %s" % (n, note[:50]))
    h = n * line_h(NOTE_PT, 1.35)
    top = FOOT_RULE_Y - 0.14 - h
    if slide is not None:
        textbox(slide, MX, top, CW, h + 0.03, [dict(runs=parse_inline(note), size=NOTE_PT, color=INK2, ratio=1.35)])
    return top - 0.2


# --------------------------------------------------------------------------- slides
def _edge_color(im):
    """median colour of the outer 2 % frame, or None if the frame is not even"""
    w, h = im.size
    b = max(2, int(min(w, h) * 0.02))
    small = im.resize((max(8, w // 8), max(8, h // 8)))
    sw, sh = small.size
    bb = max(1, b // 8)
    px = [small.getpixel((x, y)) for x in range(sw) for y in range(sh)
          if x < bb or y < bb or x >= sw - bb or y >= sh - bb]
    med = tuple(sorted(c[k] for c in px)[len(px) // 2] for k in range(3))
    far = sum(1 for c in px if max(abs(c[k] - med[k]) for k in range(3)) > 14)
    return None if far > len(px) * 0.05 else med


def _content_box(im, bg, tol=26):
    """bounding box (fractions) of pixels that differ from the backdrop"""
    small = im.resize((max(16, im.width // 6), max(16, im.height // 6)))
    sw, sh = small.size
    xs, ys = [], []
    for y in range(sh):
        for x in range(sw):
            c = small.getpixel((x, y))
            if max(abs(c[k] - bg[k]) for k in range(3)) > tol:
                xs.append(x)
                ys.append(y)
    if not xs:
        return 0.0, 0.0, 1.0, 1.0
    return min(xs) / sw, min(ys) / sh, (max(xs) + 1) / sw, (max(ys) + 1) / sh


PANEL_BG = (230, 225, 223)     # studio backdrop of the photos; the cover panel colour when no photo sets it


def _lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def _tile_radius(im):
    """Corner radius (px) of an image that is itself a dark rounded tile cut from a light
    page (light corners, dark edge midpoints), else 0. Such a card keeps its own corners."""
    w, h = im.size
    if _lum(im.getpixel((0, 0))) < 200 or _lum(im.getpixel((w // 2, 1))) > 120 \
            or _lum(im.getpixel((1, h // 2))) > 120:
        return 0
    for k in range(min(w, h) // 4):
        if _lum(im.getpixel((k, k))) < 120:
            return int(round(k / (1 - 0.7071))) + 2      # the arc crosses the diagonal at r(1 - 1/sqrt2)
    return 0


def _paste_card(canvas, card, X, Y, Wd, Hd, dpi):
    """a detail card on the cover panel: rounded corners and a soft shadow, no white mat"""
    rp = card.resize((Wd, Hd), Image.LANCZOS)
    r = max(int(0.07 * dpi), int(round(_tile_radius(card) * Wd / card.width)))
    off, blur = int(0.04 * dpi), int(0.1 * dpi)
    sh = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle([X, Y + off, X + Wd, Y + Hd + off], radius=r, fill=90)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas.paste(Image.new("RGB", canvas.size, (70, 64, 58)), (0, 0), sh)
    mask = Image.new("L", (Wd, Hd), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, Wd - 1, Hd - 1], radius=r, fill=255)
    canvas.paste(rp, (X, Y), mask)


def cover_panel(slide, imgs, px, py, pw, ph):
    """The right-hand cover panel, drawn the same way on every deck: a full-height panel in
    the studio backdrop colour. Studio photos on a light, even backdrop are merged into it
    seamlessly (feathered into the backdrop colour). Any other image (a close-up photo that
    runs off its frame, a drawn mark on its own tile) becomes a detail card with rounded
    corners and a soft shadow: in a row along the bottom under the garments, or centred and
    large when the cover has no studio photo. Returns False if the images do not suit."""
    if not imgs or any(im.get("caption") for im in imgs):
        return False
    loaded = []
    for im in imgs:
        info = image_info(im)
        if not info:
            return False
        path, asp, (l, t, r, b) = info
        pil = Image.open(path).convert("RGB")
        W, H = pil.size
        loaded.append(pil.crop((int(l * W), int(t * H), int(r * W), int(b * H))))
    edges = [_edge_color(p) for p in loaded]

    def light(e):
        return e is not None and 185 <= _lum(e) <= 250

    main = [i for i, e in enumerate(edges) if light(e)]
    cards = [i for i in range(len(loaded)) if i not in main]
    if len(cards) > 2 or (cards and len(main) > 1):
        return False
    em = [edges[i] for i in main]
    if em and max(max(abs(a[k] - b[k]) for k in range(3)) for a in em for b in em) > 20:
        return False
    cards_pil = [loaded[i] for i in cards]
    DPI = 200
    if not main:
        # no studio photo: the card(s) alone, centred and large on the plain panel
        canvas = Image.new("RGB", (int(round(pw * DPI)), int(round(ph * DPI))), PANEL_BG)
        casp = [c.width / c.height for c in cards_pil]
        gap, aw, ah = 0.3, pw - 2 * 0.75, ph - 2 * 1.35
        ch = min(ah, (aw - gap * (len(casp) - 1)) / sum(casp))
        cws = [a * ch for a in casp]
        cx = (pw - sum(cws) - gap * (len(cws) - 1)) / 2
        cy = (ph - ch) / 2 - 0.06
        for c, w in zip(cards_pil, cws):
            _paste_card(canvas, c, int(round(cx * DPI)), int(round(cy * DPI)),
                        int(round(w * DPI)), int(round(ch * DPI)), DPI)
            cx += w + gap
        _panel_picture(slide, canvas, imgs, px, py, pw, ph)
        return True
    loaded = [loaded[i] for i in main]
    edges = em
    bg = tuple(int(round(sum(e[k] for e in edges) / len(edges))) for k in range(3))
    boxes = [_content_box(p, bg) for p in loaded]
    n = len(loaded)
    mx, my = 0.42, 0.62
    asps = [p.width / p.height for p in loaded]
    # detail cards: one row at the bottom of the panel
    card_gap, card_h, card_ws = 0.22, 0.0, []
    if cards_pil:
        casp = [c.width / c.height for c in cards_pil]
        card_h = min(ph * 0.3, (pw - 2 * mx - card_gap * (len(casp) - 1)) / sum(casp))
        card_ws = [a * card_h for a in casp]
    ry0 = my
    ry1 = (ph - my - card_h - 0.34) if cards_pil else (ph - my)

    # height h: total width = sum(asp*h) - overlaps, overlap lets backdrop margins share space
    def layout(h):
        ws = [a * h for a in asps]
        ov = []
        for i in range(n - 1):
            right_margin = (1 - boxes[i][2]) * ws[i]
            left_margin = boxes[i + 1][0] * ws[i + 1]
            ov.append(max(0.0, right_margin + left_margin - 0.32))   # 0.32 in between garments
        return ws, ov, sum(ws) - sum(ov)
    top_f = min(bx[1] for bx in boxes)
    bot_f = max(bx[3] for bx in boxes)
    if cards_pil:   # little room: fit the garments themselves, the backdrop margin may spill over
        h = min(ph - 0.3, (ry1 - ry0) / max(0.3, bot_f - top_f))
    else:
        h = ry1 - ry0
    while h > 1.0:
        ws, ov, tot = layout(h)
        if tot <= pw - 2 * mx:
            break
        h -= 0.05
    pad = int(0.2 * DPI)

    def ring_median(p, box):
        """backdrop colour just around the garment (photos are lighter in the middle)"""
        sm = p.resize((max(16, p.width // 6), max(16, p.height // 6)))
        sw_, sh_ = sm.size
        cl, ct, cr, cb = box
        e = 0.06
        px_ = [sm.getpixel((x_, y_)) for y_ in range(sh_) for x_ in range(sw_)
               if (cl - 2 * e) * sw_ <= x_ <= (cr + 2 * e) * sw_ and (ct - 2 * e) * sh_ <= y_ <= (cb + 2 * e) * sh_
               and not ((cl - e / 2) * sw_ <= x_ <= (cr + e / 2) * sw_ and (ct - e / 2) * sh_ <= y_ <= (cb + e / 2) * sh_)]
        if not px_:
            return bg
        return tuple(sorted(c[k] for c in px_)[len(px_) // 2] for k in range(3))

    rings = [ring_median(p, b) for p, b in zip(loaded, boxes)]
    bg = tuple(int(round(sum(r[k] for r in rings) / len(rings))) for k in range(3))
    canvas = Image.new("RGB", (int(round(pw * DPI)), int(round(ph * DPI))), bg)
    x = (pw - tot) / 2
    # vertical: centre the union of garment boxes in the free band, not the photo frames
    top = top_f * h
    bot = bot_f * h
    y = ry0 + ((ry1 - ry0) - (bot - top)) / 2 - top
    y = min(max(y, 0.15), ph - h - 0.15)
    for i, (p, w) in enumerate(zip(loaded, ws)):
        tw, th = int(round(w * DPI)), int(round(h * DPI))
        rp = p.resize((tw, th), Image.LANCZOS)
        # match this photo's backdrop to the panel colour (a few levels at most)
        off = [bg[k] - rings[i][k] for k in range(3)]
        if any(off):
            rp = Image.merge("RGB", [band.point(lambda v, o=o: max(0, min(255, v + o)))
                                     for band, o in zip(rp.split(), off)])
        # keep the garment (+ a little backdrop and its floor shadow), fade the rest
        f = max(4, int(min(tw, th) * 0.05))
        cl, ct, cr, cb = boxes[i]
        x0 = max(f, int(cl * tw) - pad)
        y0 = max(f, int(ct * th) - pad)
        x1 = min(tw - f, int(cr * tw) + pad)
        y1 = min(th - f, int(cb * th) + pad)
        mask = Image.new("L", (tw, th), 0)
        ImageDraw.Draw(mask).rectangle([x0, y0, x1, y1], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(pad / 2.0))
        canvas.paste(rp, (int(round(x * DPI)), int(round(y * DPI))), mask)
        if i < n - 1:
            x += w - ov[i]
    if cards_pil:
        cx = (pw - sum(card_ws) - card_gap * (len(card_ws) - 1)) / 2
        cy = ph - my - card_h
        for c, w in zip(cards_pil, card_ws):
            _paste_card(canvas, c, int(round(cx * DPI)), int(round(cy * DPI)),
                        int(round(w * DPI)), int(round(card_h * DPI)), DPI)
            cx += w + card_gap
    _panel_picture(slide, canvas, imgs, px, py, pw, ph)
    return True


def _panel_picture(slide, canvas, imgs, px, py, pw, ph):
    buf = io.BytesIO()
    canvas.save(buf, "JPEG", quality=93)
    buf.seek(0)
    pic = slide.shapes.add_picture(buf, Inches(px), Inches(py), Inches(pw), Inches(ph))
    pic._element.nvPicPr.cNvPr.set("descr", " · ".join(a for a in map(img_alt, imgs) if a) or "그림")
    return pic


def new_slide(prs):
    """'Title Only' layout: the title placeholder is kept (real slide title for the
    outline view, screen readers and PDF bookmarks); every other placeholder is removed."""
    s = prs.slides.add_slide(prs.slide_layouts[5])
    for ph in list(s.placeholders):
        if ph.placeholder_format.type not in (PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE):
            ph._element.getparent().remove(ph._element)
    return s


def build_cover(prs, deck, sd, n, total):
    s = new_slide(prs)
    imgs = sd.get("images", [])
    has_img = bool(imgs)
    PANEL_X = 7.0
    panel = has_img and cover_panel(s, imgs, PANEL_X, 0, SW - PANEL_X, SH)
    lw = (PANEL_X - MX - 0.08 - 0.6) if panel else (6.05 if has_img else 9.6)
    x = MX + 0.08
    y = 0.86
    code_band(s, x, y, 0.62, 0.15)
    y += 0.42
    textbox(s, x, y, lw, 0.3, [dict(runs=[("부사관 정복 개선 아이디어 공모", "medium")], size=13, color=INK2, ratio=1.3)])
    y += 0.36
    textbox(s, x, y, lw, 0.4,
            [dict(runs=[(deck.get("category_no", "") + " ", "bold"), (deck.get("category", ""), "bold")],
                  size=18, color=GREEN, ratio=1.3, colors={"bold": GREEN})])
    title = glue(sd.get("title") or deck.get("title", ""))
    sub = sd.get("subtitle")
    lead = sd.get("lead")
    py = 6.32                                    # proposer line at the bottom
    sruns = parse_inline(sub) if sub else None
    lw2 = lw - 0.3
    lead_runs = None
    if lead:
        lead_runs = parse_inline(lead, "semibold", "bold")
        loose = parse_inline(lead, "semibold", "bold", quotes=False)
        if M.n_lines(lead_runs, 19, lw2) > M.n_lines(loose, 19, lw2):
            lead_runs = loose            # keeping a quoted term whole must not cost a line here

    def plan(sizes, max_lines, g_title, lead_pt, g_lead):
        """positions for one setting, or None if the title or the lead does not fit"""
        ts = next((z for z in sizes if M.n_lines([(title, "bold")], z, lw) <= max_lines), None)
        if ts is None:
            return None
        th = M.n_lines([(title, "bold")], ts, lw) * line_h(ts, 1.25)
        ty = y + g_title
        sy = ty + th + 0.2
        sh = M.n_lines(sruns, 17, lw) * line_h(17, 1.42) if sruns else 0.0
        lh = M.n_lines(lead_runs, lead_pt, lw2) * line_h(lead_pt, 1.45) if lead_runs else 0.0
        ly = max(sy + sh + g_lead, py - 0.4 - lh - 0.1)
        if lead_runs and ly + lh > py - 0.25:
            return None
        return dict(ts=ts, th=th, ty=ty, sy=sy, sh=sh, lead_pt=lead_pt, lh=lh, ly=ly)

    # roomy first; a long title may take 3 lines, then the gaps and the lead tighten a little
    settings = [((36, 34, 32), 2, 0.78, 19, 0.45), ((34, 32, 30), 3, 0.6, 19, 0.35),
                ((32, 30), 3, 0.5, 18, 0.3), ((30, 28), 3, 0.45, 17, 0.26)]
    L = next((r for r in (plan(*st) for st in settings) if r), None)
    if L is None:
        warn("cover: title and lead do not fit above the proposer line")
        L = plan((28,), 9, 0.45, 17, 0.26) or plan((28,), 9, 0.45, 17, -9)
    ts = L["ts"]
    textbox(s, x, L["ty"], balanced_width([(title, "bold")], ts, lw), L["th"] + 0.06, target=s.shapes.title,
            paras=[dict(runs=[(title, "bold")], size=ts, color=INK, ratio=1.25, spc=-0.025 * ts)])
    if sruns:
        textbox(s, x, L["sy"], balanced_width(sruns, 17, lw), L["sh"] + 0.05,
                [dict(runs=sruns, size=17, color=INK2, ratio=1.42)])
    hline(s, x, py, lw, RULE, 0.75)
    textbox(s, x, py + 0.18, 1.0, 0.3, [dict(runs=[("제안자", "medium")], size=12.5, color=MUTED, ratio=1.3)])
    who = sd.get("proposer", "육군 일병 ○○○")
    sn = sd.get("proposer_id")                   # e.g. '군번 26-...': same line if it fits, else one line below
    one = [(who, "bold")] + ([("   " + sn, "medium")] if sn else [])
    if sn and M.n_lines(one, 15, lw - 0.9) > 1:
        textbox(s, x + 0.9, py + 0.15, lw - 0.9, 0.34,
                [dict(runs=[(who, "bold")], size=15, color=INK, ratio=1.3)])
        textbox(s, x + 0.9, py + 0.47, lw - 0.9, 0.28,
                [dict(runs=[(sn, "medium")], size=12.5, color=INK2, ratio=1.3)])
    else:
        textbox(s, x + 0.9, py + 0.15, lw - 0.9, 0.34,
                [dict(runs=one, size=15, color=INK, ratio=1.3, colors={"medium": INK2})])
    if lead_runs:
        lp, lh, ly = L["lead_pt"], L["lh"], L["ly"]
        rect(s, x, ly + 0.02, 0.04, lh - 0.04, fill=GOLD)
        textbox(s, x + 0.3, ly, balanced_width(lead_runs, lp, lw2), lh + 0.05,
                [dict(runs=lead_runs, size=lp, color=GREEN, ratio=1.45)])
    if has_img and not panel:
        bx = MX + lw + 0.75
        bw = SW - MX - bx
        by, bh = 0.62, 6.26
        placed = plan_images(imgs, bx, by, bw, bh, gap=0.22, prefer="row")
        draw_images(s, placed, valign="center", box=(bx, by, bw, bh))
    return s


def build_content(prs, deck, sd, n, total):
    s = new_slide(prs)
    top_bar(s, deck, sd.get("stage"))
    footer(s, deck, n, total)
    where = "slide %d (%s)" % (n, sd.get("title", "")[:24])
    layout = sd.get("layout", "text-only")
    imgs = sd.get("images", [])
    blocks = make_blocks(sd)
    body_top = title_block(s, sd)
    body_bot = note_block(s, sd)
    avail = body_bot - body_top
    if layout in ("text-left", "image-large") and not imgs:
        layout = "text-only"
    if layout in ("text-top", "two-images") and not imgs:
        layout = "text-only"

    if layout == "text-only":
        lvl, h = fit_level(blocks, CW, avail, where)
        if lvl == LV_START and h < 0.7 * avail:
            # sparse page: one size up, then sit the block a little lower so the
            # empty band is not all at the bottom
            h0 = stack_height(blocks, CW, LV_ROOMY)
            if h0 <= 0.9 * avail:
                lvl, h = LV_ROOMY, h0
            spare = avail - h
            dy = min(0.35, 0.3 * spare) if spare > 0.6 else 0.0
        else:
            dy = 0.0
        draw_stack(s, blocks, MX, body_top + dy, CW, lvl)

    elif layout == "text-left":
        tw = CW * float(sd.get("text_ratio", 0.52))
        gap = 0.5
        bx = MX + tw + gap
        bw = SW - MX - bx
        lvl, h = fit_level(blocks, tw, avail, where)
        placed = plan_images(imgs, bx, body_top, bw, avail, gap=0.26)
        draw_images(s, placed)
        draw_stack(s, blocks, MX, body_top, tw, lvl)

    elif layout == "image-large":
        info = image_info(imgs[0]) if imgs else None
        asp = info[1] if info else 1.6
        cap_h = caption_height(imgs[0].get("caption"), 6) if imgs else 0
        gap = 0.5
        iw = min(CW * (1 - float(sd.get("text_ratio", 0.33))) - gap, (avail - cap_h) * asp)
        tw = CW - iw - gap
        if tw < 3.6:
            tw = 3.6
            iw = CW - tw - gap
        placed = plan_images(imgs[:1], MX, body_top, iw, avail)
        draw_images(s, placed)
        lvl, h = fit_level(blocks, tw, avail, where)
        draw_stack(s, blocks, MX + iw + gap, body_top, tw, lvl)
        if len(imgs) > 1:
            warn("%s: image-large shows only the first image" % where)

    elif layout in ("text-top", "two-images"):
        # text first, images fill what is left below
        min_img_h = 2.2
        lvl, h = fit_level(blocks, CW, max(0.5, avail - min_img_h - 0.3), where)
        end = draw_stack(s, blocks, MX, body_top, CW, lvl) if blocks else body_top
        iy = end + (0.32 if blocks else 0)
        ih = body_bot - iy
        if layout == "two-images" and len(imgs) != 2:
            warn("%s: two-images layout got %d images" % (where, len(imgs)))
        placed = plan_images(imgs, MX, iy, CW, ih, gap=0.5, prefer="row")
        draw_images(s, placed)
    else:
        warn("%s: unknown layout %r" % (where, layout))
        lvl, h = fit_level(blocks, CW, avail, where)
        draw_stack(s, blocks, MX, body_top, CW, lvl)
    return s


# --------------------------------------------------------------------------- lint
LINT_PATTERNS = [
    (r"(?<![A-Za-z0-9#])[1-5][A-Z](?![A-Za-z])", "internal option code"),
    (r"(?<![A-Za-z])[CQ]\d{1,2}(?!\d)", "internal review code"),
    (r"\[(법령|공공|언론|보도)\]", "source tag"),
    (r"★|☆", "star rating"),
    (r"현행 규정 그대로", "C2: use 근속휴가 셈 wording"),
    (r"뚜껑이 없는 현행 여군", "C1: women's jacket has flaps"),
    (r"패러다임|혁신적|시너지|다각도|사료됩니다|주목할 만|결론적으로|요약하자면|매우 중요", "AI-like wording"),
    (r"감히|부족한 소견|외람|혜안|송구", "over-polite wording"),
    (r"지원율이[^.]*(오릅|높아|증가)(?![^.]*단정)", "recruitment causality (C5)"),
    (r"장교에게 밀리|장교의 그늘|장교 옷을 따라|장교보다 돋보", "belittles officers"),
]


def lint_text(deck):
    allt = json.dumps(deck, ensure_ascii=False)
    for w in ("제안 의미", "가슴 뚜껑", "AI로", "콘셉트 이미지", "장교 정복은", "못했습니다", "확인이 필요한", "짐작", "못 찾", "확인되지", "확인 안", "추정"):   # wording the proposer asked to drop
        if w in allt:
            print("LINT: deck: %r should not appear (%d times)" % (w, allt.count(w)), file=sys.stderr)
    stem = deck.get("file_stem", "")
    if not re.match(r"^부사관정복개선아이디어공모전_[^_]+대대_일병[^_]+_[①②③④][^_]+_발표형$", stem):   # ○○○ or the real name
        print("LINT: deck: file_stem %r does not follow 부사관정복개선아이디어공모전_○○대대_일병○○○_①정복디자인_발표형"
              % stem, file=sys.stderr)
    for i, sd in enumerate(deck.get("slides", []), 1):
        texts = [sd.get(k, "") for k in ("title", "subtitle", "lead", "note")]
        for b in sd.get("blocks", []):
            for k in ("text", "by", "title"):
                v = b.get(k)
                if isinstance(v, list):
                    texts += v
                elif v:
                    texts.append(v)
            for it in b.get("items", []):
                texts += list(it.values()) if isinstance(it, dict) else [it]
            texts += b.get("head", []) or []
            for r in b.get("rows", []) or []:
                texts += r
        texts += [im.get(k, "") for im in sd.get("images", []) for k in ("caption", "alt")]
        for t in texts:
            for pat, why in LINT_PATTERNS:
                m = re.search(pat, t or "")
                if m:
                    print("LINT: slide %d: %s -> %r in %r" % (i, why, m.group(0), t[:60]), file=sys.stderr)


# --------------------------------------------------------------------------- markdown export
def export_md(deck, path):
    L = ["# %s" % deck.get("title", ""), "",
         "- 분야: %s %s" % (deck.get("category_no", ""), deck.get("category", "")),
         "- 파일: %s" % deck.get("file_stem", ""), ""]
    total = len(deck["slides"])
    for i, sd in enumerate(deck["slides"], 1):
        kind = "표지" if sd.get("kind") == "cover" else sd.get("stage", "")
        L.append("## %d / %d · %s" % (i, total, kind))
        L.append("")
        L.append("**%s**" % sd.get("title", deck.get("title", "")))
        L.append("")
        if sd.get("subtitle"):
            L += [sd["subtitle"], ""]
        if sd.get("lead"):
            L += ["> " + sd["lead"], ""]
        for b in sd.get("blocks", []):
            t = b.get("type")
            if t == "para":
                for x in (b["text"] if isinstance(b["text"], list) else [b["text"]]):
                    L += [x, ""]
            elif t == "bullets":
                L += ["- " + x for x in b.get("items", [])] + [""]
            elif t == "callouts":
                L += ["- **[%s]** %s" % (it.get("label", ""), it.get("text", "")) for it in b.get("items", [])] + [""]
            elif t == "table":
                head = b.get("head") or [""] * len(b["rows"][0])
                L.append("| " + " | ".join(head) + " |")
                L.append("|" + "---|" * len(head))
                L += ["| " + " | ".join(r) + " |" for r in b.get("rows", [])]
                L.append("")
            elif t == "quote":
                L += ["> “%s” — %s" % (b.get("text", ""), b.get("by", "")), ""]
            elif t == "goals":
                if b.get("title"):
                    L.append("**%s**" % b["title"])
                L += ["%d. **%s** %s" % (k + 1, it.get("head", ""), it.get("text", ""))
                      for k, it in enumerate(b.get("items", []))] + [""]
        for im in sd.get("images", []):
            L.append(("- [그림] %s" % img_alt(im)).rstrip())
        if sd.get("images"):
            L.append("")
        if sd.get("proposer"):
            L += ["제안자: " + sd["proposer"] + ("  " + sd["proposer_id"] if sd.get("proposer_id") else ""), ""]
        if sd.get("note"):
            L += [sd["note"], ""]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(curly(x) for x in L).rstrip() + "\n")


# --------------------------------------------------------------------------- pdf + previews
def _uno_export(pptx, pdf, profile_url):
    """Open the deck in LibreOffice through UNO, switch off the automatic
    Asian/Latin spacing (it puts a gap in '2009년', '두고,'), export PDF."""
    import uno  # noqa: F401  (python3-uno)
    from com.sun.star.beans import PropertyValue

    def pv(n, v):
        p = PropertyValue()
        p.Name, p.Value = n, v
        return p

    pipe = "deckpipe%d" % os.getpid()
    env = dict(os.environ, SAL_USE_VCLPLUGIN="svp")
    proc = subprocess.Popen(["soffice", "-env:UserInstallation=" + profile_url, "--headless", "--invisible",
                             "--nologo", "--norestore", "--nodefault",
                             "--accept=pipe,name=%s;urp;StarOffice.ComponentContext" % pipe],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
    try:
        local = uno.getComponentContext()
        resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
        ctx = None
        for _ in range(150):
            try:
                ctx = resolver.resolve("uno:pipe,name=%s;urp;StarOffice.ComponentContext" % pipe)
                break
            except Exception:
                if proc.poll() is not None:
                    raise RuntimeError("soffice exited early")
                time.sleep(0.2)
        if ctx is None:
            raise RuntimeError("could not connect to soffice")
        desk = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        doc = desk.loadComponentFromURL(uno.systemPathToFileUrl(os.path.abspath(pptx)), "_blank", 0,
                                        (pv("Hidden", True),))
        count = [0]

        def fix(shape):
            if shape.supportsService("com.sun.star.drawing.GroupShape"):
                for j in range(shape.getCount()):
                    fix(shape.getByIndex(j))
                return
            try:
                en = shape.getText().createEnumeration()
            except Exception:
                return
            while en.hasMoreElements():
                par = en.nextElement()
                try:
                    par.setPropertyValue("ParaIsCharacterDistance", False)
                    count[0] += 1
                except Exception:
                    pass

        pages = doc.getDrawPages()
        for i in range(pages.getCount()):
            pg = pages.getByIndex(i)
            for j in range(pg.getCount()):
                fix(pg.getByIndex(j))
        fd = uno.Any("[]com.sun.star.beans.PropertyValue", tuple([
            pv("UseLosslessCompression", False), pv("Quality", 92),
            pv("ReduceImageResolution", True), pv("MaxImageResolution", 300),
            pv("ExportNotes", False), pv("EmbedStandardFonts", True)]))
        doc.storeToURL(uno.systemPathToFileUrl(os.path.abspath(pdf)),
                       (pv("FilterName", "impress_pdf_Export"), pv("FilterData", fd)))
        doc.close(True)
        try:
            desk.terminate()
        except Exception:
            pass
        proc.wait(timeout=30)
        return count[0]
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()


def export_pdf(pptx, outdir):
    os.makedirs(SCRATCH, exist_ok=True)
    pdf = os.path.join(outdir, os.path.splitext(os.path.basename(pptx))[0] + ".pdf")
    lock = open(LO_PROFILE + ".lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX)          # one soffice per profile at a time
    try:
        profile_url = "file://" + LO_PROFILE
        try:
            n = _uno_export(pptx, pdf, profile_url)
            print("pdf: %s (%d paragraphs, Asian/Latin autospace off)" % (pdf, n))
            return pdf
        except Exception as e:  # fall back to plain convert-to
            warn("UNO export failed (%s); using plain --convert-to (Korean/Latin gaps may appear)" % e)
        subprocess.run(["soffice", "-env:UserInstallation=" + profile_url, "--headless",
                        "--convert-to", "pdf", "--outdir", outdir, pptx],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=240)
        return pdf
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
        lock.close()


def previews(pdf, pdir, dpi=110):
    os.makedirs(pdir, exist_ok=True)
    for f in os.listdir(pdir):
        if re.match(r"slide-\d+\.png$", f) or f == "contact.png":
            os.remove(os.path.join(pdir, f))
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", pdf, os.path.join(pdir, "raw")], check=True)
    files = sorted((f for f in os.listdir(pdir) if f.startswith("raw-")),
                   key=lambda f: int(re.findall(r"\d+", f)[-1]))
    out = []
    for f in files:
        k = int(re.findall(r"\d+", f)[-1])
        dst = os.path.join(pdir, "slide-%02d.png" % k)
        os.replace(os.path.join(pdir, f), dst)
        out.append(dst)
    contact_sheet(out, os.path.join(pdir, "contact.png"))
    return out


def contact_sheet(files, dst, cols=3, tw=620):
    if not files:
        return
    ims = [Image.open(f).convert("RGB") for f in files]
    th = int(tw * ims[0].height / ims[0].width)
    pad, lab = 24, 30
    rows = (len(ims) + cols - 1) // cols
    W = cols * tw + (cols + 1) * pad
    H = rows * (th + lab) + (rows + 1) * pad
    sheet = Image.new("RGB", (W, H), (236, 236, 234))
    d = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype(os.path.join(FONT_DIR, "Pretendard-SemiBold.otf"), 18)
    except Exception:
        f = ImageFont.load_default()
    for i, im in enumerate(ims):
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad)
        y = pad + r * (th + lab + pad)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y + lab))
        d.rectangle([x - 1, y + lab - 1, x + tw, y + lab + th], outline=(200, 200, 198))
        d.text((x, y + 4), "%d / %d" % (i + 1, len(ims)), fill=(42, 80, 52), font=f)
    sheet.save(dst)


# --------------------------------------------------------------------------- main
def make_prs(deck):
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    cp = prs.core_properties
    cp.title = deck.get("title", "")
    who = next((sd["proposer"] for sd in deck.get("slides", []) if sd.get("proposer")), "육군 일병 ○○○")
    cp.author = who
    cp.last_modified_by = who
    cp.created = cp.modified = datetime.datetime.now().replace(microsecond=0)
    cp.revision = 1
    cp.subject = "부사관 정복 개선 아이디어 공모 %s %s" % (deck.get("category_no", ""), deck.get("category", ""))
    cp.keywords = ""
    cp.comments = ""
    slides = deck.get("slides", [])
    total = len(slides)
    for i, sd in enumerate(slides, 1):
        if sd.get("kind") == "cover":
            s = build_cover(prs, deck, sd, i, total)
        else:
            s = build_content(prs, deck, sd, i, total)
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = _rgb(WHITE)
    return prs


def build(content_path, outdir, preview_dir=None, make_pdf=True):
    with open(content_path, encoding="utf-8") as f:
        deck = json.load(f)
    os.makedirs(outdir, exist_ok=True)
    stem = deck.get("file_stem") or os.path.splitext(os.path.basename(content_path))[0]
    lint_text(deck)
    # 1) the editable deck: PowerPoint wraps the text itself (Korean by word, eaLnBrk=0)
    CFG["hard_breaks"] = False
    prs = make_prs(deck)
    total = len(prs.slides)
    pptx = os.path.join(outdir, stem + ".pptx")
    prs.save(pptx)
    print("pptx: %s (%d slides)" % (pptx, total))
    md = os.path.join(outdir, stem + ".md")
    export_md(deck, md)
    print("md: %s" % md)
    pngs = []
    if make_pdf:
        # 2) the same deck with our own line breaks, only as LibreOffice's PDF source
        CFG["hard_breaks"] = True
        src_dir = os.path.join(SCRATCH, "_pdfsrc", "%s_%d" % (deck.get("deck", "deck"), os.getpid()))
        os.makedirs(src_dir, exist_ok=True)
        src = os.path.join(src_dir, stem + ".pptx")
        make_prs(deck).save(src)
        CFG["hard_breaks"] = False
        pdf = export_pdf(src, outdir)
        shutil.rmtree(src_dir, ignore_errors=True)
        pdir = preview_dir or os.path.join(SCRATCH, "preview", deck.get("deck", stem))
        pngs = previews(pdf, pdir)
        print("previews: %s (%d png + contact.png)" % (pdir, len(pngs)))
    print("warnings: %d" % len(WARNINGS))
    return pptx


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("content")
    ap.add_argument("outdir")
    ap.add_argument("--preview-dir")
    ap.add_argument("--no-pdf", action="store_true", help="write pptx and md only")
    a = ap.parse_args()
    build(a.content, a.outdir, a.preview_dir, not a.no_pdf)


if __name__ == "__main__":
    main()
