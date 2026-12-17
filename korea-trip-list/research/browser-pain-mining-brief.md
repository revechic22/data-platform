# 지시서: 방한 외국인 "막힘 지점" 수집 (브라우저용)

## 0. 배경과 목적 (먼저 읽어 주세요)
- 나는 방한 외국인을 위한 작은 유료 디지털 상품(PDF/키트 등)을 만들려고 한다. 판매처는 Etsy.
- 문제: "한국 여행 앱 가이드", "K-pop 공연 예매 가이드" 같은 정보는 2026년 무료 블로그와 Etsy 상품이 이미 많다.
- 그래서 **추측으로 주제를 고르지 않고, 실제 사람들이 반복해서 막히는데 해결책이 부족한 지점**을 데이터로 찾으려 한다.
- 이번 작업의 결과물은 **막힘 사례 목록(CSV)** 과 **주제별 요약표** 두 가지다.

## 1. 지켜야 할 규칙
- **읽기만 한다.** 글/댓글 작성, 투표, 메시지, 팔로우, 구매, 장바구니 담기 금지.
- 캡차나 로그인 요구, 차단 화면이 나오면 **우회하지 말고 그 출처는 건너뛰고** 결과에 "막힘"이라고 적는다.
- **개인정보 수집 금지:** 작성자 아이디·이름은 적지 않는다. 글 URL, 날짜, 짧은 인용(영어 원문 20단어 이내)만 기록한다.
- 페이지를 빠르게 연속으로 열지 말고, 사람이 읽는 속도로 진행한다.
- 2025-01-01 이후 글만 수집한다(정보가 빨리 바뀌는 분야라서).
- 시간 예산: 전체 약 1.5~2시간. 중간에 끊겨도 그때까지의 CSV를 넘겨주면 된다.

## 2. 무엇을 "막힘 사례"로 칠 것인가
다음 중 하나에 해당하는 **구체적인 순간**만 기록한다.
- 무언가를 하려다 **실패**했다 (카드 거절, 인증 실패, 예약 불가, 앱 가입 불가 등)
- **어떻게 하는지 몰라서** 질문했다 ("How do I…", "Is it possible to…", "Anyone managed to…")
- 했지만 **손해**를 봤다 (돈, 시간, 기회를 잃음)
- 해결은 했지만 **우회법이 번거로웠다**

기록하지 않는 것: 일반적인 일정 추천 요청, 맛집 추천, 감상문, 단순 칭찬.

## 3. 출처별 작업

### A. Reddit (목표 60~100건, 가장 중요)
서브레딧: r/koreatravel, r/seoul, r/korea, r/Living_in_Korea, r/kpop, r/kpophelp, r/solotravel(한국 관련만)

각 서브레딧에서 아래 검색어로 검색하고, 정렬은 "New"와 "Top(지난 1년)" 두 번 본다.
- `rejected`, `declined`, `didn't work`, `can't verify`, `verification`, `passport`
- `foreign card`, `Kakao`, `Naver`, `Coupang`, `Baemin`, `T-money`, `KTX`, `Korail`
- `booking`, `reservation`, `ticket`, `Interpark`, `NOL`, `Melon ticket`, `Weverse`
- `phone number`, `Korean number`, `identity`, `ARC`, `refund`, `tax refund`
- `scam`, `overcharged`, `stuck`, `help`, `frustrated`

글 본문과 **댓글까지** 본다. 댓글에 "나도 같은 문제"나 해결법이 있으면 함께 기록한다.

### B. Etsy 경쟁 상품 (목표 상품 10~15개)
검색어: `korea travel guide`, `seoul guide`, `korea apps guide`, `kpop concert korea`, `korea survival guide`

검색 결과 상위 상품마다 다음을 기록한다(별도 표, 5장 참고).
- 상품명, 가격, 리뷰 수, 가장 최근 리뷰 날짜
- "Bestseller" 표시, "N people bought this in the last 24 hours" 같은 문구 여부
- 가게의 총 판매 수(가게 페이지에 "N Sales"로 표시)
- **별 1~3개 리뷰**와 "missing", "outdated", "wish", "didn't include" 같은 말이 들어간 리뷰의 요지

