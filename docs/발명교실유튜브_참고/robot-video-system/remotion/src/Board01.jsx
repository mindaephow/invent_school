// 1편 만화 스토리보드: 장면 하나가 한 장(칸을 위에서 아래로). 글자는 하나도 그리지 않는다 — 말풍선·설명·소리 글자는 유튜브 화면이 대본에서 읽어 얹는다. --props='{\"no\":1}'
import { Place } from "./Places.jsx";
import React from "react";
import { AbsoluteFill } from "remotion";
import { Box } from "./Scene1.jsx";
import { A, INK } from "./Opening.jsx";
import { say, happy, face, turn, act, run } from "./Actor.jsx";
import { ACTS } from "./Acts.jsx";
import { SCENES } from "./ep01-cuts.js";

const FONT = "'Malgun Gothic', sans-serif", MOOD = { 놀람: "surprise", 당황: "worry", 신남: "excited" };
export const HOLD = { ...ACTS, 만세: { dur: 3, f: (u, b) => ({ hands: [[-b.sx - 46, b.sy - 100], [b.sx + 46, b.sy - 100]], behind: true, glad: true }) } };
const toActions = (l, x) => l.flatMap((a) => a === "~" ? [say(0.2, "", 3)] : a === "^" ? [happy(0, 4)] : ["<", ">", "<<", ">>", "^<", "^>"].includes(a) ? [turn(0, { "<": "left", ">": "right", "<<": "front-left", ">>": "front-right", "^<": "back-left", "^>": "back-right" }[a], 4)] : a === "run" || a === "run>" ? [run(0, 4, x + (a === "run" ? 150 : -150))] : a[0] === "!" ? [face(0, MOOD[a.slice(1)], 4)] : HOLD[a] ? [act(0, HOLD[a], 3)] : [])
  .sort((a, b) => (a.type === "act") - (b.type === "act") || (a.m === ACTS.의자앉기 ? -1 : 0)); // 앉기 위에 손동작을 겹친다
const Svg = ({ children }) => <svg width="1920" height="1080" style={{ position: "absolute", left: 0, top: 0 }}>{children}</svg>;
const S = { stroke: INK, strokeWidth: 7, strokeLinejoin: "round" };
const Chair = ({ x }) => <g transform={`translate(${x},985)`} fill="#c98a58" {...S}><rect x="-70" y="-190" width="140" height="80" rx="10" /><path d="M-60,-110 V0 M60,-110 V0" fill="none" /><rect x="-85" y="-84" width="170" height="24" rx="8" /></g>;
const Crate = ({ x }) => <g transform={`translate(${x},901)`} fill="#e2a95f" {...S}><rect x="-60" y="-80" width="120" height="80" rx="6" /><path d="M-60,-52 H60" /></g>;
const Books = ({ x }) => ["#e8543f", "#3b8fd0", "#f2c14e", "#5aa86b", "#8b6fc0"].map((c, i) => <rect key={c} x={x - 190 + i * 74} y={820 - (i % 3) * 46} width="130" height="38" rx="6" fill={c} transform={`rotate(${[-14, 9, -28, 16, -6][i]},${x - 125 + i * 74},${840 - (i % 3) * 46})`} {...S} />);
const Stack = ({ x }) => ["#e8543f", "#3b8fd0", "#f2c14e", "#5aa86b", "#8b6fc0"].map((c, i) => <rect key={c} x={x - 70 + (i % 2) * 14} y={862 - i * 42} width="140" height="42" rx="6" fill={c} {...S} />);
export const DRAW = { stack: Stack, chair: Chair, box: Crate, books: Books };

