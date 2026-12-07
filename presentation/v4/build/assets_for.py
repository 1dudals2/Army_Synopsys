"""원고가 쓰는 자산ID와 업로드할 파일 경로를 뽑는다: python3 assets_for.py <script.json> [--have blobs.json]

생성기로 한 번 렌더해 실제로 쓰인 자산(크롭·아이콘 포함)만 모은다.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_decks import ASSETS, D4, Deck
FONT = "/tmp/claude-0/s/989344684159/scratchpad/fonts/PretendardVariable.woff2"
d = json.load(open(sys.argv[1], encoding="utf-8"))
have = json.load(open(sys.argv[3], encoding="utf-8")) if len(sys.argv) > 3 else {}
deck = Deck(("0", "", "", ""), d, {})
deck.slides("local")
ids = deck.used
out = [{"id": a, "name": os.path.basename(ASSETS[a][0]), "path": os.path.join(D4, ASSETS[a][0])} for a in ids if a not in have]
if "FONT_PRETENDARD" not in have:
    out.append({"id": "FONT_PRETENDARD", "name": "PretendardVariable.woff2", "path": FONT})
print(json.dumps(out, ensure_ascii=False, indent=0))
