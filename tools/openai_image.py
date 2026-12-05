#!/usr/bin/env python3
"""OpenAI 이미지 모델로 이미지를 생성(또는 참조 이미지 기반 편집)한다.

사용 예:
  python3 tools/openai_image.py --prompt-file p.txt --out out.png [--model gpt-image-2] \
      [--size 1024x1536] [--quality high] [--ref ref1.png --ref ref2.png]

--ref 를 주면 /v1/images/edits(참조 이미지 기반)로, 없으면 /v1/images/generations 로 요청한다.
키는 환경변수 OPENAI 에서만 읽으며, 화면에 출력하지 않는다.
"""
import argparse
import base64
import json
import os
import sys
import time

import requests

API = "https://api.openai.com/v1"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt-file", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="gpt-image-2")
    ap.add_argument("--size", default="1024x1536")
    ap.add_argument("--quality", default="high")
    ap.add_argument("--ref", action="append", default=[], help="참조 이미지(편집 모드)")
    ap.add_argument("--extra", default="{}", help="추가 JSON 파라미터")
    a = ap.parse_args()

    key = os.environ.get("OPENAI")
    if not key:
        print("OPENAI 환경변수가 없습니다.", file=sys.stderr)
        return 2
    prompt = open(a.prompt_file, encoding="utf-8").read()
    extra = json.loads(a.extra)
    headers = {"Authorization": f"Bearer {key}"}

    t0 = time.time()
    r = None
    for attempt in range(4):
        try:
            if a.ref:
                files = [("image[]", (os.path.basename(p), open(p, "rb"), "image/png")) for p in a.ref]
                form = {"model": a.model, "prompt": prompt, "size": a.size, "quality": a.quality, "n": "1"}
                form.update({k: str(v) for k, v in extra.items()})
                r = requests.post(f"{API}/images/edits", headers=headers, data=form, files=files, timeout=900)
            else:
                body = {"model": a.model, "prompt": prompt, "size": a.size, "quality": a.quality, "n": 1}
                body.update(extra)
                r = requests.post(f"{API}/images/generations", headers={**headers, "Content-Type": "application/json"},
                                  json=body, timeout=900)
        except requests.RequestException as ex:
            print(f"[재시도 {attempt + 1}] 네트워크 오류: {ex}", file=sys.stderr)
            time.sleep(10 * (attempt + 1))
            continue
        if r.status_code in (429, 500, 502, 503, 504):
            print(f"[재시도 {attempt + 1}] HTTP {r.status_code}: {r.text[:300]}", file=sys.stderr)
            time.sleep(15 * (attempt + 1))
            continue
        break

    if r is None:
        print("요청 실패", file=sys.stderr)
        return 1
    try:
        data = r.json()
    except ValueError:
        print(f"HTTP {r.status_code}: {r.text[:800]}", file=sys.stderr)
        return 1
    if r.status_code != 200 or "error" in data:
        print(f"HTTP {r.status_code}: {json.dumps(data.get('error', data), ensure_ascii=False)[:1500]}", file=sys.stderr)
        return 1

    item = data["data"][0]
    if item.get("b64_json"):
        img = base64.b64decode(item["b64_json"])
    else:
        img = requests.get(item["url"], timeout=300).content
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "wb") as f:
        f.write(img)
    print(f"saved {a.out} ({len(img)} bytes, {time.time() - t0:.0f}s, model={a.model}, usage={data.get('usage')})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
