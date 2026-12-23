import json, sys
sys.stdout.reconfigure(encoding="utf-8")
ns = {"__file__": __file__}
import pathlib
exec(open(pathlib.Path(__file__).with_name("ep00_스토리보드_만들기.py"), encoding="utf-8").read(), ns)
SC, LINES, SCENE_LINES = ns["SC"], ns["LINES"], ns["SCENE_LINES"]
EP = ns["EP"]

EN = [
 ("Poohssam", "Today, we're going to build something!"),
 ("Zoomy", "Can't we just watch?"),
 ("Harinssam", "Go ahead, as much as you like. It's okay to get it wrong."),
 ("Zoomy", "...Is it really okay to get it wrong?"),
 ("Little Gear", "...I want to try it myself!"),
 ("Little Gear", "I did it myself!"),
 ("Poohssam", "Your hands, your eyes, and your never-give-up spirit all worked together!"),
 ("Zoomy", "Huh? This is fun!"),
 ("Harinssam", "Do you remember what you just made?"),
 ("Zoomy", "You put the bolt in like this!"),
 ("Poohssam", "Quiz! What's good about trying it yourself? One, hand strength. Two, never giving up. Three, both!"),
 ("Winning team", "Take the L!"),
 ("Poohssam", "Today's wrap-up! Doing it yourself is more fun than just watching!"),
 ("Harinssam", "Try something a little hard by yourself, try again when you get it wrong, and keep repeating it."),
 ("Poohssam", "Call me if you need me!"),
]
assert len(EN) == len(LINES) == 15
def by_scene(L):
    return [[list(L[i-1]) for i in SCENE_LINES[s]] for s in range(1, 7)]
