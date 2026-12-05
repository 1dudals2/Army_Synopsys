# Army_Synopsys — 육군 부사관 정복 개선 제안

육군 부사관 정복 디자인 제안 공모전(부문: ① 정복 디자인 ② 상징 마크 ③ 수장·계급 표시 ④ 역사와 전통 정체성·상징성) 제출 자료 작업 저장소입니다.

## 폴더 구성

| 경로 | 내용 |
|---|---|
| `research/` | 현행 정복·부사관 제도·해외 사례·기후 자료 리서치 노트(출처 포함) |
| `reviews/` | Gemini 4 Neon 검토·피드백 기록(프롬프트와 응답) |
| `design/` | 상징 마크·계급장·수장·셔츠 도식·라벨 벡터(SVG) 원본, `design/src/gen_assets.py`(생성 스크립트) |
| `images/openai/`, `images/seedance/` | 생성형 AI 콘셉트 이미지 원본(모델별) |
| `images/selected/` | 비교·검토 후 채택한 이미지 |
| `proposal/` | 제안서 본문(최신: `제안서_본문_v3.md`) |
| `presentation/` | 발표 자료: `발표자료_v3.pdf`(슬라이드 37장), `slides_src/`(슬라이드 원본 HTML·CSS) |
| `tools/` | 이미지 생성·AI 검토 스크립트 |

## 도구

모든 스크립트는 API 키를 환경변수에서만 읽습니다(코드·로그에 키를 남기지 않음).

- `tools/gemini_review.py` — Gemini 4 Neon(MonoRouter 프록시 경유) 검토 요청. 환경변수 `GEMINI_API_KEY`.
- `tools/openai_image.py` — OpenAI 이미지 생성/참조 편집. 환경변수 `OPENAI`.
- `tools/seedance_video.py` — Seedance 영상 생성 후 정지 프레임 추출. 환경변수 `SEEDANCE_API_KEY`.

> 생성형 AI 이미지는 디자인 콘셉트를 시각화한 참고 이미지이며, 실제 피복 사양은 본문 규격표를 기준으로 합니다.
