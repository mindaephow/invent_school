// 1편 만화 스토리보드: 장면 하나가 한 장(칸을 위에서 아래로, 말풍선에 대사). 화면에서 대본 오른쪽에 놓인다. --props='{"no":1}'
import React from "react";
import { AbsoluteFill } from "remotion";
import { Box } from "./Scene1.jsx";
import { A, INK } from "./Opening.jsx";
import { say, happy, face, turn, act, run } from "./Actor.jsx";
import { ACTS } from "./Acts.jsx";
import { SCENES } from "./ep01-cuts.js";

const FONT = "'Malgun Gothic', sans-serif", MOOD = { 놀람: "surprise", 당황: "worry", 신남: "excited" };
const HOLD = { ...ACTS, 만세: { dur: 3, f: (u, b) => ({ hands: [[-b.sx - 46, b.sy - 100], [b.sx + 46, b.sy - 100]], glad: true }) } };
const toActions = (l, x) => l.flatMap((a) => a === "~" ? [say(0.2, "", 3)] : a === "^" ? [happy(0, 4)] : a === ">" || a === "<" ? [turn(0, a === ">" ? "right" : "left", 4)] : a === "run" || a === "run>" ? [run(0, 4, x + (a === "run" ? 150 : -150))] : a[0] === "!" ? [face(0, MOOD[a.slice(1)], 4)] : HOLD[a] ? [act(0, HOLD[a], 3)] : [])
  .sort((a, b) => (a.type === "act") - (b.type === "act") || (a.m === ACTS.의자앉기 ? -1 : 0)); // 앉기 위에 손동작을 겹친다
const Svg = ({ children }) => <svg width="1920" height="1080" style={{ position: "absolute", left: 0, top: 0 }}>{children}</svg>;
const S = { stroke: INK, strokeWidth: 7, strokeLinejoin: "round" };
const Chair = ({ x }) => <g transform={`translate(${x},985)`} fill="#c98a58" {...S}><rect x="-70" y="-190" width="140" height="80" rx="10" /><path d="M-60,-110 V0 M60,-110 V0" fill="none" /><rect x="-85" y="-84" width="170" height="24" rx="8" /></g>;
const Crate = ({ x }) => <g transform={`translate(${x},901)`} fill="#e2a95f" {...S}><rect x="-60" y="-80" width="120" height="80" rx="6" /><path d="M-60,-52 H60" /></g>;
const Books = ({ x }) => ["#e8543f", "#3b8fd0", "#f2c14e", "#5aa86b", "#8b6fc0"].map((c, i) => <rect key={c} x={x - 190 + i * 74} y={820 - (i % 3) * 46} width="130" height="38" rx="6" fill={c} transform={`rotate(${[-14, 9, -28, 16, -6][i]},${x - 125 + i * 74},${840 - (i % 3) * 46})`} {...S} />);
const Stack = ({ x }) => ["#e8543f", "#3b8fd0", "#f2c14e", "#5aa86b", "#8b6fc0"].map((c, i) => <rect key={c} x={x - 70 + (i % 2) * 14} y={862 - i * 42} width="140" height="42" rx="6" fill={c} {...S} />);
const DRAW = { stack: Stack, chair: Chair, box: Crate, books: Books };

const FLOOR = { garden: "#8fcf6a", hall: "#d9c7a3" };
const Back = ({ set }) => set === "black" ? <AbsoluteFill style={{ background: "#22202b" }} /> : (
  <AbsoluteFill style={{ background: set === "garden" ? "#bfe6f7" : set === "hall" ? "#e9f0ea" : "#fbe7c2" }}>
    <Box style={{ left: 0, right: 0, top: 640, bottom: 0, background: FLOOR[set] ?? "#d3a06d", borderTop: `7px solid ${INK}` }} />
    {!set && <Box style={{ left: 620, top: 90, width: 1000, height: 330, background: "#2f6b52", border: "18px solid #8d5a36", borderRadius: 12 }} />}
    {set === "door" && <Box style={{ left: 60, top: 130, width: 400, height: 640, background: "#7fc6ea", border: `14px solid #8d5a36`, borderRadius: 8 }} />}
    {set === "hall" && <><Box style={{ left: 120, top: 60, width: 220, height: 130, background: "#5b6478", border: `7px solid ${INK}`, borderRadius: 20 }} />{[760, 1180, 1600].map((x) => <Box key={x} style={{ left: x, top: 170, width: 260, height: 260, background: "#aadcf2", border: `7px solid ${INK}` }} />)}</>}
  </AbsoluteFill>
);
const Flower = ({ x, y, c }) => <g transform={`translate(${x},${y})`} stroke={INK} strokeWidth="5"><path d="M0,0 V70" stroke="#3f8f4a" strokeWidth="10" />{[0, 72, 144, 216, 288].map((r) => <ellipse key={r} cx="0" cy="-26" rx="16" ry="24" fill={c} transform={`rotate(${r})`} />)}<circle r="13" fill="#ffd23f" /></g>;
const Butterfly = ({ x, y }) => <g transform={`translate(${x},${y}) rotate(-12)`} stroke={INK} strokeWidth="6" fill="#ff9f45"><ellipse cx="-30" cy="-16" rx="30" ry="24" /><ellipse cx="30" cy="-16" rx="30" ry="24" /><ellipse cx="-22" cy="18" rx="20" ry="18" fill="#ffd23f" /><ellipse cx="22" cy="18" rx="20" ry="18" fill="#ffd23f" /><path d="M0,-30 V32" strokeWidth="10" /></g>;
const Adult = ({ x }) => <g transform={`translate(${x},740) rotate(9)`} fill="#7b8794" {...S}><circle cy="-300" r="46" /><path d="M-50,-245 h100 l14,150 h-128 Z" /><path d="M-24,-95 L-80,0 M24,-95 L90,-20 M-44,-215 L-110,-150 M44,-215 L112,-250" fill="none" strokeWidth="22" /></g>;