const FLOOR = { garden: "#8fcf6a", hall: "#d9c7a3" };
// 과학실 앞: 칠판 · 시약 선반
const Flask = ({ x, y, c }) => <g transform={`translate(${x},${y})`} stroke={INK} strokeWidth="6" strokeLinejoin="round"><path d="M-14,-90 H14 M-10,-90 V-56 L-40,-6 Q-42,0 -34,0 H34 Q42,0 40,-6 L10,-56 V-90" fill="#eef8ff" /><path d="M-24,-32 L-40,-6 Q-42,0 -34,0 H34 Q42,0 40,-6 L24,-32 Z" fill={c} /></g>;
const Tube = ({ x, y, c }) => <g transform={`translate(${x},${y})`} stroke={INK} strokeWidth="6"><path d="M-14,-96 V-14 Q0,6 14,-14 V-96" fill="#eef8ff" /><path d="M-14,-48 V-14 Q0,6 14,-14 V-48 Z" fill={c} /></g>;
const Lab = () => <svg width="1920" height="1080" style={{ position: "absolute", left: 0, top: 0 }}>
  <g fill="#8d5a36" stroke={INK} strokeWidth="6"><rect x="1220" y="220" width="600" height="28" rx="6" /><rect x="1220" y="390" width="600" height="28" rx="6" /></g>
  <g stroke={INK} strokeWidth="6" strokeLinejoin="round" strokeLinecap="round">
    <rect x="150" y="60" width="300" height="230" rx="14" fill="#fff" />
    <g fill="none">{[0, 60, 120].map((r) => <ellipse key={r} cx="300" cy="175" rx="120" ry="40" transform={`rotate(${r} 300 175)`} />)}</g><circle cx="300" cy="175" r="24" fill="#e8543f" />
    <rect x="80" y="520" width="420" height="28" rx="6" fill="#8d5a36" />
    <path d="M150,520 H290 L276,494 H164 Z" fill="#5b6478" /><path d="M186,494 Q140,420 214,364" fill="none" strokeWidth="24" /><path d="M196,330 L232,312 L276,404 L240,422 Z" fill="#cfd8e2" /><rect x="192" y="440" width="104" height="18" rx="6" fill="#5b6478" />
  </g>
  <Flask x={370} y={520} c="#7ddc7a" /><Flask x={450} y={520} c="#ff7aa2" />
  <rect x="540" y="90" width="620" height="330" rx="12" fill="#2f6b52" stroke="#8d5a36" strokeWidth="18" />
  <Flask x={1300} y={220} c="#ff7aa2" /><Tube x={1420} y={214} c="#7ddc7a" /><Tube x={1470} y={214} c="#ffd23f" /><Flask x={1600} y={220} c="#58b7ff" /><Tube x={1730} y={214} c="#b58cf0" />
  <Tube x={1290} y={384} c="#58b7ff" /><Flask x={1420} y={390} c="#ffb347" /><Flask x={1560} y={390} c="#7ddc7a" /><Tube x={1690} y={384} c="#ff7aa2" /><Tube x={1740} y={384} c="#58b7ff" />
</svg>;
// 교실·과학실의 뒤·왼쪽·오른쪽 벽(앞 = 칠판 있는 class·lab, 과학실 뒤 = safety)
const Win = ({ x }) => <g><rect x={x} y="130" width="400" height="360" fill="#aadcf2" /><path d={`M${x + 200},130 V490 M${x},310 H${x + 400}`} fill="none" /><rect x={x - 20} y="490" width="440" height="28" rx="8" fill="#8d5a36" /></g>;
const Door = ({ x }) => <g><rect x={x} y="140" width="300" height="500" rx="8" fill="#c98a58" /><rect x={x + 60} y="200" width="180" height="140" fill="#aadcf2" /><circle cx={x + 250} cy="420" r="18" fill="#ffd23f" /></g>;
const Books4 = ({ x, y }) => <g><rect x={x} y={y} width="520" height="26" rx="6" fill="#8d5a36" />{["#e8543f", "#3b8fd0", "#f2c14e", "#5aa86b", "#8b6fc0", "#e8543f", "#3b8fd0", "#f2c14e"].map((c, i) => <rect key={i} x={x + 30 + i * 58} y={y - 90 - (i % 3) * 12} width="44" height={90 + (i % 3) * 12} rx="5" fill={c} />)}</g>;
// 유리문 찬장 한 줄(과학실 뒤 = 벽 위, 왼쪽 = 창문 아래 바닥)
const TOOLS_IN = [<><Flask x={0} y={0} c="#ff7aa2" /></>,
      <><path d="M-38,-78 L-34,-72 V-6 Q-34,0 -28,0 H28 Q34,0 34,-6 V-78" fill="#eef8ff" /><path d="M-34,-40 V-6 Q-34,0 -28,0 H28 Q34,0 34,-6 V-40 Z" fill="#7ddc7a" /><path d="M8,-60 H28 M14,-22 H28" fill="none" strokeWidth="4" /></>,
      <><rect x="-10" y="-100" width="20" height="46" fill="#eef8ff" /><circle cx="0" cy="-36" r="34" fill="#eef8ff" /><path d="M-33,-30 A34,34 0 0 0 33,-30 Z" fill="#58b7ff" /></>,
      <><Tube x={-34} y={-10} c="#ffd23f" /><Tube x={0} y={-10} c="#b58cf0" /><Tube x={34} y={-10} c="#ff7aa2" /><rect x="-58" y="-34" width="116" height="34" rx="6" fill="#8d5a36" /></>,
      <><path d="M-40,0 H46 L36,-18 H-30 Z" fill="#5b6478" /><path d="M-14,-18 Q-44,-60 -8,-96" fill="none" strokeWidth="18" /><path d="M-18,-112 L6,-126 L36,-72 L12,-60 Z" fill="#cfd8e2" /><rect x="-10" y="-50" width="56" height="12" rx="4" fill="#5b6478" /></>,
      <><path d="M14,-34 L44,-2" fill="none" strokeWidth="18" /><circle cx="-8" cy="-60" r="34" fill="#cfeaff" /></>,
      <><path d="M0,0 V-78 M-56,-78 H56" fill="none" /><path d="M-56,-78 L-76,-42 H-36 Z M56,-78 L36,-42 H76 Z" fill="#ffd23f" /><rect x="-30" y="-10" width="60" height="10" rx="4" fill="#5b6478" /></>,
      <><Flask x={0} y={0} c="#ffb347" /></>,
      <><path d="M-42,-96 H42 L8,-48 V-4 H-8 V-48 Z" fill="#eef8ff" /><ellipse cx="0" cy="-4" rx="30" ry="6" fill="#cfd8e2" /></>,
      <><path d="M-36,-60 L-32,-54 V-6 Q-32,0 -26,0 H26 Q32,0 32,-6 V-60" fill="#eef8ff" /><path d="M-32,-30 V-6 Q-32,0 -26,0 H26 Q32,0 32,-6 V-30 Z" fill="#b58cf0" /></>,
      <><Flask x={0} y={0} c="#58b7ff" /></>];
