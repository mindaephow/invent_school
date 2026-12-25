# 발명교실 유튜브 — 2D 코드 만화

결정(2026-12-24, 사용자): **Remotion 과 claude-svg-skill 을 둘 다 활용한다.**
영상은 Remotion 으로 만들고, 캐릭터 동작(걷기·말하기·손 흔들기·눈 깜빡임)은 claude-svg-skill(`claudesvg/rig.py`, MIT) 방식을 `src/Actor.jsx` 로 옮겨 쓴다.

## 어디에 무엇
- 캐릭터 그림(코드): `src/chars/` — `cast.js`(사람·푸우쌤·ep00 주요 인물), `parts.js`(부품 캐릭터), `index.js`(전원), `names.txt`(이름 목록)
- 저장한 그림: `public/youtube/chars2d/<이름>.png` (투명 배경). 기준 시트는 `public/youtube/chars/`
- 음영(입체감): `src/Actor.jsx` 의 `VOLUME` 필터가 전원에게 똑같이 걸린다
- 동작: `src/Actor.jsx` — `<Actor char={ALL.zoomy} x={960} y={900} actions={[walk(0, 2, 2150), say(2.3, "안녕"), wave(4.5)]} />`
- 장면: `src/Scene1.jsx`(ep00 장면 1 시험, 아직 시트 오려 붙인 그림), `src/RigTest.jsx`(동작 확인)

## 동작 모음 (출연진 54명 모두 같은 이름으로 쓴다)
- `src/Moves.jsx` 의 `MOVES`: 걷기 · 달리기 · 제자리달리기 · 점프 · 인사 · 말하기 · 만세 · 놀람 · 당황 · 돌아보기
- 예: `<Actor id="zoomy" char={ALL.zoomy} x={900} y={905} actions={[...MOVES.걷기(0, 900), ...MOVES.인사(1.5), ...MOVES.점프(3.5)]} />` — 첫 값은 시작 초
- 전원 움직임 확인 영상: `npx remotion render src/index.jsx cast-move out/cast_move.mp4 --scale=0.5`. 캐릭터를 더하면 자동으로 들어간다
- 팔꿈치·무릎: `src/limb.js` 가 캐릭터의 원래 팔·다리 그림을 두 마디로 나눠 굽힌다(새 캐릭터도 `tubeArm`·`tubeLeg` 로 그리면 따로 할 일 없음). 몸짓에서 손 자리만 주면 팔꿈치가, `sink`(몸 낮추기)만 주면 무릎이 저절로 굽는다. 발을 뗄 때는 `free: true` + `legs`·`knees` 각도
- 확정 오프닝(`공통/` 1~4번)은 관절을 넣기 전 그림이다. 다시 뽑으면 걷기·달리기 모습이 달라진다

## 몸짓 모음 — 로봇 조립·수업·친구 (전원 같은 이름)
- `src/Acts.jsx` 의 `ACTS`, 부르는 법: `actions={[act(0, ACTS.바닥앉기, 5), act(1, ACTS.볼트조이기, 3)]}` (시작 초, 몸짓, 길이)
- 겹쳐 쓸 수 있다: 앉아서 조이기, `walk` + `ACTS.상자들기` = 들고 걷기
- 로봇 조립: 볼트조이기 · 볼트풀기 · 스패너조이기 · 망치질 · 꾹누르기 · 부품끼우기 · 부품빼기 · 부품살펴보기 · 부품고르기 · 선꽂기 · 건전지넣기 · 스위치켜기 · 리모컨조종 · 설명서보기 · 상자들기 · 로봇자랑 · 로봇안기 · 부품떨어뜨리기 · 바닥에서찾기 · 손전등비추기 · 먼지털기 · 고장났다
- 수업: 손들기 · 칠판쓰기 · 가리키기 · 출석부르기 · 글씨쓰기 · 생각하기 · 아하 · 끄덕끄덕 · 도리도리 · 쉿 · 귀기울이기 · 문자보내기 · 전화하기 · 졸기 · 바닥앉기 · 의자앉기
- 친구·감정·장난: 박수 · 하이파이브 · 어깨동무 · 건네기 · 엄지척 · 배꼽잡고웃기 · 울기 · 화내기 · 부끄러워 · 머리긁적 · 으쓱 · 땀닦기 · 춤추기 · 살금살금 · 밀기 · 당기기 · 넘어지기 · 빙글빙글 · 헉헉 · 집중
- 손에 쥐는 도구 `PROPS`: 드라이버 · 스패너 · 망치 · 볼트 · 프레임 · 블록 · 두블록 · 건전지 · 전선 · 리모컨 · 설명서 · 상자 · 로봇 · 출석부 · 분필 · 연필 · 종이 · 휴대폰 · 손전등 · 돋보기 · 솔 · 스위치
- 확인판: `npx remotion still src/index.jsx act-show out/act.jpeg --frame=38` (다른 캐릭터는 `--props=파일.json`, 내용 `{"name":"pooh"}`)

## 오프닝
- `src/Opening.jsx`(id `opening`, 3번 곡, 확정) · `src/Opening2.jsx`(id `opening2`, 2번 곡, 큰 로봇 이야기, 완성본 `공통/4_2번곡_로봇대소동.mp4`)

## 캐릭터 시트 (앞·대각선·옆·뒤, 표정 4개, 달리기·점프)
- 저장한 시트: `public/youtube/chars2d/sheets/<이름>.png` — 다시 저장: `node render_sheets.mjs [이름 …]` (먼저 `node render_chars.mjs`)
- 영상에서 꺼내 쓰기: `face(시각, "smile"|"surprise"|"worry"|"excited")`, `turn(시각, "front"|"front-left"|"front-right"|"left"|"right"|"back-left"|"back-right"|"back")`, `run(시각, 길이, 출발x)`, `jump(시각)`
- 대각선 모습(앞옆 `front-*`, 뒤옆 `back-*`): `src/chars/diag.js` 가 앞모습 그림을 돌려서 만든다(새 캐릭터도 자동). 납작한 몸은 옆 두께를 붙이고, 둥근 몸·사람·곰은 얼굴을 옮긴다. 두꺼워지면 안 되는 전선·모자가 있으면 `SOLID` 에 몸통만 적는다. 확인판 `node render_diag.mjs [back] [sit] [이름 …]`(back = 뒤 대각선)
- 만화 칸(`ep01-cuts.js`)에서는 `"<<"`·`">>"` 가 왼쪽·오른쪽 대각선, `"^<"`·`"^>"` 가 뒤 대각선. 서로 마주 보게 한 견본: `node render_board01.mjs 대각선 [장면 번호]` → `out/대각선N.jpg`(등록하는 그림은 안 바뀜)
- 옆·뒤 그림: 부품 캐릭터 `src/chars/turns.js`, 사람·곰 옆얼굴과 뒷머리 `src/chars/cast.js`

## 명령 (이 폴더에서)
- 처음 한 번: `npm install`
- 그림 전부 다시 저장: `node render_chars.mjs` (캐릭터를 더하면 `names.txt` 에도 한 줄)
- 영상: `npx remotion render src/index.jsx rig-test out/rig_test.mp4`

음성은 아직 없다. 입모양은 글자 박자로 흉내 낸다.
