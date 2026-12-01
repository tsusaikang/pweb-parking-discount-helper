# pweb 주차할인 계산기 지금 상태
<!-- project-knowledge 상태 문서: 날짜나 세션 이름의 절을 만들지 않는다. 아래 칸을 고쳐 쓴다. 경과는 커밋 메시지로 -->

> 내용 기준일 **2026-12-01** · 마지막 갱신 **2026-12-01 22:50 KST(UTC+9)**.
> 규칙·사양·문서 지도는 `CLAUDE.md`, 결정 경위는 `HISTORY.md`, 경과는 커밋 메시지.

## 지금 상태
- 도구(app.js)는 출차 여유 15분·"⏰ 곧 만료" 반영판 이후 바뀐 것 없음. 현재 버전은 `version.json`.
- 배포: `master` = GitHub Pages(`https://tsusaikang.github.io/pweb-parking-discount-helper`).
- project-knowledge 도입(규칙 블록 v2.1·`tools/pk_docs.py`·이 칸 모양)은 작업 브랜치 `docs-check-claude` 에만
  있고 `master` 에는 아직 반영 전.

## 열린 항목
- `docs-check-claude` → `master` 반영: 사용자 "반영" 대기. 2026-12-01 맥 작업 폴더 확인 — `master` 가 GitHub 과 같고
  커밋 안 한 변경·올리지 않은 커밋·stash 없음. 반영 전에 그 뒤 맥에서 바뀐 것이 없는지만 다시 볼 것.
  반영 뒤 `python3 tools/pk_docs.py baseline`.
- 맥에서 커밋 훅 넣기: 반영 뒤 `python3 tools/pk_docs.py install`(훅은 기기마다 따로. 반영 전엔 맥 `master` 에
  스크립트가 없어 넣지 않는다).
- 규칙 문장 변경 승인 대기: HANDOVER 머리말의 "마지막 갱신 일시"(Git 이 아는 값)와 "30줄 안팎" 한도를 뺄지 —
  CLAUDE.md "문서·지식 관리 규칙".
- Cowork 세션 push 방식: CLAUDE.md 는 토큰 내장 HTTPS 리모트. cowork-git-push 스킬(번들 push)로 바꿀지 사용자 결정.
- 설치 페이지·README 문구만 고친 커밋의 버전 처리 — 미정(올린다면 v1.4.1 로 3곳).
- `_headers` 삭제 여부(Cloudflare 용 잔재, 두어도 해 없음).
- 네이버 서치어드바이저 등록을 할지(루트 저장소 `tsusaikang.github.io` 가 필요).
- 설치 페이지 휴대폰 가독성(글자 크기·가로 넘침) 미점검.
- `feature/userscript` 브랜치: 이미 `master` 에 병합돼 있고 이후 쓰지 않음. 그대로 둘지(삭제는 요청 시에만).

## 다음 시작점
`python3 tools/pk_docs.py` 와 `python3 tools/docs-check.py check` 를 돌린 뒤, 위 열린 항목 중 답이 온 것부터.

## 계속 유효한 결정
- 기록 페이지(/records/)는 두지 않는다 — 공개 저장소라 잠글 수 없고 내용이 공개 문서에 있음. → CLAUDE.md "문서 지도"
- 버전은 도구(app.js)를 바꿀 때만 올린다. → CLAUDE.md "공개 배포·버전 체계"

## 찾아볼 곳
- 결정 경위·실측 사례·폐기 방식: `HISTORY.md`(최근 결정이 맨 위).
- 파일별 역할·연결·분류: CLAUDE.md "문서 지도", `python3 tools/docs-check.py topics|links|backrefs`.
- 맥 Cowork 세션에서 push 하는 법(토큰 HTTPS 리모트·`index.lock`): CLAUDE.md "공개 배포·버전 체계".
