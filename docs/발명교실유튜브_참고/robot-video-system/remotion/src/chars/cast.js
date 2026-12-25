// ep00 캐릭터의 2D 코드 그림. 기준 = public/youtube/chars 의 확정 시트. 원점 = 발바닥 가운데(위가 -y)
// 부품: legs·arms(좌,우) · torso(팔 뒤) · head(목 기준) · eyesOpen/eyesHappy(머리 좌표) · mouths
import zoomy from "./zoomy.json";

export const pair = (fn) => [fn(-1), fn(1)];
export const st = (ink, w = 5) => `stroke="${ink}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"`;
// 선에 외곽선을 두른 굵은 선(팔·다리·소매)
export const tube = (d, color, w, ink) =>
  `<path d="${d}" fill="none" stroke="${ink}" stroke-width="${w + 9}" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${color}" stroke-width="${w}" stroke-linecap="round"/>`;
export const eyesOpen = (ink, dx, y, rx, ry, white = true) => pair((s) => {
  const x = s * dx;
  return (white ? `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="#fff" ${st(ink, 4)}/>` : "")
    + `<ellipse cx="${x}" cy="${y + (white ? 3 : 0)}" rx="${white ? rx * 0.62 : rx}" ry="${white ? ry * 0.68 : ry}" fill="${ink}"/>`
    + `<circle cx="${x + rx * 0.22}" cy="${y - ry * 0.25}" r="${Math.max(2.5, rx * 0.26)}" fill="#fff"/>`;
}).join("");
export const eyesHappy = (ink, dx, y, w, sw = 7) =>
  pair((s) => `<path d="M${s * dx - w},${y + 4} Q${s * dx},${y - w} ${s * dx + w},${y + 4}" fill="none" ${st(ink, sw)}/>`).join("");
export const mouths = (ink, y, k = 1) => {
  const g = (s) => `<g transform="translate(0,${y}) scale(${k})">${s}</g>`;
  return {
    closed: g(`<path d="M-26,-6 Q0,14 26,-6" fill="none" ${st(ink, 6)}/>`),
    small: g(`<path d="M-19,-4 Q0,18 19,-4 Q0,3 -19,-4 Z" fill="#8a2f38" ${st(ink)}/>`),
    o: g(`<ellipse cx="0" cy="6" rx="12" ry="15" fill="#8a2f38" ${st(ink)}/>`),
    wide: g(`<path d="M-28,-6 H28 Q24,28 0,29 Q-24,28 -28,-6 Z" fill="#8a2f38" ${st(ink)}/><path d="M-13,22 Q0,10 13,22 Q0,32 -13,22 Z" fill="#ee7f7a"/>`),
  };
};
export const brows = (ink, dx, y, w = 16) =>
  pair((s) => `<path d="M${s * dx - w},${y + 3} Q${s * dx},${y - 8} ${s * dx + w},${y + 3}" fill="none" ${st(ink, 7)}/>`).join("");
// 부품 캐릭터 공통: 검은 팔다리 + 흰 장갑 + 신발
const INK = "#1f2d3d";
// 운동화(발목 테·흰 코·흰 밑창·끈). skate 면 바퀴를 단다
export const sneaker = (color, ink = INK, skate = false) =>
  `<g transform="translate(0,${skate ? -12 : 0})"><path d="M-21,-28 Q-6,-37 8,-29 Q17,-20 30,-19 Q46,-15 45,-3 L-23,-3 Q-27,-20 -21,-28 Z" fill="${color}" ${st(ink, 4)}/><path d="M26,-19 Q46,-15 45,-3 H20 Q19,-13 26,-19 Z" fill="#fff" ${st(ink, 3)}/>`
  + `<rect x="-25" y="-7" width="72" height="11" rx="5.5" fill="#fbfaf6" ${st(ink, 3.5)}/><path d="M-3,-29 l13,6 M1,-23 l13,6 M7,-17 l11,4" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/><ellipse cx="-7" cy="-31" rx="15" ry="6" fill="#fff" ${st(ink, 3.5)}/></g>`
  + (skate ? [-16, 8, 32].map((x) => `<circle cx="${x}" cy="-3" r="10" fill="#f0a23a" ${st(ink, 4)}/><circle cx="${x}" cy="-3" r="3" fill="${ink}"/>`).join("") : "");
export const tubeLeg = (len, shoe, limb = "#3d424c", skate = false) => pair((s) => tube(`M0,0 Q${s * 5},${len * 0.45} 0,${len - 28}`, limb, 12, INK)
  + `<g transform="translate(0,${len}) scale(${s},1)">${sneaker(shoe, INK, skate)}</g>`);
// 손가락 세 개와 엄지가 있는 장갑. (0,0) = 손목
export const gloveHand = (color, s, ink = INK) => `<g transform="scale(${-s},1)"><path d="M-12,3 Q-23,14 -20,28 Q-21,41 -12,37 Q-10,49 -1,43 Q5,50 10,40 Q20,41 17,28 Q29,31 26,20 Q22,9 13,3 Z" fill="${color}" ${st(ink, 4)}/>`
  + `<path d="M-10,27 L-11,37 M0,29 V42 M9,27 L10,39" fill="none" ${st(ink, 3)}/><ellipse cx="0" cy="2" rx="15" ry="7" fill="${color}" ${st(ink, 4)}/></g>`;
// pose: down(늘어뜨림) · hips(허리에 손). muscle 색을 주면 알통 팔
export const tubeArm = (k = 1, pose = "down", glove = "#fff", limb = "#3d424c", muscle = null) => pair((s) => {
  const d = pose === "hips" ? `M0,0 Q${s * 56 * k},${8 * k} ${s * 52 * k},${36 * k} Q${s * 48 * k},${56 * k} ${s * 20 * k},${62 * k}` : `M0,0 Q${s * 40 * k},${14 * k} ${s * 34 * k},${72 * k}`;
  const hand = pose === "hips" ? `translate(${s * 17 * k},${62 * k}) rotate(${s * 68})` : `translate(${s * 34 * k},${74 * k}) rotate(${-s * 8})`;
  const big = muscle ? tube(`M0,0 Q${s * 34 * k},${2 * k} ${s * 46 * k},${28 * k}`, muscle, 30, INK) + `<path d="M${s * 14 * k},${-6 * k} q${s * 20 * k},${-2 * k} ${s * 28 * k},${18 * k}" fill="none" ${st("#fff", 5)} opacity="0.55"/>` : "";
  return tube(d, limb, 12, INK) + big + `<g transform="${hand} scale(${k})">${gloveHand(glove, s)}</g>`;
});

