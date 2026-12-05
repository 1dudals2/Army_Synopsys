# 이미지 생성 2차 비교 결과 — 표지용 단체 컷 (블라인드)

- 같은 사양 프롬프트(`images/prompts/cover_group.txt`), OpenAI `gpt-image-2.6-sunburst`(1536×1024) vs Seedance `dreamina-seedance-2-5-260628`(1080p 16:9 영상 → 2.5초 프레임)
- 라벨 공개: A = OpenAI, B = Seedance → **Gemini 승자 A(OpenAI)**
- 점수(사양 / 사실감 / 오류 적음 / 표지 설득력): OpenAI 7 / 7 / 6 / 7, Seedance 3 / 6 / 3 / 5
- Seedance는 영화 같은 색감과 질감이 돋보였지만, 장성급 별 계급장·칼라 휘장·문자 명찰·치마 착장(사양은 바지)·하반신 잘림 등 사양 이탈이 컸음.

## 1·2차 종합
| 비교 | 승자 |
|---|---|
| 룩1 남성 여름철 약식 정복 | OpenAI |
| 룩2 여성 여름철 약식 정복 | OpenAI |
| 룩3 남성 사계절 정복 | OpenAI |
| 표지 단체 컷 | OpenAI |

**최종: OpenAI 4 : 0 Seedance** → 제안서 이미지는 OpenAI 결과를 사용하고, 도안(SVG)을 참조 이미지로 넣어 계급장·수장 디테일을 보정함(`*_v2.png`, `detail_*.png`).
