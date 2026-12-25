// 로봇 조립·수업·친구 사이 몸짓 모음. 출연진 전원이 같은 이름으로 쓴다
// 쓰는 법: import { act } from "./Actor.jsx"; import { ACTS } from "./Acts.jsx";
//   actions={[act(0, ACTS.바닥앉기, 5), act(1, ACTS.볼트조이기, 3)]}   첫 값 = 시작 초, 끝 값 = 길이(안 적으면 기본 길이)
//   앉기 + 손 동작처럼 겹쳐 쓸 수 있다(뒤에 적은 손이 이긴다). 걷기(walk)와 겹치면 들고 걷기가 된다
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Actor, act } from "./Actor.jsx";
import { ALL } from "./chars/index.js";

const K = { stroke: "#1f2d3d", strokeWidth: 5, strokeLinejoin: "round", strokeLinecap: "round" };
const G = "#c3ccd4", R = "#e8543f", Y = "#f6c945", B = "#4aa8e0";
const dot = (x, y, r = 5, f = "#fbf6e6") => <circle key={`${x},${y}`} cx={x} cy={y} r={r} fill={f} stroke={K.stroke} strokeWidth="3" />;
// 손에 쥐는 도구. (0,0) = 쥐는 자리
export const PROPS = {
  드라이버: (spin = 0) => <g><rect x="-11" y="-34" width="22" height="50" rx="9" fill={R} {...K} /><path d={`M${-6 * Math.cos(spin)},-30 V10`} stroke="#ffd0c4" strokeWidth="4" /><rect x="-4" y="16" width="8" height="46" fill={G} {...K} strokeWidth="4" /></g>,
  스패너: (a = 0) => <g transform={`rotate(${a})`}><rect x="-8" y="-84" width="16" height="96" rx="6" fill={G} {...K} /><path d="M-22,-112 L-10,-98 H10 L22,-112 Q30,-78 0,-74 Q-30,-78 -22,-112 Z" fill="#e2e8ee" {...K} /></g>,
  망치: (a = 0) => <g transform={`rotate(${a})`}><rect x="-6" y="-70" width="12" height="86" rx="5" fill="#c98a4b" {...K} /><rect x="-32" y="-92" width="64" height="30" rx="8" fill={R} {...K} /></g>,
  볼트: () => <g><rect x="-6" y="-4" width="12" height="38" fill={G} {...K} strokeWidth="4" /><rect x="-14" y="-18" width="28" height="16" rx="4" fill="#e2e8ee" {...K} strokeWidth="4" /></g>,
  프레임: (a = 0) => <g transform={`rotate(${a})`}><rect x="-80" y="-17" width="160" height="34" rx="16" fill={Y} {...K} />{[-60, -30, 0, 30, 60].map((x) => dot(x, 0))}</g>,
  블록: (c = B) => <g><rect x="-26" y="-24" width="52" height="48" rx="7" fill={c} {...K} />{dot(-11, 0)}{dot(11, 0)}</g>,
  두블록: (gap = 0) => <g><g transform={`translate(${-26 - gap},0)`}>{PROPS.블록(B)}</g><g transform={`translate(${26 + gap},0)`}>{PROPS.블록(R)}</g></g>,
  건전지: () => <g><rect x="-15" y="-28" width="30" height="58" rx="6" fill="#6bbf4e" {...K} /><rect x="-7" y="-37" width="14" height="10" fill={G} {...K} strokeWidth="4" /><path d="M3,-16 L-7,4 H1 L-3,20 L8,-2 H0 Z" fill="#fff" /></g>,
  전선: () => <g><path d="M0,18 Q-10,60 26,74 Q60,84 52,116" fill="none" stroke={K.stroke} strokeWidth="12" strokeLinecap="round" /><path d="M0,18 Q-10,60 26,74 Q60,84 52,116" fill="none" stroke={R} strokeWidth="6" strokeLinecap="round" /><rect x="-16" y="-16" width="32" height="34" rx="6" fill="#fff" {...K} /><path d="M-7,-28 V-16 M7,-28 V-16" {...K} /></g>,
  리모컨: () => <g><path d="M0,-30 V-58" {...K} />{dot(0, -62, 6, R)}<rect x="-54" y="-30" width="108" height="58" rx="22" fill="#5b6572" {...K} />{dot(-28, 0, 11, Y)}{dot(20, -8, 7, R)}{dot(36, 4, 7, B)}</g>,
  설명서: () => <g><path d="M0,-40 L-66,-52 V32 L0,44 L66,32 V-52 Z" fill="#fff" {...K} /><path d="M0,-40 V44" {...K} /><rect x="-50" y="-30" width="32" height="24" fill={B} /><path d="M-52,8 L-14,14 M14,-24 L52,-32 M14,-4 L52,-12 M14,16 L52,8" stroke="#97a3ae" strokeWidth="5" /></g>,
  상자: () => <g><path d="M-70,-30 H70 V46 H-70 Z" fill="#d9a566" {...K} /><rect x="-46" y="-52" width="30" height="26" fill={B} {...K} /><rect x="-6" y="-58" width="16" height="30" fill={G} {...K} /><circle cx="38" cy="-36" r="18" fill={Y} {...K} /><rect x="-78" y="-34" width="156" height="20" rx="5" fill="#c98a4b" {...K} /></g>,
  로봇: () => <g><path d="M-18,44 V62 M18,44 V62 M-44,0 L-56,22 M44,0 L56,22" {...K} strokeWidth="12" /><rect x="-38" y="-14" width="76" height="60" rx="12" fill={B} {...K} /><rect x="-30" y="-66" width="60" height="48" rx="12" fill="#7cc4ee" {...K} />{dot(-12, -42, 8, Y)}{dot(12, -42, 8, Y)}<path d="M0,-66 V-80" {...K} />{dot(0, -84, 6, R)}</g>,
  출석부: () => <g><rect x="-34" y="-46" width="68" height="88" rx="6" fill="#8d5a36" {...K} /><rect x="-26" y="-34" width="52" height="68" fill="#fff" /><rect x="-14" y="-54" width="28" height="16" rx="4" fill={G} {...K} strokeWidth="4" /><path d="M-18,-18 H18 M-18,-2 H18 M-18,14 H10" stroke="#97a3ae" strokeWidth="5" /></g>,
  분필: () => <rect x="-5" y="-34" width="10" height="34" rx="4" fill="#fff" {...K} strokeWidth="4" />,
  연필: () => <g transform="rotate(-150)"><path d="M-7,-44 H7 V6 L0,22 L-7,6 Z" fill={Y} {...K} strokeWidth="4" /></g>,
  종이: () => <g><rect x="-48" y="-14" width="96" height="60" rx="3" fill="#fff" {...K} strokeWidth="4" /><path d="M-32,2 H20 M-32,16 H32" stroke="#97a3ae" strokeWidth="4" /></g>,
  휴대폰: () => <g transform="scale(1.8)"><rect x="-17" y="-34" width="34" height="62" rx="7" fill="#26323f" {...K} /><rect x="-11" y="-26" width="22" height="42" fill="#bfe4f5" /></g>,
  손전등: () => <g><path d="M-16,-30 L-90,-210 H90 L16,-30 Z" fill="#ffe14d" opacity="0.45" /><rect x="-11" y="-14" width="22" height="50" rx="5" fill="#5b6572" {...K} /><path d="M-20,-32 H20 L11,-12 H-11 Z" fill={Y} {...K} /></g>,
  돋보기: () => <g><rect x="-6" y="-12" width="12" height="44" rx="5" fill="#c98a4b" {...K} /><circle cy="-42" r="31" fill="rgba(200,235,255,.45)" {...K} strokeWidth="8" /></g>,
  솔: () => <g transform="rotate(180)"><rect x="-6" y="-10" width="12" height="42" rx="5" fill={Y} {...K} /><path d="M-17,-34 H17 L11,-10 H-11 Z" fill="#fff" {...K} /></g>,
  스위치: (on) => <g><rect x="-24" y="-30" width="48" height="60" rx="9" fill="#fff" {...K} /><rect x="-10" y={on ? -20 : 0} width="20" height="22" rx="5" fill={on ? "#6bbf4e" : R} {...K} strokeWidth="4" /></g>,
  지렛대: () => <g fill="none" strokeLinecap="round"><path d="M0,40 V-70 Q0,-96 26,-96 Q40,-96 44,-80" stroke={K.stroke} strokeWidth="22" /><path d="M0,40 V-70 Q0,-96 26,-96 Q40,-96 44,-80" stroke={G} strokeWidth="12" /><path d="M-7,56 L7,36" stroke={K.stroke} strokeWidth="12" /></g>,
  펜치: () => <g {...K}><path d="M-8,-12 Q-34,20 -26,58 L-12,58 Q-16,24 4,0 Z M8,-12 Q34,20 26,58 L12,58 Q16,24 -4,0 Z" fill={R} /><path d="M-3,-8 L-24,-30 Q-26,-64 -4,-68 V-30 Z M3,-8 L24,-30 Q26,-64 4,-68 V-30 Z" fill={G} />{dot(0, -14, 7)}</g>,
  롱노즈: () => <g {...K}><path d="M-8,-12 Q-32,20 -24,58 L-11,58 Q-15,24 4,0 Z M8,-12 Q32,20 24,58 L11,58 Q15,24 -4,0 Z" fill={B} /><path d="M-3,-8 L-15,-24 L-6,-108 H-2 V-24 Z M3,-8 L15,-24 L6,-108 H2 V-24 Z" fill={G} />{dot(0, -14, 7)}</g>,
  드릴: () => <g {...K}><rect x="42" y="-46" width="46" height="10" fill={G} strokeWidth="4" /><rect x="24" y="-54" width="22" height="26" rx="4" fill="#5b6572" /><rect x="-44" y="-64" width="70" height="46" rx="16" fill={Y} /><path d="M-26,-20 H2 L-6,28 H-32 Z" fill="#5b6572" /><rect x="-44" y="26" width="52" height="22" rx="6" fill={Y} /></g>,
};
const T = PROPS, sin = (u, hz = 1) => Math.sin(u * hz * 2 * Math.PI), up = (u, a, b) => Math.max(0, Math.min(1, (u - a) / (b - a)));
const work = (b) => b.cy + 18; // 손일 하는 높이(배 앞)

