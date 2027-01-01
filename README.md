# 모어톡 (More Talk) — 웹사이트

모어톡 전연령 화상영어의 정적 웹사이트입니다.

## 구조

| 경로 | 내용 |
|------|------|
| `/` | 모어톡 공식 홈페이지 (브랜드·커리큘럼·수강료·무료 학습 프로그램 안내) |
| `/study` | 학생용 **모어톡 미니노트** — 5분 예습·복습 단어장 (주제 17세트 + 영문 기사) |
| `/privacy/` | 개인정보처리방침 (정적 HTML, `privacy/index.html`) |
| `/terms/` | 이용약관 — 4주 횟수제·변경·보강 규정 포함 (정적 HTML, `terms/index.html`) |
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

### 커리큘럼 · 통합 교재 미리보기 · 수강료 표 (`index.html`)

- 2026-12-20에 `dajeong-web`과 같은 구조로 정리했습니다: `#curriculum` 의 3×2 코스 카드(2026-12-21 생활영어 Lv.1·Lv.2를 한 장으로 통합 + 모어톡만의 **파닉스 1장** = 6장), `curriculum-sub` 안내 문구, 겹치던 `#signature`(Curated & Original) 섹션은 제거.
- `더 보기`(`#textbookMoreBtn`) → 통합 `#textbookSampler` 한 곳: 탭 **전체 / 스토리북 / 코믹북 / 생활·비즈니스·시험**(`.tb-tab[data-filter]`, 카드 `data-group`), `#textbookCount`("교재 22종") 와 `#textbookGrid` 하나. 목적별 카드 8장(성인 생활영어 Lv.1·Lv.2 2장 + 비즈니스 3장 + 어학시험 OPIc·토익스피킹·IELTS 3장)은 고정, 레벨 카드(`.lv-card`)는 `lvBuild()` 가 뒤에 붙입니다. **스토리북·코믹북은 레벨마다 대표 1권만 카드로 노출**(스토리북 7 + 코믹북 7)해 `교재 22종`입니다.
- `LEVEL_BOOKS` 상수표 한 곳에서 관리합니다. 화면에는 **Level 1 ~ Level 7** 만 보여 주고 내부 단계 숫자·타사 교재명은 쓰지 않습니다. 표의 모든 책(2026-12-29 기준 스토리북 67권·코믹북 25권)은 데이터로 그대로 남고, 맛보기 그리드에는 레벨마다 `pick: true` 표시가 있는 대표 1권만 `lvReadyItems()` 가 골라 붙입니다(pick 표시가 없으면 그 레벨의 첫 책). 대표: 스토리북 `story-lv1-goldilocks`·`story-lv2-lion-and-mouse`·`story-lv3-emperor-new-clothes`·`story-lv4-secret-garden`·`story-lv5`·`story-lv6`·`story-lv7-phantom`, 코믹북 `comic-lv1-story11`·`comic-lv2-story12`·`comic-lv3-piper`·`comic-lv4-crusoe`·`comic-lv5-story14`·`comic-lv6`·`comic-lv7-story13`. 카드 배지·제목·하단 링크(`첫 단원 맛보기`)는 같은 규칙으로 통일했습니다.
- "준비 중" 카드는 만들지 않고 그리드 아래 한 줄 안내 바(`.lv-more` — `📖 Level 1~7 각 레벨 대표 1권 맛보기 · 신간 스토리북·코믹북이 계속 추가됩니다`)로만 알립니다. 새 레벨 이미지가 들어오면 `LV_AUTO` 가 `lvBuild()` 를 다시 불러 카드가 자동으로 추가됩니다(스토리북 → 코믹북 순, 레벨 순 · 레벨당 1장).
- 카드에 쓰는 이미지: `assets/textbooks/{slug}-1..3.webp`(1280×720) 와 카드용 `{slug}-1-sm.webp` / `{slug}-2-sm.webp`(560×315). 성인 생활영어는 `every-lv1`·`every-lv2` 카드로 분리해 각각 `every-lv1-1..3.webp`·`every-lv2-1..3.webp`를 그대로 씁니다. 어학시험은 시험별 카드(`exam-opic`·`exam-toeic`·`exam-ielts`)로 분리했고, 2026-12-27부터 10유닛 완본(22쪽) 미리보기 `exam-opic-1..3` · `exam-toeic-1..3` · `exam-ielts-1..3`(표지 · Unit 1 실전 테스트 · Unit 1 모범 답변)을 씁니다. 이전 4쪽 시범본 이미지 `exam-1..4.webp` 는 남겨 두었지만 카드에서는 쓰지 않습니다.
- 빈 레벨에 새 자료를 넣을 때: `assets/textbooks/lv-story-{level}-1..3.webp`, `lv-story-{level}-1..2-sm.webp`(코믹북은 `lv-comic-...`) 이름으로 이미지만 바꿔 넣으면 새로고침하는 순간 카드가 열립니다. 빈 레벨 자리에는 1×1 자리표시용 `lv-{kind}-{level}-1-sm.webp` 가 들어 있습니다(404 방지).
- 2026-12-26: 비즈니스 Lv.1 카드(`business-lv1`)를 4쪽 시범본에서 **10유닛 완본(12쪽)** 미리보기로 교체했습니다 — `business-lv1-1..3.webp` = 표지·목차(1쪽) / Unit 1(2쪽) / Unit 10(11쪽), `data-pages="표지|첫 단원|한 장 더"`. 미니노트에는 `bk-biz-lv1`(비즈니스 영어 Lv.1 · 초급 · Unit 1~10 · 50표현) 세트가 `BOOK_SETS` 에 추가됐습니다(홈 6주제·`?set=daily` 는 그대로).
- 2026-12-26(Lv.2): 비즈니스 Lv.2 카드(`business-lv2`)를 4쪽 시범본에서 **10유닛 완본(12쪽)** 미리보기로 교체했습니다 — `business-lv2-1..3.webp` = 표지·목차(1쪽) / Unit 1(2쪽) / Unit 10(11쪽), `data-pages="표지|첫 단원|한 장 더"`. 미니노트에는 `bk-biz-lv2`(비즈니스 영어 Lv.2 · 중급 · Unit 1~10 · 50표현) 세트가 `BOOK_SETS` 에 추가됐습니다(홈 6주제·`?set=daily` 는 그대로).
- 2026-12-26(Lv.3): 비즈니스 Lv.3 카드(`business-lv3`)를 4쪽 시범본에서 **10유닛 완본(12쪽)** 미리보기로 교체했습니다 — `business-lv3-1..3.webp` = 표지·목차(1쪽) / Unit 1(2쪽) / Unit 10(11쪽), `data-pages="표지|첫 단원|한 장 더"`. 미니노트에는 `bk-biz-lv3`(비즈니스 영어 Lv.3 · 고급 · Unit 1~10 · 50표현) 세트가 `BOOK_SETS` 에 추가됐습니다(홈 6주제·`?set=daily` 는 그대로).
- 2026-12-26(생활영어 Lv.3): 성인 생활영어 Lv.3 카드(`every-lv3`)를 새로 추가했습니다 — `every-lv3-1..3.webp` = 표지·목차(1쪽) / Unit 1(2쪽) / Unit 10(11쪽), `data-pages="표지|첫 단원|한 장 더"`. 미니노트에는 `bk-life3`(생활영어 Lv.3 — 고급 10유닛 · Unit 1~10 · 50표현) 세트가 `BOOK_SETS` 에 추가됐습니다(72세트·330회차·3,599표현 · 홈 6주제·`?set=daily` 는 그대로). 교재 카드 22 → 23종(목적별 9 + 레벨 14), 과정 소개 문구 생활영어 Lv.1~Lv.3.
- 2026-12-26(생활영어 Lv.1·Lv.2 20유닛): 성인 생활영어 Lv.1·Lv.2 카드(`every-lv1`·`every-lv2`)를 **20유닛 완본(22쪽)** 미리보기로 교체했습니다 — `every-lv1-1..3.webp`·`every-lv2-1..3.webp` = 표지·목차(1쪽, 20 Units) / Unit 1(2쪽) / Unit 20(21쪽), `data-pages="표지|첫 단원|한 장 더"`. 미니노트 `bk-life1`·`bk-life2` 가 Unit 1~20·100표현씩으로 늘고, 각 유닛에 **💬 Short Dialogue 6줄 대화**(`day.dialogue` — PDF 실제 대화문 + 존댓말 해석 · 뜻/영어 가리기 토글 연동 · 줄 듣기)가 붙었습니다(72세트·350회차·3,699표현 · 홈 6주제·`?set=daily` 는 그대로). 교재 23종 유지.
- 2026-12-26(생활영어 Lv.3·비즈니스 Lv.1 20유닛): 성인 생활영어 Lv.3·비즈니스 Lv.1 카드(`every-lv3`·`business-lv1`)를 **20유닛 완본(22쪽)** 미리보기로 교체했습니다 — `every-lv3-1..3.webp`·`business-lv1-1..3.webp` = 표지·목차(1쪽, 20 Units) / Unit 1(2쪽) / Unit 20(21쪽), `data-pages="표지|첫 단원|한 장 더"`. 미니노트 `bk-life3`·`bk-biz-lv1` 이 Unit 1~20·100표현씩으로 늘고, 모든 유닛에 **💬 Short Dialogue 6줄 대화**(`day.dialogue` — PDF 실제 대화문 + 존댓말 해석 · 화자 이름 배지(Minji·David·Grace) · 뜻/영어 가리기 토글 연동 · 줄 듣기)가 붙었습니다(72세트·370회차·3,799표현 · 홈 6주제·`?set=daily` 는 그대로). 교재 23종 유지.
- 2026-12-26(비즈니스 Lv.2·Lv.3 20유닛): 비즈니스 Lv.2·Lv.3 카드(`business-lv2`·`business-lv3`)를 **20유닛 완본(22쪽)** 미리보기로 교체했습니다 — `business-lv2-1..3.webp`·`business-lv3-1..3.webp` = 표지·목차(1쪽, 20 Units) / Unit 1(2쪽) / Unit 20(21쪽), `data-pages="표지|첫 단원|한 장 더"`. 미니노트 `bk-biz-lv2`·`bk-biz-lv3` 이 Unit 1~20·100표현씩으로 늘고, 모든 유닛에 **💬 Short Dialogue 6줄 대화**(`day.dialogue` — PDF 실제 대화문 + 존댓말 해석 · 화자 이름 배지(Minji·David·Grace))가 붙었습니다. 새 표현 뜻(`ko`)은 사전식 간결형. 총 72세트·390회차·3,899표현 · 홈 6주제·`?set=daily` 는 그대로. 교재 23종 유지.
- 2026-12-27(어학시험 3권 10유닛 완본): OPIc·토익스피킹·IELTS 카드 3장을 4쪽 시범본 미리보기에서 **10유닛 완본(22쪽)** 미리보기로 교체했습니다 — `exam-opic-1..3.webp`·`exam-toeic-1..3.webp`·`exam-ielts-1..3.webp` = 표지(1쪽) / Unit 1 실전 테스트(2쪽) / Unit 1 모범 답변(3쪽), `data-pages="표지|첫 단원|모범 답변"`. 미니노트에는 예습형 3세트 `bk-exam-opic`·`bk-exam-toeic`·`bk-exam-ielts`(+30회차 +150표현 → 85세트·455회차·4,503표현)가 추가되고 모범 답변 AI 음성 30개 · 성인 6줄 대화 AI 음성 120개 · 속도 3단계(0.65x·0.8x 기본·1.0x) · 자연스러운 영어 보이스 선택이 들어갔습니다. 교재 23종 유지.
- 2026-12-27(AI 음성 MP3 1.0x 기본 · TTS 속도 분리): AI 음성 MP3(어학시험 모범 답변 30개 · 성인 6줄 대화 120개)는 TTS 속도와 따로 **기본 1.0x** 로 재생됩니다 — 🎧 버튼 옆 `속도 1.0x` 토글로 1.0x ↔ 0.85x(`prefs.mp3Rate` · `preservesPitch`). 위 3단계(0.65x·0.8x 기본·1.0x)는 `🔊 원어민 듣기`(TTS) 전용. 재생 전 `load()` · `preload="metadata"` · 재생 중 `🎧 AI 음성 재생 중 (1.0x)` 토스트 · 폴백 시 `MP3를 못 불러와 기본 음성으로 재생해요 (사유)` 토스트(`data-source="mp3"`/`"tts"`)로 항상 표시. `audioBase()` 는 어느 /study 경로에서도 `https://www.moretalk.co.kr/study/audio/` 로 풀립니다.
- 2026-12-28(프리토크 20주제): `freetalk-20` 카드(**성인 생활영어 · 프리토크** / `Free Talk · 20 Topics`)를 목적별 카드의 `성인 생활영어 Lv.3` 바로 뒤에 추가했습니다 — `freetalk-20-1..3.webp` = 표지(1쪽) / Topic 01 학생 화면 `Morning Person vs. Night Owl`(2쪽) / `Practice & Upgrade`(3쪽), `data-pages="표지|첫 주제|실전 연습"`, `data-srcs` 3장, `TB_TARGET["freetalk-20"]` 추가. 이미지는 `work/freetalk-deploy/make_freetalk_previews.py` 가 `downloads/MoreTalk_FreeTalk_20Topics.pdf` 1~3쪽을 1920×1080 렌더로 뽑아 1280×720·560×315 webp 로 저장합니다. 교재 카드 23 → 24종(목적별 10 + 레벨 14).
- 2026-12-28(스토리북·코믹북 14권 첫 단원 전체): 대표 14권(스토리북 7 + 코믹북 7)을 '표지 + 첫 단원 전체'로 늘렸습니다 — 스토리북 5장(`{slug}-1..5.webp` = 표지 · BEFORE YOU READ · PART 1 READ 1 · PART 1 READ 2 · PART 1 CHECK IN), 코믹북 6장(`{slug}-1..6.webp` = 표지 · SCENE 1~4 · CHECK IN Part 1). 라벨은 `LEVEL_BOOKS[kind].pages`, 이미지는 LMS 최신 PDF(`moretalk-lms/public/books` 12-24·12-25판)에서 `work/unit1_preview/make_unit1_previews.py` 로 1280×720 q82 · `-sm` 560×315 webp 생성. 페이저에 현재 위치 배지 `{i} / {N}`(`#tbCounter`) 추가, `data-pages` 라벨 상한 3→8, 모바일(≤680px)은 라벨 대신 숫자 도트(36px)로 한 줄 표시. 기존 `-3`(마지막 쪽)은 첫 단원 3쪽으로 교체. 10권(every·business·freetalk·exam)은 Unit 1·Topic 01이 이미 전체라 변경 없음.
- 수강료 상단(`#pricing .section-head`): 1줄 안내 + 3열 표(`.tuition-table` — 수업 횟수 | 4주 총 횟수 | 변경·보강) + 1줄 안내(`.tuition-note`). 값: 주1회→4회→1회, 주2회→8회→2회, 주3회→12회→3회, 주5회→20회→4회. (dajeong-web `src/styles-overrides.css` 도 같은 표 스타일)

