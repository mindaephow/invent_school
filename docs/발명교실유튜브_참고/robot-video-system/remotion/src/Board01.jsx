// 1편 스토리보드 그림: 장면 하나가 한 장(컷 최대 8개). --props='{"no":1}'
import React from "react";
import { AbsoluteFill } from "remotion";
import { Box, Room } from "./Scene1.jsx";
import { A, Board, INK } from "./Opening.jsx";
import { say, happy, face, turn, act, run } from "./Actor.jsx";
import { ACTS, PROPS } from "./Acts.jsx";
import { SCENES } from "./ep01-cuts.js";

const FONT = "'Malgun Gothic', sans-serif", MOOD = { 놀람: "surprise", 당황: "worry", 신남: "excited" };
const HOLD = { ...ACTS, 만세: { dur: 3, f: (u, b) => ({ hands: [[-b.sx - 46, b.sy - 100], [b.sx + 46, b.sy - 100]], glad: true }) } };
const toActions = (l) => l.flatMap((a) => a === "~" ? [say(0.2, "", 3)] : a === "^" ? [happy(0, 4)] : a === ">" || a === "<" ? [turn(0, a === ">" ? "right" : "left", 4)] : a === "run" ? [run(0, 4, 1750)] : a[0] === "!" ? [face(0, MOOD[a.slice(1)], 4)] : HOLD[a] ? [act(0, HOLD[a], 3)] : [])
  .sort((a, b) => (a.type === "act") - (b.type === "act") || (a.m === ACTS.의자앉기 ? -1 : 0)); // 앉기 위에 손동작을 겹친다
const Svg = ({ children }) => <svg width="1920" height="1080" style={{ position: "absolute", left: 0, top: 0 }}>{children}</svg>;
const S = { stroke: INK, strokeWidth: 7, strokeLinejoin: "round" };
const Chair = ({ x }) => <g transform={`translate(${x},905)`} fill="#c98a58" {...S}><rect x="-70" y="-190" width="140" height="80" rx="10" /><path d="M-60,-110 V0 M60,-110 V0" fill="none" /><rect x="-85" y="-84" width="170" height="24" rx="8" /></g>;
const Crate = ({ x }) => <g transform={`translate(${x},821)`} fill="#e2a95f" {...S}><rect x="-60" y="-80" width="120" height="80" rx="6" /><path d="M-60,-52 H60" /></g>;
const Books = ({ x }) => ["#e8543f", "#3b8fd0", "#f2c14e", "#5aa86b", "#8b6fc0"].map((c, i) => <rect key={c} x={x - 190 + i * 74} y={820 - (i % 3) * 46} width="130" height="38" rx="6" fill={c} transform={`rotate(${[-14, 9, -28, 16, -6][i]},${x - 125 + i * 74},${840 - (i % 3) * 46})`} {...S} />);
const Stack = ({ x }) => ["#e8543f", "#3b8fd0", "#f2c14e", "#5aa86b", "#8b6fc0"].map((c, i) => <rect key={c} x={x - 70 + (i % 2) * 14} y={862 - i * 42} width="140" height="42" rx="6" fill={c} {...S} />);
const DRAW = { stack: Stack, chair: Chair, box: Crate, books: Books };

const Picture = ({ c }) => {
  const [cx, cy, z] = c.cam ?? [960, 540, 1], X = Math.min(1920 - 960 / z, Math.max(960 / z, cx)), Y = Math.min(1080 - 540 / z, Math.max(540 / z, cy));
  return (
    <div style={{ position: "absolute", width: 1920, height: 1080, transformOrigin: "0 0", transform: `scale(${z}) translate(${960 / z - X}px,${540 / z - Y}px)` }}>
      {c.set === "black" ? <AbsoluteFill style={{ background: "#22202b" }} /> : c.set === "paper" ? <AbsoluteFill style={{ background: "#fffdf4" }} /> : c.board ? <Board /> : <Room />}
      {c.board && <Box style={{ left: 130, top: 110, width: 1616, textAlign: "center", color: "#fff", fontFamily: FONT, fontWeight: 900, fontSize: 130 }}>{c.board}</Box>}
      {c.set === "door" && <><Box style={{ left: 160, top: 120, width: 560, height: 680, background: "#7fc6ea", border: `10px solid ${INK}` }} /><Box style={{ left: 640, top: 880, width: 170, height: 34, background: "#8d5a36", border: `6px solid ${INK}`, borderRadius: 10 }} /></>}
      {c.rows?.map((r, i) => <Box key={r} style={{ left: 420, top: 90 + i * 180, width: 1080, borderBottom: `6px solid ${INK}`, fontFamily: FONT, fontWeight: 900, fontSize: 110, color: INK, display: "flex", justifyContent: "space-between" }}><span>{r}</span><span style={{ color: "#e8543f" }}>○</span></Box>)}
      <Svg>{c.props?.map(([k, x], i) => React.createElement(DRAW[k], { key: i, x }))}</Svg>
      {c.cast?.map(([n, x, a]) => <A key={n} n={n} x={x} s={n === "pooh" ? 1.05 : 1} actions={toActions(a)} />)}
      {c.note && <Box style={{ left: c.note[1] - 190, top: 330, width: 400, padding: "26px 10px", background: "#fff", border: `7px solid ${INK}`, borderRadius: 34, textAlign: "center", fontFamily: FONT, fontWeight: 900, fontSize: 44, color: INK, whiteSpace: "pre-line" }}>{c.note[0]}</Box>}
      {c.big && <Box style={{ left: c.big[1], top: c.big[2], translate: "-50% -50%", whiteSpace: "nowrap", fontFamily: FONT, fontWeight: 900, fontSize: c.big[3], color: c.big[4], WebkitTextStroke: "22px white", paintOrder: "stroke fill" }}>{c.big[0]}</Box>}
    </div>
  );
};

export const Board01 = ({ no, lines }) => {
  const sc = SCENES[no - 1], K = 480 / 1920;
  let t = (no - 1) * 30;
  const mm = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
  return (
    <AbsoluteFill style={{ background: "#fff", fontFamily: FONT, color: INK }}>
      <div style={{ position: "absolute", left: 30, top: 18, fontSize: 38, fontWeight: 900 }}>1편 「출석!」 장면 {no}. {sc.title} <span style={{ fontSize: 24, color: "#5b6478" }}>{mm(t)}~{mm(t + 30)} · {sc.place}</span></div>
      {sc.cuts.map((c, i) => {
        const a = t; t += c.sec;
        return (
          <div key={i} style={{ position: "absolute", left: 20 + (i % 4) * 495, top: 86 + Math.floor(i / 4) * 450, width: 480 }}>
            <div style={{ position: "relative", width: 480, height: 270, overflow: "hidden", border: `3px solid ${INK}`, borderRadius: 8, boxSizing: "border-box" }}><div style={{ transform: `scale(${K})`, transformOrigin: "0 0" }}><Picture c={c} /></div></div>
            <div style={{ fontSize: 19, fontWeight: 900, marginTop: 6, color: "#3452c7" }}>S{no}-C{i + 1} · {mm(a)} ({c.sec}초) <span style={{ color: "#5b6478", fontWeight: 600 }}>{c.shot}</span></div>
            <div style={{ fontSize: 22, fontWeight: 800, lineHeight: 1.3, wordBreak: "keep-all" }}>{c.line ? lines[no - 1][c.line - 1] : <span style={{ color: "#b0602a" }}>({c.to})</span>}</div>
            {c.line && <div style={{ fontSize: 18, color: "#5b6478", wordBreak: "keep-all" }}>{c.to}</div>}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