const Cab = ({ y = 160, h = 150 }) => <>{[0, 1, 2, 3, 4, 5, 6, 7].map((i) => <g key={i}><rect x={200 + i * 190} y={y} width="190" height={h} fill="#d9b483" /><rect x={214 + i * 190} y={y + 14} width="162" height={h - 28} rx="6" fill="#d8f0fb" />
  {[0, 1].map((r) => <g key={r} transform={`translate(${295 + i * 190},${y + h / 2 + 4 + r * (h / 2 - 22)}) scale(0.8)`} stroke={INK} strokeWidth="6" strokeLinejoin="round" strokeLinecap="round">{TOOLS_IN[(i + r * 5) % TOOLS_IN.length]}</g>)}
  <rect x={214 + i * 190} y={y + h / 2 + 4} width="162" height="12" fill="#d9b483" />
  <path d={`M${228 + i * 190},${y + 72} L${272 + i * 190},${y + 28} M${228 + i * 190},${y + 98} L${250 + i * 190},${y + 76}`} fill="none" stroke="#fff" strokeWidth="9" strokeLinecap="round" /><rect x={(i % 2 ? 217 : 361) + i * 190} y={y + h / 2 - 24} width="12" height="48" rx="6" fill="#5b6478" strokeWidth="4" /></g>)}</>;