// 사람·곰의 눈: 흰자 + 갈색 눈동자 + 동공 + 반짝임 (lash: 윗눈꺼풀 선)
export const irisEyes = (ink, dx, y, rx, ry, iris, lash = 5) => pair((s) => {
  const x = s * dx;
  return `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="#fff" ${st(ink, 3)}/><ellipse cx="${x}" cy="${y + 2}" rx="${rx * 0.72}" ry="${ry * 0.82}" fill="${iris}"/>`
    + `<ellipse cx="${x}" cy="${y + 3}" rx="${rx * 0.4}" ry="${ry * 0.48}" fill="#1b100c"/><circle cx="${x + rx * 0.26}" cy="${y - ry * 0.28}" r="${rx * 0.26}" fill="#fff"/><circle cx="${x - rx * 0.28}" cy="${y + ry * 0.36}" r="${rx * 0.12}" fill="#fff"/>`
    + `<path d="M${x - rx - 1},${y - ry * 0.35} Q${x},${y - ry - 7} ${x + rx + 1},${y - ry * 0.35}" fill="none" ${st(ink, lash)}/>`;
}).join("");
const line = (d, c, w) => `<path d="${d}" fill="none" ${st(c, w)}/>`;
const fill = (d, f, ink, w = 4) => `<path d="${d}" fill="${f}" ${st(ink, w)}/>`;

// ── 푸우쌤: 겨자색 니트 비니 · 둥근 뿔테 안경 · 청록 후디와 목에 건 헤드폰 · 올리브 카고바지
const B = "#3d2417", FUR = "#b9763a", CREAM = "#f0cc96", HOOD = "#4f8796", DHOOD = "#3b6c7a", OLIVE = "#837447";
const pooh = {
  dims: { legX: 48, hipY: -122, shoulderX: 84, shoulderY: -250, neckY: -264, eyeY: -108 },
  legs: pair((sd) => fill("M-40,-10 H40 Q44,40 36,88 Q0,98 -34,88 Q-44,40 -40,-10 Z", OLIVE, B, 5)
    + `<g transform="translate(${sd * 24},0)">` + fill("M-17,24 H17 L15,60 Q0,66 -15,60 Z", "#746640", B, 3) + fill("M-19,20 H19 V34 Q0,40 -19,34 Z", "#8d7e50", B, 3) + `</g>`
    + line("M-30,82 Q0,92 30,82", "#5f5232", 4) + line(`M${-sd * 12},0 q${sd * 8},22 ${sd * 2},44`, "#5f5232", 3)
    + `<g transform="translate(0,122) scale(${sd},1)">` + fill("M-34,-10 Q-36,-38 -2,-37 Q22,-36 34,-22 Q54,-20 53,-4 Q52,2 40,2 H-24 Q-34,2 -34,-10 Z", "#f6eeda", B, 5)
    + fill("M-33,-12 Q-32,-32 -12,-35 L-6,-12 Z", "#3f8288", B, 3) + fill("M-6,-12 Q14,-6 22,-22 L34,-20 Q30,-4 -6,-6 Z", "#e2a13a", B, 3)
    + line("M-4,-32 L12,-24 M2,-38 L18,-30", "#fff", 5) + line("M-31,-7 H50", "#d9cdb0", 5) + `</g>`),
  torso: fill("M-66,-276 Q0,-296 66,-276 Q104,-240 106,-180 Q110,-130 102,-106 Q0,-90 -102,-106 Q-110,-130 -106,-180 Q-104,-240 -66,-276 Z", HOOD, B, 5)
    + fill("M-102,-128 Q0,-112 102,-128 L102,-106 Q0,-90 -102,-106 Z", DHOOD, B, 4) + line("M-84,-118 v16 M-60,-114 v16 M-36,-112 v16 M-12,-111 v16 M12,-111 v16 M36,-112 v16 M60,-114 v16 M84,-118 v16", "#2f5763", 3)
    + fill("M-70,-130 L-46,-184 H46 L70,-130 Q0,-118 -70,-130 Z", "#57909f", B, 4) + line("M-46,-184 Q-42,-148 -68,-134 M46,-184 Q42,-148 68,-134", B, 3)
    + line("M-70,-236 q10,24 4,46 M72,-232 q-10,20 -4,40 M-88,-170 q16,6 22,22 M90,-166 q-18,4 -24,22 M-40,-258 q6,14 -4,28 M46,-256 q-4,14 8,26", DHOOD, 5) + line("M-86,-222 q8,-22 24,-34", "#7fb0bd", 6),
  arms: pair((sd) => tube(`M0,0 Q${sd * 40},36 ${sd * 32},94`, HOOD, 44, B) + tube(`M${sd * 34},80 L${sd * 32},96`, DHOOD, 40, B)
    + fill(`M${sd * 14},108 Q${sd * 8},138 ${sd * 30},146 Q${sd * 54},142 ${sd * 50},112 Q${sd * 32},102 ${sd * 14},108 Z`, FUR, B, 5) + line(`M${sd * 26},142 v-12 M${sd * 39},141 v-12`, B, 3)),
  head: pair((sd) => `<circle cx="${sd * 90}" cy="-184" r="32" fill="${FUR}" ${st(B)}/><circle cx="${sd * 91}" cy="-185" r="17" fill="#d9a066"/>`).join("")
    + fill("M0,-206 Q-84,-208 -106,-128 Q-126,-86 -112,-52 Q-86,-6 0,-4 Q86,-6 112,-52 Q126,-86 106,-128 Q84,-208 0,-206 Z", FUR, B, 5)
    + `<ellipse cx="0" cy="-52" rx="62" ry="45" fill="${CREAM}"/>` + pair((sd) => line(`M${sd * 66},-134 q${-sd * 22},-12 ${-sd * 44},0`, "#6a3f1e", 8)).join("")
    + fill("M-24,-82 Q0,-94 24,-82 Q22,-62 0,-58 Q-22,-62 -24,-82 Z", B, B, 3) + `<ellipse cx="-8" cy="-80" rx="8" ry="4" fill="#fff" opacity="0.45"/>` + line("M0,-58 V-46", B, 5)
    + fill("M-108,-140 Q-112,-214 -62,-246 Q0,-276 62,-246 Q112,-214 108,-140 Q0,-168 -108,-140 Z", "#e2a233", B, 5)
    + line("M-70,-236 Q-84,-206 -82,-172 M-34,-254 Q-44,-220 -42,-180 M0,-260 V-184 M34,-254 Q44,-220 42,-180 M70,-236 Q84,-206 82,-172", "#c4871f", 5)
    + fill("M-112,-150 Q0,-190 112,-150 L108,-122 Q0,-158 -108,-122 Z", "#edb548", B, 5) + line("M-88,-154 l3,24 M-58,-163 l2,24 M-28,-168 v24 M2,-170 v24 M32,-168 l-1,24 M62,-163 l-2,24 M90,-153 l-3,23", "#c4871f", 4)
    + pair((sd) => `<circle cx="${sd * 43}" cy="-106" r="35" fill="#fff" fill-opacity="0.12" ${st("#6e3f22", 9)}/>` + line(`M${sd * 78},-110 L${sd * 104},-116`, "#6e3f22", 7) + line(`M${sd * 60},-130 q${sd * 8},6 ${sd * 11},15`, "#fff", 4)).join("") + line("M-9,-110 Q0,-118 9,-110", "#6e3f22", 7)
    + pair((sd) => line(`M${sd * 24},24 q${sd * 3},24 ${sd * 1},52`, B, 9) + line(`M${sd * 24},24 q${sd * 3},24 ${sd * 1},52`, "#e8eee9", 4) + `<rect x="${sd * 25 - 4}" y="72" width="8" height="16" rx="3" fill="#cfd8d3" ${st(B, 3)}/>`).join(""),
  eyesOpen: irisEyes(B, 43, -106, 17, 19, "#7a4a26"),
  eyesHappy: eyesHappy(B, 43, -105, 17),
  yoke: pair((sd) => `<ellipse cx="${sd * 74}" cy="-240" rx="20" ry="24" fill="${HOOD}"/>`).join(""),
  mouths: { ...mouths(B, -36, 0.72), closed: fill("M-30,-44 Q-24,-26 0,-44 Q24,-26 30,-44", "none", B, 5) + line("M-36,-48 l8,6 M36,-48 l-8,6", B, 4) },
};

