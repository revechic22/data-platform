# 이어서 하기 (2026-12-18 세션 정리)

부업 레이더(돈 흐름 레이더 + 1인 창업 인사이트 + 이번 주 한 장) 작업 상태. 다음 세션은 이 파일부터 읽는다.
브랜치: `claude/clever-pasteur-mmjyub`. 신님께는 한국어, 쉬운 말로.

## 지금 구조
- Drive 폴더 하나: "부업 레이더" (`weekly/drive.json`의 `folder_id`). 하위 폴더 3개는 없앴다(휴지통).
- 매주 새 문서 3개: 이번 주 한 장 · 돈 흐름 레이더 N주차 · 1인 창업 인사이트 N주차 (링크는 `weekly-links.md`)
- 누적 문서 1개: `weekly/notes.md` → "누적 노트 · 후보와 생각" (1부 후보 장부, 2부 사고 노트).
  두 레이더는 notes.md의 자기 부분만 고치고 올리지 않는다. 토요일 저녁 한 장(`DIGEST.md`)이 새로 올리고 `notes_id`를 바꾼다.
- 일정(예약 작업): 토 14:47 인사이트 → 토 16:13 돈 흐름 → 토 18:43 한 장(알림). 매일 21:41 돈 흐름 수집.
- 규칙: `STYLE.md`(쓰는 법·모양), `money-radar/RUN.md`, `insight-radar/RUN.md`, `DIGEST.md`.

## 이번 세션에 한 것
1. 모양: `tools/render_doc.py`가 Markdown → 색 입힌 HTML(제목 띠, 결론 상자, 상태 칩, 카드 상자, 막대 그림표, 점수 표, 영상 썸네일). Drive create_file에 text/html로 올린다. 실패하면 Markdown 그대로.
   - 스타일은 class로 묶어 작게 만든다(파일 참조가 안 될 때 textContent로 직접 넣을 수 있게).
2. 시점: 모든 카드에 `시점:` 줄(글을 쓴 날 / 영상 올린 날 + 영상 속 일이 일어난 때). 보고서마다 `## 기준` 칸.
   - `money-radar/when.py` — 근거 링크의 작성일. 네이버 카페는 신님 로그인 쿠키(환경의 network secret, apis.naver.com, Cookie 헤더)로 조회. 회원 전용 글은 "작성일 모름(회원 전용)".
   - 규칙: 1년 넘은 근거는 "오래됨". 날짜 모르는/오래된 근거만으로는 [볼 만함] 금지.
3. 카페 그물: 관련도 순이 2021~22년 글을 끌어와서, 카페는 최신 순만 받게 고침(`radar.py`).
4. `money-radar/demand.py` — 네이버 검색광고 키워드 도구로 최근 30일 월 검색 수. 카드에 `지금 검색:` 줄.

## 1주차에서 알게 된 것
- ③ 셀러 순이익: 근거 글이 2021·2022년, 검색 "스마트스토어 정산" 월 10회 → 내릴 후보.
- ① 공부방 출결: 근거 카페 글은 회원 전용이라 날짜 모름. 대신 "출결버스" 월 9,480회 검색 → 유료 수요는 지금 있음.
- ⑤ 구독 해지: "넷플릭스 해지" 월 2,880회. ④ 근무표 월 430회. ② 고객관리차트 월 90회.
- Drive의 1주차 문서는 아직 이 결과(회원 전용·2021~22년·검색 수)를 반영하기 전 버전. 12/19(토) 자동 실행이 새 규칙으로 다시 만든다.

