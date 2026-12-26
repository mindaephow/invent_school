// 유튜브 화면(만화 편집기)이 캐릭터·물건을 한 명씩 그리는 코드. node build_web.mjs → public/youtube/cast.js (window.CAST)
// CAST.svg(이름, { view, sit, act, mood }) → SVG 글. 발바닥 가운데 = (0,0), 그림틀 = BOX. 이름이 "물건:의자" 꼴이면 물건
import React from "react";
import { renderToStaticMarkup } from "react-dom/server.browser";
import { Actor, act, face, happy, say, POSE } from "./Actor.jsx";
import { ACTS, PROPS } from "./Acts.jsx";
import { HOLD, DRAW, Flower, Butterfly, Adult } from "./Board01.jsx";
import { ALL } from "./chars/index.js";

export const BOX = [-460, -640, 920, 700];
export const GROUPS = {
  사람: { pooh: "푸우쌤", "pooh-b": "푸우쌤 2", harin: "하린쌤", seungwon: "승원이" },
  "학교 선생님": { principal: "교장선생님", viceprincipal: "교감선생님", homeroom: "담임선생님", science: "과학선생님", gym: "체육선생님", afterschool: "방과후 담당" },
  "모터·바퀴·톱니": { zoomy: "씽씽이", angie: "딱각이", torky: "뚝심이", steppy: "또박이", "roller-big": "데굴네 아빠", "roller-mid": "데굴네 엄마", "roller-small": "데굴이", zigzag: "요리조리", rumble: "우르릉", "gear-big": "톱니네 아빠", "gear-mid": "톱니네 엄마", "gear-small": "톱니네 막내", bendy: "꺾이 누나", "uncle-grip": "꽉잡 삼촌", shafty: "쭉이" },
  "보드·전기·선": { boardy: "보드리", remo: "리모", zappy: "찌릿이", wiry: "줄줄이", duo: "두가닥", trio: "세가닥", blinky: "반짝이", steady: "천천이" },
  센서: { tappy: "콕콕이", peeper: "초롱이", rulo: "재재", lumi: "환이", echo: "쫑긋이", tilty: "기우뚱" },
  "프레임·볼트·공구": { plato: "판판이", lanky: "길쭉이", bendo: "꺾돌이", tiny: "꼬마판", bolty: "조이", nutty: "너티", shorty: "땅콩이", tally: "키다리", washy: "동글이", pressy: "꾹꾹이", "mini-pressy": "콩꾹이", "tall-pressy": "쭉꾹이", twisty: "돌돌이", wrenchy: "렌찌" },
  악당: { drainer: "방전이", unplugger: "뽑기", static: "잡음이", overheater: "과열이", slippy: "미끄럼이", wobbler: "헐렁이", dusty: "먼지군", tangler: "엉킴이" },
};
for (const g of Object.values(GROUPS)) for (const n of Object.keys(g)) if (!ALL[n]) delete g[n];
const lost = Object.keys(ALL).filter((n) => !Object.values(GROUPS).some((g) => g[n])); if (lost.length) console.warn("이름 없는 캐릭터", lost);