const Walls = ({ set }) => <svg width="1920" height="1080" style={{ position: "absolute", left: 0, top: 0 }}><g stroke={INK} strokeWidth="7" strokeLinejoin="round">
  {set === "class-back" && <><rect x="460" y="100" width="1000" height="300" rx="14" fill="#d9b483" />{[["#fff", 520], ["#fdeea0", 750], ["#cfe8ff", 980], ["#ffd6d6", 1210]].map(([c, x], i) => <rect key={x} x={x} y={150 + (i % 2) * 24} width="180" height="190" fill={c} />)}
    {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => <g key={i}><rect x={320 + i * 160} y="460" width="160" height="180" fill="#8fb8d8" /><circle cx={450 + i * 160} cy="550" r="9" fill={INK} /></g>)}</>}
  {set === "class-left" && <><Win x={140} /><Win x={760} /><Win x={1380} /></>}
  {set === "class-right" && <><Door x={140} /><Books4 x={720} y={340} /><Books4 x={720} y={520} /><rect x="1440" y="180" width="300" height="220" rx="14" fill="#fff" /><circle cx="1590" cy="290" r="80" fill="#fdeea0" /><path d="M1590,290 V230 M1590,290 H1640" /></>}
  {set === "safety" && <><Cab y={40} h={270} /><rect x="200" y="500" width="1520" height="140" fill="#dfe6ee" /><path d="M580,500 V640 M960,500 V640 M1340,500 V640" fill="none" /><rect x="180" y="470" width="1560" height="36" rx="8" fill="#5b6478" />
    {[390, 770, 1150, 1530].map((x) => <g key={x}><rect x={x - 90} y="506" width="180" height="50" rx="14" fill="#aadcf2" />{[[30, "#2b2a33"], [16, "#cfd8e2"]].map(([w, c]) => <path key={w} d={`M${x},462 V376 Q${x},342 ${x + 35},342 Q${x + 70},342 ${x + 70},382`} fill="none" stroke={c} strokeWidth={w} />)}<rect x={x + 54} y="378" width="32" height="20" rx="4" fill="#cfd8e2" /><rect x={x - 26} y="448" width="52" height="24" rx="6" fill="#cfd8e2" /><rect x={x - 48} y="404" width="42" height="14" rx="7" fill="#cfd8e2" /><circle cx={x - 52} cy="411" r="16" fill="#e8543f" /><path d={`M${x + 70},412 q-18,26 0,32 q18,-6 0,-32 Z`} fill="#58b7ff" strokeWidth="4" /></g>)}</>}
  {set === "lab-left" && <><Cab y={322} h={318} /><g transform="translate(0,-78) scale(1,0.75)"><Win x={140} /><Win x={1380} /></g></>}
  {set === "lab-right" && <><Door x={140} />{[["출석 부를 때", "조용히 집중"], ["크게 부르면", "바로 멈추기"], ["교실에서", "뛰지 않기"], ["블록으로", "겨누지 않기"], ["다치면", "바로 말하기"], ["떨어진 부품", "바로 줍기"], ["공구는", "아래로 들기"], ["어려워도", "스스로 하기"], ["도는 기어에", "손대지 않기"], ["친구 것은", "허락 받기"], ["모르면", "나와서 묻기"], ["배틀 뒤에는", "“잘했어!”"], ["느려도", "괜찮아"], ["책을 다시", "확인하기"], ["친구 배움 기회", "뺏지 않기"], ["친구를", "방해하지 않기"]].map(([t, u], i) => <g key={u} transform={`translate(${470 + (i % 4) * 220},${40 + Math.floor(i / 4) * 142})`}><rect width="200" height="128" rx="10" fill="#8d5a36" /><rect x="14" y="12" width="172" height="104" fill="#fff" />
      <g stroke="none" fontFamily={FONT} fontWeight="900" textAnchor="middle" fill={INK}><text x="100" y="54" fontSize={t.length > 6 ? 22 : 26}>{t}</text><text x="100" y="98" fontSize={u.length > 6 ? 26 : 30} fill="#e8543f">{u}</text></g></g>)}<path d="M1384,120 V100 H1446 V120" fill="none" strokeWidth="12" /><rect x="1350" y="120" width="130" height="100" rx="12" fill="#fff" /><path d="M1402,138 H1428 V157 H1447 V183 H1428 V202 H1402 V183 H1383 V157 H1402 Z" fill="#e8543f" stroke="none" /><g transform="translate(-130,0)"><rect x="1480" y="300" width="110" height="260" rx="30" fill="#e8543f" /><rect x="1510" y="260" width="50" height="44" fill="#5b6478" /><path d="M1535,262 Q1640,250 1620,380" fill="none" strokeWidth="14" /></g><Door x={1540} /></>}
