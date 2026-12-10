"""③ 3E 가슴 근속 휘장 3년판(대안) — 3E_3y. 캔버스 1200×750, 흰 바탕, 그림 안 제목 없음, 글자 26px 이상.

  python3 design/src/v5figs/svc3e3y.py [key ...]   → design/v5/<key>.svg   (key: 3E_3y)

10단계(3→30년)를 두 줄 5칸으로 놓는다: 위 3·6·9·12·15년, 아래 18·21·24·27·30년. 칸 아래에 연수.
휘장 = svc3y.chest_badge_3y(years, D): 소매 근속 장식과 같은 메달이다(같은 물건, 다는 자리만 가슴).
  잎 관 + 가운데 팔각 기둥(② 2B) + 색 4단계(은색 → 금색 → 금색 + 암록 바탕 → 바깥 테) + 금 송이 1·2·3.
  지름 32mm, 30년은 바깥 테까지 약 36mm [제안값]. 그림에서는 32mm = D32 px.
칸 바탕은 지금 정복 흑녹(③은 ①과 따로 내는 부문이라 옷 색을 바꾸지 않는다. 3S 그림들과 같은 바탕).
두 줄 5칸이라 단계 묶음(3칸·3칸·3칸·1칸)이 줄을 넘는다. 그래서 단계가 바뀌는 칸 사이(9→12, 18→21, 27→30)에만
옅은 세로 점선을 둔다. 단계 이름 글은 넣지 않는다(라벨을 12개 안으로. 단계 이름은 3E_service_badge·3S_ladder에 있음).
라벨 12개: 연수 10 + 아래 메모 2('멀리서는 색 4단계 · 가까이서는 송이 1·2·3', '소매 근속 장식과 같은 메달 · …').
svc3y.py(소매 담당)·cat3new.py는 고치지 않고 가져다 쓰기만 한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from gen_options_v5 import *  # noqa: E402,F401,F403
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svc3y import BRK, STEPS, chest_badge_3y, defs_3y, tile  # noqa: E402  (읽기만)
from cat3new import note  # noqa: E402  (읽기만: 옅은 회색 알약 메모)

W, H = 1200, 750
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "v5")
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")

D32 = 148                      # 32mm 휘장 지름(px). 30년은 바깥 테까지 약 1.14배(≈ 169px) → 칸(196) 안 여유 약 13px
TW, TH, GAP = 196, 196, 18     # 칸 폭·높이·사이
ROW_Y = (30, 312)              # 두 줄 칸 위 끝
LAB_DY = 42                    # 칸 아래 끝 → 연수 글 기준선
TIER_END = (9, 18, 27)         # 이 연수 칸 오른쪽에서 단계가 바뀐다(다음 칸이 새 단계)


def fig_3E_3y():
    defs = defs_3y()
    g = []
    x0 = (W - (5 * TW + 4 * GAP)) / 2
    for r, yrs in enumerate((STEPS[:5], STEPS[5:])):
        ty = ROW_Y[r]
        for c, yv in enumerate(yrs):
            tx = x0 + c * (TW + GAP)
            badge = f'<g transform="translate({tx + TW / 2:.1f},{ty + TH / 2:.1f})">{chest_badge_3y(yv, D32)}</g>'
            cl, body = tile(f"e{yv}", tx, ty, TW, TH, badge, rx=12)
            defs += cl
            g.append(body)
            g.append(text(round(tx + TW / 2, 1), ty + TH + LAB_DY, f"{yv}년", 28, 800, INK, "middle"))
            if yv in TIER_END and c < len(yrs) - 1:        # 단계가 바뀌는 칸 사이: 옅은 세로 점선
                sx = tx + TW + GAP / 2
                g.append(f'<path d="M{sx:.1f},{ty - 4} L{sx:.1f},{ty + TH + LAB_DY + 8}" stroke="{BRK}" '
                         f'stroke-width="2.4" stroke-dasharray="6 6"/>')
    y_note = ROW_Y[1] + TH + LAB_DY + 74
    g.append(note(W / 2, y_note, "멀리서는 색 4단계 · 가까이서는 송이 1·2·3", 26))
    g.append(text(W / 2, y_note + 62, "소매 근속 장식과 같은 메달 · 지름 32mm(30년 약 36mm)", 26, 700, MUTED, "middle"))
    return svg(W, H, "".join(g), defs, bg=PAPER)


FIGS = {"3E_3y": fig_3E_3y}


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    for key in sys.argv[1:] or list(FIGS):
        pth = os.path.join(OUTDIR, key + ".svg")
        tmp = pth + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(FIGS[key]())
        os.replace(tmp, pth)
        print("saved", os.path.relpath(os.path.normpath(pth), os.path.normpath(REPO)))