// ── 하린쌤: 턱선 단발 · 흰 반팔티 · 초록 앞치마와 공구주머니 · 청바지 · 흰 운동화
const H = "#43261b", SKIN = "#f8cda4", HAIR = "#4a2b20", APRON = "#93bb7b", ADARK = "#62894f", JEAN = "#557a9c";
const harin = {
  dims: { legX: 27, hipY: -196, shoulderX: 56, shoulderY: -322, neckY: -340, eyeY: -86 },
  legs: pair((sd) => fill("M-22,-8 H22 Q21,80 17,160 H-17 Q-22,80 -22,-8 Z", JEAN, H) + line(`M${sd * 4},10 q${-sd * 5},70 0,130`, "#416382", 3)
    + fill("M-20,148 H20 L21,170 H-21 Z", "#7a9cba", H) + fill("M-11,170 H11 V180 H-11 Z", SKIN, H, 3)
    + `<g transform="translate(0,196) scale(${sd},1)">` + fill("M-21,-8 Q-22,-28 0,-27 Q14,-27 24,-17 Q39,-15 38,-3 Q37,2 27,2 H-13 Q-21,2 -21,-8 Z", "#fbfaf5", H) + line("M-4,-24 l12,6 M2,-27 l12,6", "#b9b4a6", 3) + line("M-19,-4 H36", "#9cc48a", 4) + `</g>`),
  torso: fill("M-14,-350 H14 V-316 Q0,-308 -14,-316 Z", SKIN, H)
    + fill("M-18,-330 Q-50,-328 -58,-312 Q-50,-260 -48,-190 H48 Q50,-260 58,-312 Q50,-328 18,-330 Q0,-312 -18,-330 Z", "#fdfcf7", H)
    + fill("M-32,-324 L-40,-270 H40 L32,-324 L21,-326 L27,-282 H-27 L-21,-326 Z", APRON, H)
    + fill("M-42,-278 H42 Q48,-200 62,-112 Q0,-100 -62,-112 Q-48,-200 -42,-278 Z", APRON, H)
    + fill("M-24,-266 H24 V-236 Q0,-228 -24,-236 Z M-34,-178 H32 L34,-132 Q0,-124 -36,-132 Z", "none", ADARK, 3)
    + `<circle cx="-32" cy="-276" r="5" fill="#cdbb7e" ${st(H, 2)}/><circle cx="32" cy="-276" r="5" fill="#cdbb7e" ${st(H, 2)}/>`
    + line("M-44,-224 Q0,-210 48,-204", H, 14) + line("M-44,-224 Q0,-210 48,-204", "#cbbd8e", 8)
    + line("M31,-214 v-26", "#9aa5ae", 8) + fill("M23,-254 q-4,14 8,14 q12,0 8,-14 l-4,8 h-8 Z", "#b9c2ca", H, 3) + line("M50,-212 v-22", "#9aa5ae", 5) + fill("M45,-258 h11 v24 h-11 Z", "#c96a2e", H, 3)
    + fill("M19,-218 H63 L60,-176 Q41,-166 22,-176 Z", "#bdb08a", H) + line("M23,-208 H59", "#9b8f68", 3),
  arms: pair((sd) => tube(`M${sd * 3},6 Q${sd * 24},60 ${sd * 24},126`, SKIN, 19, H) + fill(`M${-sd * 8},-10 Q${sd * 18},-10 ${sd * 24},36 Q${sd * 10},46 ${-sd * 4},40 Z`, "#fdfcf7", H)
    + fill(`M${sd * 15},126 Q${sd * 8},146 ${sd * 18},157 Q${sd * 22},162 ${sd * 26},155 L${sd * 30},158 Q${sd * 37},156 ${sd * 35},142 L${sd * 33},126 Z`, SKIN, H) + line(`M${sd * 15},136 q${-sd * 7},8 ${-sd * 3},14`, H, 4)),
  head: fill("M0,-202 Q-98,-204 -98,-98 Q-96,-40 -106,-6 Q-92,16 -56,6 Q-40,-20 -44,-50 L44,-50 Q40,-20 56,6 Q92,16 106,-6 Q96,-40 98,-98 Q98,-204 0,-202 Z", HAIR, H)
    + pair((sd) => `<ellipse cx="${sd * 72}" cy="-74" rx="11" ry="17" fill="${SKIN}" ${st(H, 4)}/>`).join("")
    + fill("M-70,-112 Q-74,-52 -44,-22 Q-22,0 0,2 Q22,0 44,-22 Q74,-52 70,-112 Q56,-168 0,-168 Q-56,-168 -70,-112 Z", SKIN, H)
    + fill("M-82,-84 Q-94,-182 0,-188 Q94,-182 82,-84 Q70,-92 66,-128 Q44,-112 20,-118 Q26,-132 24,-146 Q4,-108 -36,-112 Q-20,-124 -18,-138 Q-40,-112 -68,-116 Q-70,-100 -82,-84 Z", HAIR, H, 3)
    + line("M-60,-172 Q-86,-140 -86,-60 M62,-170 Q86,-138 88,-60 M10,-186 Q34,-168 52,-138", "#6d4333", 5) + line("M-74,-150 Q-94,-100 -92,-30 M78,-146 Q94,-96 92,-26 M-20,-184 Q-52,-168 -66,-140 M28,-180 Q58,-166 72,-132 M-96,-8 q18,12 36,6 M96,-8 q-18,12 -36,6", "#7a4c38", 3) + line("M-58,-166 Q-30,-190 8,-186", "#9a6a52", 7)
    + pair((sd) => line(`M${sd * 46},-112 Q${sd * 31},-121 ${sd * 17},-113`, H, 5)).join("")
    + pair((sd) => `<ellipse cx="${sd * 48}" cy="-54" rx="14" ry="8" fill="#ef9a86" opacity="0.55"/>`).join("") + line("M1,-66 q-6,12 5,13", "#c98f68", 3),
  eyesOpen: irisEyes(H, 31, -86, 15, 17, "#6b3d24", 6) + pair((sd) => line(`M${sd * 45},-93 l${sd * 8},-6`, H, 4)).join(""),
  eyesHappy: eyesHappy(H, 31, -84, 15, 6),
  mouths: { ...mouths(H, -30, 0.6), closed: fill("M-18,-34 Q0,-20 18,-34", "none", "#8e3b36", 5) },
};