</g></svg>;
const Back = ({ set }) => set?.startsWith("p:") ? <AbsoluteFill><Place name={set.slice(2)} /></AbsoluteFill> : set === "black" ? <AbsoluteFill style={{ background: "#22202b" }} /> : (
  <AbsoluteFill style={{ background: set === "garden" ? "#bfe6f7" : set === "hall" ? "#e9f0ea" : set === "safety" || set === "battle" || set?.startsWith("lab") ? "#e4eef7" : "#fbe7c2" }}>
    <Box style={{ left: 0, right: 0, top: set === "battle" ? 340 : 640, bottom: 0, background: FLOOR[set] ?? "#d3a06d", borderTop: `7px solid ${INK}` }} />
    {set === "lab" && <Lab />}
    {(set?.startsWith("class-") || set === "lab-left" || set === "lab-right" || set === "safety") && <Walls set={set} />}
    {set === "battle" && <svg width="1920" height="1080" style={{ position: "absolute", left: 0, top: 0 }}>
      <g stroke={INK} strokeWidth="7"><rect x="100" y="70" width="340" height="200" fill="#aadcf2" /><rect x="1480" y="70" width="340" height="200" fill="#aadcf2" /><path d="M270,70 V270 M1650,70 V270" fill="none" /></g>
      <ellipse cx="960" cy="740" rx="820" ry="290" fill="#f3f0e6" stroke="#e8543f" strokeWidth="26" />
      <ellipse cx="960" cy="740" rx="200" ry="72" fill="none" stroke="#2f6bd0" strokeWidth="12" />
      <path d="M960,452 V1028" stroke="#97a3ae" strokeWidth="8" strokeDasharray="30 24" />
    </svg>}
    {!set && <Box style={{ left: 460, top: 90, width: 1000, height: 330, background: "#2f6b52", border: "18px solid #8d5a36", borderRadius: 12 }} />}
    {!set && <svg width="1920" height="1080" style={{ position: "absolute", left: 0, top: 0 }} fontFamily={FONT} fontWeight="900" textAnchor="middle">
      <g transform="translate(65,110) scale(0.66) translate(-70,-90)"><rect x="70" y="90" width="500" height="350" rx="14" fill="#fff" stroke={INK} strokeWidth="9" /><text x="320" y="152" fontSize="46" fill={INK}>시간표</text>
        {["월", "화", "수", "목", "금"].map((d, c) => <g key={d}><text x={134 + c * 93} y="208" fontSize="34" fill={INK}>{d}</text>{[0, 1, 2, 3].map((r) => <rect key={r} x={94 + c * 93} y={226 + r * 50} width="80" height="40" rx="6" fill={["#ffd6d6", "#fdeea0", "#cfe8ff", "#d8f3d0", "#e7dcfa"][(c + r * 2) % 5]} stroke={INK} strokeWidth="3" />)}</g>)}</g>
      <g stroke={INK} strokeWidth="6" fill="#fff"><rect x="1484" y="90" width="206" height="330" rx="12" /><rect x="1704" y="90" width="206" height="330" rx="12" /></g>
      <text x="1587" y="145" fontSize="34" fill={INK}>알림</text><path d="M1508,165 H1666" stroke="#e8543f" strokeWidth="5" />
      {[0, 1, 2, 3, 4].map((r) => <g key={r}><circle cx="1514" cy={206 + r * 44} r="8" fill="#e8543f" /><path d={`M1534,${206 + r * 44} H${r % 2 ? 1630 : 1662}`} stroke="#97a3ae" strokeWidth="9" strokeLinecap="round" /></g>)}
      <text x="1807" y="145" fontSize="30" fill={INK}>오늘의 급식</text><path d="M1728,165 H1886" stroke="#e8543f" strokeWidth="5" />
      {["쌀밥", "미역국", "불고기", "김치", "우유"].map((m, i) => <text key={m} x="1807" y={218 + i * 44} fontSize="30" fill={INK}>{m}</text>)}
    </svg>}
    {set === "door" && <Box style={{ left: 60, top: 130, width: 400, height: 640, background: "#7fc6ea", border: `14px solid #8d5a36`, borderRadius: 8 }} />}
    {set === "door" && <svg data-leaf width="1920" height="1080" style={{ position: "absolute", left: 0, top: 0 }} stroke={INK} strokeWidth="7" strokeLinejoin="round">
      <path d="M74,144 L250,196 V722 L74,784 Z" fill="#b9774a" /><path d="M104,206 L220,236 V424 L104,414 Z M104,470 L220,472 V664 L104,700 Z" fill="none" stroke="#8d5a36" strokeWidth="9" /><circle cx="220" cy="456" r="15" fill="#ffd23f" />
    </svg>}
    {set === "hall" && <><Box style={{ left: 120, top: 60, width: 220, height: 130, background: "#5b6478", border: `7px solid ${INK}`, borderRadius: 20 }} />{[760, 1180, 1600].map((x) => <Box key={x} style={{ left: x, top: 170, width: 260, height: 260, background: "#aadcf2", border: `7px solid ${INK}` }} />)}</>}
  </AbsoluteFill>
);
export const Flower = ({ x, y, c }) => <g transform={`translate(${x},${y})`} stroke={INK} strokeWidth="5"><path d="M0,0 V70" stroke="#3f8f4a" strokeWidth="10" />{[0, 72, 144, 216, 288].map((r) => <ellipse key={r} cx="0" cy="-26" rx="16" ry="24" fill={c} transform={`rotate(${r})`} />)}<circle r="13" fill="#ffd23f" /></g>;
export const Butterfly = ({ x, y }) => <g transform={`translate(${x},${y}) rotate(-12)`} stroke={INK} strokeWidth="6" fill="#ff9f45"><ellipse cx="-30" cy="-16" rx="30" ry="24" /><ellipse cx="30" cy="-16" rx="30" ry="24" /><ellipse cx="-22" cy="18" rx="20" ry="18" fill="#ffd23f" /><ellipse cx="22" cy="18" rx="20" ry="18" fill="#ffd23f" /><path d="M0,-30 V32" strokeWidth="10" /></g>;
export const Adult = ({ x }) => <g transform={`translate(${x},740) rotate(9)`} fill="#7b8794" {...S}><circle cy="-300" r="46" /><path d="M-50,-245 h100 l14,150 h-128 Z" /><path d="M-24,-95 L-80,0 M24,-95 L90,-20 M-44,-215 L-110,-150 M44,-215 L112,-250" fill="none" strokeWidth="22" /></g>;

