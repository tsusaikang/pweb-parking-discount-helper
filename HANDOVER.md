# pweb 주차할인 계산기 지금 상태
<!-- docs-as-wiki 상태 문서: 날짜나 세션 이름의 절을 만들지 않는다. 아래 칸을 고쳐 쓴다. 경과는 커밋 메시지로 -->

> 내용 기준일 **2027-01-01** (KST).
> 규칙은 `CLAUDE.md`, 사양·절차는 `docs/`, 결정 경위는 `HISTORY.md`, 경과는 커밋 메시지.

## 지금 상태
- 도구(app.js)의 마지막 변경은 제휴주말권 차량에 다른 할인권을 추천하지 않게 한 것(모두의주차장 답변 반영). 현재 버전은 `version.json`.
- 배포: `master` = GitHub Pages(`https://tsusaikang.github.io/pweb-parking-discount-helper`).
- 문서 관리는 docs-as-wiki(옛 이름 project-knowledge) 규칙 v2.1. 사양·절차는 `docs/` 위키에 주제별로 있다. 맥에는 커밋 훅이 들어가 있다.
- push: 소스트리·맥의 Claude Code 는 SSH 로 바로, Cowork 세션은 cowork-git-push 스킬(맥에서 커밋 → 번들 → 클라우드에서 push). → `docs/release.md`

## 열린 항목
- 평일인 공휴일에 무료2시간권이 (평일)·(주말) 중 무엇으로 나오는지 미확인.
- 무료2시간(주말)의 `dup_limit` 은 2(평일은 1)다. 주말에 2장까지 넣을 수 있다는 뜻인지 미확인. 계산기는 1장으로 본다.
- 제휴주말권 차량의 실제 휴대폰 할인등록 화면 미확인(시험 화면과 조회 응답만 확인).
- 다른 건물의 할인권 종류·가격이 `TICKETS` 와 달라도 감지하지 못한다. 사이트 응답 `listDiscountType`(PC 화면에선 할인
  버튼의 `price`·`time` 속성)과 대조하면 막을 수 있다.
- 모바일 북마클릿을 페이지를 연 지 한참 뒤에 누르면 경과가 짧게 나올 가능성 — 모바일 화면에서 확인 필요.
- 설치 페이지·README 문구만 고친 커밋의 버전 처리 — 규칙은 미정. 지금까지는 올리지 않았다(v1.4.3·v1.4.5 때의 설치 페이지 수정).
- 설치 페이지 §6 "아직 부족할 때" 예시가 실제 패널과 다르다. 30분권이 "✓ 적용됨"인데 위에는 "적용된 할인: 없음 · 커버 30분"으로
  나온다. 실제 패널은 적용된 할인을 「현재 적용된 할인」에 따로 보여 준다. 설치 페이지라 사용자 승인 뒤 고친다.
- `소개글.txt` 는 v1.1.0 이후 바뀐 것(모바일의 읽기 전용 조회, 자동 실행 방식)이 빠져 있다. 게시할 때 고친다.
- `_headers` 삭제 여부(Cloudflare 용 잔재, 두어도 해 없음).
- 네이버 서치어드바이저 등록을 할지(루트 저장소 `tsusaikang.github.io` 가 필요).
- 설치 페이지 휴대폰 가독성(글자 크기·가로 넘침) 미점검.
- `master` 말고 남은 브랜치: 모두 `master` 에 들어 있고 더는 쓰지 않음. 그대로 둘지(삭제는
  요청 시에만 — 클라우드 프록시로는 브랜치 삭제가 안 되니 소스트리나 GitHub 화면에서).

## 다음 시작점
`python3 tools/pk_docs.py`, `python3 tools/docs-check.py check`, `python3 tools/pk_wiki.py check` 를 돌린 뒤, 위 열린 항목 중 답이 온 것부터.

## 계속 유효한 결정
- 새로운 외부 할인은 이용 조건을 확인한 뒤 계산에 반영한다. → `docs/external-discounts.md`
- 기록 페이지(/records/)는 두지 않는다 — 공개 저장소라 잠글 수 없고 내용이 공개 문서에 있음. → `docs/file-map.md`
- 버전은 도구(app.js)를 바꿀 때만 올린다. → `docs/release.md`

## 찾아볼 곳
- 결정 경위·실측 사례·폐기 방식: `HISTORY.md`(최근 결정이 맨 위).
- 사양·절차: `python3 tools/pk_wiki.py find <낱말>`, 분류는 `docs/categories.md`.
- `docs/` 밖 파일의 역할·연결: `docs/file-map.md`, `python3 tools/docs-check.py topics|links|backrefs`.
- Cowork 세션에서 push 하는 법(cowork-git-push, 리모트 이름 `github`, lock 파일): `docs/release.md`.
