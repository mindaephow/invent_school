# 발명교실 유튜브 — 만드는 방식과 음성

## 새 PC 준비 (한 번)
1. 파이썬 3.12 에서 `pip install supertonic==1.3.1`
2. 처음 실행할 때 음성 모델(약 385MB)이 `~/.cache/supertonic3` 에 자동으로 받아진다. 그래픽카드 필요 없음.

## 음성은 이렇게 만든다
- `python make_voice.py 씽씽이 "안녕! 나는 씽씽이야." out.wav`
- 목소리 56개(캐릭터 55명 + 데굴네 막내 데굴이) 설정은 `public/youtube/voices/voices.json` (표는 `build_voices.py`, 고치고 `python build_voices.py` 를 돌리면 견본까지 다시 만든다. `python build_voices.py 이름` 은 그 캐릭터만) (기본 목소리 M1~M5·F1~F5 섞는 비율, 높낮이, 빠르기). 새 캐릭터는 한 줄 더한다.
- 한 편 음성은 `python build_episode.py <음성대본.md> <폴더>`. 감정(높낮이)은 음색이 바뀌지 않게 `pitch.py` 로만 바꾼다(빨리 감기처럼 높이면 다른 사람 목소리가 된다, 선생님 지적 2026-12-26). `pitch.py` 는 Shotcut 이 깔려 있어야 한다.
- 동작 시간·효과음까지 넣은 본편 소리는 `python mix_episode.py <음성대본.md> <장면 음성 폴더>`(길이는 맞추지 않는다. 앞 로고·뒤 노래는 넣지 않는다). 전체·말만·효과음만 파일과 시간표(`5분_시간표.json`, 영상·자막이 쓸 시작·끝 초)가 나온다. 목소리에 울림 효과는 넣지 않는다(선생님 지적 2026-12-26).
- 이 무료 패키지에는 목소리 복제 기능이 없다(기본 10개 + 섞기).
- 유튜브 설명란에 "AI로 만든 음성"이라고 적는다. 섞은 목소리의 수익화 조건은 올리기 전에 라이선스를 확인한다.

## 만드는 방식 (2026-12-24 결정)
- **1번(정함)**: Claude(Sonnet)가 캐릭터 시트만 보고 SVG 로 직접 그려 움직인다(스킬 없음). 시험본 `../remotion/compare/model_test/sonnet.html`. 영상 파일로 뽑으려면 Remotion 으로 옮겨야 한다(아직 안 함).
- 참고 3번: Remotion + claude-svg-skill 방식(`../remotion/src/Actor.jsx`)
- 참고 4번: Remotion + GSAP, OpenMontage 지침(`compare/model_test/montage.jsx`)
- 효과음: 코드로 만든다(`../remotion/compare/model_test/sfx.mjs`). 배경음악 후보: 유튜브 오디오 라이브러리(아직 안 받음).
