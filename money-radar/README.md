# 돈 흐름 레이더 (Money Radar)

매주 8개 공식·공개 경로에서 '불편'과 '지불 의사' 신호를 모아, 1인이 만들 수 있는 후보 상위 5개를 보고서로 만든다.

| # | 그물 | 경로 | 인증 |
|---|---|---|---|
| ① | 앱스토어 매출 31위~ 비게임 앱의 저평점 리뷰 (kr/us/jp/gb/de/tw) | itunes.apple.com RSS | 없음 |
| ② | Apify Store 유료 도구 이용자 증가 | api.apify.com/v2/store | 없음 |
| ③ | 카카오(다음) 블로그 | dapi.kakao.com | 환경 비밀값 |
| ④ | 유튜브 리뷰 영상 댓글 | YouTube Data API | 환경 비밀값 |
| ⑤ | 다음 카페 | dapi.kakao.com | 환경 비밀값 |
| ⑥ | 네이버 블로그·카페 | NAVER API HUB | `NAVER_APIHUB_CLIENT_ID/SECRET` |
| ⑦ | Hacker News | hn.algolia.com | 없음 |
| ⑧ | Stack Exchange (softwarerecs, webapps) | api.stackexchange.com | 없음 |

Bluesky 공개 검색은 403이라 제외했다. Reddit·Etsy·크몽·네이버 쇼핑·구글플레이는 막혀 있거나 공식 API가 없어서 쓰지 않는다(우회 수집 안 함).

- `python3 radar.py` — 수집 → `data/runs/<날짜>/candidates.json.gz`, `snapshot.json.gz`. `data/seen.txt`로 중복을 거르고, 광고·홍보 패턴(`config.json`의 `noise`)은 버림. 35일 지난 원자료는 삭제.
- 매일 수집(예약 작업 '돈 흐름 레이더 매일 수집', 21:41 KST) + 주간 보고(월 06:17 KST). 검색 API는 한 번에 최근 50~100건만 주기 때문에, 하루 한 번씩 떠야 한 주를 덮을 수 있음.
- `python3 check.py "<키워드>" --country kr` — 앱스토어 경쟁 앱·평가 수·가격 (유료 수요 빠른 확인)
- `python3 digest.py --week --top 600 --titles` — 한 주치를 '실제 사람의 고민' 점수로 추려 보기 (`--ids`로 원문, `--stats`로 집계)
- `RUN.md` — 매주 실행하는 세션용 채점·보고 지침
- `config.json` — 검색 문구, 그물별 상한, 앱스토어 순위 구간
- 보고서: `data/reports/`와 Google Drive 폴더 '돈 흐름 레이더'
