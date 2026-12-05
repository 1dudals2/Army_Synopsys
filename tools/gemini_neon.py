#!/usr/bin/env python3
"""Gemini 4 Neon 호출 도구 (MonoRouter 경유, curl 사용).

사용법:
  python3 tools/gemini_neon.py PROMPT_FILE [-o OUT_FILE] [-s SYSTEM_FILE] [-t xhigh|high|medium|low] [--budget N]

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

BASE = "https://monogpt.kr/api/monorouter/v1/gemini/v1beta/models/{model}"
ENDPOINT = BASE + ":generateContent"
# 스트리밍(SSE): 응답 헤더가 바로 오므로 Cloudflare 100초 응답 대기 제한(HTTP 524)에 걸리지 않는다.
STREAM_ENDPOINT = BASE + ":streamGenerateContent?alt=sse"
RETRY_CODES = {"429", "500", "502", "503", "504", "520", "522", "524", "000"}


def _parse_sse(raw):
    """SSE 본문에서 (본문 텍스트, usage, finishReason, 오류) 를 뽑는다. thought 파트는 버린다."""
    texts, usage, finish, err = [], {}, None, None
    for line in raw.splitlines():
        line = line.strip()
        if not line.startswith("data:"):
            continue
        payload = line[5:].strip()
        if not payload or payload == "[DONE]":
            continue
        try:
            ev = json.loads(payload)
        except json.JSONDecodeError:
            continue
        if isinstance(ev, dict) and ev.get("error"):
            err = json.dumps(ev["error"], ensure_ascii=False)[:800]
            continue
        for c in ev.get("candidates") or []:
            for part in (c.get("content") or {}).get("parts") or []:
                if not part.get("thought"):
                    texts.append(part.get("text", ""))
            if c.get("finishReason"):
                finish = c["finishReason"]
        if ev.get("usageMetadata"):
            usage = ev["usageMetadata"]
    return "".join(texts), usage, finish, err


def call(prompt, system=None, model="gemini-4-neon", thinking="high", max_tokens=32768, retries=4, stream=True, budget=None):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("GEMINI_API_KEY 가 설정되어 있지 않습니다.")
    levels = ["xhigh", "high", "medium", "low"]
    level = thinking
    body_path = out_path = None
    last_err = None
    try:
        for attempt in range(retries + 1):
            # 스트리밍이면 추론 요약(thought)도 받아서 첫 바이트가 일찍 오게 한다(본문에서는 버림).
            # budget(생각 토큰 수)을 주면 단계 대신 토큰 상한으로 생각 길이를 맞춘다.
            think_cfg = {"thinkingBudget": budget} if budget else {"thinkingLevel": level}
            if stream:
                think_cfg["includeThoughts"] = True
            body = {
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"maxOutputTokens": max_tokens, "thinkingConfig": think_cfg},
            }
            if system:
                body["systemInstruction"] = {"parts": [{"text": system}]}
            if body_path is None:
                fd, body_path = tempfile.mkstemp(suffix=".json")
                os.close(fd)
                out_path = body_path + ".resp"
            with open(body_path, "w", encoding="utf-8") as f:
                json.dump(body, f, ensure_ascii=False)
            sys.stderr.write(f"[gemini] attempt {attempt + 1}/{retries + 1} thinking={'budget:' + str(budget) if budget else level}\n")
            cmd = [
                "curl", "-sS", "-N", "--max-time", "2400",
                "-H", "@-",  # 헤더(키 포함)는 표준입력으로 전달
                "-H", "Content-Type: application/json",
                "--data-binary", "@" + body_path,
                "-o", out_path, "-w", "%{http_code}",
                (STREAM_ENDPOINT if stream else ENDPOINT).format(model=model),
            ]
            p = subprocess.run(cmd, input=f"x-goog-api-key: {key}\n", capture_output=True, text=True)
            code = (p.stdout or "").strip()[-3:]
            raw = open(out_path, encoding="utf-8", errors="replace").read() if os.path.exists(out_path) else ""
            if code == "200" and stream:
                text, usage, finish, err = _parse_sse(raw)
                if text.strip():
                    usage = dict(usage or {}, thinkingLevelUsed=("budget:" + str(budget)) if budget else level)
                    return text, usage, finish
                last_err = "스트리밍 응답이 비었습니다: " + (err or raw[:800])
                if attempt < retries:
                    time.sleep(5 * (2 ** attempt))
                    continue
                break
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
            # 실패 사유를 한 줄로 남긴다(키는 표준입력으로만 보내므로 여기 나오지 않는다).
            sys.stderr.write(f"[gemini] attempt {attempt + 1} failed: HTTP {code} {raw[:120].strip()!r}\n")
            if code == "524" and budget:
                # 생각 토큰 상한을 30% 줄여 다시 시도
                budget = max(1024, int(budget * 0.7))
            elif code == "524" and level in ("xhigh", "high"):
                # MonoRouter 는 생각이 약 100초를 넘으면 끊긴다(초당 약 110토큰).
                # 다음 단계(high/medium)로 바로 내리는 대신, 100초 안에 들어가는 가장 깊은 생각(8,000토큰)으로 다시 묻는다.
                budget = 8000
            elif code == "524" and level in levels and levels.index(level) < len(levels) - 1:
                # 응답 대기 시간 초과: 추론 단계를 한 단계 낮춰 다시 시도
                level = levels[levels.index(level) + 1]
            if code in RETRY_CODES and attempt < retries:
                time.sleep(5 * (2 ** attempt))
                continue
            break
    finally:
        for path in (body_path, out_path):
            if not path:
                continue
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
    ap.add_argument("--budget", type=int, help="생각 토큰 상한(thinkingBudget). 주면 -t 대신 쓴다")
    ap.add_argument("--no-stream", action="store_true", help="스트리밍 대신 generateContent 한 번에 받기")
    a = ap.parse_args()
    prompt = open(a.prompt_file, encoding="utf-8").read()
    system = open(a.system_file, encoding="utf-8").read() if a.system_file else None
    text, usage, finish = call(prompt, system, a.model, a.thinking, a.max_tokens, stream=not a.no_stream, budget=a.budget)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    sys.stdout.write(text + "\n")
    used = (usage or {}).get("thinkingLevelUsed", a.thinking)
    sys.stderr.write(f"[gemini] model={a.model} thinking_requested={a.thinking} thinking_used={used} finish={finish} usage={json.dumps(usage)}\n")


if __name__ == "__main__":
    main()
