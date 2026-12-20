# 모어톡 (More Talk) — 웹사이트

모어톡 전연령 화상영어의 정적 웹사이트입니다.

## 구조

| 경로 | 내용 |
|------|------|
| `/` | 모어톡 공식 홈페이지 (브랜드·커리큘럼·수강료·무료 학습 프로그램 안내) |
| `/study` | 학생용 **모어톡 미니노트** — 5분 예습·복습 단어장 (주제 17세트 + 영문 기사) |
| `/study/sets/<id>.json` | 교재 단어 세트 91권 — `?set=<id>&unit=<n>` 로 그 한 권만 내려받아 열립니다 (홈 목록에는 나오지 않음) |

- 홈페이지의 **무료 학습 프로그램** 섹션에서 `📱 모어톡 미니노트 열기` 버튼(`href="/study/"`)으로 연결됩니다.
- 모든 페이지는 외부 라이브러리 없이 단일 HTML 파일로 동작합니다.

### 교재 단어 세트 (`study/sets/`)

- LMS가 수업 30분 전에 보내는 `?set=<id>&unit=<n>` 링크로 **한 권만** 불러옵니다. 홈 목록에는 넣지 않아 기존 주제·자체교재 목록이 길어지지 않습니다.
- 세트 id는 중립 슬러그만 씁니다: `rd-*`(리딩) · `grd-*`(그레이디드 리딩) · `kid-*`(키즈 리딩) · `lv-*`(워드 리딩) · `snd-*`(파닉스).
- 교재 이름·출판사 이름은 이 저장소(공개 페이지·JSON·HTML)에 넣지 않습니다. JSON 안에도 중립 제목(`리딩 핵심 단어 (Unit 1~12)` · `파닉스 핵심 단어 (Unit 1~8)`)만 있습니다.
- `unit` 은 회차 라벨(`Unit 6`)을 기준으로 찾으므로 Review 회차나 빠진 유닛이 있는 책도 해당 유닛으로 열립니다. `?day=<n>` 도 같은 뜻으로 계속 동작합니다.

### 매일 갱신 주제 세트 공용 JSON (`study/sets/topics.json`)

- 매일 08:30 예약 작업이 갱신하는 주제 세트 01~08(SETS 배열 + `DAILY_LATEST`)을 그대로 내보낸 **공용 JSON**입니다 (`schema: moretalk.daily-topics.v1`).
- 두 사이트(모어톡 미니노트 · DJ Tutor 미니노트)가 함께 읽는 한 벌의 데이터입니다. DJ Tutor 홈페이지는 `https://www.moretalk.co.kr/study/sets/topics.json` 을 fetch 해 성인용 필터를 거쳐 같은 회차·표현을 보여 줍니다 (CORS 헤더는 `vercel.json`의 `/study/sets/*` 설정).
- 수정은 `study/index.html` 의 `SETS` 를 고친 뒤 `python3 scripts/export_study_topics.py` 로 다시 내보냅니다. (매일 아침 예약 작업도 이 스크립트를 함께 실행합니다.)

### 레벨별 자체 스토리북 · 코믹북 (`index.html`)

- 홈페이지 `#curriculum` 안의 `#level-books` 한 섹션에서 스토리북과 코믹북을 함께 보여 줍니다. 상단 탭 **전체 / 스토리북 / 코믹북**(`.tb-tab[data-lv-filter]`)으로 필터하고, 카드 배지(`스토리북 · Level N` / `코믹북 · Level N`)로 구분합니다. 지금 열린 카드는 스토리북 5권 + 코믹북 5권(Level 3~7) = 10장입니다. (2026-12-20 정식 코믹북 L3~L7 오픈, 기존 Level 4 시범본 카드는 정식 L4 맥베스로 교체했습니다.)
- `LEVEL_BOOKS` 상수표 한 곳에서 관리합니다. 화면에는 **Level 1 ~ Level 7** 만 보여 주고 내부 단계 숫자·타사 교재명은 쓰지 않습니다.
- "준비 중" 카드는 만들지 않고 그리드 아래 한 줄 안내 바(`.lv-more` — `🔜 Level 1~7 신간 스토리북·코믹북이 계속 추가됩니다`)로만 알립니다. 새 레벨 이미지가 들어오면 `LV_AUTO` 가 `lvBuild()` 를 다시 불러 카드가 자동으로 추가됩니다(레벨 순 정렬, 탭 필터 유지).
- 카드에 쓰는 이미지: `assets/textbooks/{slug}-1..3.webp`(1280×720) 와 카드용 `{slug}-1-sm.webp` / `{slug}-2-sm.webp`(560×315).
- 빈 레벨에 새 자료를 넣을 때: `assets/textbooks/lv-story-{level}-1..3.webp`, `lv-story-{level}-1..2-sm.webp`(코믹북은 `lv-comic-...`) 이름으로 이미지만 바꿔 넣으면 새로고침하는 순간 카드가 열립니다. 빈 레벨 자리에는 1×1 자리표시용 `lv-{kind}-{level}-1-sm.webp` 가 들어 있습니다(404 방지).

## 배포

Vercel에서 정적 사이트로 호스팅됩니다 (`vercel.json`의 `cleanUrls: true` 적용, `/study/sets/*` 에 CORS `Access-Control-Allow-Origin: *`).

## 로컬에서 실행

```bash
python3 -m http.server 8000
# http://localhost:8000/          → 홈페이지
# http://localhost:8000/study/    → 모어톡 미니노트
# http://localhost:8000/study/?set=rd-33&unit=3   → 교재 단어 세트 한 권
```
