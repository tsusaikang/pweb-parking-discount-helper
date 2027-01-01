---
role: 사양
categories: [문서 관리]
aliases: [문서 지도, 등록부]
---

# 파일 지도 — 역할·분류·연결

`tools/docs-check.py` 가 이 표를 읽는다. **`docs/` 밖의 모든 추적 파일은 이 표에 한 줄씩 있어야 한다**(없으면 `check` 실패 —
새 파일을 만들면 여기에 먼저 등록). `docs/` 안의 문서는 각 문서 머리말이 역할·분류·의존을 가지므로 적지 않는다.
연결은 **정방향만** 적고 역참조는 도구가 계산한다(`backrefs`). 연결 형식은 `종류: 대상(감시 키워드, 쉼표 구분) — 이유` 를 `;` 로
나열 — **이 파일이 대상을 쓴다**는 방향이다. 종류는 **의존**(대상의 값·동작이 바뀌면 이 파일도 같이 고쳐야 함) /
**참고**(읽으면 도움, 자동으로 어긋나지는 않음) / **상충**(아직 해소하지 못한 불일치 — 해소 전까지 남겨 둔다). 감시 키워드는
대상 파일의 바뀐 줄에 그 단어가 있을 때만 영향 후보로 본다.

분류(복수 허용, `topics <분류>` 로 조회):

- **규칙** — 어떻게 일하는가(지침·절대 규칙·소통 원칙)
- **상태** — 지금 어디까지 왔고 다음은 무엇인가, 미완료·입력 대기
- **이력** — 과거 결정·실측·폐기된 방식의 당시 원문(현재 값으로 덮지 않는다)
- **공개안내** — 사용자에게 공개된 설명(설치 페이지·README·소개 글)
- **코드** — 실행되는 산출물(내용은 git 이력이 맡는다)
- **배포자산** — 배포·검색엔진·소유권용 파일(수정에 주의, 일부는 삭제 금지)
- **도구** — 점검 스크립트

