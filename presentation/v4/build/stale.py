"""blobs/blobs_<n>.json 기준으로 다시 올려야 할 자산(새로 쓰이거나 파일이 바뀐 것)을 뽑는다.

  python3 stale.py <n> <script.json>   → JSON 목록(id, name, path)
"""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_decks import ASSETS, D4, Deck
FONT = "/tmp/claude-0/s/989344684159/scratchpad/fonts/PretendardVariable.woff2"
n, script = sys.argv[1], sys.argv[2]
bp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blobs", f"blobs_{n}.json")
have = json.load(open(bp, encoding="utf-8")) if os.path.exists(bp) else {}
sha = have.get("_sha", {})
deck = Deck(("0", "", "", ""), json.load(open(script, encoding="utf-8")), {})
deck.slides("local")
out = []
for a in deck.used + ["FONT_PRETENDARD"]:
    p = FONT if a == "FONT_PRETENDARD" else os.path.join(D4, ASSETS[a][0])
    h = hashlib.sha256(open(p, "rb").read()).hexdigest()
    if a not in have or sha.get(a) != h:
        out.append({"id": a, "name": os.path.basename(p), "path": p, "reason": "new" if a not in have else ("changed" if a in sha else "unknown-sha")})
print(json.dumps(out, ensure_ascii=False, indent=0))
