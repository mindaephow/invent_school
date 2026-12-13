---
name: dev-server
description: 개발서버 열기 — "개발서버 열어줘", "서버 열어줘", "로컬 열어줘", "설계 화면 열어줘" 라고 하면 바로 이 스킬을 따른다. invent_school 개발 서버(포트 3178)를 확인·켜고 설계 화면을 브라우저 패널에 연다.
---

# 개발서버 열어줘 (invent_school, 포트 3178)

사용자가 "개발서버 열어줘"라고 하면 묻지 말고 아래 순서로 한 번에 한다.

1. 응답 확인: `curl -s -o /dev/null -w "%{http_code}" http://localhost:3178/design.html` — 200 이면 이미 떠 있으니 2번으로 간다.
2. 안 떠 있으면 `preview_start` 의 `invent-school-dev` 로 켠다(Bash 로 서버를 직접 돌리지 않는다). 설정이 없는 PC 는 `scripts/assembly-tools/README.md` 새 PC 절 3번.
3. 브라우저 패널은 **먼저 선생님 로그인 화면 `http://localhost:3178/index.html`** 을 연다(이미 열려 있으면 다시 열지 않고 그 탭을 쓴다 — 사용자 화면을 요청 없이 새로고침하지 않는다). `design.html` 은 로그인 여부를 확인하기 전에 열지 않는다 — 로그인 전에 열면 학생 로그인(아이디+숫자 6자리)이 떠서 사용자가 거듭 지적했다(CLAUDE.md 세션 시작 3번).
4. `index.html` 에 "선생님 로그인" 폼이 보이면 "오른쪽 창에서 선생님 로그인해 주세요" 한 줄만 말하고 `design.html` 은 열지 않은 채 기다린다. 폼이 없으면(이미 로그인) 그때 `http://localhost:3178/design.html?subject=robot` 을 연다. 비밀번호는 대신 입력하지 않는다.
5. **"열었다"고 보고하기 전에 브라우저 패널이 실제로 열려 있는지 확인한다(사용자 지시 2026-12-13, 서버만 켜고 패널이 안 열린 사고가 셀 수 없이 반복됨).** `tabs_context` 로 패널·탭이 있는지 보고(숨김이면 `show_pane preview`), `navigate` 후 `get_page_text` 나 스크린샷으로 `index.html` 의 "선생님 로그인" 화면이 실제로 떴는지 본다. `preview_start` 가 "refused"·`navOk:false` 면 서버가 아직 안 떴으니 포트가 열릴 때까지 기다렸다 다시 `navigate` 한다. 확인 못 했으면 "열었다"가 아니라 "못 열었다"고 쓴다.
6. 보고는 한 줄: 포트, 켠 방법(이미 떠 있었는지/새로 켰는지), 로그인 필요 여부.