| 파일 | 역할 | 분류 | 범위·갱신 | 연결 |
|---|---|---|---|---|
| `CLAUDE.md` | 작업 규칙 | 규칙 | 모든 작업에 적용되는 규칙과 문서 위치. 제자리 갱신, 사양·경위는 적지 않음 | 참고: HANDOVER.md — 지금 상태; 참고: docs/categories.md — 사양 문서의 분류 |
| `HANDOVER.md` | 현재 상태(인수인계) | 상태 | 칸(지금 상태·열린 항목·다음 시작점·계속 유효한 결정·찾아볼 곳)을 고쳐 쓴다. 크기 한도 없음 — 늘어나면 pk_docs.py 가 경고 | 참고: CLAUDE.md — 규칙 정본; 참고: HISTORY.md — 경위 |
| `HISTORY.md` | 결정 경위·실측 사례·폐기 방식 | 이력 | 당시 원문 보존, 새 결정은 최상단 "최근 결정"에 | 참고: docs/categories.md — 현행 사양 |
| `README.md` | 저장소 소개(GitHub 첫 화면) | 공개안내 | 무엇·왜·사용 방법·구성. 도구 동작이 바뀌면 현행화 | 참고: index.html — 설치 안내 상세; 의존: app.js(EXIT_BUFFER) — 추천 규칙 설명; 의존: docs/external-discounts.md — 주말권 기준 설명 |
| `소개글.txt` | "왜 만들었나" 소개 글(게시처 미확인) | 공개안내 | 초안. 도구 동작이 바뀌면 현행화 | 참고: index.html — 설치 페이지 링크 |
| `app.js` | 계산기 본체(유일한 로직 원본) | 코드 | 값·동작의 정본. 바꾸면 VERSION 과 공개 안내를 같이 | 참고: index.html — 푸터 HOME 링크 대상 |
| `pweb-parking-calc.user.js` | Tampermonkey 래퍼 | 코드 | 로직 없음. 파일을 고치면 `@version` 올림 | 의존: app.js — 매번 로드해 실행 |
| `index.html` | 설치·사용 안내 페이지(GitHub Pages 랜딩) + 버전 이력 | 공개안내 | 북마클릿 로더, 설치 방법 A/B, 화면 예시, §7 계산 규칙 요약, 버전 이력 | 의존: docs/calculation.md — §7 계산 규칙 요약; 의존: docs/external-discounts.md — §7 `#weekend`; 의존: docs/delivery.md — §3·§4 설치 안내; 의존: version.json(version) — h1 배지·화면 예시 버전을 fetch; 의존: app.js(VERSION, EXIT_BUFFER, BASE_FREE, TICKETS) — §6 화면 예시·§7 계산 규칙 요약; 의존: pweb-parking-calc.user.js — 설치 버튼이 이 파일을 가리킴 |
| `version.json` | 현재 버전 정본(배지·옛 북마클릿 업데이트 판정) | 배포자산 | 삭제·필드명 변경 금지 | 의존: app.js(VERSION) — 같은 semver |
| `sitemap.xml` | 검색엔진 사이트맵 | 배포자산 | lastmod 가 2026-07-21 그대로(갱신 규칙은 정한 적 없음) | 참고: index.html — 등록 URL |
| `robots.txt` | 검색엔진 허용 | 배포자산 | 불변 | — |
| `_headers` | Cloudflare Pages 용 CORS 설정(잔재) | 배포자산 | GitHub Pages 에선 미사용. 삭제 여부는 사용자 결정 | — |
| `.nojekyll` | GitHub Pages 의 Jekyll 처리 비활성 | 배포자산 | 불변 | — |
| `googleefc4499566ba1a64.html` | Google Search Console 소유권 확인 | 배포자산 | **삭제 금지** | — |
| `tools/test-calc.js` | 계산 자동 테스트 | 도구 | Node 내장 모듈만. 계산·가드 동작을 바꾸면 기대 결과를 같이 고침 | 의존: app.js(EXIT_BUFFER, BASE_FREE, TICKETS, trackList, badStruct) — 실행 결과를 검사 |
| `tools/docs-check.py` | 파일 지도·값 일치 점검 도구 | 도구 | 표준 라이브러리만. 이 표의 형식이 바뀌면 같이 고침 | 의존: docs/file-map.md(파일 지도) — 이 표를 읽음 |
| `tools/pk_docs.py` | docs-as-wiki 문서 점검 스크립트 | 도구 | 프로젝트에서 고치지 않음 — 스킬의 새 판으로 교체 | 의존: .pk-docs.json — 읽을 문서·상태 문서·기준 시점; 의존: tools/pk_lang.py — 출력 문구 |
| `tools/pk_lang.py` | pk_*.py 의 언어별 문구 | 도구 | 다른 pk 스크립트와 같은 판으로 함께 교체 | — |
| `tools/pk_wiki.py` | `docs/` 위키 조회·점검 스크립트 | 도구 | 프로젝트에서 고치지 않음 — 스킬의 새 판으로 교체 | 의존: .pk-docs.json — 위키 위치; 의존: tools/records-check.py — 변경 읽기 함수 |
| `tools/records-check.py` | pk_wiki.py 가 쓰는 함수(기록 페이지는 없음) | 도구 | 프로젝트에서 고치지 않음 — 스킬의 새 판으로 교체 | 의존: tools/pk_lang.py — 출력 문구 |
| `.pk-docs.json` | pk_docs.py 설정 | 도구 | 세션마다 읽는 문서·상태 문서·보관 위치·기준 시점. 읽을 문서가 바뀌면 고침 | 참고: HANDOVER.md — 상태 문서; 참고: HISTORY.md — 보관 위치 |

기록 페이지(records, `/records/`)는 이 프로젝트에 **두지 않는다**(2026-10-29 사용자 결정 — 공개 저장소라 잠글 수
없고 내용이 이미 공개 문서에 있음). 공개 웹 화면은 설치 페이지 `index.html` 하나이며, 그 행의 **의존** 연결(`docs/`·app.js·
version.json)이 문서→웹 영향 경로다 — 그 파일들이 바뀌면 `docs-check.py affected` 가 index.html 을 띄운다. 필요해지면 다시 묻는다.
