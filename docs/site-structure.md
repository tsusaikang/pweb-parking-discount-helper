---
role: 사양
categories: [사이트]
aliases: [사이트 구조, 모바일 할인등록 화면 지원, 조사 방법 메모]
depends_on:
  - ../app.js | 여기 적힌 화면 구조를 읽는 코드
---

# pweb 할인등록 화면 구조

pweb.kr 은 우리가 고칠 수 없는 사이트다. 도구가 읽는 화면·데이터와, 조사할 때 걸리는 함정을 적는다. 구조가 어긋났을 때의
처리는 [호환성 가드](compat-guard.md).

## PC(데스크톱) 화면 (2026-07-16 조사)

할인등록 화면: `/discount/registration` (모바일 화면은 경로·구조가 다르다 — 아래 "모바일 화면")

**API** (페이지가 내부적으로 호출. PC 모드에서는 직접 부르지 않는다 — 유일한 예외는 모바일 모드의 읽기 전용 조회)

- `POST /discount/registration/listForDiscount` — 차량 목록 조회 (`fncDoListMst()`)
- `POST /discount/registration/getForDiscount` — 선택 차량 상세 (`fncDetailInfo(iID, iCardType)`)

**PC 모드에서 도구가 읽는 전역 (PC 는 이게 전부다)**

| 소스 | 내용 |
|---|---|
| `window.dataSetMst` | 조회된 차량 목록. `id`·`carNo`·`incar_min`(**목록을 조회한 순간**의 경과분)·`dscnt_cnt`. 조회마다 새 배열로 바뀐다 |
| `#peId` (input) | 현재 선택된 차량 id → `dataSetMst` 에서 찾아 쓴다 |
| `window.dataSetDtl` | 선택 차량에 **이미 적용된 할인** 목록. `discount_name`·`dc_time`(차감분)·`discountTypeId`. 할인이 없으면 `[]`, 상세를 불러오는 중·실패면 `null` → `null` 이면 계산하지 않고 대기 |
| `#differentTime` (span) | 주차시간 사람이 읽는 형식("6시간 20분"). `dataSetMst` 없을 때 폴백 |

## 모바일 화면

모바일은 PC 와 **완전히 다른 페이지**다 (jQuery Mobile):
`/discount/doViewRegistrationDscnt/{peId}/{토큰}/{YYYYMMDD}/{iCardType}`

- 페이지에 있는 것: `#carNo`·`#differentTime`("8시간 25분" 형식, input value)·
  `#peId` hidden·할인 적용 버튼 `fncGoDscnt(1~5)` (숫자 = discountTypeId).
- **적용된 할인 내역이 페이지에 없다.** 그래서 조회 API 를 읽기 전용으로 쓴다
  (사용자 승인, 5초 스로틀): `POST /discount/registration/getForDiscount`,
  파라미터 `id`(URL 3번째)·`startDate`(URL 5번째, 8자리 그대로 OK)·
  `iCardType`(URL 6번째)·`member_id`(사이드 메뉴의 "이름(ID)" 패턴에서
  `/\(([A-Za-z0-9]{2,12})\)/` 로 추출 — innerText 아닌 **textContent** 로,
  패널이 접혀 있어도 읽힘). 적용 내역은 응답의 **`parkVisitCar`** 필드
  (데스크톱도 `dataSetDtl = eval(data.parkVisitCar)` 로 같은 필드를 쓴다.
  필드 구성은 dataSetDtl 과 동일: discountTypeId·dc_time·discount_name).
- 할인이 없는 차는 빈 배열 `[]` 로 온다(2026-12-23 실측).
- 이 조회는 `startDate` 가 입차일보다 늦으면 500 오류다(2026-12-27 확인).

## 함정

- **이 관리자 화면은 요금(원)을 계산하지 않는다.** `finalFee` 는 항상 `""`,
  `parkEntry.dFee` 는 항상 `0`이다 — 20시간 주차한 무할인 차량도 그렇다.
  요금은 출차 시점에 계산되는 듯하다. **`finalFee`/`dFee` 에 기대지 마라.**
  그래서 이 도구는 전부 **시간**으로 계산한다.
- **`grace_time` 은 쓰지 마라.** 값이 -1, 181, 888, 1290, 112336 으로 들쭉날쭉하고
  `incar_min` 과 상관관계가 없다. 의미를 특정하지 못했다. 무시하기로 했다.
- **할인내역 표는 `<table>` 이 아니다.** dhtmlx 그리드(`XgridDtl`)라 DOM 에서
  `<table>` 로 긁으면 헤더만 나온다. 적용된 할인은 `window.dataSetDtl` 에서 읽어야 한다.
- **Claude 의 브라우저 자동화(`javascript_tool`)로 사이트를 조사할 때, API 응답 원문을 그대로 반환하면 도구 쪽 필터에 차단된다**
  ("Cookie/query string data"). 입차이미지 URL 의 쿼리스트링 때문으로 보인다.
  구조·키만 뽑거나 숫자를 마스킹해서 반환하면 통과한다.

## 조사 방법

차량번호는 **2자리 이상**이면 검색된다. 입차 중인 차를 모를 땐 흔한 조합("23" 등)을
넣으면 수십 대가 잡힌다. 목록에는 화면의 입차일(기본값은 어제) 이후 입차한 차만 나오므로, 더 전에 들어온 차는
날짜를 앞당겨 조회한다. 그중 `dscnt_cnt > 0` 인 차를 선택하면 `dataSetDtl` 에
적용된 할인이 들어와, **주차권을 적용해 보지 않고도** 표시 방식을 확인할 수 있다.