// ── 톱니네 막내: 노란 작은 톱니 · 뒤로 쓴 파란 모자 · 파란 운동화
const teeth = Array.from({ length: 10 }, (_, i) => i * 36).map((a) => `<rect x="-17" y="-104" width="34" height="34" rx="9" fill="#f6c945" ${st(INK)} transform="rotate(${a + 18})"/>`).join("");
const gearSmall = {
  dims: { legX: 26, hipY: -84, shoulderX: 74, shoulderY: -172, neckY: -172, eyeY: -14 },
  legs: tubeLeg(84, "#4a94cc"),
  torso: "",
  arms: tubeArm(0.72),
  head: teeth + `<circle r="84" fill="#f6c945" ${st(INK)}/><circle r="63" fill="#fbda6e" ${st("#c99b23", 4)}/>`
    + `<path d="M-58,-62 Q-54,-126 6,-124 Q62,-124 62,-62 Q2,-80 -58,-62 Z" fill="#3f7fc4" ${st(INK)}/><path d="M48,-76 Q96,-82 100,-60 Q76,-52 54,-62 Z" fill="#336aa8" ${st(INK)}/><rect x="-20" y="-80" width="40" height="14" rx="6" fill="#e2b85a" ${st(INK, 4)}/>`
    + pair((s) => `<ellipse cx="${s * 42}" cy="12" rx="11" ry="7" fill="#f08a6c" opacity="0.6"/>`).join(""),
  eyesOpen: eyesOpen(INK, 23, -14, 16, 20),
  eyesHappy: eyesHappy(INK, 23, -12, 16),
  mouths: mouths(INK, 24, 0.75),
};

// ── 판판이: 구멍 뚫린 네모 프레임 · 빨간 운동화
const holes = [-90, -45, 0, 45, 90].flatMap((x) => [-90, -45, 0, 45, 90].map((y) => [x, y]))
  .filter(([x, y]) => Math.abs(x) === 90 || Math.abs(y) === 90)
  .map(([x, y]) => `<circle cx="${x}" cy="${y}" r="11" fill="#fbf6e6" ${st("#4b5866", 4)}/>`).join("");
const plato = {
  dims: { legX: 40, hipY: -86, shoulderX: 108, shoulderY: -180, neckY: -186, eyeY: -20 },
  legs: tubeLeg(86, "#d9463f"),
  torso: "",
  arms: tubeArm(1),
  head: `<rect x="-118" y="-118" width="236" height="236" rx="18" fill="#b4bec8" ${st(INK, 6)}/><path d="M-106,10 L14,-106 H56 L-106,56 Z" fill="#fff" opacity="0.35"/>`
    + holes + brows(INK, 38, -52),
  eyesOpen: eyesOpen(INK, 36, -18, 21, 25),
  eyesHappy: eyesHappy(INK, 36, -16, 20, 9),
  mouths: mouths(INK, 30, 1),
};

// ── 승원이: 뒤로 쓴 빨간 야구모자 · 볼 반창고 · 회색 후디 · 검정 조거팬츠 · 빨간 하이탑
const K = "#2a1e22", GRAY = "#9ca2aa", DGRAY = "#818891", PANT = "#2f3036";
const seungwon = {
  dims: { legX: 33, hipY: -156, shoulderX: 58, shoulderY: -266, neckY: -280, eyeY: -96 },
  legs: pair((sd) => fill("M-30,-8 H30 Q34,60 24,112 Q20,124 16,128 H-18 Q-30,108 -30,80 Z", PANT, K) + line(`M${sd * 10},66 q${-sd * 14},8 ${-sd * 20},24 M${-sd * 4},10 q${sd * 8},24 ${sd * 2},46`, "#4a4c55", 4)
    + fill("M-19,116 H19 V132 H-19 Z", "#26272c", K, 3)
    + `<g transform="translate(0,156) scale(${sd},1)">` + fill("M-24,-10 V-30 Q-8,-36 8,-30 L20,-20 Q43,-16 42,-4 Q41,3 30,3 H-16 Q-24,3 -24,-10 Z", "#d63a36", K)
    + fill("M22,-18 Q43,-14 42,-4 Q41,2 30,2 H18 Z", "#fbfaf5", K, 3) + line("M-22,-5 H40", "#fbfaf5", 7) + line("M-6,-28 L10,-22 M-2,-22 L14,-16 M2,-16 L18,-10", "#fff", 4) + `<circle cx="-12" cy="-19" r="6" fill="#fbfaf5"/></g>`),
  torso: fill("M-11,-290 H11 L0,-266 Z", "#fdfcf7", K, 3)
    + fill("M-50,-280 Q-30,-292 -14,-288 L0,-270 L14,-288 Q30,-292 50,-280 Q68,-262 68,-214 Q70,-170 64,-148 Q0,-134 -64,-148 Q-70,-170 -68,-214 Q-68,-262 -50,-280 Z", GRAY, K, 5)
    + fill("M-34,-290 Q-30,-258 0,-266 Q30,-258 34,-290 Q18,-282 14,-288 L0,-272 L-14,-288 Q-18,-282 -34,-290 Z", "#b3b9c0", K, 3)
    + fill("M-63,-166 Q0,-154 63,-166 L64,-148 Q0,-134 -64,-148 Z", DGRAY, K, 3) + fill("M-42,-170 L-30,-204 H30 L42,-170 Q0,-162 -42,-170 Z", "none", K, 3)
    + pair((sd) => line(`M${sd * 13},-266 q${sd * 4},26 ${sd * 1},48`, K, 8) + line(`M${sd * 13},-266 q${sd * 4},26 ${sd * 1},48`, "#e9ebee", 3)).join("") + line("M-52,-240 q10,18 4,36 M52,-236 q-9,16 -3,32", DGRAY, 4),
  arms: pair((sd) => tube(`M0,0 Q${sd * 34},42 ${sd * 26},98`, GRAY, 28, K) + tube(`M${sd * 28},86 L${sd * 26},99`, DGRAY, 25, K)
    + fill(`M${sd * 15},106 Q${sd * 10},128 ${sd * 20},140 Q${sd * 25},146 ${sd * 29},138 L${sd * 34},140 Q${sd * 42},136 ${sd * 38},122 L${sd * 37},106 Z`, "#eab287", K) + line(`M${sd * 16},118 q${-sd * 8},8 ${-sd * 2},14`, K, 4)),
  head: pair((sd) => `<ellipse cx="${sd * 78}" cy="-86" rx="14" ry="20" fill="#efbb8c" ${st(K, 4)}/>` + line(`M${sd * 78},-94 q${sd * 6},8 0,16`, "#b9805a", 3)).join("")
    + fill("M-74,-128 Q-80,-60 -54,-30 Q-30,-2 0,0 Q30,-2 54,-30 Q80,-60 74,-128 Q60,-178 0,-178 Q-60,-178 -74,-128 Z", "#f4c494", K)
    + fill("M-80,-92 Q-94,-160 -58,-172 H58 Q94,-160 80,-92 Q70,-108 66,-134 Q44,-120 26,-138 Q18,-116 -2,-112 Q2,-126 -2,-138 Q-16,-116 -40,-118 Q-30,-130 -32,-140 Q-48,-122 -68,-128 Q-68,-108 -80,-92 Z", "#241815", K, 3)
    + fill("M62,-176 Q124,-168 132,-124 Q106,-124 76,-146 Z", "#b12f2c", K)
    + fill("M-84,-144 Q-88,-216 0,-220 Q88,-216 84,-144 Q62,-158 34,-158 Q30,-182 0,-182 Q-30,-182 -34,-158 Q-62,-158 -84,-144 Z", "#da423c", K, 5)
    + fill("M-34,-158 Q-30,-184 0,-184 Q30,-184 34,-158 Q16,-168 8,-150 L2,-166 L-10,-148 L-12,-166 Z", "#241815", K, 3)
    + fill("M-36,-162 H36 V-150 Q0,-156 -36,-150 Z", "#c73732", K, 3) + `<circle cx="-12" cy="-156" r="2.5" fill="#f4d9d6"/><circle cx="0" cy="-157" r="2.5" fill="#f4d9d6"/><circle cx="12" cy="-156" r="2.5" fill="#f4d9d6"/><ellipse cx="0" cy="-220" rx="10" ry="6" fill="#b12f2c" ${st(K, 3)}/>`
    + line("M-56,-200 Q-30,-214 -8,-214", "#ee7a72", 5)
    + pair((sd) => line(`M${sd * 52},-121 Q${sd * 36},-132 ${sd * 18},-124`, K, 7)).join("")
    + line("M-2,-74 q-6,10 6,11", "#c58a64", 4) + `<g transform="rotate(-42 52 -56)"><rect x="36" y="-63" width="34" height="14" rx="7" fill="#f6dcb0" ${st("#8a5a36", 3)}/><rect x="47" y="-63" width="12" height="14" fill="#eecb95"/></g>`,
  eyesOpen: irisEyes(K, 34, -96, 16, 18, "#5a3220", 5),
  eyesHappy: eyesHappy(K, 34, -94, 16, 7),
  yoke: pair((sd) => `<ellipse cx="${sd * 51}" cy="-261" rx="12" ry="16" fill="${GRAY}"/>`).join(""),
  mouths: { ...mouths(K, -38, 0.7), closed: fill("M-32,-50 Q0,-44 32,-52 Q28,-20 0,-20 Q-26,-22 -32,-50 Z", "#fff", K, 4) + line("M-26,-36 Q0,-30 27,-37", "#d8ccc8", 3) },
};

