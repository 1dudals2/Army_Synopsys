#!/usr/bin/env python3
"""Fill the proposer's real unit, name and service number into the 8 submission files and build them.

    python3 engine/personalize.py final/me.json final [--only g|m] [--no-build]

me.json (keep it out of git: final/ is ignored, because the repository is public):
    {"unit": "○군단 ○○여단 ○○○대대", "unit_short": "○○○대대", "rank": "일병", "name": "○○○", "sn": "○○-○○○○○○○○"}

Reads the placeholder templates gemini/content/c1-c4.json and mine/content/m1-m4.json
('육군 일병 ○○○', '○○대대', '일병○○○', '군번 ○○-○○○○○○○○'), writes filled copies to
<outdir>/content/ and builds them into <outdir>/out/ (PDF, PPTX, MD, _한눈에.png), previews in
<outdir>/preview/. Stops if any ○ placeholder is left after filling.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                       # proposal/v6_submission
SETS = {
    "g": [os.path.join(ROOT, "gemini", "content", "c%d.json" % i) for i in range(1, 5)],
    "m": [os.path.join(ROOT, "mine", "content", "m%d.json" % i) for i in range(1, 5)],
    "t": [os.path.join(ROOT, "mine", "content", "m0.json")],      # 종합안 (one file for the whole proposal)
}
ENGINE = {"g": os.path.join(HERE, "deck.py"), "m": os.path.join(ROOT, "mine", "engine", "doc.py"),
          "t": os.path.join(ROOT, "mine", "engine", "doc.py")}


def fill(text, me):
    who = "%s %s %s" % (me["unit"], me["rank"], me["name"])
    pairs = [
        ("_○○대대_일병○○○", "_%s_%s%s" % (me["unit_short"], me["rank"], me["name"])),     # file name
        ("육군 일병 ○○○입니다", "%s %s %s입니다" % (me["unit_short"], me["rank"], me["name"])),  # spoken opening: short form
        ("육군 일병 ○○○", who),                                                         # cover, header, footer, signature
        ("군번 ○○-○○○○○○○○", "군번 " + me["sn"]),
    ]
    for old, new in pairs:
        if old not in text and not old.endswith("입니다"):
            sys.exit("placeholder %r not found" % old)
        text = text.replace(old, new)
    if "○" in text:
        i = text.index("○")
        sys.exit("placeholder left after filling: ...%s..." % text[max(0, i - 30): i + 10])
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("me")
    ap.add_argument("outdir")
    ap.add_argument("--only", choices=["g", "m", "t"])
    ap.add_argument("--no-build", action="store_true")
    a = ap.parse_args()
    me = json.load(open(a.me, encoding="utf-8"))
    for k in ("unit", "unit_short", "rank", "name", "sn"):
        if not me.get(k):
            sys.exit("me.json: %s missing" % k)
    cdir, odir, pdir = (os.path.join(a.outdir, d) for d in ("content", "out", "preview"))
    for d in (cdir, odir, pdir):
        os.makedirs(d, exist_ok=True)
    for kind in ([a.only] if a.only else ["m", "g"]):
        for src in SETS[kind]:
            text = fill(open(src, encoding="utf-8").read(), me)
            c = json.loads(text)
            dst = os.path.join(cdir, os.path.basename(src))
            open(dst, "w", encoding="utf-8").write(text)
            stem = c["file_stem"]
            print("%s -> %s" % (os.path.basename(src), stem), flush=True)
            if a.no_build:
                continue
            pv = os.path.join(pdir, os.path.splitext(os.path.basename(src))[0])
            subprocess.run([sys.executable, ENGINE[kind], dst, odir, "--preview-dir", pv], check=True)
            shutil.copyfile(os.path.join(pv, "contact.png"), os.path.join(odir, stem + "_한눈에.png"))


if __name__ == "__main__":
    main()
