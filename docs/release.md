---
role: 절차
categories: [배포·설치]
aliases: [공개 배포, 버전 체계, push, 검색 등록]
depends_on:
  - ../app.js | VERSION·RELEASED
  - ../version.json | 현재 버전 정본
---

# 배포·버전·push

## 버전과 배포

index.html 을 `https://tsusaikang.github.io/pweb-parking-discount-helper` 에 올려 배포한다
(GitHub Pages 서브도메인 — 커스텀 도메인 대비 만료·탈취 위험이 없고 무료. version.json CORS 는
GitHub Pages 가 기본 허용). `_headers` 는 Cloudflare 용 잔재라 GitHub Pages 에선 쓰이지 않는다.

**버전 체계 (semver, 2026-07-22 확정)**: `app.js` `VERSION` 상수 = `version.json` = index.html 이력 최상단 =
같은 `v대.중.소`. 배포일은 `RELEASED` = 이력 최상단 날짜(`tools/test-calc.js` 가 대조). 설치 페이지 h1 배지는
`version.json` 을 fetch 해 표시한다. 규칙(도구 app.js 기준): 대=쓰는 방식 변화, 중=새 기능, 소=도구의 버그·문구·UI.
**배포 절차: app.js 를 바꾸면 `app.js VERSION`·`version.json`·index.html 이력 항목 3곳을 같은
semver 로 올리고, `RELEASED` 와 이력 날짜를 배포일로 맞춰 push.**(`check` 가 셋을 대조. 현재 버전은 `version.json` 에서 본다 — 다른 문서에 옮겨 적지 않는다.) app.js 는 version.json 을 fetch 하지 않는다 — 로더가 늘 최신 app.js 를 받으므로
구버전 배너 로직을 두지 않는다(옛 내장형 북마클릿만 version.json 을 읽는다 — 아래 "지우면 안 되는 파일"). 버전은 도구(app.js)의
변경에 붙는다: 운영 문서만 고친 커밋은 올리지 않고, **설치 페이지·README 문구만 고친 경우의 처리는 미정**
(HANDOVER.md 「열린 항목」). push 뒤 배포 확인은 GitHub Actions 의 `pages-build-deployment` 런이 그 커밋으로
생겼는지, 그리고 `https://tsusaikang.github.io/pweb-parking-discount-helper/version.json` 이 새 값을 주는지로
한다(CDN 캐시 최대 10분 — 아래).

- **GitHub Pages 가 push 를 받고도 빌드를 누락한 사례가 실제로 있었다**
  (머지 push 에 pages-build-deployment 런이 아예 안 생김). 배포가 이상하면
  Actions 에서 최신 런이 어느 커밋인지 확인하고, 아무 커밋이나 push 해서
  재트리거하면 된다. 반영 후에도 CDN 캐시 최대 10분.
- **file:// 로 index.html 을 브라우저 자동화로 못 연다.** 사용자가 직접 더블클릭하면 된다.

## Cowork 세션에서 push 하는 법 (2026-12-01 사용자 결정)

커밋은 맥 연결 폴더에서 하고, push 는
**cowork-git-push 스킬**로 한다 — 올릴 커밋을 번들로 묶어 클라우드로 옮긴 뒤 클라우드의 GitHub 프록시로 push.
클라우드 clone 에서 직접 커밋하지 않는다. 이 저장소의 리모트 이름은 `origin` 이 아니라 **`github`** 다(스킬의
`origin` 자리에 `github`). 맥의 `github` 리모트는 SSH 주소
(`git@github.com:tsusaikang/pweb-parking-discount-helper.git`)이고, 소스트리와 맥에서 도는 Claude Code 는 맥의 SSH 키로
바로 push 한다. 원격 주소에 토큰을 넣지 않는다. Cowork 의 device_bash VM 은 파일 삭제가
기본 금지라 git 이 lock 파일을 못 지운다 — 읽기용 확인은 `git --no-optional-locks status`, 커밋 전에 연결 폴더
삭제 권한을 한 번 받는다.

## 검색 등록과 지우면 안 되는 파일

**검색 등록**: robots.txt·sitemap.xml·.nojekyll 배포됨.
**Google** — Search Console 소유권 확인 파일 `googleefc4499566ba1a64.html`
(**삭제 금지**, 지우면 소유권 해제) + URL 검사에서 색인 생성 요청까지 완료.
**네이버** — 서치어드바이저는 호스트 단위(`https://tsusaikang.github.io`)만
등록 가능해서, 확인 파일을 둘 **루트 저장소(`tsusaikang.github.io`)를 새로
만들어야** 진행 가능. 할지는 HANDOVER.md 「열린 항목」.

- `version.json` — 현재 버전 정본. 읽는 곳이 둘이다: (1) 설치 페이지의 h1 배지·화면 예시 버전(index.html 이
  fetch), (2) **2026-07-21 이전의 코드 내장형 북마클릿**(아직 쓰는 사람이 있을 수 있음)이 자신의 VERSION 과 비교해
  "업데이트 안내"를 띄우는 근거. 그래서 **파일을 없애거나 `version` 필드명을 바꾸지 않는다.**
