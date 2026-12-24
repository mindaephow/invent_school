# 발명교실 유튜브 — 2D 코드 만화

결정(2026-12-24, 사용자): **Remotion 과 claude-svg-skill 을 둘 다 활용한다.**
영상은 Remotion 으로 만들고, 캐릭터 동작(걷기·말하기·손 흔들기·눈 깜빡임)은 claude-svg-skill(`claudesvg/rig.py`, MIT) 방식을 `src/Actor.jsx` 로 옮겨 쓴다.

## 어디에 무엇
- 캐릭터 그림(코드): `src/chars/` — `cast.js`(사람·푸우쌤·ep00 주요 인물), `parts.js`(부품 캐릭터), `index.js`(전원), `names.txt`(이름 목록)
- 저장한 그림: `public/youtube/chars2d/<이름>.png` (투명 배경). 기준 시트는 `public/youtube/chars/`
- 음영(입체감): `src/Actor.jsx` 의 `VOLUME` 필터가 전원에게 똑같이 걸린다
- 동작: `src/Actor.jsx` — `<Actor char={ALL.zoomy} x={960} y={900} actions={[walk(0, 2, 2150), say(2.3, "안녕"), wave(4.5)]} />`
- 장면: `src/Scene1.jsx`(ep00 장면 1 시험, 아직 시트 오려 붙인 그림), `src/RigTest.jsx`(동작 확인)

## 캐릭터 시트 (앞·옆·뒤, 표정 4개, 달리기·점프)
- 저장한 시트: `public/youtube/chars2d/sheets/<이름>.png` — 다시 저장: `node render_sheets.mjs [이름 …]` (먼저 `node render_chars.mjs`)
- 영상에서 꺼내 쓰기: `face(시각, "smile"|"surprise"|"worry"|"excited")`, `turn(시각, "front"|"left"|"right"|"back")`, `run(시각, 길이, 출발x)`, `jump(시각)`
- 옆·뒤 그림: 부품 캐릭터 `src/chars/turns.js`, 사람·곰 옆얼굴과 뒷머리 `src/chars/cast.js`

## 명령 (이 폴더에서)
- 처음 한 번: `npm install`
- 그림 전부 다시 저장: `node render_chars.mjs` (캐릭터를 더하면 `names.txt` 에도 한 줄)
- 영상: `npx remotion render src/index.jsx rig-test out/rig_test.mp4`

음성은 아직 없다. 입모양은 글자 박자로 흉내 낸다.