// ── 푸우쌤 외출복: 야구점퍼
const poohB = {
  ...pooh,
  yoke: "",
  torso: fill("M-66,-276 Q0,-296 66,-276 Q104,-240 106,-180 Q110,-130 102,-106 Q0,-90 -102,-106 Q-110,-130 -106,-180 Q-104,-240 -66,-276 Z", "#2f5f6b", B, 5)
    + fill("M-30,-282 Q0,-258 30,-282 L26,-102 H-26 Z", "#f4ead2", B) + fill("M-102,-128 Q-64,-122 -28,-118 L-27,-100 Q-68,-100 -102,-106 Z M102,-128 Q64,-122 28,-118 L27,-100 Q68,-100 102,-106 Z", "#e2a233", B, 4)
    + pair((sd) => line(`M${sd * 31},-274 L${sd * 27},-106`, "#e2a233", 8) + line(`M${sd * 56},-176 l${sd * 22},26`, B, 4) + `<circle cx="${sd * 15}" cy="-190" r="6" fill="#c9a45a" ${st(B, 2)}/>`).join(""),
  arms: pooh.arms.map((a) => a.replaceAll(`stroke="${HOOD}"`, 'stroke="#f4ead2"').replaceAll(`stroke="${DHOOD}"`, 'stroke="#e2a233"')),
};

// 주머니에 손을 넣은 자세. 팔을 들 때는 원래 팔(upArms)을 쓴다
pooh.upArms = pooh.arms;
pooh.arms = [pooh.arms[0], tube("M0,0 Q46,30 32,70 Q26,82 12,88", HOOD, 44, B) + line("M26,66 Q4,86 14,108", B, 5)];
poohB.upArms = poohB.arms;
poohB.arms = [poohB.arms[0], tube("M0,0 Q46,34 38,72 Q30,96 2,104", "#f4ead2", 44, B) + tube("M16,100 L0,105", "#e2a233", 38, B) + line("M-6,86 L-16,122", B, 5)];
seungwon.upArms = seungwon.arms;
seungwon.arms = [tube("M0,0 Q-40,42 -30,84 Q-24,102 -2,112", GRAY, 28, K) + tube("M-12,104 L-1,113", DGRAY, 25, K) + line("M-12,126 L12,108", K, 5), seungwon.arms[1]];
pooh.posed = [false, true]; poohB.posed = [false, true]; seungwon.posed = [true, false];

zoomy.upArms = tubeArm(1);
zoomy.arms = tubeArm(1, "hips");
zoomy.posed = [true, true];
zoomy.legs = tubeLeg(-zoomy.dims.hipY, "#eef1f4");

// ── 시트용: 눈썹 분리 · 옆·뒤 모습
const splitBrow = (ch, svg, ink, dx, y, w) => { ch.head = ch.head.replace(svg, ""); ch.brow = { svg, ink, dx, y, w }; };
splitBrow(pooh, pair((sd) => line(`M${sd * 66},-134 q${-sd * 22},-12 ${-sd * 44},0`, "#6a3f1e", 8)).join(""), "#6a3f1e", 44, -138, 20);
splitBrow(harin, pair((sd) => line(`M${sd * 46},-112 Q${sd * 31},-121 ${sd * 17},-113`, H, 5)).join(""), H, 31, -115, 13);
splitBrow(seungwon, pair((sd) => line(`M${sd * 52},-121 Q${sd * 36},-132 ${sd * 18},-124`, K, 7)).join(""), K, 35, -126, 16);
poohB.head = pooh.head; poohB.brow = pooh.brow;
const zBrow = '<path d="M-52,-132 Q-38,-146 -20,-137 M20,-137 Q38,-146 52,-132" fill="none" stroke="#1f2d3d" stroke-width="10" stroke-linecap="round"/>';
const zoomyC = { ...zoomy, torso: "" };
splitBrow(zoomyC, zBrow, INK, 36, -137, 16);
splitBrow(plato, brows(INK, 38, -52), INK, 38, -54, 16);

// 뒤에서 본 머리(사람·곰). 몸통은 옷 색 실루엣으로 그린다
pooh.backColor = HOOD; poohB.backColor = "#2f5f6b"; harin.backColor = "#fdfcf7"; seungwon.backColor = GRAY;
pooh.backHead = pair((sd) => `<circle cx="${sd * 90}" cy="-184" r="32" fill="${FUR}" ${st(B)}/>`).join("")
  + fill("M0,-206 Q-84,-208 -106,-128 Q-132,-70 -108,-44 Q-70,-4 0,-4 Q70,-4 108,-44 Q132,-70 106,-128 Q84,-208 0,-206 Z", FUR, B, 5)
  + fill("M-108,-124 Q-114,-214 -62,-246 Q0,-276 62,-246 Q114,-214 108,-124 Q0,-152 -108,-124 Z", "#e2a233", B, 5)
  + line("M-60,-242 Q-72,-200 -70,-140 M0,-262 V-146 M60,-242 Q72,-200 70,-140", "#c4871f", 5) + fill("M-112,-136 Q0,-168 112,-136 L106,-106 Q0,-134 -106,-106 Z", "#edb548", B, 5)
  + fill("M-62,-20 Q0,14 62,-20 Q56,52 0,58 Q-56,52 -62,-20 Z", "#3b6c7a", B, 4);