// 대각선: 푸우쌤과 아이들이 서로를 본다(푸우쌤이 없으면 가운데를 본다). 방향을 따로 적은 칸은 그대로
const facing = (cast, [n, x, a]) => { const p = cast.find(([m]) => m === "pooh"); return cast.length < 2 || a.some((k) => /^\^?[<>]/.test(k)) ? [] : [n === "pooh" ? (cast.some((o) => o[1] > x) ? ">>" : "<<") : x > (p ? p[1] : 960) ? "<<" : ">>"]; };
export const Picture = ({ c, dia }) => {
  const [cx, cy, z] = c.cam ?? [960, 540, 1], X = Math.min(1920 - 960 / z, Math.max(960 / z, cx)), Y = Math.min(1080 - 540 / z, Math.max(540 / z, cy));
  return (
    <div style={{ position: "absolute", width: 1920, height: 1080, transformOrigin: "0 0", transform: `scale(${z}) translate(${960 / z - X}px,${540 / z - Y}px)` }}>
      {c.notext && <style>{"text{visibility:hidden}"}</style>}
      <Back set={c.set} />
      {c.adults && <Svg>{[230, 980, 1790].map((x) => <Adult key={x} x={x} />)}</Svg>}
      <Svg>{c.props?.map(([k, x], i) => React.createElement(DRAW[k], { key: i, x }))}</Svg>
      {c.cast?.map(([n, x, a, o]) => <A key={n} n={n} x={x} y={o.y} s={(n === "pooh" ? 1.05 : 1) * (o.s ?? 1)} actions={toActions(dia ? [...a, ...facing(c.cast, [n, x, a])] : a, x)} />)}
      <Svg>{c.set === "garden" && [90, 260, 420, 980, 1130, 1700, 1840].map((x, i) => <Flower key={x} x={x} y={930 + (i % 3) * 30} c={["#ff7aa2", "#b58cf0", "#ff9a5a"][i % 3]} />)}{c.fly && <Butterfly x={c.fly[0]} y={c.fly[1]} />}</Svg>
    </div>
  );
};


const W = 980, H = 551, GAP = 14;
export const boardHeight = (no) => SCENES[no].length * (H + GAP) - GAP;
export const Board01 = ({ no, dia }) => (
  <AbsoluteFill style={{ background: "#fff", fontFamily: FONT, color: INK }}>
    {SCENES[no].map((c, i) => (
      <div key={i} style={{ position: "absolute", left: 0, top: i * (H + GAP), width: W, height: H, overflow: "hidden", border: `5px solid ${INK}`, borderRadius: 10, boxSizing: "border-box" }}>
        <div style={{ transform: `scale(${W / 1920})`, transformOrigin: "0 0" }}><Picture c={c} dia={dia} /></div>
      </div>
    ))}
  </AbsoluteFill>
);
