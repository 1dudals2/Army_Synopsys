#!/usr/bin/env python3
"""3_svc_new.png(네 칸: 3E·3F·3G·3H)에서 옵션 카드용으로 칸 하나씩 잘라 낸다.

  python3 -I design/src/v5figs/crop_svc_new.py
    → proposal/v5_options/img/3_svc_new_3F.png, 3_svc_new_3G.png, 3_svc_new_3H.png

칸 경계는 짐작하지 않고 그림에서 찾는다.
  1) 흰색이 아닌 픽셀 지도를 만든다.
  2) 가로로 절반 넘게 흰색이 아닌 행 = 칸(검은 재킷 창 + 테)이 있는 행 띠.
  3) 그 행 띠 안에서 절반 넘게 흰색이 아닌 열 = 칸 → 칸 4개의 왼쪽·오른쪽 끝(테 포함).
     칸마다 제 열 안에서 다시 행을 세어 위·아래 끝을 잡는다(3E 칸은 테가 4px로 다른 칸 2px보다 두껍고,
     아래쪽에 아주 옅은 견본 띠가 있음).
  4) 칸 아래에서 칸마다(이웃 칸과의 틈 가운데까지) 글자 픽셀의 범위를 찾는다 → 두 줄 라벨의 아래 끝.
  5) 칸 + 라벨을 감싸고 흰 여백(MARGIN)을 둔다. 여백은 이웃 칸과의 틈 가운데를 넘지 않는다.
세 장의 높이·폭을 같게 맞춘다(행은 네 칸이 같으므로 위·아래를 공통으로 쓴다).
표준 라이브러리와 PIL만 쓴다(python3 -I로 돌려도 이 폴더의 다른 파일을 불러오지 않음).
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.normpath(os.path.join(HERE, "..", "..", "..", "proposal", "v5_options", "img"))
SRC = os.path.join(IMG, "3_svc_new.png")
NAMES = ("3E", "3F", "3G", "3H")      # 칸 순서(왼쪽 → 오른쪽)
WANT = ("3F", "3G", "3H")             # 잘라 낼 칸
WHITE_T = 235                         # 회색조 값이 이보다 작으면 '흰색 아님'
MARGIN = 20                           # 흰 여백(px, 2배 그림 기준)


def runs(vals, thr):
    """vals[i] > thr 인 연속 구간 [(시작, 끝 포함)]."""
    out, start = [], None
    for i, v in enumerate(vals):
        if v > thr and start is None:
            start = i
        elif v <= thr and start is not None:
            out.append((start, i - 1))
            start = None
    if start is not None:
        out.append((start, len(vals) - 1))
    return out


def profile(mask, box, axis):
    """mask(흰색 아님 = 255)의 box 안에서 행(axis='row') 또는 열(axis='col')마다 흰색 아닌 비율(0~1)."""
    sub = mask.crop(box)
    w, h = sub.size
    line = sub.resize((1, h) if axis == "row" else (w, 1), Image.BOX)
    return [v / 255 for v in line.tobytes()]          # 'L' 모드: 한 바이트 = 한 픽셀


def main():
    im = Image.open(SRC).convert("RGB")
    W, H = im.size
    mask = im.convert("L").point(lambda v: 255 if v < WHITE_T else 0)

    # 2) 칸 행: 가로로 절반 넘게 흰색이 아닌 가장 긴 연속 구간
    rows = runs(profile(mask, (0, 0, W, H), "row"), 0.5)
    cy0, cy1 = max(rows, key=lambda r: r[1] - r[0])
    # 3) 칸 열: 둥근 모서리를 피해 칸 행 띠의 가운데 부분에서 센다
    pad = (cy1 - cy0) // 10
    cols = [r for r in runs(profile(mask, (0, cy0 + pad, W, cy1 - pad), "col"), 0.5) if r[1] - r[0] > W * 0.1]
    if len(cols) != len(NAMES):
        sys.exit(f"칸을 {len(NAMES)}개 찾아야 하는데 {len(cols)}개 찾음: {cols}")

    # 이웃 칸과의 틈 가운데(여백이 넘지 않는 경계)
    mids = [0] + [(cols[i][1] + cols[i + 1][0]) // 2 for i in range(len(cols) - 1)] + [W]
    boxes = []
    for i, (x0, x1) in enumerate(cols):
        zx0, zx1 = mids[i], mids[i + 1]
        # 칸 제 열 안에서 위·아래 끝: 흰색 아닌 픽셀이 하나라도 있는 행이 띠 가운데 행부터 끊기지 않고 이어지는 구간.
        # (테 두께가 칸마다 다르고, 3E 칸 아래쪽 견본 띠는 아주 옅은 색이라 '절반 넘게' 기준으로는 칸이 끊겨 보인다)
        mid = (cy0 + cy1) // 2
        ky0, ky1 = next(r for r in runs(profile(mask, (x0, 0, x1 + 1, H), "row"), 0) if r[0] <= mid <= r[1])
        # 4) 라벨: 칸 아래 영역에서 이 칸 몫(틈 가운데까지)의 글자 범위, 줄 수 확인
        tb = mask.crop((zx0, ky1 + 1, zx1, H)).getbbox()
        if tb is None:
            sys.exit(f"{NAMES[i]} 칸 아래에서 라벨을 찾지 못함")
        tx0, ty0, tx1, ty1 = tb[0] + zx0, tb[1] + ky1 + 1, tb[2] + zx0, tb[3] + ky1 + 1
        lines = runs(profile(mask, (zx0, ky1 + 1, zx1, H), "row"), 0)
        if len(lines) != 2:
            sys.exit(f"{NAMES[i]} 칸 라벨이 두 줄이어야 하는데 {len(lines)}줄: {lines}")
        bx0 = max(zx0, min(x0, tx0) - MARGIN)
        bx1 = min(zx1, max(x1 + 1, tx1) + MARGIN)
        boxes.append((bx0, bx1, ky0, ty1))
        print(f"{NAMES[i]}: 칸 x {x0}~{x1}, y {ky0}~{ky1} · 라벨 x {tx0}~{tx1 - 1}, y {ty0}~{ty1 - 1} (두 줄)")

    # 5) 세 장 크기 맞춤: 폭은 가장 넓은 것, 위·아래는 잘라 낼 칸들에 공통
    sel = [b for b, n in zip(boxes, NAMES) if n in WANT]
    top = max(0, min(b[2] for b in sel) - MARGIN)
    bottom = min(H, max(b[3] for b in sel) + MARGIN)
    width = max(b[1] - b[0] for b in sel)
    for i, name in enumerate(NAMES):
        if name not in WANT:
            continue
        bx0, bx1 = boxes[i][:2]
        extra = width - (bx1 - bx0)
        bx0, bx1 = bx0 - extra // 2, bx1 + (extra - extra // 2)
        crop = im.crop((bx0, top, bx1, bottom))
        out = os.path.join(IMG, f"3_svc_new_{name}.png")
        crop.save(out, optimize=True)
        print(f"saved {os.path.relpath(out, os.path.join(HERE, '..', '..', '..'))}  box=({bx0},{top},{bx1},{bottom}) "
              f"size={crop.size}")


if __name__ == "__main__":
    main()