poohB.backHead = pooh.backHead.replace('fill="#3b6c7a"', 'fill="#e2a233"');
harin.backHead = fill("M0,-202 Q-98,-204 -98,-98 Q-96,-40 -106,-6 Q-60,26 0,14 Q60,26 106,-6 Q96,-40 98,-98 Q98,-204 0,-202 Z", HAIR, H)
  + line("M-50,-180 Q-82,-110 -78,-8 M0,-196 Q-8,-90 -2,4 M52,-178 Q84,-108 78,-6 M-24,-190 Q-46,-110 -40,2 M26,-190 Q48,-110 42,2", "#6d4333", 5);
seungwon.backHead = pair((sd) => `<ellipse cx="${sd * 78}" cy="-86" rx="14" ry="20" fill="#efbb8c" ${st(K, 4)}/>`).join("")
  + fill("M-76,-136 Q-84,-60 -44,-22 Q0,4 44,-22 Q84,-60 76,-136 Z", "#241815", K, 4)
  + fill("M-84,-128 Q-88,-216 0,-220 Q88,-216 84,-128 Q0,-156 -84,-128 Z", "#da423c", K, 5) + line("M0,-220 V-146 M-46,-208 Q-58,-180 -56,-140 M46,-208 Q58,-180 56,-140", "#b12f2c", 4)
  + fill("M-48,-10 Q0,22 48,-10 Q40,40 0,44 Q-40,40 -48,-10 Z", "#818891", K, 4);
for (const h of [pooh, poohB, harin, seungwon]) h.human = true;
harin.flatHead = seungwon.flatHead = true;   // 사람 얼굴의 턱 그늘은 수염처럼 보인다

// ── 사람·곰 옆얼굴(오른쪽을 봄). 눈·입·눈썹이 한쪽만 있는 별도 그림
const profileFace = (ink, ex, ey, rx, ry, iris, mx, my, mk, closed, bw, by) => {
  const at = (x, html) => `<g transform="translate(${x},0) scale(0.8,1)">${html}</g>`;
  const m = mouths(ink, my, mk);
  if (closed) m.closed = `<g transform="translate(0,${my}) scale(${mk})"><path d="M-22,-4 Q0,14 22,-8" fill="none" ${st(ink, 6)}/></g>`;
  return {
    eyesOpen: at(ex, irisEyes(ink, 0, ey, rx, ry, iris)),
    eyesHappy: at(ex, eyesHappy(ink, 0, ey + 1, rx, 6)),
    mouths: Object.fromEntries(Object.entries(m).map(([k, v]) => [k, at(mx, v)])),
    brow: { ink, dx: 0, y: by, w: bw, svg: at(ex, line(`M${-bw},${by + 2} Q0,${by - 7} ${bw},${by + 3}`, ink, 6)), at: ex },
  };
};
const earBear = fill("M-52,-168 a32,32 0 1,0 -28,-50 a32,32 0 0,0 28,50 Z", FUR, B, 5);
const bearSide = (cup) => `<circle cx="-58" cy="-190" r="32" fill="${FUR}" ${st(B)}/><circle cx="-56" cy="-190" r="16" fill="#d9a066"/>`
  + fill("M-4,-206 Q-92,-204 -104,-110 Q-108,-24 -16,-6 Q60,-4 86,-34 Q124,-38 122,-66 Q118,-92 92,-96 Q94,-190 -4,-206 Z", FUR, B, 5)
  + fill("M54,-84 Q104,-96 120,-66 Q122,-38 88,-30 Q56,-28 50,-52 Z", CREAM, CREAM, 2) + fill("M104,-84 Q126,-82 124,-68 Q112,-60 102,-70 Z", B, B, 3)
  + `<circle cx="48" cy="-106" r="33" fill="#fff" fill-opacity="0.12" ${st("#6e3f22", 9)}/>` + line("M16,-110 L-52,-126", "#6e3f22", 7)
  + fill("M-106,-132 Q-112,-214 -58,-246 Q0,-276 58,-246 Q104,-214 100,-140 Q0,-168 -106,-132 Z", "#e2a233", B, 5)
  + line("M-56,-240 Q-72,-200 -70,-150 M-10,-260 Q-16,-210 -14,-160 M38,-254 Q42,-210 40,-160", "#c4871f", 5)
  + fill("M-110,-144 Q-6,-184 106,-152 L102,-122 Q-6,-154 -104,-114 Z", "#edb548", B, 5);
const bearTorso = (main, hem, deco = "") => fill("M-30,-282 Q40,-292 64,-250 Q86,-200 80,-108 Q10,-90 -66,-108 Q-78,-220 -30,-282 Z", main, B, 5) + fill("M-68,-128 Q10,-112 80,-128 L80,-108 Q10,-90 -66,-108 Z", hem, B, 4) + deco;
pooh.sideView = { head: bearSide("#3c6f6a"), torso: bearTorso(HOOD, DHOOD, fill("M16,-130 L34,-182 H70 L78,-130 Z", "#57909f", B, 4)), ...profileFace(B, 48, -106, 17, 19, "#7a4a26", 80, -36, 0.55, true, 20, -136) };
poohB.sideView = { ...pooh.sideView, torso: bearTorso("#2f5f6b", "#e2a233", fill("M46,-278 Q76,-230 80,-108 L58,-103 Q62,-210 30,-284 Z", "#f4ead2", B, 4)) };

harin.sideView = {
  head: fill("M-6,-200 Q-102,-200 -102,-96 Q-100,-30 -116,0 Q-82,22 -34,10 L-20,-60 L20,-150 Z", HAIR, H)
    + fill("M-30,-160 Q30,-186 62,-150 Q78,-124 72,-94 Q90,-66 70,-62 Q76,-34 56,-16 Q36,4 8,0 Q-32,-8 -46,-50 Z", SKIN, H)
    + `<ellipse cx="-22" cy="-74" rx="12" ry="17" fill="${SKIN}" ${st(H, 4)}/>` + `<ellipse cx="30" cy="-52" rx="13" ry="8" fill="#ef9a86" opacity="0.55"/>`
    + fill("M-30,-192 Q60,-214 84,-130 Q52,-126 30,-150 Q10,-108 -30,-96 Q-30,-70 -46,-46 Q-80,-80 -82,-130 Q-70,-190 -30,-192 Z", HAIR, H, 3)
    + line("M-60,-170 Q-90,-110 -96,-20 M-30,-182 Q-64,-130 -66,-60 M10,-190 Q50,-176 66,-146", "#7a4c38", 3),
  torso: fill("M-12,-350 H12 V-318 H-12 Z", SKIN, H) + fill("M-28,-328 Q20,-336 32,-310 L30,-190 H-32 Q-44,-270 -28,-328 Z", "#fdfcf7", H)
    + fill("M6,-278 H34 Q42,-200 46,-112 Q14,-104 -18,-112 Q-6,-190 6,-278 Z", APRON, H) + line("M10,-278 L-10,-326", APRON, 9) + line("M-32,-222 Q0,-212 40,-214", "#cbbd8e", 9) + fill("M-6,-218 H26 L24,-178 Q10,-170 -4,-178 Z", "#bdb08a", H),
  ...profileFace(H, 42, -88, 14, 17, "#6b3d24", 52, -30, 0.55, true, 13, -115),
};

