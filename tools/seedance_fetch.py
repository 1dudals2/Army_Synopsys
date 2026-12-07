#!/usr/bin/env python3
"""이미 만든 Seedance 작업(task id)의 상태를 확인하고, 끝났으면 영상·마지막 프레임·정지 프레임을 내려받는다.

  python3 tools/seedance_fetch.py --task cgt-... --out-dir out --name jacket [--frames-at 1,2.5,4] [--wait 900]
키는 환경변수 SEEDANCE_API_KEY 에서만 읽으며, 화면에 출력하지 않는다. 저장하는 작업 JSON의 URL 서명 쿼리는 지운다.
"""
import argparse, json, os, subprocess, sys, time
import requests

BASE = os.environ.get("SEEDANCE_BASE_URL", "https://monogpt.kr/api/monorouter/seedance/api/v3")


def redact(o):
    if isinstance(o, dict):
        return {k: redact(v) for k, v in o.items()}
    if isinstance(o, list):
        return [redact(v) for v in o]
    if isinstance(o, str) and o.startswith("http") and "?" in o:
        return o.split("?", 1)[0]
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--frames-at", default="1,2.5,4")
    ap.add_argument("--wait", type=int, default=900)
    a = ap.parse_args()
    key = os.environ.get("SEEDANCE_API_KEY")
    if not key:
        print("SEEDANCE_API_KEY 환경변수가 없습니다.", file=sys.stderr)
        return 2
    h = {"Authorization": f"Bearer {key}"}
    t0 = time.time()
    info, status = {}, None
    while True:
        try:
            info = requests.get(f"{BASE}/contents/generations/tasks/{a.task}", headers=h, timeout=60).json()
            status = info.get("status")
        except (requests.RequestException, ValueError) as ex:
            print(f"poll error: {ex}", file=sys.stderr)
        if status in ("succeeded", "failed", "cancelled", "expired") or time.time() - t0 > a.wait:
            break
        time.sleep(10)
    os.makedirs(a.out_dir, exist_ok=True)
    with open(os.path.join(a.out_dir, f"{a.name}_task.json"), "w", encoding="utf-8") as f:
        json.dump(redact(info), f, ensure_ascii=False, indent=2)
    if status != "succeeded":
        print(f"task {a.task}: {status}", file=sys.stderr)
        return 1
    c = info.get("content", {})
    vp = os.path.join(a.out_dir, f"{a.name}.mp4")
    with open(vp, "wb") as f:
        f.write(requests.get(c["video_url"], timeout=600).content)
    if c.get("last_frame_url"):
        with open(os.path.join(a.out_dir, f"{a.name}_last.jpg"), "wb") as f:
            f.write(requests.get(c["last_frame_url"], timeout=300).content)
    for t in [x.strip() for x in a.frames_at.split(",") if x.strip()]:
        out = os.path.join(a.out_dir, f"{a.name}_t{t.replace('.', '_')}s.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", t, "-i", vp, "-frames:v", "1", out], check=False)
    print(f"done {a.task} -> {a.out_dir}/{a.name}*")
    return 0


if __name__ == "__main__":
    sys.exit(main())