// 이름: { dur: 기본 길이, f: (지난 초, 몸 치수 b, 길이) => 자세 }.  b.sx 어깨 반폭 · b.sy 어깨 · b.cy 가슴 · b.fy 눈 높이
export const ACTS = {
  // ── 로봇 조립 ──
  볼트조이기: { dur: 2.4, f: (u, b) => ({ hands: [[-26, work(b) + 26], [16 + 5 * sin(u, 2.5), work(b) - 34]], hold: [T.프레임(0), T.드라이버(u * 16)], tilt: 5 + 2 * sin(u, 1.2) }) },
  볼트풀기: { dur: 2.4, f: (u, b, n) => ({ hands: [[-26, work(b) + 26], [16 + 5 * sin(u, 2), work(b) - 34 - 26 * up(u, n * 0.6, n - 0.2)]], hold: [T.프레임(0), T.드라이버(-u * 16)], tilt: -4 }) },
  스패너조이기: { dur: 2.4, f: (u, b) => ({ hands: [[-30, work(b) + 24], [34 + 16 * sin(u, 1.2), work(b) + 6 - 12 * sin(u, 1.2)]], hold: [T.볼트(), T.스패너(-62 + 26 * sin(u, 1.2))], lean: 3 * sin(u, 1.2) }) },
  망치질: { dur: 2.1, f: (u, b) => { const h = Math.abs(sin(u, 0.75)); return { hands: [[-32, work(b) + 30], [34, work(b) - 10 - 74 * h]], hold: [T.블록(B), T.망치(-50 + 42 * h)], tilt: 4 }; } },
  꾹누르기: { dur: 1.8, f: (u, b) => { const p = Math.max(0, sin(u, 0.8)); return { hands: [[-15, work(b) - 8 + 22 * p], [15, work(b) - 8 + 22 * p]], both: <g transform="translate(0,34)">{T.블록(Y)}</g>, sink: 0.1 * p, tilt: 3, face: p > 0.4 ? "worry" : undefined }; } },
  부품끼우기: { dur: 1.8, f: (u, b, n) => { const g = 46 * (1 - up(u, n * 0.35, n * 0.55)); return { hands: [[-50 - g, work(b)], [50 + g, work(b)]], both: T.두블록(g), glad: u > n * 0.6 }; } },
  부품빼기: { dur: 1.8, f: (u, b, n) => { const g = 46 * up(u, n * 0.55, n * 0.65); return { hands: [[-50 - g + 2 * sin(u, 9) * (g ? 0 : 1), work(b)], [50 + g, work(b)]], both: T.두블록(g), face: g ? "surprise" : "worry" }; } },
  부품살펴보기: { dur: 2.4, f: (u, b) => ({ hands: [[-62, b.fy + 84], [62, b.fy + 84]], both: T.프레임(12 * sin(u, 0.6)), tilt: 6 * sin(u, 0.6) }) },
  부품고르기: { dur: 2.4, f: (u, b) => ({ hands: [[-34 + 12 * sin(u, 1.6), work(b) + 14 + 10 * sin(u, 2.1)], [34 + 12 * sin(u, 1.9), work(b) + 14 - 10 * sin(u, 2.1)]], both: <g transform="translate(0,52)">{T.상자()}</g>, tilt: 6 * sin(u, 0.7) }) },
  선꽂기: { dur: 2, f: (u, b, n) => { const k = up(u, n * 0.3, n * 0.55); return { hands: [[-56, work(b) + 10], [92 - 50 * k, work(b) + 4]], hold: [<g transform="translate(34,0) scale(1.4)">{T.블록("#3f9a5f")}</g>, <g transform="translate(-20,0) rotate(-90)">{T.전선()}</g>], glad: k === 1 }; } },
  건전지넣기: { dur: 2, f: (u, b, n) => { const k = up(u, n * 0.3, n * 0.6); return { hands: [[-56, work(b) + 34], [22, work(b) - 74 + 46 * k]], hold: [<g transform="translate(50,4) scale(1.7)">{T.블록("#5b6572")}</g>, <g transform="translate(-20,18)">{T.건전지()}</g>], glad: k === 1 }; } },
  스위치켜기: { dur: 1.6, f: (u, b, n) => { const on = u > n * 0.45; return { hands: [[-62, work(b) + 14], [on ? 34 : 60, work(b) + (on ? -14 : 24)]], hold: [<g transform="translate(46,0) scale(1.5)">{T.스위치(on)}</g>, null], glad: on, fx: on ? "✨" : null }; } },
  리모컨조종: { dur: 2.6, f: (u, b) => ({ hands: [[-46, work(b) + 4 * sin(u, 3)], [46, work(b) - 4 * sin(u, 3)]], both: T.리모컨(), lean: 7 * sin(u, 0.7), face: "excited" }) },
  설명서보기: { dur: 2.6, f: (u, b) => ({ hands: [[-58, work(b) + 4], [58, work(b) + 4]], both: T.설명서(), tilt: 5 * sin(u, 0.45) }) },
  상자들기: { dur: 2.6, f: (u, b) => ({ hands: [[-66, work(b) + 6], [66, work(b) + 6]], both: T.상자(), lean: -3 + 1.5 * sin(u, 1.7) }) },
  로봇자랑: { dur: 2, f: (u, b) => ({ behind: true, hands: [[-b.sx * 0.95, b.fy - 120 + 6 * sin(u, 2)], [b.sx * 0.95, b.fy - 120 + 6 * sin(u, 2)]], both: <g transform="translate(0,-72) scale(1.7)">{T.로봇()}</g>, glad: true, fx: "✨" }) },
  로봇안기: { dur: 2.2, f: (u, b) => ({ hands: [[-34, work(b) + 14], [34, work(b) + 14]], both: T.로봇(), glad: true, tilt: 5 * sin(u, 0.7) }) },
  부품떨어뜨리기: { dur: 1.8, f: (u, b, n) => { const k = up(u, n * 0.25, n * 0.5); return { hands: [[-62, b.cy + 8], [62, b.cy + 8]], both: <g transform={`translate(0,${-b.cy * 0.9 * k * k})`}>{T.프레임(50 * k)}</g>, face: k ? "surprise" : "smile" }; } },
  바닥에서찾기: { dur: 2.6, f: (u, b) => ({ sink: 0.6, legs: [32, -32], lean: 12 * sin(u, 0.4), hands: [[-b.sx * 0.7, b.hip * 0.35], [b.sx * 0.6 + 26 * sin(u, 0.8), b.hip * 0.5]], hold: [null, T.돋보기()], face: "worry", fx: "❓" }) },
  손전등비추기: { dur: 2.4, f: (u, b) => ({ hands: [null, [b.sx + 50, b.cy - 44]], hold: [null, <g transform={`rotate(${50 + 16 * sin(u, 0.5)})`}>{T.손전등()}</g>] }) },
  먼지털기: { dur: 1.8, f: (u, b) => ({ hands: [[-34, work(b) + 16], [16 + 26 * sin(u, 2.6), work(b) - 16]], hold: [T.블록(G), T.솔()] }) },
  고장났다: { dur: 2, f: (u, b) => ({ hands: [[-34, work(b) + 14], [34, work(b) + 14]], both: <g transform={`rotate(${10 + 2 * sin(u, 8)})`}>{T.로봇()}</g>, face: "worry", fx: "💢", tilt: 5 }) },
  // ── 수업 ──
  손들기: { dur: 1.8, f: (u, b) => ({ behind: true, hands: [null, [b.sx * 1.2 + 4 * sin(u, 2.5), b.fy - 118]], face: "excited" }) },
  칠판쓰기: { dur: 2.4, f: (u, b) => ({ hands: [null, [b.sx + 40 + 16 * sin(u, 1.7), b.fy - 20 + 16 * sin(u, 1.1)]], hold: [null, T.분필()], tilt: 4 }) },
  가리키기: { dur: 1.8, f: (u, b) => ({ hands: [[-b.sx - 8, b.hip - 20], [b.sx + 110, b.sy - 34 + 6 * sin(u, 2)]], tilt: 4 }) },
  출석부르기: { dur: 2.6, f: (u, b) => ({ hands: [[-30, work(b) - 2], [18 + 6 * sin(u, 2), work(b) - 4 + 8 * sin(u, 1)]], hold: [T.출석부(), T.연필()], mouth: ["small", "wide", "small", "o"][Math.floor(u * 7) % 4] }) },
  글씨쓰기: { dur: 2.4, f: (u, b) => ({ hands: [[-36, work(b) + 14], [20 + 16 * sin(u, 1.9), work(b) + 6 + 5 * sin(u, 3)]], both: <g transform="translate(6,0)">{T.종이()}</g>, hold: [null, T.연필()], tilt: 6 }) },
  생각하기: { dur: 2.2, f: (u, b) => ({ out: true, hands: [[-b.sx - 8, b.hip - 20], [b.sx * 0.35, b.fy + 72]], tilt: 9, fx: "💭" }) },
  아하: { dur: 1.6, f: (u, b) => ({ behind: true, hands: [null, [b.sx * 1.2, b.fy - 40 - 20 * up(u, 0, 0.3)]], fx: "💡", face: "excited" }) },
  끄덕끄덕: { dur: 1.6, f: (u) => ({ lean: 5 * Math.abs(sin(u, 1.1)), sink: 0.07 * Math.abs(sin(u, 1.1)) }) },
  도리도리: { dur: 1.6, f: (u) => ({ tilt: 11 * sin(u, 1.6), face: "worry" }) },
  쉿: { dur: 1.6, f: (u, b) => ({ out: true, hands: [[-b.sx - 8, b.hip - 20], [8, b.fy + 48]], tilt: 5, mouth: "o" }) },
  귀기울이기: { dur: 1.8, f: (u, b) => ({ hands: [null, [b.sx * 0.95, b.fy]], tilt: 11 }) },
  문자보내기: { dur: 2.2, f: (u, b) => ({ hands: [[-20, work(b) - 6], [14 + 4 * sin(u, 5), work(b) - 4 + 4 * sin(u, 4)]], hold: [T.휴대폰(), null] }) },
  전화하기: { dur: 2.2, f: (u, b) => ({ hands: [[-b.sx * 1.02, b.hip - 8], [b.sx * 1.5, b.fy + 40]], hold: [null, T.휴대폰()], tilt: 5, mouth: ["small", "wide", "closed", "o"][Math.floor(u * 6) % 4] }) },
  졸기: { dur: 2.6, f: (u) => ({ tilt: 9 + 7 * sin(u, 0.4), glad: true, fx: "💤" }) },
  바닥앉기: { dur: 3, f: () => ({ sink: 0.72, legs: [35, -35] }) },
  의자앉기: { dur: 3, f: (u, b) => ({ sink: 0.35, under: <g><path d={`M${-Math.max(80, b.sx * 0.95)},${b.hip * 0.6} V-2 M${Math.max(80, b.sx * 0.95)},${b.hip * 0.6} V-2`} {...K} stroke="#8d5a36" strokeWidth="12" /><rect x={-Math.max(100, b.sx * 1.2)} y={b.hip * 0.65 - 4} width={Math.max(200, b.sx * 2.4)} height="20" rx="8" fill="#e0a565" {...K} /></g> }) },
  // ── 친구·감정·장난 ──
  박수: { dur: 1.8, f: (u, b) => { const g = 12 + 36 * Math.abs(sin(u, 1.6)); return { hands: [[-g, b.cy - 10], [g, b.cy - 10]], glad: true }; } },
  하이파이브: { dur: 1.2, f: (u, b, n) => { const k = up(u, 0.25, n * 0.5); return { hands: [null, [b.sx + 20 + 70 * k, b.fy - 60]], glad: true, lean: 6 * k }; } },
  어깨동무: { dur: 2.4, f: (u, b) => ({ hands: [null, [b.sx + 105, b.sy - 6]], glad: true, lean: 4 * sin(u, 0.7) }) },
  건네기: { dur: 1.8, f: (u, b, n) => ({ hands: [null, [b.sx + 20 + 78 * up(u, 0.2, n * 0.5), work(b) - 20]], hold: [null, <g transform="translate(12,-34) scale(1.2)">{T.블록(R)}</g>], glad: true }) },
  엄지척: { dur: 1.6, f: (u, b) => ({ hands: [null, [b.sx + 44, b.cy - 30 - 8 * Math.abs(sin(u, 1))]], glad: true, fx: "👍" }) },
  배꼽잡고웃기: { dur: 2, f: (u, b) => ({ hands: [[-26, work(b) + 10], [26, work(b) + 10]], glad: true, mouth: "wide", lean: 4 * sin(u, 3), sink: 0.08 + 0.05 * sin(u, 5) }) },
  울기: { dur: 2.2, f: (u, b) => ({ hands: [[-32 - 5 * sin(u, 3), b.fy + 12], [32 + 5 * sin(u, 3), b.fy + 12]], glad: true, mouth: "o", fx: "💧", sink: 0.06 }) },
  화내기: { dur: 1.8, f: (u, b) => ({ hands: [[-b.sx * 1.02, b.hip - 8], [b.sx * 1.02, b.hip - 8]], face: "worry", fx: "💢", lean: 2 * sin(u, 6) }) },
  부끄러워: { dur: 2, f: (u, b) => ({ hands: [[-40, b.fy + 48], [40, b.fy + 48]], glad: true, tilt: 7 * sin(u, 0.8) }) },
  머리긁적: { dur: 1.8, f: (u, b) => ({ out: true, hands: [[-b.sx - 8, b.hip - 20], [b.sx * 0.8 + 9 * sin(u, 3.4), b.fy - 62]], face: "worry", tilt: 7 }) },
  으쓱: { dur: 1.4, f: (u, b) => ({ hands: [[-b.sx - 58, b.cy - 40], [b.sx + 58, b.cy - 40]], tilt: 8 }) },
  땀닦기: { dur: 1.8, f: (u, b) => ({ out: true, hands: [[-b.sx - 8, b.hip - 20], [b.sx * 0.6 + 14 * sin(u, 0.7), b.fy - 46]], fx: "💦" }) },
  춤추기: { dur: 3, f: (u, b) => { const q = sin(u, 0.8); return { hands: [[-b.sx - 44, b.cy - 70 * q - 30], [b.sx + 44, b.cy + 70 * q - 30]], lean: 9 * q, dx: 16 * q, legs: [8 * q, 8 * q], glad: true, fx: "🎵" }; } },
  살금살금: { dur: 2.4, f: (u, b) => ({ hands: [[-38, b.cy - 24], [38, b.cy - 24]], sink: 0.16 + 0.05 * sin(u, 1.6), legs: [14 * sin(u, 0.8), 14 * sin(u, 0.8)], lean: 6 }) },
  밀기: { dur: 2.2, f: (u, b) => ({ hands: [[b.sx + 40, b.cy + 34], [b.sx + 66, b.cy + 8]], sink: 0.14, lean: 13 + 2 * sin(u, 3), legs: [30, -8], face: "worry", fx: "💦" }) },
  당기기: { dur: 2.2, f: (u, b) => ({ hands: [[b.sx + 24, b.cy + 34], [b.sx + 60, b.cy + 6]], sink: 0.14, lean: -15 + 3 * sin(u, 2), legs: [10, -28], face: "worry", fx: "💦" }) },
  넘어지기: { dur: 2, f: (u, b, n) => { const k = up(u, 0.1, 0.45) ** 2; return { lean: 84 * k, sink: Math.max(0, 1 + (b.sx * 0.95) / b.hip) * k, free: true, legs: [20 * k, -20 * k], knees: [-40 * k, 30 * k], hands: [[-b.sx - 30, b.sy - 50], [b.sx + 30, b.sy - 50]], face: "surprise", fx: u > n * 0.4 ? "💫" : null }; } },
  빙글빙글: { dur: 2, f: (u, b) => ({ hands: [[-b.sx - 50, b.cy - 40], [b.sx + 50, b.cy - 40]], lean: u * 360 % 360, lift: 26, free: true, legs: [24, -24], knees: [-40, 40], face: "excited" }) },
  헉헉: { dur: 2, f: (u, b) => ({ hands: [[-b.sx * 0.45, b.hip * 0.8], [b.sx * 0.45, b.hip * 0.8]], sink: 0.12 + 0.05 * sin(u, 1.8), tilt: 4, mouth: "o", fx: "💦" }) },
  집중: { dur: 1.6, f: (u, b) => ({ hands: [[-b.sx * 0.9, b.hip * 0.95], [b.sx * 0.9, b.hip * 0.95]] }) },
};

// 확인판(act-show): 한 캐릭터가 모든 몸짓을 동시에 되풀이한다. --props='{"name":"zoomy"}' 로 캐릭터를 바꾼다
export const ActShow = ({ name }) => {
  const f = useCurrentFrame(), c = ALL[name], h = -c.dims.neckY - c.dims.eyeY + 210, s = 215 / h;
  return (
    <AbsoluteFill style={{ background: "#fbe7c2" }}>
      <svg width="1920" height="1920" fontFamily="Malgun Gothic" fontWeight="800" textAnchor="middle" fill="#2b2a33">
        {Object.entries(ACTS).map(([n, m], i) => {
          const x = 120 + (i % 8) * 240, y = 215 + Math.floor(i / 8) * 238;
          return <g key={n}><Actor id={`${name}${i}`} char={c} x={x} y={y} scale={s} actions={Array.from({ length: Math.ceil(6 / m.dur) }, (_, k) => act(k * m.dur, m))} /><text x={x} y={y + 22} fontSize="20">{n}</text></g>;
        })}
        <text x="1860" y="1900" fontSize="22">{(f / 30).toFixed(1)}초</text>
      </svg>
    </AbsoluteFill>
  );
};