seungwon.sideView = {
  head: fill("M-6,-180 Q-86,-180 -82,-100 Q-78,-40 -40,-20 L0,-120 Z", "#241815", K, 4)
    + fill("M-40,-160 Q20,-190 62,-156 Q76,-130 72,-100 Q94,-72 72,-66 Q78,-36 58,-18 Q38,2 6,0 Q-42,-6 -56,-66 Z", "#f4c494", K)
    + `<ellipse cx="-26" cy="-84" rx="14" ry="20" fill="#efbb8c" ${st(K, 4)}/>` + line("M-26,-92 q8,8 0,16", "#b9805a", 3)
    + fill("M-52,-166 Q10,-196 68,-150 Q50,-130 34,-148 Q22,-116 4,-120 Q6,-140 -4,-144 Q-20,-116 -46,-96 Q-66,-130 -52,-166 Z", "#241815", K, 3)
    + fill("M-58,-176 Q-128,-168 -134,-126 Q-106,-124 -72,-146 Z", "#b12f2c", K) + fill("M-78,-140 Q-84,-218 0,-222 Q80,-220 82,-158 Q10,-176 -78,-140 Z", "#da423c", K, 5) + line("M-46,-202 Q-20,-218 8,-216", "#ee7a72", 5)
    + `<g transform="rotate(-42 34 -52)"><rect x="18" y="-59" width="34" height="14" rx="7" fill="#f6dcb0" ${st("#8a5a36", 3)}/><rect x="29" y="-59" width="12" height="14" fill="#eecb95"/></g>`,
  torso: fill("M-30,-286 Q22,-296 42,-262 Q52,-210 46,-148 Q4,-136 -46,-148 Q-58,-240 -30,-286 Z", GRAY, K, 5) + fill("M-44,-166 Q4,-154 46,-166 L46,-148 Q4,-134 -46,-148 Z", DGRAY, K, 3)
    + fill("M-34,-288 Q-70,-262 -46,-232 Q-18,-242 -6,-282 Z", "#b3b9c0", K, 4) + fill("M10,-170 L22,-202 H44 L46,-170 Z", "none", K, 3) + line("M26,-274 q8,26 4,46", "#e9ebee", 4),
  ...profileFace(K, 42, -96, 15, 18, "#5a3220", 50, -40, 0.62, false, 16, -126),
};
seungwon.sideView.mouths.closed = `<g transform="translate(50,0) scale(0.8,1)">${fill("M-26,-50 Q0,-44 24,-52 Q22,-22 0,-22 Q-20,-24 -26,-50 Z", "#fff", K, 4)}</g>`;

// 뒤에서 보이는 앞치마 끈
harin.backTorso = line("M-30,-328 L30,-228 M30,-328 L-30,-228", APRON, 10) + line("M-44,-224 Q0,-212 44,-224", APRON, 14) + line("M0,-220 q-30,-14 -30,4 q10,12 30,-4 q30,-14 30,4 q-10,12 -30,-4 l-12,30 M0,-220 l12,30", APRON, 7);

// ── 학교 선생님 5명: 하린쌤 몸 틀 + 옷·머리·안경만 다르게
const glasses = (cx, y, r) => [cx, -cx].map((x) => `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="#2b2a33" stroke-width="5"/>`).join("") + line(`M${-cx + r},${y} Q0,${y - 7} ${cx - r},${y}`, "#2b2a33", 5);
const teacher = ({ coat, shirt = "#fdfcf7", pants, hair, male, specs, tie, whistle }) => {
  const dye = (s) => s.replaceAll(HAIR, hair).replaceAll("#6d4333", hair).replaceAll("#7a4c38", hair).replaceAll("#9a6a52", hair);
  const face = pair((sd) => `<ellipse cx="${sd * 72}" cy="-74" rx="11" ry="17" fill="${SKIN}" ${st(H, 4)}/>`).join("")
    + fill("M-70,-112 Q-74,-52 -44,-22 Q-22,0 0,2 Q22,0 44,-22 Q74,-52 70,-112 Q56,-168 0,-168 Q-56,-168 -70,-112 Z", SKIN, H);
  const t = {
    dims: harin.dims, human: true, flatHead: true, backColor: coat, eyesOpen: harin.eyesOpen, eyesHappy: harin.eyesHappy, mouths: harin.mouths, brow: { ...harin.brow },
    legs: harin.legs.map((s) => s.replaceAll(JEAN, pants).replaceAll("#416382", "#22252d").replaceAll("#7a9cba", pants).replaceAll("#fbfaf5", male ? "#3a2c26" : "#fbfaf5").replaceAll("#9cc48a", "#22252d")),
    arms: harin.arms.map((s) => s.replaceAll("#fdfcf7", coat).replaceAll(`stroke="${SKIN}"`, `stroke="${coat}"`)),
    torso: fill("M-14,-350 H14 V-316 Q0,-308 -14,-316 Z", SKIN, H)
      + fill("M-18,-330 Q-50,-328 -58,-312 Q-56,-220 -54,-150 Q0,-138 54,-150 Q56,-220 58,-312 Q50,-328 18,-330 Q0,-312 -18,-330 Z", coat, H)
      + fill("M-22,-328 L0,-262 L22,-328 Q0,-312 -22,-328 Z", shirt, H, 3)
      + (tie ? fill("M-6,-318 H6 L10,-276 L0,-262 L-10,-276 Z", tie, H, 3) : "")
      + (whistle ? line("M-22,-326 Q-6,-260 2,-244 Q10,-260 22,-326", "#d63a36", 5) + `<circle cx="2" cy="-236" r="10" fill="#c9ced6" ${st(H, 3)}/>` : line("M0,-262 V-146", H, 3) + pair((sd) => line(`M${sd * 18},-190 h${sd * 22}`, H, 4)).join("")),
    head: male
      ? face + fill("M-76,-96 Q-92,-182 0,-188 Q92,-182 76,-96 Q68,-110 64,-136 Q30,-126 -6,-146 Q-30,-128 -64,-134 Q-68,-110 -76,-96 Z", hair, H, 4) + line("M1,-66 q-6,12 5,13", "#c98f68", 3)
      : dye(harin.head),
    backHead: male ? face + fill("M-76,-70 Q-94,-188 0,-190 Q94,-188 76,-70 Q40,-40 0,-44 Q-40,-40 -76,-70 Z", hair, H, 4) : dye(harin.backHead),
    sideView: {
      ...harin.sideView,
      torso: harin.sideView.torso && fill("M-12,-350 H12 V-318 H-12 Z", SKIN, H) + fill("M-28,-328 Q20,-336 34,-310 L42,-150 Q4,-138 -42,-150 Q-48,-270 -28,-328 Z", coat, H),
      head: male
        ? fill("M-30,-160 Q30,-186 62,-150 Q78,-124 72,-94 Q90,-66 70,-62 Q76,-34 56,-16 Q36,4 8,0 Q-32,-8 -46,-50 Z", SKIN, H) + fill("M-48,-48 Q-96,-110 -70,-166 Q-20,-206 50,-178 Q72,-164 68,-138 Q30,-146 8,-134 Q-8,-100 -26,-96 Q-30,-70 -48,-48 Z", hair, H, 4) + `<ellipse cx="-22" cy="-74" rx="12" ry="17" fill="${SKIN}" ${st(H, 4)}/>`
        : dye(harin.sideView.head),
    },
  };
  if (specs) { t.head += glasses(31, -86, 24); t.sideView.head += `<circle cx="42" cy="-88" r="22" fill="none" stroke="#2b2a33" stroke-width="5"/>` + line("M20,-90 L-20,-80", "#2b2a33", 5); }
  return t;
};
const principal = teacher({ coat: "#2f3d63", pants: "#2b2f42", hair: "#b9bcc4", male: true, specs: true, tie: "#b8413c" });
const viceprincipal = teacher({ coat: "#7a4a78", pants: "#3b3346", hair: "#33241f", specs: true });
const homeroom = teacher({ coat: "#e8918c", pants: "#5a6072", hair: "#6b3f26" });
const science = teacher({ coat: "#f4f6f8", shirt: "#9fd0e8", pants: "#4b5563", hair: "#2a1f1c", male: true, tie: "#3f8f6b" });
const gym = teacher({ coat: "#2f8f6a", pants: "#243b55", hair: "#241815", male: true, whistle: true });
const afterschool = teacher({ coat: "#d9a441", pants: "#4a3f35", hair: "#1f1714", specs: true });

