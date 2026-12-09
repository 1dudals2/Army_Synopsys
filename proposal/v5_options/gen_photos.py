#!/usr/bin/env python3
"""options.json 의 photo 이미지를 OpenAI 이미지 모델로 만든다(키는 환경변수, 화면에 출력하지 않음).

  python3 proposal/v5_options/gen_photos.py [--only KEY ...] [--n 1] [--jobs 4] [--dry]

- 원본 PNG: $SCRATCH/v5/photos/raw/<key>[_v].png (기본 SCRATCH=/tmp/claude-0/s/989344684159/scratchpad)
- 보고서용 JPEG(긴 변 1400px): proposal/v5_options/img/<key>.jpg  (변형이 여럿이면 첫 번째를 쓰고, 나머지는 raw 에만 둔다)
"""
import argparse
import concurrent.futures as cf
import json
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SCRATCH = os.environ.get("SCRATCH_DIR", "/tmp/claude-0/s/989344684159/scratchpad")
RAW = os.path.join(SCRATCH, "v5", "photos", "raw")
PROMPTS = os.path.join(SCRATCH, "v5", "photos", "prompts")
LOGS = os.path.join(SCRATCH, "v5", "photos", "logs")
IMG = os.path.join(HERE, "img")
SIZES = {"1024x1024", "1024x1536", "1536x1024"}

STYLE = (
    "\n\nPhotography style (keep): professional e-commerce product photo using the ghost-mannequin (invisible mannequin) "
    "technique - the garment floats with natural 3D volume as if worn by an invisible person; no person, no skin, no visible "
    "mannequin, no stand, no hanger, no props. Seamless matte light neutral-gray studio backdrop (about #EAEAEA), soft even "
    "diffused light, faint contact shadow, neutral white balance, true-to-life colour, crisp focus with visible fine fabric weave "
    "and realistic stitching. Real catalogue photo, not an illustration, not CGI. No text, no lettering, no numbers, no logos, "
    "no watermark, no rank insignia with readable marks, no name tag."
)


GUARD = (
    "\n\nAlways: gold buttons are plain domed metal buttons with a simple embossed rim only - no eagle, no national emblem, "
    "no crest. No readable text or numbers anywhere."
)


def photos(opts):
    for cat in opts.get("categories", []):
        for op in cat.get("options", []):
            for im in op.get("images", []):
                if im.get("kind") == "photo":
                    yield cat.get("n"), op.get("id"), im


def run_one(key, prompt, size, variant, via):
    os.makedirs(RAW, exist_ok=True)
    os.makedirs(PROMPTS, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    tag = f"{key}_{variant}" if variant else key
    pf = os.path.join(PROMPTS, f"{tag}.txt")
    with open(pf, "w", encoding="utf-8") as f:
        f.write(prompt)
    out = os.path.join(RAW, f"{tag}.png")
    log = os.path.join(LOGS, f"{tag}.log")
    cmd = [sys.executable, os.path.join(ROOT, "tools", "openai_image.py"), "--via", via, "--prompt-file", pf,
           "--out", out, "--size", size, "--quality", "high"]
    with open(log, "w", encoding="utf-8") as lf:
        rc = subprocess.call(cmd, stdout=lf, stderr=subprocess.STDOUT, cwd=ROOT)
    return tag, rc, out if os.path.exists(out) else None


def to_jpeg(src, dst, long_side=1400):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    s = long_side / max(w, h)
    if s < 1:
        im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    im.save(dst, "JPEG", quality=88, optimize=True, progressive=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--options", default=os.path.join(HERE, "options.json"))
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--n", type=int, default=1, help="키마다 만들 변형 수")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--via", default="monorouter")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    opts = json.load(open(a.options, encoding="utf-8"))
    todo = []
    for n, oid, im in photos(opts):
        key = im["key"]
        if a.only and key not in a.only:
            continue
        prompt = im.get("prompt_en", "").strip()
        if "ghost" not in prompt.lower():
            prompt += STYLE
        prompt += GUARD
        size = im.get("size") if im.get("size") in SIZES else "1024x1536"
        for v in range(a.n):
            todo.append((key, prompt, size, (v + 1) if a.n > 1 else 0))
    print(f"photo {len(todo)}건")
    if a.dry:
        for t in todo:
            print(" ", t[0], t[2], len(t[1]), "chars")
        return 0
    os.makedirs(IMG, exist_ok=True)
    done = {}
    with cf.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        futs = [ex.submit(run_one, k, p, s, v, a.via) for k, p, s, v in todo]
        for fu in cf.as_completed(futs):
            tag, rc, out = fu.result()
            print(("OK  " if out else "FAIL"), tag, "rc=", rc)
            if out:
                key = tag.rsplit("_", 1)[0] if a.n > 1 else tag
                done.setdefault(key, []).append(out)
    for key, outs in done.items():
        first = sorted(outs)[0]
        to_jpeg(first, os.path.join(IMG, f"{key}.jpg"))
        print("jpeg", key)
    return 0


if __name__ == "__main__":
    sys.exit(main())