const at = (y, el, s = 1) => <g transform={`scale(${s}) translate(0,${y})`}>{el}</g>;
export const THING = {
  칠판: <rect x="-430" y="-290" width="860" height="290" rx="12" fill="#2f6b52" stroke="#8d5a36" strokeWidth="18" />,
  책상: <g fill="#c98a58" stroke="#2b2a33" strokeWidth="7" strokeLinejoin="round"><path d="M-150,-170 V0 M150,-170 V0" fill="none" strokeWidth="16" /><rect x="-160" y="-150" width="320" height="46" /><rect x="-190" y="-184" width="380" height="36" rx="10" /></g>,
  "과학실 책상": <g stroke="#2b2a33" strokeWidth="7" strokeLinejoin="round"><rect x="-430" y="-170" width="860" height="170" rx="8" fill="#dfe6ee" /><path d="M-144,-170 V0 M144,-170 V0 M-196,-100 h44 M-22,-100 h44 M152,-100 h44" fill="none" /><rect x="-452" y="-210" width="904" height="44" rx="10" fill="#3d4350" /></g>,
  의자: at(-985, <DRAW.chair x={0} />), 나무상자: at(-901, <DRAW.box x={0} />), "쌓은 책": at(-904, <DRAW.stack x={0} />), "흩어진 책": at(-858, <DRAW.books x={0} />),
  로봇: at(-64, PROPS.로봇(), 1.8), "부품 상자": at(-48, PROPS.상자(), 1.6), 설명서: at(-46, PROPS.설명서(), 1.5), 출석부: at(-44, PROPS.출석부(), 1.5), 리모컨: at(-30, PROPS.리모컨(), 1.5), 건전지: at(-32, PROPS.건전지(), 1.8),
  꽃: at(-70, <Flower x={0} y={0} c="#ff7aa2" />, 1.3), 나비: at(-60, <Butterfly x={0} y={0} />, 1.3), 어른: at(-740, <Adult x={0} />, 1.2),
};
export const THINGS = Object.keys(THING);
// 손에 쥐는 도구를 따로 놓기: [이름, 그림의 아래 끝] — 아래 끝을 발바닥 자리(0)에 맞춘다
const TOOL = [["드라이버", 62], ["스패너", 12], ["망치", 16], ["볼트", 34], ["프레임", 17], ["블록", 24], ["전선", 116], ["손전등", 36], ["돋보기", 32], ["솔", 34], ["스위치", 30], ["분필", 0], ["연필", 30], ["종이", 46], ["휴대폰", 28], ["지렛대", 62], ["펜치", 60], ["롱노즈", 60], ["드릴", 50]];
for (const [n, low] of TOOL) THING[n] = at(-low, PROPS[n](), 1.5);
export const TOOLS = TOOL.map(([n]) => n);
export const VIEWS = { front: "앞", "front-left": "왼쪽 앞(대각선)", "front-right": "오른쪽 앞(대각선)", left: "왼쪽 옆", right: "오른쪽 옆", "back-left": "왼쪽 뒤(대각선)", "back-right": "오른쪽 뒤(대각선)", back: "뒤" };
export const SITS = { "": "서 있기", 의자앉기: "의자에 앉기", 바닥앉기: "바닥에 앉기" };
export const MOODS = { smile: "보통", happy: "웃기", say: "말하기", excited: "신남", surprise: "놀람", worry: "걱정", cry: "울기", stern: "단호" };
const MOVE = { 걷기: { legs: [-22, 22], arms: [22, 6] }, 달리기: POSE.run, 점프: POSE.jump }, HANDS = { ...HOLD };
delete HANDS.의자앉기; delete HANDS.바닥앉기;
export const POSES = [...Object.keys(MOVE), ...Object.keys(HANDS)];

export function svg(name, { view = "front", sit = "", act: pose = "", mood = "smile" } = {}) {
  const thing = name.startsWith("물건:") && THING[name.slice(3)], char = ALL[name]; let el = thing;
  if (char) {
    const hold = (m) => act(0, { f: (u, b) => m.f(m.dur * 0.7, b, m.dur) }, 99);
    const actions = [mood === "happy" ? happy(0) : mood === "say" ? say(0.2, "", 3) : face(0, mood), HANDS[pose] && hold(HANDS[pose]), HOLD[sit] && hold(HOLD[sit])].filter(Boolean); // 앉기가 마지막: 손동작과 겹치면 앉은 다리가 이긴다
    const { face: own, ...set } = MOVE[pose] ?? {};
    if (pose === "달리기" && (view === "left" || view === "right")) Object.assign(set, { arms: [45, 45], elbows: [-80, -80], knees: [70, 20] }); // 옆 달리기: 팔꿈치·무릎을 굽힌다
    el = <Actor char={char} x={0} y={0} actions={actions} set={{ ...set, view, ...(own && mood === "smile" ? { face: own } : {}) }} />;
  }
  return el ? renderToStaticMarkup(<svg xmlns="http://www.w3.org/2000/svg" viewBox={BOX.join(" ")} width={BOX[2]} height={BOX[3]}>{el}</svg>) : "";
}
