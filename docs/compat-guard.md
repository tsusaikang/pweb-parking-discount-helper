---
role: 사양
categories: [화면]
aliases: [호환성 가드, 사용 금지, 조회 실패 처리]
depends_on:
  - ../app.js | compat()·block()·M.badStruct 동작
  - site-structure.md | 검사하는 기대 구조
---

# 호환성 가드

화면 구조가 예상과 다르면 틀린 숫자를 보여 주지 않고 멈춘다(2026-07-16 사용자 요청). 기대 구조는
[할인등록 화면 구조](site-structure.md).

## 검사와 차단

건물마다 사이트 구조가 다를 수 있다. 매 폴링마다 `compat()` 로 기대 구조를
검사하고, **할인등록 화면인데** 하나라도 어긋나면 **폴링을 완전히 멈추고 ⛔사용금지 화면**만 남긴다(화면 위치별
구분은 아래 3단계)
(계산 UI 전부 제거, "강주상 (tsusai@msn.com) 에게 문의" + 기술 사유 표시).
**차단은 되돌아오지 않는다**: `block()` 이 `BLOCKED=true` 를 세우고 `render()`
맨 앞에서 이를 막는다 — 폴링만 끊으면 `visibilitychange` 같은 다른 경로로 `render()` 가 한 번 더 불릴 수
있기 때문(경위는 `HISTORY.md`).
BLOCKED 는 IIFE 지역 변수라 **패널을 닫았다 다시 열면 새 실행에서 초기화**된다(새로고침 불필요).
검사 항목(PC 모드 — 모바일 모드는 아래): `#peId` 존재, `fncDoListMst`·`fncDetailInfo` 함수 존재,
`dataSetMst` 배열 + `id`/`carNo`/`incar_min` 필드 + incar_min 숫자,
`dataSetDtl` 배열 + `discountTypeId`/`dc_time`/`discount_name` 필드 + dc_time 숫자.
데이터가 아직 없으면(조회 전) 정적 검사만 통과하면 대기 상태로 둔다.

compat 실패 시 **위치로 3단계** 구분한다 — hostname 이 `*.pweb.kr` 이 아니면 "전용 도구" 안내,
pweb.kr 인데 지원 경로(PC `/discount/registration`, 모바일 `/discount/doViewRegistrationDscnt/…`)가 아니면(로그인 페이지 등) "로그인 후
할인등록 화면에서 실행" 안내(파란 ℹ, 폴링 유지 → 구조가 나타나면 자동 복귀),
**할인등록 화면인데도 구조가 어긋날 때만** ⛔사용금지(폴링 중단). 도메인 하드코딩
금지 원칙은 건물 번호(서브도메인 앞부분) 이야기고, pweb.kr 플랫폼 suffix 검사는
도구 이름("pweb 전용")과 일치하므로 허용.

## 모바일 모드의 검사와 조회 실패

- compat 검사(모바일 모드): #differentTime + 파싱 가능, fncGoDscnt 존재,
  URL 차량id 숫자, parkVisitCar 필드 검증. 할인이 없는 차는 빈 배열로 오므로 **배열이
  아니면 "할인 없음"이 아니라 읽기 실패**로 보고 `M.badStruct` 에 넣는다.
- **조회 실패는 2종으로 나눈다** (`M` 은 app.js 모바일 모드의 조회 상태 객체): 응답 본문은 왔는데 기대 필드가
  없으면 `M.badStruct`++ =
  **구조 변경 → ⛔차단**(**연속 2회**여야 차단. 세션 만료·순간 서버 오류가 JSON 으로 한 번 온 것만으로
  굳지 않게. 5초 스로틀이라 ~10초), 네트워크·세션 등으로 아예 못 받은 건
  `M.err` = **일시적 → 차단하지 않고 재시도**(데이터 없으면 "연결이 불안정합니다" 대기 화면).
  `M.err` 횟수를 차단 사유로 쓰지 말 것(경위는 `HISTORY.md`). `document.hidden` 이면 조회 자체를 건너뛰고,
  `visibilitychange` 로 **포그라운드 복귀 시 `M.err`·스로틀을 초기화해 즉시 재조회**한다(리스너는 패널 닫을 때
  detachVis 로 해제).
