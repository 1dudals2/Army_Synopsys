# 이미지 생성 1차 비교 결과 — OpenAI vs Seedance (블라인드)

- 일시: 2026-12-05
- 모델: OpenAI `gpt-image-2.6-sunburst`(1024×1536, quality high) / Seedance `dreamina-seedance-2-5-260628`(1080p, 3:4, 5초 영상 → 2.5초 프레임)
- 프롬프트: 두 모델에 같은 사양 프롬프트 사용(`images/prompts/look0*.txt`). Seedance에는 정지 촬영용 문장(`seedance_motion_prefix.txt`)만 앞에 추가.
- 평가: Gemini 4 Neon에게 출처를 가린 A/B로 제시(라벨은 무작위 배정, 평가 후 공개). 원문은 `img_compare1_gemini_response.md`.

## 라벨 공개
| 룩 | A | B | Gemini 승자 | 승자 모델 |
|---|---|---|---|---|
| 룩1 남성 여름철 약식 정복(중사) | Seedance | OpenAI | B | **OpenAI** |
| 룩2 여성 여름철 약식 정복(하사) | OpenAI | Seedance | A | **OpenAI** |
| 룩3 남성 사계절 정복(원사) | Seedance | OpenAI | B | **OpenAI** |

## 점수(10점 만점, 사양 일치 / 사실감 / 오류 적음 / 설득력)
| 룩 | OpenAI | Seedance |
|---|---|---|
| 룩1 | 6 / 6 / 6 / 7 | 4 / 6 / 4 / 5 |
| 룩2 | 7 / 6 / 6 / 7 | 3 / 6 / 4 / 4 |
| 룩3 | 6 / 6 / 6 / 7 | 3 / 6 / 3 / 4 |

## 결론
- **사양 전달력은 OpenAI가 3:0으로 우세** → 제안서 착용 이미지는 OpenAI 결과를 기본으로 사용.
- Seedance는 사진 같은 질감·조명이 좋지만, 계급장을 장교식으로 바꾸거나 지시에 없는 패치·칼라 휘장·문자를 넣는 등 사양 이탈이 많았음.
- OpenAI 결과도 보정 필요: 룩1 갈매기 수(2개), 룩2 갈매기 수(1개), 룩3 피크드 라펠·근속 줄 4개·약장 1줄.