### C. YouTube 댓글 (목표 영상 5~8개, 사례 20~40건)
검색어: `korea travel mistakes 2026`, `korea apps for tourists`, `things I wish I knew before korea`, `korea travel tips 2026`
조회수 높은 영상 위주로, 댓글에서 질문과 실패담만 기록한다.

### D. (시간이 남으면) Tripadvisor 한국 포럼
Tripadvisor의 South Korea / Seoul 포럼에서 최근 질문을 같은 기준으로 기록한다.

## 4. 1단계 결과물: 막힘 사례 CSV
열(헤더 그대로 사용):

```
id,source,url,post_date,category,situation,quote,who,outcome,severity,paid_hint
```

| 열 | 적는 법 |
|---|---|
| id | 1부터 순번 |
| source | reddit / etsy_review / youtube / tripadvisor |
| url | 글이나 댓글의 URL |
| post_date | YYYY-MM-DD (모르면 YYYY-MM) |
| category | 아래 목록 중 하나 |
| situation | 무슨 상황에서 무엇이 막혔는지 한 줄, 한국어로 구체적으로 (예: "KTX 앱 결제 시 해외 비자카드 3D 인증 실패") |
| quote | 영어 원문 짧은 인용, 20단어 이내 |
| who | tourist / resident / kpop_fan / business / family / student / unknown |
| outcome | solved / workaround / unsolved / unknown |
| severity | 3=완전히 막힘 또는 돈 손해, 2=번거로운 우회, 1=불편·질문 |
| paid_hint | 대행 서비스를 썼다, 돈 내고 해결했다, 돈 낼 의향을 말했다 등이 있으면 짧게 적고, 없으면 비움 |

category 목록:
`payment_card`, `app_signup_verification`, `phone_number_sim`, `transport_booking`, `taxi`, `ticketing_concert`, `ticketing_other`, `restaurant_booking`, `delivery_food`, `shopping_online`, `tax_refund`, `accommodation`, `medical_beauty`, `map_navigation`, `banking_money`, `language`, `scam_overcharge`, `airport_immigration`, `other`

## 5. 1단계 결과물 2: Etsy 경쟁 표

```
title,url,price_usd,reviews,latest_review_date,bestseller,bought_24h,shop_sales,complaints
```

`complaints`에는 낮은 별점 리뷰와 "빠졌다/낡았다" 리뷰의 요지를 한국어로 적는다.

## 6. 2단계: 해결책이 얼마나 있는지 확인
1단계가 끝나면 `category + situation`이 비슷한 것끼리 묶는다. 건수가 많은 **상위 10개 묶음**마다 다음을 확인한다.
- 구글에서 영어로 그 문제를 검색했을 때, 첫 페이지에 **정확한 해결법**을 주는 무료 글이 몇 개인가
- 그 글들이 2026년 기준으로 최신인가
- Etsy에 그 문제를 직접 다루는 유료 상품이 있는가

점수는 이렇게 매긴다.
- `free_coverage`: 0=없음, 1=대충 언급만, 2=제대로 된 글 1~2개, 3=좋은 글 3개 이상
- `paid_coverage`: 0=없음, 1=관련 상품 있음, 2=그 문제 전용 상품 있음

## 7. 최종 요약표 (마지막에 작성)

```
cluster,count,avg_severity,unsolved_ratio,paid_hint_count,free_coverage,paid_coverage,note
```

그리고 아래 세 가지를 짧게 적는다.
1. **건수가 많고, 심각도가 높고, 해결책이 부족한 상위 5개 묶음**과 그 이유
2. 예상과 달랐던 점
3. 접근이 막혀서 못 본 출처

## 8. 넘겨줄 것
- 막힘 사례 CSV 전체
- Etsy 경쟁 표
- 최종 요약표와 3줄 요약

CSV는 코드 블록에 그대로 붙여 주면 된다. 나중에 다른 Claude가 이 데이터를 분석해서 상품 주제를 고를 것이다.
