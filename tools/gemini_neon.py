#!/usr/bin/env python3
"""Gemini 4 Neon 호출 도구 (MonoRouter 경유, curl 사용).

사용법:
  python3 tools/gemini_neon.py PROMPT_FILE [-o OUT_FILE] [-s SYSTEM_FILE] [-t xhigh|high|medium|low]

- API 키는 환경변수 GEMINI_API_KEY 에서 읽어 curl 표준입력으로만 전달합니다 (명령줄/로그에 남기지 않음).
- 응답 본문(텍스트)을 표준출력에 쓰고, -o 를 주면 파일에도 저장합니다.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time

ENDPOINT = "https://monogpt.kr/api/monorouter/v1/gemini/v1beta/models/{model}:generateContent"
RETRY_CODES = {"429", "500", "502", "503", "504", "000"}


def call(prompt, system=None, model="gemini-4-neon", thinking="high", max_tokens=32768, retries=4):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("GEMINI_API_KEY 가 설정되어 있지 않습니다.")
    body = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "maxOutputTokens": max_tokens,
            "thinkingConfig": {"thinkingLevel": thinking},
        },
    }
    if system:
        body["systemInstruction"] = {"parts": [{"text": system}]}

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False)
        body_path = f.name
    out_path = body_path + ".resp"
    last_err = None
    try:
        for attempt in range(retries + 1):
            cmd = [
                "curl", "-sS", "--max-time", "900",
                "-H", "@-",  # 헤더(키 포함)는 표준입력으로 전달
                "-H", "Content-Type: application/json",
                "--data-binary", "@" + body_path,
                "-o", out_path, "-w", "%{http_code}",
                ENDPOINT.format(model=model),
            ]
            p = subprocess.run(cmd, input=f"x-goog-api-key: {key}\n", capture_output=True, text=True)
            code = (p.stdout or "").strip()[-3:]
            raw = open(out_path, encoding="utf-8", errors="replace").read() if os.path.exists(out_path) else ""
            if code == "200":
                resp = json.loads(raw)
                cands = resp.get("candidates") or []
                if not cands:
                    last_err = "응답에 candidates 가 없습니다: " + raw[:800]
                    break
                parts = cands[0].get("content", {}).get("parts", [])
                text = "".join(x.get("text", "") for x in parts if not x.get("thought"))
                return text, resp.get("usageMetadata", {}), cands[0].get("finishReason")
            last_err = f"HTTP {code}: {raw[:800]} {p.stderr[:300]}"
            if code in RETRY_CODES and attempt < retries:
                time.sleep(5 * (2 ** attempt))
                continue
            break
    finally:
        for path in (body_path, out_path):
            try:
                os.remove(path)
            except OSError:
                pass
    sys.exit("Gemini 호출 실패: " + str(last_err))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt_file")
    ap.add_argument("-o", "--out")
    ap.add_argument("-s", "--system-file")
    ap.add_argument("-t", "--thinking", default="high", choices=["low", "medium", "high", "xhigh"])
    ap.add_argument("-m", "--model", default="gemini-4-neon")
    ap.add_argument("--max-tokens", type=int, default=32768)
    a = ap.parse_args()
    prompt = open(a.prompt_file, encoding="utf-8").read()
    system = open(a.system_file, encoding="utf-8").read() if a.system_file else None
    text, usage, finish = call(prompt, system, a.model, a.thinking, a.max_tokens)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    sys.stdout.write(text + "\n")
    sys.stderr.write(f"[gemini] model={a.model} thinking={a.thinking} finish={finish} usage={json.dumps(usage)}\n")


if __name__ == "__main__":
    main()