// 하린쌤(사용자 선택 2026-12-25: 귀여운 리본 단발 + 로켓 앞치마). 선생님 틀을 만든 뒤라 다른 선생님은 그대로
const bow = (x, y, c) => fill(`M${x},${y} l-22,-13 v26 Z M${x},${y} l22,-13 v26 Z`, c, H, 3) + `<circle cx="${x}" cy="${y}" r="6" fill="${c}" ${st(H, 3)}/>`;
const plane = (x, y, c, k = 1) => `<g transform="translate(${x},${y}) scale(${k})">${fill("M0,-22 Q6,-18 5,-6 L24,6 V12 L5,6 L4,16 L11,22 V26 L0,23 L-11,26 V22 L-4,16 L-5,6 L-24,12 V6 L-5,-6 Q-6,-18 0,-22 Z", c, H, 3)}</g>`;
const rocket = (x, y, k = 1, a = 30) => `<g transform="translate(${x},${y}) rotate(${a}) scale(${k})">${fill("M-9,20 Q0,46 9,20 Z", "#ffa53b", H, 3) + fill("M-11,6 L-24,24 L-10,20 Z M11,6 L24,24 L10,20 Z", "#e2475a", H, 3) + fill("M0,-34 Q17,-14 11,22 H-11 Q-17,-14 0,-34 Z", "#f4f7fb", H, 3) + `<circle cx="0" cy="-8" r="6" fill="#5aa9e6" ${st(H, 3)}/>`}</g>`;
const star = (x, y) => `<circle cx="${x}" cy="${y}" r="3" fill="#ffe27a"/>`;
const BOB = "#2e1d1a", NAVY = "#2f4a8a", dyeHair = (s) => s.replaceAll(HAIR, BOB).replaceAll("#6d4333", "#4a302a").replaceAll("#7a4c38", "#4a302a");
harin.head = fill("M-86,-140 Q-118,-60 -104,-18 Q-84,6 -52,-14 L-52,-40 L52,-40 L52,-14 Q84,6 104,-18 Q118,-60 86,-140 Z", BOB, H)
  + homeroom.head.replaceAll("#6b3f26", BOB).replace("M-70,-112 Q-74,-52 -44,-22 Q-22,0 0,2 Q22,0 44,-22 Q74,-52 70,-112", "M-74,-112 Q-82,-42 -48,-14 Q-26,4 0,4 Q26,4 48,-14 Q82,-42 74,-112")
  + pair((sd) => `<ellipse cx="${sd * 51}" cy="-46" rx="18" ry="11" fill="#ff8a93" opacity="0.48"/>`).join("") + bow(58, -160, "#ff6f91");
harin.eyesOpen = irisEyes(H, 34, -78, 21, 24, "#5a3020", 6) + pair((sd) => `<circle cx="${sd * 34 + 8}" cy="-88" r="7" fill="#fff"/><circle cx="${sd * 34 - 7}" cy="-68" r="3.5" fill="#fff"/>`).join("");
harin.mouths = { ...harin.mouths, closed: fill("M-13,-34 Q0,-30 13,-34 Q10,-17 0,-17 Q-10,-17 -13,-34 Z", "#d9576b", "#8e3b36", 4) };
harin.brow = { ...harin.brow, svg: pair((sd) => line(`M${sd * 46},-116 Q${sd * 32},-124 ${sd * 20},-118`, H, 4)).join("") };
harin.torso = fill("M-14,-350 H14 V-316 Q0,-308 -14,-316 Z", SKIN, H) + fill("M-18,-330 Q-50,-328 -58,-312 Q-50,-250 -46,-200 H46 Q50,-250 58,-312 Q50,-328 18,-330 Q0,-312 -18,-330 Z", "#fdfcf7", H)
  + fill("M-30,-286 H30 L34,-252 H46 L58,-124 Q0,-110 -58,-124 L-46,-252 H-34 Z", NAVY, H) + line("M-28,-284 L-38,-322 M28,-284 L38,-322", NAVY, 9)
  + rocket(-14, -196, 1.25) + plane(24, -228, "#ffd66b", 0.8) + star(30, -168) + star(-36, -238) + star(16, -144);
harin.sideView.torso = harin.sideView.torso.replaceAll(APRON, NAVY) + rocket(18, -184, 0.7);
harin.sideView.head = fill("M-60,-150 Q-118,-70 -104,-16 Q-74,14 -40,-8 L-30,-60 Z", BOB, H) + dyeHair(harin.sideView.head) + bow(-14, -168, "#ff6f91");
harin.backTorso = harin.backTorso.replaceAll(APRON, NAVY);
harin.backHead = fill("M0,-204 Q-104,-206 -106,-100 Q-122,-30 -104,-2 Q-60,20 0,8 Q60,20 104,-2 Q122,-30 106,-100 Q104,-206 0,-204 Z", BOB, H) + line("M-48,-180 Q-78,-110 -70,-14 M0,-196 V-8 M48,-180 Q78,-110 70,-14", "#4a302a", 5);
harin.flatHead = true; // 입체 그림자가 턱 아래에서 수염처럼 보여 끈다

export const CAST = { pooh, "pooh-b": poohB, harin, seungwon, principal, viceprincipal, homeroom, science, gym, afterschool, zoomy: zoomyC, plato, "gear-small": gearSmall };