### 미니노트 하단 링크

- 2027-01-01: 미니노트 하단 푸터(`.home-foot`)에 **`수업 취소·사전 결석 신청 →`**(`https://lms.moretalk.co.kr/cancel`) 작은 링크를 추가했습니다. 개인정보·토큰 없이 LMS 학부모 직접 사전 취소 페이지로 이동합니다.
- 2027-01-01(위치 조정): 방문자용 **홈 전체 목록(`#scrHome`)** 에서는 취소 링크를 제거하고 `모어톡 미니노트 · 수강생 무료 학습 프로그램` 문구만 남겼습니다. 대신 알림톡으로 여는 **개별 학습 카드 화면(`?set=...` · `?set=daily` · `?set=art-...` → `#scrLearn`)** 맨 아래에 같은 푸터로 취소 링크를 추가했습니다. **영문 기사 모음(`?articles=`)** · **교재 2권 묶음(`?books=`)** 은 그대로 유지합니다.

### 법적 고지 페이지

- `/privacy/`(개인정보처리방침)와 `/terms/`(이용약관)는 `dajeongedu.kr/GDx55` 문안을 바탕으로 모어톡 사업자 정보(상호 More talk 모어톡 · 대표 김세진 · 사업자등록번호 678-06-03684 · 충청남도 천안시 서북구 성정공원2길 14, 401 디043호 · 010-6553-5090 · 카카오톡 채널)와 4주 횟수제 규정(주 1회 1회 · 주 2회 2회 · 주 3회 3회 · 주 5회 4회)에 맞춰 정리했습니다. 통신판매업 신고는 2027-01-02 예정으로 표기했고 신고번호는 넣지 않았습니다.
- 메인 페이지 푸터에 `개인정보처리방침 · 이용약관` 링크가 있습니다.

## 배포

Vercel에서 정적 사이트로 호스팅됩니다 (`vercel.json`의 `cleanUrls: true` 적용, `/study/sets/*` 에 CORS `Access-Control-Allow-Origin: *`).

## 로컬에서 실행

```bash
python3 -m http.server 8000
# http://localhost:8000/          → 홈페이지
# http://localhost:8000/study/    → 모어톡 미니노트
# http://localhost:8000/study/?set=rd-33&unit=3   → 교재 단어 세트 한 권
```