json.dump({"ko": by_scene(LINES), "en": by_scene(EN)}, open(EP + r"\dialogue.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

META = {
 1: ("푸우쌤 교실, 첫날. 칠판에 큰 글씨 '만들기!', 책상마다 팝콘 통", "푸우쌤, 씽씽이, 부품들", "부품들이 구경만 하려 하고, 씽씽이가 볼트를 팝콘인 줄 안다", "부품들은 느긋·장난, 씽씽이는 놀람·민망, 푸우쌤은 부드러운 미소"),
 2: ("같은 교실, 작업대 앞", "하린쌤, 푸우쌤, 씽씽이, 톱니네 막내, 부품들", "하린쌤이 환경만 만들고 물러서고, 부품들이 망설이다 막내가 먼저 집는다", "씽씽이는 불안, 막내는 호기심과 결심, 하린쌤과 푸우쌤은 기다리는 차분한 표정"),
 3: ("교실 작업대", "톱니네 막내, 판판이(프레임), 푸우쌤, 부품들", "막내가 볼트를 거꾸로 돌려 풀리고, 다시 해서 성공한다", "막내는 집중 → 땀 → 환희, 부품들은 놀람 → 박수, 푸우쌤은 흐뭇함"),
 4: ("교실 작업대", "씽씽이, 하린쌤, 푸우쌤, 부품들", "부품들이 신나서 계속 만든다(몽타주), 씽씽이가 방금 만든 걸 기억해 말한다", "부품들은 몰입과 즐거움, 씽씽이는 신남과 자랑스러움, 푸우쌤은 어이없음 반 웃음 반"),
 5: ("교실 (칠판과 바닥 팻말)", "푸우쌤, 부품들(구경팀·만들기팀)", "퀴즈를 맞히고 '누가 먼저 완성하나' 대결, 진 팀이 L 챌린지", "푸우쌤은 진지하다가 웃음, 만들기팀은 의기양양, 구경팀은 억울하고 우스꽝스러움"),
 6: ("교실 앞", "푸우쌤, 하린쌤, 부품들", "구호와 정리, 학부모에게 한마디", "모두 뿌듯하고 따뜻한 표정, 하린쌤은 카메라를 보며 다정하게"),
}
COMMON = """# 0편 장면 프롬프트 (PD 작성, 승인 전 생성 금지 — 스토리보드 PD 승인 완료, 대본 15줄 고정)

고정 대본은 `dialogue.json`, 컷표는 `스토리보드.md`. 장면마다 30초 클립 1개(Muse), 한글판·영어판 대사만 다르고 화면은 같다. 대사는 대본 그대로(만들 때마다 바뀌면 실패).

## 매 장면 프롬프트에 그대로 넣을 공통 문구 (장면프롬프트틀.md 기준)
- 기준 이미지(2026-12-23 확정 캐릭터 시트): `public/youtube/chars/` 의 캐릭터별 시트. 장면에 나오는 캐릭터의 시트를 모두 붙인다(`poohssam-A.jpg`, `harinssam.jpg`, `zoomy.jpg`, `the-cogs.jpg`, `plato.jpg`, `boardy.jpg`, `angie.jpg`, `zappy.jpg`, `blinky.jpg`, `pressy.jpg`, `the-rollers.jpg`). 생김새·색은 시트와 똑같이:
  - 씽씽이(DC모터, `zoomy.jpg`): 파란 모서리가 있는 은색 네모 모터 몸통, 윗면에 빨강·검정 전선, 오른쪽 옆에 짧은 둥근 축, 몸통 앞면에 눈·웃는 입, 검은 팔다리와 흰 장갑·흰 운동화. 씩씩하고 활발한 표정.
  - 톱니네 막내(`the-cogs.jpg` 의 가장 작은 노란 기어만): 노란 작은 톱니바퀴 몸, 둥근 눈과 웃는 입, 파란 야구 모자.
  - 판판이(프레임, `plato.jpg`): 은회색 정사각 판에 둥근 구멍이 격자로 뚫려 있고, 판 앞면에 눈·입 얼굴, 검은 팔다리와 빨간 운동화.
  - 이름 없는 부품들(구경팀·만들기팀): 메인보드(`boardy.jpg`, 초록 기판·회색 모자), 서보모터(`angie.jpg`, 파란 몸통·주황 앞면·흰 별 모양 혼), 건전지(`zappy.jpg`, 초록·주황 근육 팔), LED(`blinky.jpg`, 노란 둥근 램프), 리벳(`pressy.jpg`, 은색), 바퀴(`the-rollers.jpg`, 검은 타이어). 구경팀과 만들기팀은 색 리본으로 구분한다. 이름과 대사는 주지 않는다.
  - 볼트는 얼굴 없는 은색 소품(손에 쥐는 진짜 볼트)으로 그린다. 시트의 얼굴 있는 볼트너트 캐릭터와 섞이지 않게 한다.
- 푸우쌤(`poohssam-A.jpg`, 기본 옷 A): 갈색 곰, 둥근 갈색 테 안경, 겨자색 비니, 목에 건 청록 헤드폰, 청록 후디, 올리브 카고바지, 흰 스니커즈. 지시봉·펜·넥타이 같은 선생님 소품은 없다. 차분한 미소. **장면 안 등장인물**이다. 부품 친구들과 같은 공간에서 마주 보고, 입을 움직여 대사를 하고 손짓·행동을 한다. 나레이션 해설 금지, 화면 구석 오버레이·작은 창 금지.
- 하린쌤(`harinssam.jpg`): 턱선 길이 갈색 단발의 여자 선생님, 흰 티셔츠, 연두색 작업 앞치마, 허리의 작은 공구 주머니, 청바지, 흰 운동화, 차분한 미소.
- 프레임은 막대가 아니라 구멍이 많은 판 모양. 볼트는 오른쪽으로 돌려 조이고 왼쪽으로 돌려 푼다.
- 한국 학교 교실 배경, 어린이 교육용 의인화 마스코트 2D 카툰(진하고 또렷한 어두운 외곽선, 선명한 색, 부드러운 음영, 크고 둥근 반짝이는 눈), 초등학생이 보기 재미있는 병맛 톤, 선명한 색.
- 화면 글자(【자막】)는 영상 편집 단계에서 얹는다고 적어 두고 생성 프롬프트에서는 칠판·카드가 비어 있게 두거나 글자 없이 그린다(글자 생성 오류 방지). ⚠ Muse 에서 글자가 맞게 나오는지는 확인 못 했다.
- 선생님은 설명하거나 시범을 보이지 않는다. 지켜보고, 환경을 만들고, 질문·격려만 한다.

"""
out = [COMMON]
t = 0
for si in range(1, 7):
    place, cast, title, cuts = SC[si]
    pl, who, prob, face = META[si]
    out.append(f"## 장면 {si} ({t//60}:{t%60:02d}–{(t+30)//60}:{(t+30)%60:02d}) {title}")
    out.append(f"- 장소: {pl}\n- 누가: {who}\n- 무슨 문제: {prob}\n- 표정: {face}\n")
    out.append("컷 순서 (초는 장면 안 기준, 대사는 한글 대본 그대로 — 영어판은 `dialogue.json` en):")
    cur = 0
    for ci, (d, ln, comp, fr, snd) in enumerate(cuts, 1):
        line = ""
        if ln:
            spk, txt = LINES[ln-1]; line = f' 대사 — {spk}: "{txt}"'
        out.append(f"{ci}. {cur}–{cur+d}초 · {comp}. {fr}. 소리: {snd}.{line}")
        cur += d
    out.append("")
    t += 30
out.append("""## 쇼츠 (PD 확정)
S3-C1 ~ S4-C7 (영상 60~120초, 장면 3·4 전체) 를 본편에서 그대로 잘라 1분 쇼츠로 쓴다. 따로 생성하지 않는다(한도 절약).

## 생성 전 확인 (PD)
- 한글판 대사 15줄·영어판 15줄이 `dialogue.json` 과 같은지 장면마다 세어 본다.
- 장면 안에서 푸우쌤이 구석 오버레이가 아닌지, 하린쌤 생김새가 장면마다 같은지 본다.
- Muse 주간 한도: 30초 클립 6개 = 3분 1편이 일주일치. 한 번에 만들고 다시 만들 일을 만들지 않는다.
""")
open(EP + r"\장면프롬프트.md", "w", encoding="utf-8").write("\n".join(out))
d = json.load(open(EP + r"\dialogue.json", encoding="utf-8"))
print("ko", [len(s) for s in d["ko"]], sum(len(s) for s in d["ko"]), "en", [len(s) for s in d["en"]], sum(len(s) for s in d["en"]))
