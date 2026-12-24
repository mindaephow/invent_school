// 1편 「출석!」 컷표. 스토리보드 그림(Board01.jsx)과 표(episodes/ep01/스토리보드-방과후.md)가 모두 여기서 나온다
// sec 길이(초) · line 맡은 대사 번호(없으면 삽입 컷) · shot 구도 글 · cam [가운데 x, 가운데 y, 배율] · set 배경
// cast [이름, x, 동작들, 옵션] — 동작: ACTS·표정(!놀람 등)·말(~) · props 소품 · from→to 시작·끝 그림 · snd 소리
const SEAT = { zappy: 760, wiry: 990, boardy: 1450, zoomy: 1680 }, EMPTY = 1220;
const kids = (over = {}, base = ["의자앉기"]) => Object.entries(SEAT).map(([n, x]) => [n, x, over[n] ?? base]);
const all5 = (over = {}) => [...kids(over), ["roller-small", EMPTY, over["roller-small"] ?? ["의자앉기"]]];
const P = (...a) => ["pooh", 330, a], CH = ["chair", EMPTY];
const FULL = [960, 540, 1], KIDS = [1220, 640, 1.45], POOH = [330, 620, 1.9], one = (x, z = 2.2, y = 720) => [x, y, z];

export const SCENES = [
  { no: 1, title: "한 명이 없다", place: "푸우쌤 교실", link: "칠판 앞에 선 푸우쌤 → 2장면 칠판의 오늘의 약속", cuts: [
    { sec: 4, line: 1, shot: "클로즈업·고정", cam: POOH, cast: [P("출석부르기", "!놀람", "~")], from: "출석부를 보는 푸우쌤", to: "눈이 커지며 굳는다", snd: "음악 뚝" },
    { sec: 3, shot: "클로즈업·천천히 다가감", cam: one(EMPTY, 2.4, 760), props: [CH], from: "빈 의자가 작게", to: "빈 의자가 화면 가득", snd: "휘잉 바람" },
    { sec: 3, line: 2, shot: "미디엄·고정", cam: KIDS, cast: kids({}, ["의자앉기", "!놀람", "~"]), props: [CH], from: "아이들이 의자를 본다", to: "다 같이 놀라 소리친다", snd: "아이들 합창" },
    { sec: 2, shot: "글자 화면", set: "black", big: ["10분 전", 960, 540, 230, "#ffd23f"], from: "화면이 되감긴다", to: "「10분 전」", snd: "되감기 소리" },
    { sec: 6, line: 3, shot: "풀샷·고정", cam: FULL, board: "푸우쌤", cast: [["pooh", 560, ["칠판쓰기", "~"]]], from: "칠판에 이름을 쓴다", to: "분필이 뚝 부러져 날아간다", snd: "끼익, 뚝!" },
    { sec: 4, line: 4, shot: "미디엄·고정", cam: one(SEAT.zappy), cast: [["zappy", SEAT.zappy, ["의자앉기", "손들기", "~"]]], from: "손을 번쩍", to: "고개를 갸웃", snd: "찌릿이 대사" },
    { sec: 4, line: 5, shot: "클로즈업·고정", cam: POOH, cast: [P("끄덕끄덕", "^", "~")], from: "진지한 얼굴", to: "씩 웃는다", snd: "아이들 웃음" },
    { sec: 4, line: 6, shot: "풀샷·고정", cam: FULL, cast: [P("만세", "^", "~"), ...kids({}, ["의자앉기", "^"])], props: [CH], from: "푸우쌤이 두 팔을 벌린다", to: "아이들이 웃는다(빈 의자는 그대로)", snd: "푸우쌤 대사" },
  ] },
  { no: 2, title: "오늘의 약속", place: "푸우쌤 교실", link: "푸우쌤이 다음 이름을 본다 → 3장면 이름을 부르려는 푸우쌤", cuts: [
    { sec: 6, line: 1, shot: "풀샷·천천히 다가감", cam: FULL, board: "출석 = 조용히, 집중!", cast: [["pooh", 420, ["가리키기", "~"]]], from: "빈 칠판", to: "약속이 크게 적힌다", snd: "딩동" },
    { sec: 2, line: 2, shot: "미디엄·고정", cam: KIDS, cast: kids({}, ["의자앉기", "손들기", "^", "~"]), props: [CH], from: "앉은 아이들", to: "모두 손을 든다", snd: "아이들 합창" },
    { sec: 3, line: 3, shot: "미디엄·고정", cam: POOH, cast: [P("출석부르기", "~")], from: "출석부를 편다", to: "이름을 부른다", snd: "푸우쌤 대사" },
    { sec: 4, line: 4, shot: "미디엄·고정", cam: one(SEAT.zappy), cast: [["zappy", SEAT.zappy, ["만세", "^", "~"]]], from: "벌떡 일어난다", to: "두 팔 알통을 자랑", snd: "찌릿!" },
    { sec: 4, line: 5, shot: "미디엄·고정", cam: POOH, cast: [P("출석부르기", "^", "~")], from: "웃으며 고개를 끄덕", to: "다음 이름을 본다", snd: "푸우쌤 대사" },
    { sec: 7, line: 6, shot: "클로즈업·천천히 다가감", cam: one(SEAT.boardy), cast: [["boardy", SEAT.boardy, ["설명서보기", "~"]]], from: "안내문을 꺼내 읽는다", to: "끝없이 읽는다", snd: "딩, 딩, 딩" },
    { sec: 4, line: 7, shot: "클로즈업·고정", cam: POOH, cast: [P("땀닦기", "~")], from: "눈을 껌뻑", to: "땀을 닦고 다음 줄로", snd: "푸우쌤 대사" },
  ] },
  { no: 3, title: "너무 빠른 대답", place: "푸우쌤 교실", link: "푸우쌤이 다음 줄을 본다 → 4장면 줄줄이", cuts: [
    { sec: 3, line: 1, shot: "미디엄·고정", cam: [420, 640, 1.7], cast: [P("출석부르기", "~")], props: [["stack", 760]], from: "출석부 다음 줄", to: "입을 여는 순간", snd: "푸우쌤 대사" },
    { sec: 3, line: 2, shot: "클로즈업·확 다가감", cam: one(SEAT.zoomy, 2.3), cast: [["zoomy", SEAT.zoomy, ["의자앉기", "손들기", "!신남", "~"]]], from: "이름이 끝나기 전", to: "손이 번쩍번쩍번쩍", snd: "슝슝슝" },
    { sec: 5, line: 3, shot: "미디엄·고정", cam: POOH, cast: [P("도리도리", "~")], from: "고개를 천천히 젓는다", to: "다시 이름을 부른다", snd: "푸우쌤 대사" },
    { sec: 4, line: 4, shot: "클로즈업·고정", cam: one(SEAT.zoomy, 2.3), cast: [["zoomy", SEAT.zoomy, ["만세", "!신남", "~"]]], from: "또 못 참는다", to: "벌떡 일어난다", snd: "슝!" },
    { sec: 5, line: 5, shot: "미디엄·고정", cam: one(SEAT.boardy, 2), cast: [["boardy", SEAT.boardy, ["의자앉기", "생각하기", "~"]]], from: "손가락으로 센다", to: "고개를 끄덕", snd: "딩" },
    { sec: 4, line: 6, shot: "클로즈업·고정", cam: POOH, cast: [P("쉿", "~")], from: "손가락을 입에", to: "천천히 끝까지 부른다", snd: "푸우쌤 대사" },
    { sec: 3, line: 7, shot: "클로즈업·천천히 다가감", cam: one(SEAT.zoomy, 2.4), cast: [["zoomy", SEAT.zoomy, ["의자앉기", "집중", "!당황", "~"]]], from: "두 손을 쥐고 부들부들", to: "끝까지 듣고 한 번만 대답", snd: "부들부들… 네!" },
    { sec: 3, line: 8, shot: "풀샷·고정", cam: FULL, cast: [P("엄지척", "^", "~"), ...kids({ zoomy: ["의자앉기", "부끄러워", "^"] }, ["의자앉기", "박수", "^"])], props: [CH, ["stack", 560]], from: "푸우쌤이 활짝", to: "모두 박수(빈 의자는 그대로)", snd: "짝짝짝" },
  ] },
  { no: 4, title: "우당탕탕", place: "푸우쌤 교실", link: "출석부 동그라미 다섯 개 → 5장면 상자 다섯 개", cuts: [
    { sec: 3, line: 1, shot: "미디엄·고정", cam: POOH, cast: [P("출석부르기", "~")], from: "출석부", to: "이름을 부른다", snd: "푸우쌤 대사" },
    { sec: 7, line: 2, shot: "클로즈업·점점 멀어짐", cam: one(SEAT.wiry), cast: [["wiry", SEAT.wiry, ["으쓱", "~"]]], from: "말을 시작한다", to: "말이 끝나지 않는다", snd: "점점 빨라지는 말" },
    { sec: 4, line: 3, shot: "풀샷·좌우로 흔들", cam: [1500, 640, 1.5], cast: [["zoomy", 1560, ["의자앉기", "만세", "!신남", "~"]], ["boardy", 1230, ["의자앉기", "헉헉"]]], big: ["빙글빙글", 1560, 380, 110, "#3b5f9e"], from: "의자를 타고 돈다", to: "책 더미 쪽으로 미끄러진다", snd: "위이잉" },
    { sec: 3, shot: "풀샷·쿵 흔들림", cam: FULL, cast: [P("!놀람"), ["zoomy", 1500, ["!놀람"]]], props: [["books", 960]], big: ["우당탕탕!", 980, 300, 230, "#e8543f"], from: "책이 기울어진다", to: "와르르 쏟아진다", snd: "우당탕탕!" },
    { sec: 4, line: 4, shot: "미디엄·고정", cam: [420, 640, 1.7], cast: [P("출석부르기", "!당황", "~")], props: [["books", 760]], from: "책을 피한다", to: "출석부만 보고 다음 이름을 부른다", snd: "툭, 툭" },
    { sec: 4, line: 5, shot: "클로즈업·고정", cam: one(SEAT.zoomy, 2.4), cast: [["zoomy", SEAT.zoomy, ["의자앉기", "쉿", "^", "~"]]], from: "장난기 가득한 얼굴", to: "입을 가리고 흉내 낸다", snd: "가느다란 목소리" },
    { sec: 3, line: 6, shot: "미디엄·고정", cam: [880, 680, 1.9], cast: [["zappy", 760, ["배꼽잡고웃기", "~"]], ["wiry", 990, ["배꼽잡고웃기"]]], from: "서로 쳐다본다", to: "킥킥 웃는다", snd: "킥킥" },
    { sec: 2, shot: "클로즈업·고정", set: "paper", rows: ["찌릿이", "보드리", "줄줄이", "씽씽이", "데굴이"], from: "출석부", to: "데굴이 칸에도 동그라미", snd: "쓱" },
  ] },
  { no: 5, title: "상자가 남았다", place: "푸우쌤 교실", link: "모두의 눈이 씽씽이에게 → 6장면 고개 숙인 씽씽이", cuts: [
    { sec: 6, line: 1, shot: "풀샷·고정", cam: FULL, cast: [P("상자들기", "^", "~"), ...kids({}, ["의자앉기", "^"])], props: [CH], from: "상자를 안고 온다", to: "하나씩 나눠 준다", snd: "푸우쌤 대사" },
    { sec: 3, shot: "클로즈업·천천히 다가감", cam: one(EMPTY, 2.4, 760), props: [CH, ["box", EMPTY]], from: "빈 의자에 상자를 놓는다", to: "상자만 덩그러니", snd: "툭" },
    { sec: 6, line: 2, shot: "미디엄·고정", cam: one(SEAT.boardy, 2), cast: [["boardy", SEAT.boardy, ["생각하기", "~"]]], from: "손가락으로 센다", to: "고개를 갸웃", snd: "딩, 딩" },
    { sec: 4, line: 3, shot: "미디엄·고정", cam: [990, 700, 1.9], cast: [["zappy", 880, ["건네기", "^", "~"]]], props: [CH, ["box", EMPTY]], from: "남은 상자를 본다", to: "손을 쭉 뻗는다", snd: "찌릿이 대사" },
    { sec: 4, line: 4, shot: "클로즈업·고정 (1장면 첫 컷과 똑같이)", cam: POOH, cast: [P("출석부르기", "!놀람", "~")], from: "출석부를 보는 푸우쌤", to: "눈이 커지며 굳는다", snd: "음악 뚝" },
    { sec: 4, line: 5, shot: "미디엄·고정", cam: [1090, 680, 1.8], cast: [["wiry", SEAT.wiry, ["가리키기", "!당황", "~"]]], props: [CH, ["box", EMPTY]], from: "빈 의자를 가리킨다", to: "고개를 갸웃", snd: "줄줄이 대사" },
    { sec: 3, shot: "풀샷·씽씽이 쪽으로 다가감", cam: [1240, 620, 1.35], cast: [["pooh", 700, [">"]], ["zappy", 990, [">"]], ["wiry", 1200, [">"]], ["boardy", 1420, [">"]], ["zoomy", 1690, ["땀닦기", "!당황"]]], from: "모두 앞을 본다", to: "천천히 씽씽이를 돌아본다", snd: "끼이익" },
  ] },
  { no: 6, title: "단호한 푸우쌤", place: "푸우쌤 교실", link: "걱정하는 씽씽이 → 7장면 문으로 달린다", cuts: [
    { sec: 3, shot: "미디엄·고정, 음악 없음", cam: one(SEAT.zoomy, 2.1), cast: [["zoomy", SEAT.zoomy, ["머리긁적", "!당황"]]], from: "시선을 피한다", to: "고개를 숙인다", snd: "조용함" },
    { sec: 6, line: 1, shot: "클로즈업·고정", cam: one(SEAT.zoomy, 2.3), cast: [["zoomy", SEAT.zoomy, ["손들기", "!당황", "~"]]], from: "손을 천천히 든다", to: "작은 목소리로 말한다", snd: "씽씽이 대사" },
    { sec: 6, line: 2, shot: "미디엄·고정, 둘이 마주 봄", cam: [960, 640, 1.5], cast: [["pooh", 720, ["집중", "!당황", "~"]], ["zoomy", 1200, ["부끄러워", "!당황"]]], from: "출석부를 내려놓는다", to: "웃음을 거두고 낮게 말한다", snd: "낮은 목소리(소리치지 않음)" },
    { sec: 4, line: 3, shot: "클로즈업·고정", cam: POOH, cast: [P("집중", "!당황", "~")], from: "푸우쌤 얼굴", to: "걱정하는 얼굴", snd: "푸우쌤 대사" },
    { sec: 5, line: 4, shot: "풀샷·천천히 멀어짐", cam: FULL, cast: [P("가리키기", "!당황", "~"), ...kids({}, ["의자앉기", "!당황"])], props: [CH], from: "푸우쌤이 빈 의자를 본다", to: "아이들도 빈 의자를 본다", snd: "푸우쌤 대사" },
    { sec: 2, shot: "클로즈업·고정", cam: one(EMPTY, 2.4, 760), props: [CH], from: "빈 의자", to: "그대로 2초", snd: "조용함" },
    { sec: 4, line: 5, shot: "클로즈업·고정", cam: one(SEAT.zoomy, 2.3), cast: [["zoomy", SEAT.zoomy, ["부끄러워", "!당황", "~"]]], from: "고개를 든다", to: "눈이 글썽", snd: "씽씽이 대사" },
  ] },
  { no: 7, title: "제가 찾아올게요", place: "푸우쌤 교실 문 앞", link: "제자리에 선 아이들 → 8장면 다 같이 생각한다", cuts: [
    { sec: 4, line: 1, shot: "풀샷·따라감", cam: [1000, 620, 1.25], set: "door", cast: [["zoomy", 1050, ["<", "run", "~"]]], big: ["쌔앵", 1400, 420, 120, "#3b5f9e"], from: "자리를 박차고 나온다", to: "문으로 쏜살같이", snd: "쌔앵!" },
    { sec: 3, line: 2, shot: "미디엄·고정", cam: [1500, 620, 1.7], set: "door", cast: [["pooh", 1500, ["집중", "!당황", "~"]]], from: "푸우쌤이 돌아본다", to: "낮고 짧게 말한다", snd: "낮은 목소리" },
    { sec: 2, shot: "클로즈업·쿵 멈춤", cam: [900, 740, 2], set: "door", cast: [["zoomy", 900, ["<", "!놀람"]]], big: ["끼이익!", 1080, 540, 90, "#e8543f"], from: "문턱 바로 앞", to: "끼이익 멈춘다", snd: "끼이익!" },
    { sec: 4, line: 3, shot: "미디엄·고정, 둘이 마주 봄", cam: [1050, 640, 1.5], set: "door", cast: [["zoomy", 870, ["머리긁적", "!당황"]], ["pooh", 1290, ["생각하기", "~"]]], from: "푸우쌤이 문 앞으로 온다", to: "씽씽이가 생각한다", snd: "푸우쌤 대사" },
    { sec: 5, line: 4, shot: "미디엄·고정", cam: one(SEAT.boardy, 2), cast: [["boardy", SEAT.boardy, ["가리키기", "!당황", "~"]]], from: "손가락을 하나 편다", to: "두 개를 편다", snd: "딩, 딩" },
    { sec: 5, line: 5, shot: "미디엄·고정", cam: [900, 680, 1.8], cast: [["zappy", 740, ["!놀람"]], ["wiry", 1000, ["으쓱", "!당황", "~"]]], from: "따라 나가려던 둘", to: "쿵 부딪혀 멈춘다", snd: "쿵, 쿵" },
    { sec: 5, line: 6, shot: "클로즈업·고정", cam: POOH, cast: [P("끄덕끄덕", "~")], from: "눈높이를 낮춘다", to: "다정하게 끄덕", snd: "푸우쌤 대사" },
    { sec: 2, line: 7, shot: "클로즈업·고정", cam: [900, 740, 2.1], set: "door", cast: [["zoomy", 900, ["집중", "~"]]], from: "차렷", to: "그대로 얼음", snd: "뽁" },
  ] },
  { no: 8, title: "확인하기", place: "푸우쌤 교실", link: "모두 문 쪽을 본다 → 9장면 문 앞", cuts: [
    { sec: 4, line: 1, shot: "풀샷·고정", cam: FULL, cast: [P("생각하기", "~"), ...kids({}, ["의자앉기", "생각하기"])], props: [CH], from: "푸우쌤이 묻는다", to: "모두 턱을 괸다", snd: "푸우쌤 대사" },
    { sec: 3, line: 2, shot: "클로즈업·고정", cam: one(SEAT.zappy), cast: [["zappy", SEAT.zappy, ["손들기", "~"]]], from: "손을 번쩍", to: "크게 말한다", snd: "찌릿이 대사" },
    { sec: 4, line: 3, shot: "클로즈업·고정", cam: one(SEAT.wiry), cast: [["wiry", SEAT.wiry, ["울기", "~"]]], from: "걱정한다", to: "눈물이 그렁", snd: "줄줄이 대사" },
    { sec: 4, line: 4, shot: "클로즈업·고정", cam: one(SEAT.boardy), cast: [["boardy", SEAT.boardy, ["아하", "~"]]], from: "생각한다", to: "전구가 켜진다", snd: "딩!" },
    { sec: 5, line: 5, shot: "미디엄·고정", cam: [420, 620, 1.7], cast: [P("문자보내기", "~")], note: ["데굴이, 어디예요?", 760], from: "휴대폰을 꺼낸다", to: "문자가 날아간다", snd: "톡톡, 슝" },
    { sec: 4, line: 6, shot: "미디엄·고정", cam: [560, 620, 1.55], cast: [P("문자보내기", "!당황", "~"), ["zappy", 640, ["으쓱"]], ["wiry", 830, ["으쓱"]]], note: ["피자 1+1 !!", 1000], from: "띠링! 모두 몰려든다", to: "실망해서 어깨를 으쓱", snd: "띠링, 뿌우" },
    { sec: 4, line: 7, shot: "미디엄·고정", cam: [560, 620, 1.55], cast: [P("문자보내기", "^", "~"), ["zoomy", 660, ["귀기울이기", "!놀람"]], ["boardy", 860, ["!놀람"]]], note: ["돌봄교실이요!\n지금 가요!", 1010], from: "다시 띠링!", to: "푸우쌤이 활짝 웃는다", snd: "띠링!" },
    { sec: 2, shot: "풀샷·고정", cam: FULL, cast: [P("만세", "^"), ...kids({}, ["만세", "^"])], props: [CH], from: "모두 숨을 참는다", to: "만세!", snd: "와아!" },
  ] },
  { no: 9, title: "데굴이가 왔다", place: "푸우쌤 교실 문 앞", link: "다 같이 자리로 간다 → 10장면 모두 앉아 있다", cuts: [
    { sec: 4, shot: "풀샷·고정", cam: FULL, set: "door", cast: [["pooh", 1500, ["귀기울이기"]], ["zoomy", 1180, ["귀기울이기"]]], big: ["데굴데굴…", 470, 330, 120, "#3b5f9e"], from: "열린 문, 아무도 없다", to: "소리가 가까워지다 덜컹", snd: "데굴데굴, 덜컹!" },
    { sec: 5, line: 1, shot: "클로즈업·고정", cam: [700, 740, 2.1], set: "door", cast: [["roller-small", 720, ["밀기", "!당황", "~"]]], from: "문턱에 걸린 데굴이", to: "바동거린다", snd: "덜컹덜컹" },
    { sec: 5, line: 2, shot: "미디엄·따라감", cam: [1000, 660, 1.6], set: "door", cast: [["zoomy", 1130, ["살금살금", "~"]], ["roller-small", 720, ["!놀람"]]], from: "뛰려다 우뚝 멈춘다", to: "살금살금 걷는다", snd: "끼익! 살금살금" },
    { sec: 6, line: 3, shot: "미디엄·고정, 둘이 마주 봄", cam: [830, 700, 1.9], set: "door", cast: [["zoomy", 980, ["부끄러워", "!당황", "~"]], ["roller-small", 720, ["!놀람"]]], from: "데굴이 앞에 선다", to: "고개 숙여 사과한다", snd: "씽씽이 대사" },
    { sec: 4, line: 4, shot: "클로즈업·고정", cam: [720, 760, 2.4], set: "door", cast: [["roller-small", 720, ["엄지척", "^", "~"]]], from: "잠깐 생각한다", to: "활짝 웃는다", snd: "데굴이 대사" },
    { sec: 4, line: 5, shot: "풀샷·따라감", cam: [900, 620, 1.25], set: "door", cast: [["zoomy", 560, ["밀기", "!신남"]], ["roller-small", 800, ["만세", "!신남"]], ["pooh", 1400, ["엄지척", "^", "~"]]], from: "씽씽이가 뒤에서 민다", to: "둘이 함께 굴러 들어온다", snd: "위잉, 데굴데굴" },
    { sec: 2, shot: "풀샷·고정", cam: FULL, cast: [P("박수", "^"), ...all5({ "roller-small": ["만세", "^"], zappy: ["박수", "^"], wiry: ["박수", "^"], boardy: ["박수", "^"], zoomy: ["박수", "^"] })], from: "데굴이가 자리로", to: "모두 박수", snd: "짝짝짝" },
  ] },
  { no: 10, title: "다시 출석, 퀴즈", place: "푸우쌤 교실", link: "시끌시끌한 교실, 푸우쌤이 숨을 들이쉰다 → 뒤 노래(2편 예고)", cuts: [
    { sec: 3, line: 1, shot: "클로즈업·고정", cam: one(SEAT.zappy), cast: [["zappy", SEAT.zappy, ["의자앉기", "손들기", "^", "~"]]], from: "바르게 앉아 있다", to: "손을 번쩍", snd: "네!" },
    { sec: 4, line: 2, shot: "클로즈업·고정", cam: one(SEAT.boardy), cast: [["boardy", SEAT.boardy, ["의자앉기", "손들기", "~"]]], from: "안내문을 꺼내려다", to: "도로 넣고 손을 든다", snd: "딩" },
    { sec: 4, line: 3, shot: "클로즈업·천천히 다가감", cam: one(SEAT.wiry), cast: [["wiry", SEAT.wiry, ["의자앉기", "쉿", "!당황"]]], from: "입을 막고 참는다", to: "못 참고 터진다", snd: "읍… 펑!" },
    { sec: 3, line: 4, shot: "클로즈업·고정", cam: one(SEAT.zoomy), cast: [["zoomy", SEAT.zoomy, ["의자앉기", "손들기", "^", "~"]]], from: "두 손을 무릎에", to: "또렷하게 손을 든다", snd: "네!" },
    { sec: 4, line: 5, shot: "클로즈업·고정", cam: one(EMPTY, 2.4, 760), cast: [["roller-small", EMPTY, ["의자앉기", "만세", "^", "~"]]], from: "비어 있던 그 의자", to: "데굴이가 활짝", snd: "네!" },
    { sec: 6, line: 6, shot: "풀샷·고정", cam: FULL, board: "출석은 왜 부를까요?", cast: [["pooh", 420, ["가리키기", "~"]]], big: ["3", 1500, 480, 260, "#ffd23f"], from: "칠판에 퀴즈", to: "3, 2, 1", snd: "똑딱똑딱" },
    { sec: 3, line: 7, shot: "미디엄·고정", cam: KIDS, cast: all5(Object.fromEntries(["zappy", "wiry", "boardy", "zoomy", "roller-small"].map((n) => [n, ["만세", "^", "~"]]))), from: "서로 본다", to: "다 같이 외친다", snd: "딩동댕!" },
    { sec: 3, line: 8, shot: "풀샷·고정", cam: FULL, cast: [P("손들기", "^", "~"), ...all5({ boardy: ["출석부르기", "~"] })], from: "보드리가 출석부를 들고 부른다", to: "푸우쌤이 번쩍 손을 들고, 숨을 크게 들이쉰다", snd: "네! 후웁…" },
  ] },
];