## 2차: 일하는 방식 다시 보기 (신님이 보낸 영상 vXrTBF366WA, 애디 오스마니 글 요약)
진단: 지금 체계는 "AI가 보고서를 쓰고, 시험은 신님이 30분씩"이었다 — 모터만 바꾸고 기계 배치는 그대로.
적용한 것:
- `money-radar/sells.py` — 1주 테스트(이미 팔리나?)를 주간 실행이 직접 한다. ① 공부방 출결: 크몽 24·예스폼 10 판매 중.
- `tools/check_report.py` — 올리기 전 기준 점검(시점·지금 검색·1주 테스트 줄, 날짜 없는 [볼 만함] 금지, 굵게·이모지).
- `IMPOSSIBLE.md` — 막힌 것 목록. 새 모델·도구가 나오면 다시 시켜 본다.
- 후보에 `남길 기준` / `접을 날짜`. 한 장의 다음 행동은 '결정'만(조사는 AI가 이미 함).
결정 대기(큰 것): 매주 1위 후보로 무료 작은 도구·양식을 AI가 만들어 신님 사이트(dadweekend.kr 등)에 올리고,
방문·다운로드로 남길지 접을지 정하는 "실험 공장"으로 바꿀지. 공개 게시라 신님 허락 필요.

## 3차: 실험 공장으로 전환 (신님 결정, 12/18)
- 규칙: `FACTORY.md`. 장부: `lab/experiments.md`. 사이트: Vercel 프로젝트 `tool-lab` → https://tool-lab-six.vercel.app (공개, 보호 끔)
- 첫 실험: 공부방 출결·수납 체크 https://tool-lab-six.vercel.app/chulgyeol/ (남길 기준: 30일 안에 사용 30회, 접을 날짜 2027-01-17)
- 계측: `/api/hit?e=..&a=view|use|download`, 읽기 `/api/stats`. 저장소(Upstash KV) 연결 완료(12/18, 키는 lab:* — school-notice 데이터와 분리). "selftest"는 점검용 숫자.
  (기존 KV store_hm9SdU2n6hcIvSX4를 school-notice와 함께 씀)
- 아직 안 한 것: 사람들이 찾아올 길(dadweekend.kr 글 또는 검색 유입). 도구만 있으면 아무도 안 온다 — 다음 단계 1순위.
- 매주 돈 흐름 실행(RUN.md 4b)이 숫자 읽기 → 접기/남기기 → 새 실험 1개까지 한다. 한 장에는 '실험 현황'이 핵심.

## 결정 대기 / 다음 할 일
- [x] "이미 팔리는 것" 확인 → sells.py로 매주 실행이 직접 함 (그물이 아니라 후보별 검증 단계로).
- 지식iN: 안 넣기로 함(22문구 2,113건 중 주제 맞는 글 4%, 대부분 개인 소비 고민, API에 날짜 없음). 구독·결제 주제만 예외로 볼 수 있음.
- 커뮤니티(뽐뿌·더쿠·클리앙 등) 우회 수집: 하지 않음(약관·원칙·예약 작업 규칙).
- 12/19 자동 실행 결과 확인: 시점/지금 검색 줄이 들어갔는지, ① 상태가 바뀌었는지, 누적 노트가 올라갔는지.
- 네이버 쿠키는 로그아웃하면 만료 → when.py가 다시 "로그인하지 않았습니다"면 신님께 재입력 요청.
- 환경에 cafe.naver.com, apis.naver.com 허용을 추가했다(카페 날짜 조회용).

## 현재 Drive 문서 (12/18)
- 이번 주 한 장: https://docs.google.com/document/d/1txIjyxNz0gPlnkEvm_RxId_Q9WQpxz5FNQ2x-yAv7H4
- 돈 흐름 레이더 1주차: https://docs.google.com/document/d/1lIEb75nyDPJs3HU9PV2W_7UtIBsBMxRCcRHpyxHnxho
- 1인 창업 인사이트 1주차: https://docs.google.com/document/d/10S09dpM9q6hLICjc8r2N8syH1wBp9Z6o33BDZTyabrc
- 누적 노트: https://docs.google.com/document/d/1MCvANGmqAnKURIfb6q-o12p2nD1a0B9tiu4o8QFDE5E
