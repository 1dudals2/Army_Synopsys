#!/usr/bin/env python3
"""Gemini 4 Neon(MonoRouter 프록시 경유)에게 검토/피드백을 요청한다.

사용 예:
  python3 tools/gemini_review.py --prompt-file prompt.md --out review.md \
      [--system-file system.md] [--image a.png --image b.png] [--model gemini-4-neon]

키는 환경변수 GEMINI_API_KEY 에서만 읽으며, 화면에 출력하지 않는다.
"""
import argparse
import base64
import json
import mimetypes
import os
import sys
import time

import requests

BASE = os.environ.get("GEMINI_BASE_URL", "https://monogpt.kr/api/monorouter/v1/gemini")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt-file", required=True)
    ap.add_argument("--system-file")
    ap.add_argument("--image", action="append", default=[], help="첨부 이미지(여러 번 지정 가능)")
    ap.add_argument("--model", default="gemini-4-neon")
    ap.add_argument("--out", help="응답 텍스트를 저장할 파일")
    ap.add_argument("--raw-out", help="원본 JSON 응답을 저장할 파일")
    ap.add_argument("--max-tokens", type=int, default=32768)
    ap.add_argument("--no-stream", action="store_true", help="스트리밍 대신 단일 응답으로 받기(긴 검토는 프록시 시간 초과 위험)")
    ap.add_argument("--thinking-budget", type=int, help="생각 토큰 상한(미지정 시 모델 기본값)")
    ap.add_argument("--no-thought-stream", action="store_true",
                    help="생각 요약을 스트리밍하지 않음(기본: 생각 요약을 먼저 받아 프록시 100초 무응답 제한을 피함, 본문에는 넣지 않음)")
    a = ap.parse_args()

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        print("GEMINI_API_KEY 환경변수가 없습니다.", file=sys.stderr)
        return 2

    parts = [{"text": open(a.prompt_file, encoding="utf-8").read()}]
    for img in a.image:
        mt = mimetypes.guess_type(img)[0] or "image/png"
        with open(img, "rb") as f:
            parts.append({"inline_data": {"mime_type": mt, "data": base64.b64encode(f.read()).decode()}})

    body = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"maxOutputTokens": a.max_tokens},
    }
    thinking = {}
    if not a.no_stream and not a.no_thought_stream:
        thinking["includeThoughts"] = True
    if a.thinking_budget is not None:
        thinking["thinkingBudget"] = a.thinking_budget
    if thinking:
        body["generationConfig"]["thinkingConfig"] = thinking
    if a.system_file:
        body["systemInstruction"] = {"parts": [{"text": open(a.system_file, encoding="utf-8").read()}]}

    headers = {"x-goog-api-key": key, "Content-Type": "application/json"}
    if not a.no_stream:
        return stream(a, body, headers)
    url = f"{BASE}/v1beta/models/{a.model}:generateContent"

    r = None
    for attempt in range(5):
        try:
            r = requests.post(url, headers=headers, json=body, timeout=900)
        except requests.RequestException as ex:
            print(f"[재시도 {attempt + 1}] 네트워크 오류: {ex}", file=sys.stderr)
            time.sleep(15 * (attempt + 1))
            continue
        if r.status_code in (429, 500, 502, 503, 504, 524):
            print(f"[재시도 {attempt + 1}] HTTP {r.status_code}", file=sys.stderr)
            time.sleep(15 * (attempt + 1))
            continue
        break

    if r is None:
        print("요청 실패", file=sys.stderr)
        return 1
    try:
        data = r.json()
    except ValueError:
        print(f"HTTP {r.status_code}: JSON 아님\n{r.text[:1000]}", file=sys.stderr)
        return 1
    if a.raw_out:
        with open(a.raw_out, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    if r.status_code != 200 or "error" in data:
        print(f"HTTP {r.status_code}: {json.dumps(data.get('error', data), ensure_ascii=False)[:1500]}", file=sys.stderr)
        return 1

    cands = data.get("candidates") or [{}]
    text = "".join(p.get("text", "") for p in cands[0].get("content", {}).get("parts", []) if not p.get("thought"))
    usage = data.get("usageMetadata", {})
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    print(text)
    print(
        f"\n[model={a.model} finish={cands[0].get('finishReason')} "
        f"in={usage.get('promptTokenCount')} out={usage.get('candidatesTokenCount')} "
        f"thoughts={usage.get('thoughtsTokenCount')}]",
        file=sys.stderr,
    )
    return 0


def stream(a, body, headers) -> int:
    """SSE 스트리밍으로 받는다. 첫 바이트가 빨리 와서 프록시(Cloudflare) 100초 제한에 걸리지 않는다."""
    url = f"{BASE}/v1beta/models/{a.model}:streamGenerateContent?alt=sse"
    for attempt in range(5):
        chunks, last, finish = [], {}, None
        try:
            with requests.post(url, headers=headers, json=body, timeout=(30, 900), stream=True) as r:
                if r.status_code != 200:
                    msg = r.text[:1500]
                    print(f"[시도 {attempt + 1}] HTTP {r.status_code}: {msg}", file=sys.stderr)
                    if r.status_code in (429, 500, 502, 503, 504, 524):
                        time.sleep(15 * (attempt + 1))
                        continue
                    return 1
                # 바이트 단위로 줄을 나눈 뒤 UTF-8로 해석한다(문자열 splitlines는 U+0085 등에서 줄을 잘못 끊음).
                for raw_b in r.iter_lines():
                    raw = raw_b.decode("utf-8", errors="replace") if raw_b else ""
                    if not raw or not raw.startswith("data:"):
                        continue
                    payload = raw[5:].strip()
                    if payload == "[DONE]":
                        break
                    try:
                        ev = json.loads(payload)
                    except ValueError:
                        continue
                    if "error" in ev:
                        print(f"스트림 오류: {json.dumps(ev['error'], ensure_ascii=False)[:1500]}", file=sys.stderr)
                        return 1
                    last = ev
                    for c in ev.get("candidates", []) or []:
                        finish = c.get("finishReason") or finish
                        for p in c.get("content", {}).get("parts", []) or []:
                            if p.get("text") and not p.get("thought"):
                                chunks.append(p["text"])
        except requests.RequestException as ex:
            print(f"[시도 {attempt + 1}] 네트워크 오류: {ex}", file=sys.stderr)
            time.sleep(15 * (attempt + 1))
            continue
        text = "".join(chunks)
        if not text:
            print(f"[시도 {attempt + 1}] 빈 응답(finish={finish})", file=sys.stderr)
            time.sleep(10)
            continue
        if a.raw_out:
            with open(a.raw_out, "w", encoding="utf-8") as f:
                json.dump(last, f, ensure_ascii=False, indent=2)
        if a.out:
            with open(a.out, "w", encoding="utf-8") as f:
                f.write(text)
        print(text)
        usage = last.get("usageMetadata", {})
        print(
            f"\n[model={a.model} finish={finish} in={usage.get('promptTokenCount')} "
            f"out={usage.get('candidatesTokenCount')} thoughts={usage.get('thoughtsTokenCount')}]",
            file=sys.stderr,
        )
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