const Picture = ({ c }) => {
  const [cx, cy, z] = c.cam ?? [960, 540, 1], X = Math.min(1920 - 960 / z, Math.max(960 / z, cx)), Y = Math.min(1080 - 540 / z, Math.max(540 / z, cy));
  return (
    <div style={{ position: "absolute", width: 1920, height: 1080, transformOrigin: "0 0", transform: `scale(${z}) translate(${960 / z - X}px,${540 / z - Y}px)` }}>
      <Back set={c.set} />
      {c.adults && <Svg>{[230, 980, 1790].map((x) => <Adult key={x} x={x} />)}</Svg>}
      <Svg>{c.props?.map(([k, x], i) => React.createElement(DRAW[k], { key: i, x }))}</Svg>
      {c.cast?.map(([n, x, a, o]) => <A key={n} n={n} x={x} y={o.y} s={(n === "pooh" ? 1.05 : 1) * (o.s ?? 1)} actions={toActions(a, x)} />)}
      <Svg>{c.set === "garden" && [90, 260, 420, 980, 1130, 1700, 1840].map((x, i) => <Flower key={x} x={x} y={930 + (i % 3) * 30} c={["#ff7aa2", "#b58cf0", "#ff9a5a"][i % 3]} />)}{c.fly && <Butterfly x={c.fly[0]} y={c.fly[1]} />}</Svg>
      {c.note && <Box style={{ left: c.noteX, top: 600, translate: "-50% 0", padding: "8px 24px", background: "#fff", border: `6px solid ${INK}`, borderRadius: 14, fontFamily: FONT, fontWeight: 900, fontSize: 46, whiteSpace: "nowrap" }}>{c.note}</Box>}
      {c.big && <Box style={{ left: c.big[1], top: c.big[2], translate: "-50% -50%", rotate: c.set === "black" ? "0deg" : "-6deg", whiteSpace: "nowrap", fontFamily: FONT, fontWeight: 900, fontSize: c.big[3], color: c.big[4], WebkitTextStroke: "22px white", paintOrder: "stroke fill" }}>{c.big[0]}</Box>}
    </div>
  );
};

// 말풍선. phone = 문자·방송(네모, 파란 바탕)
const Bubble = ({ line, x, y, tail, kind, w = 440 }) => {
  const [, who, text] = line.match(/^([^:]*): (.*)$/), left = Math.max(10, Math.min(970 - w, x - w / 2));
  return (
    <div style={{ position: "absolute", left, top: y, width: w, display: "flex", justifyContent: "center" }}>
      <div style={{ position: "relative", background: kind ? "#dff0ff" : "#fff", border: `4px solid ${INK}`, borderRadius: kind ? 12 : 34, padding: "8px 22px 12px", fontSize: 32, fontWeight: 900, lineHeight: 1.28, wordBreak: "keep-all", textAlign: "center" }}>
        <div style={{ fontSize: 22, color: "#3452c7" }}>{who}</div>{text}
        <div style={{ position: "absolute", bottom: -15, left: `calc(50% + ${Math.max(-28, Math.min(28, tail - left - w / 2))}px)`, width: 22, height: 22, background: "inherit", borderRight: `4px solid ${INK}`, borderBottom: `4px solid ${INK}`, transform: "rotate(45deg)" }} />
      </div>
    </div>
  );
};
const Cap = ({ children, top }) => <div style={{ position: "absolute", left: 0, [top ? "top" : "bottom"]: 0, background: "#ffe58a", borderRight: `4px solid ${INK}`, [top ? "borderBottom" : "borderTop"]: `4px solid ${INK}`, padding: "6px 18px 8px", fontSize: 28, fontWeight: 900 }}>{children}</div>;

const W = 980, H = 551, GAP = 14;
export const boardHeight = (no) => SCENES[no].length * (H + GAP) - GAP;
export const Board01 = ({ no, lines }) => (
  <AbsoluteFill style={{ background: "#fff", fontFamily: FONT, color: INK }}>
    {SCENES[no].map((c, i) => (
      <div key={i} style={{ position: "absolute", left: 0, top: i * (H + GAP), width: W, height: H, overflow: "hidden", border: `5px solid ${INK}`, borderRadius: 10, boxSizing: "border-box" }}>
        <div style={{ transform: `scale(${W / 1920})`, transformOrigin: "0 0" }}><Picture c={c} /></div>
        {c.cap && <Cap top>{c.cap}</Cap>}{c.cap2 && <Cap>{c.cap2}</Cap>}
        {c.say?.map(([n, x, y, tail, kind, w]) => <Bubble key={n} line={lines[n - 1] ?? "?: ?"} x={x} y={y} tail={tail} kind={kind} w={w} />)}
      </div>
    ))}
  </AbsoluteFill>
);
