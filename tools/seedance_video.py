#!/usr/bin/env python3
"""Seedance(MonoRouter 프록시 경유)로 영상을 생성하고, 정지 이미지용 프레임을 추출한다.

Seedance 는 영상 생성 모델이므로, 카메라를 고정한 짧은 영상을 만든 뒤
마지막 프레임(return_last_frame)과 ffmpeg 추출 프레임을 정지 이미지로 사용한다.

사용 예:
  python3 tools/seedance_video.py --prompt-file p.txt --out-dir out/seedance --name look01 \
      [--model dreamina-seedance-2-5-260628] [--ratio 3:4] [--resolution 1080p] [--duration 5] \
      [--first-frame img.png]

키는 환경변수 SEEDANCE_API_KEY 에서만 읽으며, 화면에 출력하지 않는다.
"""
import argparse
import base64
import json
import mimetypes
import os
import subprocess
import sys
import time

import requests

BASE = os.environ.get("SEEDANCE_BASE_URL", "https://monogpt.kr/api/monorouter/seedance/api/v3")


def redact_urls(o):
    """URL 문자열의 쿼리(서명 토큰)를 제거한 사본을 돌려준다."""
    if isinstance(o, dict):
        return {k: redact_urls(v) for k, v in o.items()}
    if isinstance(o, list):
        return [redact_urls(v) for v in o]
    if isinstance(o, str) and o.startswith("http") and "?" in o:
        return o.split("?", 1)[0]
    return o


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt-file", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--model", default="dreamina-seedance-2-5-260628")
    ap.add_argument("--ratio", default="3:4")
    ap.add_argument("--resolution", default="1080p")
    ap.add_argument("--duration", type=int, default=5)
    ap.add_argument("--first-frame", help="첫 프레임 이미지(이미지→영상 모드)")
    ap.add_argument("--audio", action="store_true", help="오디오 생성(기본: 무음)")
    ap.add_argument("--frames-at", default="1,2.5,4", help="추출할 시점(초), 쉼표 구분")
    ap.add_argument("--timeout", type=int, default=1800)
    a = ap.parse_args()

    key = os.environ.get("SEEDANCE_API_KEY")
    if not key:
        print("SEEDANCE_API_KEY 환경변수가 없습니다.", file=sys.stderr)
        return 2
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    prompt = open(a.prompt_file, encoding="utf-8").read().strip()

    content = [{"type": "text", "text": prompt}]
    if a.first_frame:
        mt = mimetypes.guess_type(a.first_frame)[0] or "image/png"
        b64 = base64.b64encode(open(a.first_frame, "rb").read()).decode()
        content.append({"type": "image_url", "image_url": {"url": f"data:{mt};base64,{b64}"}, "role": "first_frame"})

    body = {
        "model": a.model,
        "content": content,
        "resolution": a.resolution,
        "ratio": "adaptive" if a.first_frame else a.ratio,
        "duration": a.duration,
        "generate_audio": bool(a.audio),
        "watermark": False,
        "return_last_frame": True,
    }

    r = requests.post(f"{BASE}/contents/generations/tasks", headers=headers, json=body, timeout=120)
    try:
        data = r.json()
    except ValueError:
        print(f"HTTP {r.status_code}: {r.text[:800]}", file=sys.stderr)
        return 1
    if r.status_code != 200 or "error" in data:
        print(f"생성 요청 실패 HTTP {r.status_code}: {json.dumps(data.get('error', data), ensure_ascii=False)[:1500]}",
              file=sys.stderr)
        return 1
    task_id = data["id"]
    print(f"task created: {task_id}")

    os.makedirs(a.out_dir, exist_ok=True)
    t0 = time.time()
    status = None
    info = {}
    while time.time() - t0 < a.timeout:
        time.sleep(10)
        try:
            g = requests.get(f"{BASE}/contents/generations/tasks/{task_id}", headers=headers, timeout=60)
            info = g.json()
        except (requests.RequestException, ValueError) as ex:
            print(f"poll error: {ex}", file=sys.stderr)
            continue
        status = info.get("status")
        if status in ("succeeded", "failed", "cancelled", "expired"):
            break
    # 결과 URL에는 서명(자격 증명) 쿼리가 붙어 있으므로, 저장본에서는 쿼리를 지운다.
    with open(os.path.join(a.out_dir, f"{a.name}_task.json"), "w", encoding="utf-8") as f:
        json.dump(redact_urls(info), f, ensure_ascii=False, indent=2)
    if status != "succeeded":
        print(f"task {status}: {json.dumps(info.get('error', info), ensure_ascii=False)[:1500]}", file=sys.stderr)
        return 1

    c = info.get("content", {})
    video_path = os.path.join(a.out_dir, f"{a.name}.mp4")
    with open(video_path, "wb") as f:
        f.write(requests.get(c["video_url"], timeout=600).content)
    if c.get("last_frame_url"):
        with open(os.path.join(a.out_dir, f"{a.name}_last.jpg"), "wb") as f:
            f.write(requests.get(c["last_frame_url"], timeout=300).content)
    for t in [x.strip() for x in a.frames_at.split(",") if x.strip()]:
        out = os.path.join(a.out_dir, f"{a.name}_t{t.replace('.', '_')}s.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", t, "-i", video_path, "-frames:v", "1", out],
                       check=False)
    print(f"done in {time.time() - t0:.0f}s -> {a.out_dir} (usage={info.get('usage')})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
