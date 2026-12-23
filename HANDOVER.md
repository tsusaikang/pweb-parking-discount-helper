# pweb 주차할인 계산기 지금 상태
<!-- project-knowledge 상태 문서: 날짜나 세션 이름의 절을 만들지 않는다. 아래 칸을 고쳐 쓴다. 경과는 커밋 메시지로 -->

> 내용 기준일 **2026-12-23** (KST).
> 규칙·사양·문서 지도는 `CLAUDE.md`, 결정 경위는 `HISTORY.md`, 경과는 커밋 메시지.

## 지금 상태
- v1.4.1(PC 경과시간·적용 내역 읽기 실패 수정, 계산 테스트 추가)은 `fix/v1.4.1` 브랜치에 있고 **아직 배포하지 않았다**.
  `master` 에 합쳐 push 하면 배포된다.
- 배포: `master` = GitHub Pages(`https://tsusaikang.github.io/pweb-parking-discount-helper`).
- 문서 관리는 project-knowledge 규칙 v2.1(CLAUDE.md 끝 규칙 블록·`tools/pk_docs.py`·이 칸 모양). 2026-12-01 `master` 에
  반영. 맥에는 커밋 훅이 들어가 있다.
- push: 소스트리·맥의 Claude Code 는 SSH 로 바로, Cowork 세션은 cowork-git-push 스킬(맥에서 커밋 → 번들 → 클라우드에서 push). → CLAUDE.md "공개 배포·버전 체계"

## 열린 항목
- 무료2시간(평일)권을 주말·공휴일에도 쓸 수 있는지 — 사용자 확인 필요. 못 쓰면 그날은 추천에서 빼야 한다.
- 다른 건물의 할인권 종류·가격이 `TICKETS` 와 달라도 감지하지 못한다. 사이트 응답 `listDiscountType`(PC 화면에선 할인
  버튼의 `price`·`time` 속성)과 대조하면 막을 수 있다.
- 모바일 북마클릿을 페이지를 연 지 한참 뒤에 누르면 경과가 짧게 나올 가능성 — 모바일 화면에서 확인 필요.
- 설치 페이지·README 문구만 고친 커밋의 버전 처리 — 미정(올린다면 v1.4.1 로 3곳).
- `_headers` 삭제 여부(Cloudflare 용 잔재, 두어도 해 없음).
- 네이버 서치어드바이저 등록을 할지(루트 저장소 `tsusaikang.github.io` 가 필요).
- 설치 페이지 휴대폰 가독성(글자 크기·가로 넘침) 미점검.
- `feature/userscript`·`docs-check-claude` 브랜치: 둘 다 `master` 에 들어 있고 더는 쓰지 않음. 그대로 둘지(삭제는
  요청 시에만 — 클라우드 프록시로는 브랜치 삭제가 안 되니 소스트리나 GitHub 화면에서).

## 다음 시작점
`python3 tools/pk_docs.py` 와 `python3 tools/docs-check.py check` 를 돌린 뒤, 위 열린 항목 중 답이 온 것부터.

## 계속 유효한 결정
- 기록 페이지(/records/)는 두지 않는다 — 공개 저장소라 잠글 수 없고 내용이 공개 문서에 있음. → CLAUDE.md "문서 지도"
- 버전은 도구(app.js)를 바꿀 때만 올린다. → CLAUDE.md "공개 배포·버전 체계"

## 찾아볼 곳
- 결정 경위·실측 사례·폐기 방식: `HISTORY.md`(최근 결정이 맨 위).
- 파일별 역할·연결·분류: CLAUDE.md "문서 지도", `python3 tools/docs-check.py topics|links|backrefs`.
- Cowork 세션에서 push 하는 법(cowork-git-push, 리모트 이름 `github`, lock 파일): CLAUDE.md "공개 배포·버전 체계".
