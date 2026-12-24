// 「우당탕탕」 오프닝 2 — 2번 곡(public/opening2.mp3, 곡 전체)의 가사 시간에 맞춘 한 편짜리 이야기:
// 달리기 → 문 벌컥 → 큰 로봇 조립 → 팔이 툭 → 불이 꺼짐 → 고침 → 행진 → 와르르
import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, staticFile, useCurrentFrame, interpolate, spring } from "remotion";
import { FPS, Box, Room, Sfx, Bolt } from "./Scene1.jsx";
import { walk, say, wave, happy, face, run, jump } from "./Actor.jsx";
import { A, Big, INK } from "./Opening.jsx";

export const OPENING2_SEC = 60.5;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };
const BEAT = 0.774; // 2번 곡 한 박(초)
// 컷 안에서도 노래 시간(초)을 그대로 쓴다. T = 지금 노래 시간, at(노래 초) = 컷 기준 초
const Start = React.createContext(0);
const useSong = () => { const a = React.useContext(Start), f = useCurrentFrame(); return { T: a + f / FPS, f, at: (s) => s - a, pop: (s) => (a + f / FPS < s ? 0 : spring({ frame: f - Math.round((s - a) * FPS), fps: FPS, config: { damping: 10 } })) }; };
const ramp = (T, a, b, from = 0, to = 1) => interpolate(T, [a, b], [from, to], clamp);
const hop = (at, s, n, i = 0) => Array.from({ length: n }, (_, k) => jump(at(s) + i * 0.1 + k * BEAT, 0.6));
const Svg = ({ children }) => <svg width="1920" height="1080" style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>{children}</svg>;
const P = { stroke: INK, strokeWidth: 9, strokeLinejoin: "round", strokeLinecap: "round" };

// 큰 로봇. (x, y) = 발바닥 가운데. off = 부품마다 [dx, dy, 회전] 만큼 떨어뜨린다. arms = 팔 각도[왼, 오른]
const Robot = ({ x, y = 900, s = 1, on = true, glad = false, open = false, off = {}, arms = [14, 14], tilt = 0, legs = [0, 0] }) => {
  const t = (n, base = "") => { const [dx, dy, r] = off[n] ?? [0, 0, 0]; return `translate(${dx},${dy}) ${base} rotate(${r})`; };
  const eye = on ? "#ffe14d" : "#4b5563";
  return (
    <Svg>
      <g transform={`translate(${x},${y}) scale(${s}) rotate(${tilt})`}>
        {[-1, 1].map((k, i) => (
          <g key={k} transform={t(i ? "legR" : "legL", `translate(${k * 62},-160)`)}>
            <g transform={`rotate(${legs[i]})`}><rect x="-26" y="0" width="52" height="125" fill="#9aa7b4" {...P} /><rect x="-52" y="112" width="104" height="48" rx="18" fill="#e8543f" {...P} /></g>
          </g>
        ))}
        {[-1, 1].map((k, i) => (
          <g key={k} transform={t(i ? "armR" : "armL", `translate(${k * 146},-372)`)}>
            <g transform={`rotate(${-k * arms[i]})`}>
              <rect x="-22" y="0" width="44" height="150" rx="16" fill="#9aa7b4" {...P} /><circle r="36" fill="#f6c945" {...P} />
              <path d="M-40,196 Q-48,146 0,146 Q48,146 40,196 L18,196 Q20,172 0,172 Q-20,172 -18,196 Z" fill="#e8543f" {...P} />
            </g>
          </g>
        ))}
        <g transform={t("body")}>
          <rect x="-140" y="-410" width="280" height="262" rx="34" fill="#4aa8e0" {...P} />
          <rect x="-86" y="-364" width="172" height="150" rx="16" fill={open ? "#26323f" : "#dff1fb"} {...P} />
          {open ? (
            <g fill="none" strokeWidth="11" strokeLinecap="round">
              <path d="M-66,-330 H66 M-66,-250 H66" stroke="#6bbf4e" />
              <path d={on ? "M-66,-290 H66" : "M-66,-290 H-16 Q0,-290 -4,-262 M66,-290 H24 Q10,-290 14,-316"} stroke="#e8543f" />
            </g>
          ) : [["#e8543f", -48], ["#f6c945", 0], ["#6bbf4e", 48]].map(([c, cx], i) => <circle key={c} cx={cx} cy="-290" r="19" fill={on ? c : "#8b97a3"} {...P} strokeWidth="6" />)}
        </g>
        <g transform={t("head")}>
          <rect x="-24" y="-438" width="48" height="36" fill="#9aa7b4" {...P} />
          <path d="M0,-600 V-650" {...P} /><circle cy="-662" r="20" fill={on ? "#e8543f" : "#8b97a3"} {...P} />
          <rect x="-112" y="-600" width="224" height="166" rx="40" fill="#7cc4ee" {...P} />
          {[-50, 50].map((cx) => glad && on
            ? <path key={cx} d={`M${cx - 26},-520 Q${cx},-560 ${cx + 26},-520`} fill="none" {...P} strokeWidth="13" />
            : <g key={cx}><circle cx={cx} cy="-530" r="33" fill={eye} {...P} />{on && <circle cx={cx} cy="-530" r="13" fill={INK} />}</g>)}
          <path d={on ? "M-42,-474 Q0,-440 42,-474" : "M-36,-464 H36"} fill="none" {...P} />
        </g>
      </g>
    </Svg>
  );
};

// 달리는 길: scroll 만큼 왼쪽으로 흐른다(먼 것은 천천히)
const Street = ({ scroll = 0 }) => (
  <AbsoluteFill style={{ background: "#aee0f7", overflow: "hidden" }}>
    <Svg>
      <circle cx="1640" cy="170" r="90" fill="#ffd84d" />
      {[0, 1, 2, 3].map((i) => { const cx = 2500 - ((scroll * 0.15 + i * 720) % 2880); return <path key={i} d={`M${cx - 130},230 a50,50 0 0 1 60,-60 a70,70 0 0 1 130,0 a50,50 0 0 1 60,60 Z`} fill="#fff" />; })}
      {[0, 1, 2, 3, 4].map((i) => <ellipse key={i} cx={2700 - ((scroll * 0.3 + i * 700) % 3500)} cy="800" rx="480" ry="250" fill="#8fd17a" />)}
      {[0, 1, 2, 3, 4, 5, 6].map((i) => {
        const x = 2100 - ((scroll * 0.7 + i * 380) % 2660), h = 230 + ((i * 97) % 130), c = ["#f7a38b", "#ffe08a", "#c9b3ea", "#9fd8cf", "#f6b8cf", "#ffc78a", "#b9d3f5"][i];
        return (
          <g key={i} transform={`translate(${x},800)`}>
            <rect x="0" y={-h} width="270" height={h} fill={c} {...P} strokeWidth="7" /><path d={`M-24,${-h} L135,${-h - 110} L294,${-h} Z`} fill="#c9583f" {...P} strokeWidth="7" />
            <rect x="40" y={-h + 40} width="64" height="64" fill="#e6f6fd" {...P} strokeWidth="6" /><rect x="166" y={-h + 40} width="64" height="64" fill="#e6f6fd" {...P} strokeWidth="6" /><rect x="100" y="-100" width="70" height="100" fill="#8d5a36" {...P} strokeWidth="6" />
          </g>
        );
      })}
      <rect x="-10" y="800" width="1940" height="290" fill="#77808c" {...P} />
      {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => <rect key={i} x={2100 - ((scroll + i * 300) % 2400)} y="925" width="150" height="16" rx="8" fill="#fff" />)}
    </Svg>
  </AbsoluteFill>
);

const Rays = ({ c1, c2, spin = 0.4 }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ background: c1, overflow: "hidden" }}><Svg><g transform={`translate(960,560) rotate(${f * spin})`}>{Array.from({ length: 12 }, (_, i) => <path key={i} d="M0,0 L1500,-190 L1500,190 Z" transform={`rotate(${i * 30})`} fill={c2} />)}</g></Svg></AbsoluteFill>;
};
const Floor = ({ color = "#c9915c" }) => <Box style={{ left: 0, right: 0, top: 830, bottom: 0, background: color, borderTop: `8px solid ${INK}` }} />;
// 뭉게구름 먼지
const Dust = ({ x, y, r, seed = 0 }) => {
  const f = useCurrentFrame();
  return <Svg><g transform={`translate(${x},${y})`}>{Array.from({ length: 13 }, (_, i) => { const a = i * 2.4 + seed, d = i ? r * (0.55 + 0.12 * Math.sin(f / 3 + i)) : 0; return <circle key={i} cx={Math.cos(a) * d * 1.25} cy={Math.sin(a) * d * 0.8} r={r * (0.42 + 0.05 * Math.sin(f / 2 + i * 2))} fill={i % 3 ? "#fff" : "#ece6da"} stroke="#b9b1a3" strokeWidth="6" />; })}<ellipse rx={r * 0.75} ry={r * 0.5} fill="#fff" /></g></Svg>;
};
const Logo = ({ y = 400, w = 1300, k = 1 }) => <Img src={staticFile("logo.svg")} style={{ position: "absolute", left: 960 - w / 2, top: y, width: w, translate: "0 -50%", scale: String(k) }} />;

// 0–1.8 준비, 출발!
const Ready = () => {
  const { T, at } = useSong();
  return (
    <AbsoluteFill>
      <Street />
      {[["gear-small", 800, 0.9], ["boardy", 1200, 1.05], ["zoomy", 1630, 1.15]].map(([n, x, s]) => <A key={n} n={n} x={x} y={900} s={s} actions={[face(at(1.21), "excited"), jump(at(1.21), 0.55)]} />)}
      <A n="pooh" x={330} y={905} s={1.45} actions={[say(at(0.4), "준비", 0.6), say(at(1.21), "출발", 0.6), happy(at(1.21)), wave(at(1.1), 0.9)]} />
      {T >= 1.21 ? <Big key="b" x={1200} y={230} size={240}>출발!</Big> : T >= 0.46 && <Big key="a" x={1200} y={230} size={200} color="#3b7ac2">준비…</Big>}
    </AbsoluteFill>
  );
};

// 1.8–9.35 한 명씩 뛰어들어 온다(뒤에 온 친구는 뒤에 선다)
const Dash = () => {
  const { T, at } = useSong();
  return (
    <AbsoluteFill>
      <Street scroll={(T - 1.8) * 900} />
      {[["gear-big", 6.27, 290, 0.95, 880], ["angie", 4.72, 660, 0.95, 905], ["boardy", 3.17, 1080, 1, 880], ["zoomy", 1.8, 1520, 1.1, 905]].map(([n, s, x, sc, y]) => (
        <A key={n} n={n} x={x} y={y} s={sc} actions={[run(at(s) + 0.9, 99, x - 0.01), run(at(s), 0.9, -300)]} />
      ))}
      {T < 4.4 && <Sfx text="다다다다!" x={620} y={260} size={150} delay={at(3.17) * FPS} />}
      {T >= 6.27 && <Sfx text="같이 가!" x={430} y={300} size={130} color="#3b7ac2" delay={at(6.27) * FPS} />}
      {T >= 7.8 && <Sfx text="서둘러!" x={1420} y={300} size={150} delay={at(7.8) * FPS} />}
    </AbsoluteFill>
  );
};

// 9.35–13.6 외침 박자마다 만화 칸이 쾅쾅 박힌다(두 바퀴)
const HITS = [[9.35, "우!", "zoomy", "#ffd24d"], [10.13, "당!", "boardy", "#ff9d8a"], [10.53, "탕탕!", "gear-big", "#a8d8ff"], [11.3, "우!", "angie", "#b8ecb0"], [12.05, "당!", "gear-small", "#e2c4ff"], [12.45, "탕탕!", "gear-mid", "#ffc78a"]];
const Panels = () => {
  const { T, pop, at } = useSong();
  return (
    <AbsoluteFill style={{ background: INK, overflow: "hidden" }}>
      {HITS.map(([s, word, n, bg], i) => T >= s && !(i < 3 && T > HITS[i + 3][0] + 0.4) && (
        <Box key={s} style={{ left: 24 + (i % 3) * 632, top: 24, width: 608, height: 1032, background: bg, overflow: "hidden", borderRadius: 18, translate: `0 ${(1 - pop(s)) * (i % 2 ? 1100 : -1100)}px` }}>
          <Box style={{ left: -((i % 3) * 632) - 24, top: -24, width: 1920, height: 1080 }}>
            <A n={n} x={328 + (i % 3) * 632} y={1000} s={n === "gear-small" ? 1.9 : 1.6} actions={[jump(at(s) + 0.1, 0.6), face(at(s), "excited"), wave(at(s) + 0.6, 0.9)]} />
            <Box style={{ left: 328 + (i % 3) * 632, top: 200, translate: "-50% -50%", rotate: `${i % 2 ? 6 : -6}deg`, fontFamily: "'Malgun Gothic', sans-serif", fontWeight: 900, fontSize: i % 3 === 2 ? 210 : 280, color: "#e8543f", whiteSpace: "nowrap", WebkitTextStroke: "24px white", paintOrder: "stroke fill" }}>{word}</Box>
          </Box>
        </Box>
      ))}
    </AbsoluteFill>
  );
};

// 13.6–15.5 다 같이 부딪쳐 먼지 구름
const Cloud = () => {
  const { f, pop } = useSong();
  return (
    <AbsoluteFill>
      <Street scroll={5600} />
      <A n="zoomy" x={420 + Math.sin(f) * 8} y={890} actions={[face(0, "surprise")]} />
      <A n="gear-big" x={1500 + Math.cos(f) * 8} y={890} actions={[face(0, "surprise")]} />
      <Dust x={960 + Math.sin(f * 1.7) * 10} y={560} r={430} />
      <Logo y={540} w={1240} k={pop(13.6)} />
    </AbsoluteFill>
  );
};

// 15.5–19 문이 덜컹덜컹 → 벌컥! 문짝째 넘어지고 우르르
const Burst = () => {
  const { T, f, at } = useSong();
  const open = T >= 17.95, fall = ramp(T, 17.95, 18.12), shake = open ? 0 : Math.sin(f * 2.3) * ramp(T, 15.6, 17.8, 2, 14);
  return (
    <AbsoluteFill>
      <Room wall="#cfeaf6" />
      <Box style={{ left: 60, top: 60, width: 560, height: 420, background: "#2f6b52", border: "16px solid #8d5a36", borderRadius: 10, outline: `6px solid ${INK}`, color: "#fff", fontFamily: "'Malgun Gothic', sans-serif", fontWeight: 900, fontSize: 84, textAlign: "center", lineHeight: "190px" }}>발명교실</Box>
      <Box style={{ left: 960, top: 120, width: 560, height: 680, background: "#7fc6ea", border: `10px solid ${INK}` }} />
      {!open && <Box style={{ left: 970 + shake, top: 130, width: 540, height: 660, background: "#a86b3f", outline: `8px solid ${INK}`, rotate: `${shake * 0.12}deg` }}><Box style={{ left: 60, top: 60, width: 420, height: 240, background: "#c98a58", border: `6px solid ${INK}` }} /><Box style={{ left: 450, top: 360, width: 46, height: 46, borderRadius: 30, background: "#f2c14e", border: `6px solid ${INK}` }} /></Box>}
      {open && <Svg><path d={`M970,800 L1510,800 L${1510 + 110 * fall},${130 + 850 * fall} L${970 - 110 * fall},${130 + 850 * fall} Z`} fill="#a86b3f" {...P} /></Svg>}
      {open && [["boardy", 1420, 0.95, 850], ["gear-big", 1020, 0.95, 850], ["zoomy", 1230, 1.1, 905]].map(([n, x, s, y], i) => { const k = ramp(T, 17.98 + i * 0.05, 18.3 + i * 0.05); return <A key={n} n={n} x={1240 + (x - 1240) * k} y={790 + (y - 790) * k} s={s * (0.45 + 0.55 * k)} actions={[face(0, "excited"), jump(at(17.98) + i * 0.05, 0.5), wave(at(18.3), 1)]} />; })}
      <A n="pooh" x={330} s={1.05} actions={open ? [face(0, "surprise"), jump(at(17.98), 0.5)] : [happy(0, at(16.9)), wave(0.2, 1.3), say(0.3, "어서 와", 1.1), face(at(16.9), "surprise")]} />
      {!open && T > 16 && <Sfx text="덜컹덜컹" x={1715} y={330} size={84} color="#3b5f9e" delay={at(16.1) * FPS} />}
      {open && <Sfx text="벌컥!" x={1240} y={210} size={210} delay={at(17.95) * FPS} />}
    </AbsoluteFill>
  );
};

// 19–21.7 비탈길: 커다란 너트가 데굴데굴 쫓아온다
const Nut = ({ x, y, r, rot }) => <Svg><g transform={`translate(${x},${y}) rotate(${rot})`}><path d={Array.from({ length: 6 }, (_, i) => `${i ? "L" : "M"}${r * Math.cos((i * Math.PI) / 3)},${r * Math.sin((i * Math.PI) / 3)}`).join("") + "Z"} fill="#c3ccd6" {...P} strokeWidth="12" /><circle r={r * 0.5} fill="#ffe9b8" {...P} strokeWidth="12" /><path d={`M${-r * 0.72},${-r * 0.2} L${-r * 0.5},${-r * 0.62}`} stroke="#fff" strokeWidth="16" strokeLinecap="round" /></g></Svg>;
const Slope = () => {
  const { T, f, at } = useSong();
  const k = T - 19;
  return (
    <AbsoluteFill style={{ background: "#ffe9b8", overflow: "hidden" }}>
      <AbsoluteFill style={{ rotate: "9deg", scale: "1.2" }}>
        <Box style={{ left: -300, right: -300, top: 760, height: 900, background: "#e0a565", borderTop: `10px solid ${INK}` }} />
        {Array.from({ length: 9 }, (_, i) => <Box key={i} style={{ left: 2200 - ((k * 900 + i * 300) % 2700), top: 850, width: 130, height: 12, borderRadius: 6, background: "#b97f45" }} />)}
        <Nut x={330 + k * 70} y={530} r={250} rot={f * 9} />
        {[["gear-mid", 900, 0.9], ["zoomy", 1270, 0.95], ["boardy", 1620, 0.85]].map(([n, x, s]) => <A key={n} n={n} x={x} y={770} s={s} actions={[run(0, 9, x - 40)]} />)}
        {[0, 1, 2].map((i) => <Bolt key={i} s={0.55} x={760 + i * 420 + k * 60} y={200 + Math.abs(Math.sin(k * 5 + i)) * -120 + 60} rot={f * 14 + i * 80} />)}
      </AbsoluteFill>
      <Sfx text="데굴데굴~" x={1380} y={170} size={170} delay={at(20.1) * FPS} />
    </AbsoluteFill>
  );
};

// 21.7–27.2 어두운 무대: 외침마다 큰 로봇이 한 덩어리씩 붙는다
const Build = () => {
  const { T, at, pop } = useSong();
  const from = (s, dx, dy, r) => { const k = 1 - pop(s); return [dx * k, dy * k, r * k]; };
  const lit = T >= 24.8;
  const word = T >= 24.8 ? ["과학!", "#3b7ac2", 24.8] : T >= 23.45 ? ["로봇!", "#e8543f", 23.45] : T >= 22.5 ? ["과학!", "#3b7ac2", 22.5] : T >= 22.1 ? ["로봇!", "#e8543f", 22.1] : null;
  return (
    <AbsoluteFill>
      {lit ? <Rays c1="#ffd24d" c2="#ffe48f" /> : <AbsoluteFill style={{ background: "#27304a" }}><Svg><path d="M800,-20 H1120 L1420,900 H500 Z" fill="#4a5878" /></Svg></AbsoluteFill>}
      <Floor color={lit ? "#e0a565" : "#3a4564"} />
      <Robot x={960} y={905} s={1.15} on={lit} glad={T > 25.6} arms={lit ? [130 + Math.sin(T * 8) * 12, 130 - Math.sin(T * 8) * 12] : [14, 14]}
        off={{ legL: from(22.1, -200, 900, 40), legR: from(22.1, 200, 900, -40), body: from(22.5, 0, -1100, 30), armL: from(23.45, -1300, 0, -200), armR: from(23.45, 1300, 0, 200), head: from(24.0, 0, -1100, -60) }} />
      {lit && [["gear-mid", 170, 0.85], ["zoomy", 440, 0.9], ["boardy", 1480, 0.9], ["angie", 1760, 0.85]].map(([n, x, s], i) => <A key={n} n={n} x={x} s={s} actions={[happy(0), ...hop(at, 24.8, 4, i)]} />)}
      {word && <Big key={word[2]} x={word[2] === 22.1 || word[2] === 23.45 ? 390 : 1530} y={lit ? 190 : 330} size={210} color={word[1]}>{word[0]}</Big>}
    </AbsoluteFill>
  );
};

// 27.2–29.55 결승선: 먼저 온 친구들이 늦는 친구를 응원한다
const Finish = () => {
  const { T, at } = useSong();
  const inn = T >= 29.0;
  return (
    <AbsoluteFill>
      <Street scroll={300} />
      <Svg><rect x="1150" y="230" width="22" height="640" fill="#fff" {...P} /><rect x="1810" y="230" width="22" height="640" fill="#fff" {...P} /><rect x="1130" y="180" width="722" height="120" fill="#e8543f" {...P} /><text x="1491" y="266" textAnchor="middle" fontFamily="Malgun Gothic" fontWeight="900" fontSize="84" fill="#fff">도착!</text></Svg>
      {[["zoomy", 1360, 0.9, 860], ["boardy", 1640, 0.9, 860]].map(([n, x, s, y], i) => <A key={n} n={n} x={x} y={y} s={s} actions={[happy(0), say(0.1, "", 2), ...hop(at, 27.4, 3, i)]} />)}
      <A n="gear-small" x={1060} y={912} s={1.25} actions={inn ? [happy(0), jump(at(29.0), 0.55)] : [walk(0, at(29.0), 330)]} />
      <Sfx text={inn ? "해냈다!" : "힘내!"} x={inn ? 700 : 760} y={300} size={150} color={inn ? "#2f8f5b" : "#e8543f"} delay={inn ? at(29.0) * FPS : 8} />
    </AbsoluteFill>
  );
};

// 29.55–33.95 로봇 팔이 툭 → 다 같이 들어서 착!
const ArmOff = () => {
  const { T, at } = useSong();
  const down = ramp(T, 29.9, 30.25), up = ramp(T, 31.4, 32.25), k = down * (1 - up), fixed = T >= 32.3;
  const lifting = T > 30.6 && !fixed;
  return (
    <AbsoluteFill>
      <Room wall={fixed ? "#d8f0c8" : "#f6d9b0"} />
      <Robot x={960} y={905} s={1.1} glad={fixed} arms={[14, fixed ? 135 + Math.sin(T * 9) * 14 : 14]} off={{ armR: [300 * k, 330 * k * k, 75 * k] }} tilt={T > 29.9 && T < 30.6 ? Math.sin(T * 40) * 1.5 : 0} />
      {fixed && <Svg><g transform="translate(1121,496)">{[45, -45].map((a) => <rect key={a} x="-60" y="-15" width="120" height="30" fill="#fff" {...P} strokeWidth="6" transform={`rotate(${a})`} />)}</g></Svg>}
      <A n="zoomy" x={360} s={1} actions={fixed ? [happy(0), ...hop(at, 32.3, 2)] : [face(at(29.95), "surprise", 1.4), wave(at(31.4), 0.8)]} />
      <A n="gear-mid" x={1420 + 110 * k} s={0.95} actions={fixed ? [happy(0), ...hop(at, 32.3, 2, 1)] : lifting ? [face(0, "excited"), wave(at(30.7), 1.6, 1), wave(at(30.7), 1.6, -1)] : [face(at(29.95), "surprise")]} />
      {T < 31.3 && <Sfx text="툭!" x={1530} y={300} size={190} delay={at(30.1) * FPS} />}
      {fixed && <Sfx text="착!" x={1500} y={260} size={210} color="#2f8f5b" delay={at(32.3) * FPS} />}
    </AbsoluteFill>
  );
};

// 33.95–37.1 불이 꺼짐 → 손전등으로 찾기 → 끊어진 선을 이어 번쩍!
const Dark = () => {
  const { T, at } = useSong();
  const on = T >= 36.8, look = T >= 35.6;
  const bx = 960 + (look ? 190 * Math.cos((T - 35.6) * 4) * ramp(T, 35.6, 36.6, 1, 0) : 0), by = 555 - (look ? 160 * Math.sin((T - 35.6) * 5) * ramp(T, 35.6, 36.6, 1, 0) : 0);
  return (
    <AbsoluteFill>
      {on ? <Rays c1="#8fd6ff" c2="#c4ebff" /> : <AbsoluteFill style={{ background: "#39435f" }} />}
      <Floor color={on ? "#c9915c" : "#4a4a63"} />
      <Robot x={960} y={905} s={1.2} on={on} open arms={on ? [120, 120] : [4, 4]} />
      {!on && <AbsoluteFill style={{ background: look ? `radial-gradient(circle 190px at ${bx}px ${by}px, rgba(255,240,170,0.35) 0 96%, rgba(24,28,52,0.62) 100%)` : "rgba(24,28,52,0.5)" }} />}
      <A n="boardy" x={360} s={1.05} actions={on ? [happy(0), jump(at(36.8), 0.6)] : [face(0, "worry"), ...(look ? [wave(at(35.6), 1.1)] : [])]} />
      <A n="angie" x={1560} s={1.05} actions={on ? [happy(0), jump(at(36.8), 0.6)] : [face(0, look ? "smile" : "worry")]} />
      {!look && <Sfx text="어… 꺼졌네?" x={400} y={270} size={110} color="#5f7fc4" delay={8} />}
      {on && <Sfx text="번쩍!" x={1480} y={200} size={210} color="#e8543f" delay={at(36.8) * FPS} />}
    </AbsoluteFill>
  );
};

// 37.1–40.15 작은 톱니가 커다란 스패너를 번쩍 든다
const Myself = () => {
  const { T, at, pop } = useSong();
  const k = pop(38.55);
  return (
    <AbsoluteFill>
      <Rays c1="#ff9d6b" c2="#ffb98f" />
      <Floor />
      <A n="zoomy" x={330} s={0.95} actions={[happy(at(38.55)), ...hop(at, 38.55, 2)]} />
      <A n="pooh" x={1600} s={1.05} actions={[happy(at(38.55)), wave(at(38.7), 1.3)]} />
      <A n="gear-small" x={960} y={905} s={1.9} actions={[face(0, k ? "excited" : "worry"), ...(k ? [wave(at(38.55), 3, 1), wave(at(38.55), 3, -1)] : [])]} />
      <Svg><g transform={`translate(960,${820 - 430 * k}) rotate(${(1 - k) * -6 + Math.sin(T * 9) * 2})`}>
        <rect x="-300" y="-30" width="600" height="60" rx="26" fill="#c3ccd6" {...P} />
        {[-1, 1].map((s) => <path key={s} transform={`translate(${s * 330},0) scale(${s},1)`} d="M-60,-62 Q30,-100 84,-52 L24,-22 V22 L84,52 Q30,100 -60,62 Z" fill="#e2e8ee" {...P} />)}
      </g></Svg>
      {k > 0 && <Sfx text="내가 했어!" x={960} y={170} size={170} delay={at(38.55) * FPS} />}
    </AbsoluteFill>
  );
};

// 40.15–46.35 괴짜 패션쇼: 한 명씩 → 다 같이. 모자 = 깔때기·냄비·프로펠러·꽃
const HATS = {
  funnel: <><path d="M-78,0 H78 L20,-86 V-150 H-20 V-86 Z" fill="#c3ccd6" {...P} /></>,
  pot: <><path d="M-150,-40 H-84 M84,-40 H150" {...P} strokeWidth="18" /><path d="M-88,-8 V-92 H88 V-8 Z" fill="#e8543f" {...P} /><ellipse cy="-92" rx="88" ry="16" fill="#f4887a" {...P} /></>,
  flower: <>{[0, 1, 2, 3, 4, 5].map((i) => <circle key={i} cx={46 * Math.cos(i * 1.047)} cy={-90 + 46 * Math.sin(i * 1.047)} r="32" fill="#ff8fb8" {...P} strokeWidth="6" />)}<path d="M0,-54 V0" {...P} stroke="#2f8f5b" strokeWidth="14" /><circle cy="-90" r="28" fill="#ffd84d" {...P} strokeWidth="6" /></>,
};
const Prop = () => { const f = useCurrentFrame(); return <><path d="M-80,0 Q-80,-76 0,-76 Q80,-76 80,0 Z" fill="#6bbf4e" {...P} /><path d="M0,-76 V-112" {...P} /><ellipse cy="-116" rx={20 + 90 * Math.abs(Math.cos(f * 0.9))} ry="15" fill="#f6c945" {...P} /></>; };
// [캐릭터, 모자, 모자 높이(발에서, 배율 1), 바탕]
const STARS = [["zoomy", "funnel", 292, "#ffd24d", "#ffe48f"], ["boardy", "pot", 330, "#8fd6ff", "#c4ebff"], ["angie", "prop", 318, "#ffb0c8", "#ffd0de"], ["gear-mid", "flower", 300, "#b8ecb0", "#d6f6d0"]];
const Star = ({ i, x, y = 905, s, at0 }) => {
  const [n, hat, h] = STARS[i], f = useCurrentFrame(), sway = Math.sin(f / 5 + i) * 4;
  return <div style={{ position: "absolute", inset: 0, transformOrigin: `${x}px ${y}px`, rotate: `${sway}deg` }}><A n={n} x={x} y={y} s={s} actions={[happy(0), wave(at0, 1.1, i % 2 ? 1 : -1)]} /><Svg><g transform={`translate(${x},${y - h * s}) scale(${s * 0.85})`}>{hat === "prop" ? <Prop /> : HATS[hat]}</g></Svg></div>;
};
const Quirky = () => {
  const { T, at } = useSong();
  const cuts = [40.15, 41.7, 43.25, 44.6], i = cuts.findLastIndex((c) => T >= c - 0.001), all = i === 3;
  const st = STARS[all ? 3 : i];
  return (
    <AbsoluteFill>
      <Rays key={i} c1={st[3]} c2={st[4]} spin={1} />
      <Floor color="#c65b7c" />
      {all ? STARS.map((_, j) => <Star key={j} i={j} x={300 + j * 440} s={1.15} at0={at(44.7)} />) : <Star key={i} i={i} x={960} s={2} at0={at(cuts[i]) + 0.1} />}
      {all && <Sfx text="우리는 괴짜들!" x={960} y={190} size={165} delay={at(44.6) * FPS} />}
    </AbsoluteFill>
  );
};

// 46.35–51.7 로봇과 다 같이 춤
const Dance = () => {
  const { T, at } = useSong();
  const b = Math.floor((T - 46.51) / BEAT), side = b % 2 ? 1 : -1, sw = Math.sin(((T - 46.51) / BEAT) * Math.PI);
  const c = [["#ffd24d", "#ffe48f"], ["#ff9db5", "#ffc2d1"], ["#8fd6ff", "#c4ebff"], ["#b8ecb0", "#d6f6d0"]][((b % 4) + 4) % 4];
  return (
    <AbsoluteFill>
      <Rays c1={c[0]} c2={c[1]} spin={1.2} />
      <Floor color="#7d5bb0" />
      <Robot x={960 + sw * 40} y={905} s={1.1} glad tilt={sw * 5} arms={side > 0 ? [150, 60] : [60, 150]} legs={[sw * 8, sw * 8]} />
      {[["pooh", 200, 1], ["zoomy", 540, 0.95], ["boardy", 1380, 0.95], ["gear-big", 1720, 0.9]].map(([n, x, s], i) => <A key={n} n={n} x={x} s={s} actions={[say(0, "", 5), happy(0), ...hop(at, 46.9 + (i % 2) * BEAT * 0.5, 6), wave(at(48.9), 2, i % 2 ? 1 : -1)]} />)}
    </AbsoluteFill>
  );
};

// 51.7–57.45 거리 행진 → 로봇이 휘청
const Parade = () => {
  const { T, at } = useSong();
  const wob = ramp(T, 55.8, 57.4), st = Math.sin((T / BEAT) * Math.PI * 2), stop = T >= 55.8;
  return (
    <AbsoluteFill>
      <Street scroll={Math.min(T, 55.8) * 330} />
      <Robot x={960} y={890} s={1.15} on glad={!stop} tilt={stop ? Math.sin((T - 55.8) * 7) * 12 * wob : st * 1.5} legs={stop ? [0, 0] : [st * 20, -st * 20]} arms={stop ? [80 + wob * 40, 80 + wob * 40] : [14 + st * 25, 14 - st * 25]} />
      {[["gear-small", 180, 1], ["gear-mid", 480, 0.9], ["zoomy", 1430, 1], ["pooh", 1740, 1.05]].map(([n, x, s], i) => (
        <A key={n} n={n} x={x} s={s} actions={stop ? [face(at(55.9), "surprise")] : [walk(0, 9, x - 0.01), say(0, "", 4), wave(0.4 + i * 0.6, 1.6, i % 2 ? 1 : -1)]} />
      ))}
      {!stop && Array.from({ length: 22 }, (_, i) => <Box key={i} style={{ left: (i * 197) % 1900, top: ((T * (180 + (i % 5) * 40) + i * 131) % 1100) - 40, width: 22, height: 34, background: ["#e8543f", "#f6c945", "#6bbf4e", "#4aa8e0", "#ff8fb8"][i % 5], rotate: `${T * 200 + i * 40}deg` }} />)}
      {stop && <Sfx text="어? 어어?" x={420} y={250} size={150} color="#3b5f9e" delay={at(55.9) * FPS} />}
    </AbsoluteFill>
  );
};

// 57.45–60.5 탕! 탕! 와르르 → 로고
const Crash = () => {
  const { T, at, pop } = useSong();
  const k = pop(57.72), g = (n) => ({ legL: [-470, 90, -80], legR: [500, 90, 85], armL: [-560, 330, 70], armR: [560, 330, -70], body: [150, 135, 9], head: [-110, 400, -16] })[n].map((v) => v * k);
  const smoke = ramp(T, 58.2, 59.0, 1, 0);
  return (
    <AbsoluteFill>
      <Street scroll={55.8 * 330} />
      <Robot x={960} y={890} s={1.15} on glad={T > 59} off={Object.fromEntries(["legL", "legR", "armL", "armR", "body", "head"].map((n) => [n, g(n)]))} />
      {T > 57.72 && smoke > 0 && <AbsoluteFill style={{ opacity: smoke }}><Dust x={560} y={760} r={260} /><Dust x={1360} y={760} r={260} seed={2} /><Dust x={960} y={700} r={330} seed={4} /></AbsoluteFill>}
      {[["gear-mid", 190, 0.9], ["zoomy", 1730, 1]].map(([n, x, s], i) => <A key={n} n={n} x={x} s={s} actions={T > 59 ? [happy(0), wave(at(59.05), 1.3, i ? 1 : -1)] : [face(0, "surprise"), jump(at(57.72), 0.5)]} />)}
      {T >= 57.93 && <Logo y={270} w={1200} k={pop(57.93)} />}
    </AbsoluteFill>
  );
};

const CUTS = [[0, Ready], [1.8, Dash], [9.35, Panels], [13.6, Cloud], [15.5, Burst], [19.0, Slope], [21.7, Build], [27.2, Finish], [29.55, ArmOff], [33.95, Dark], [37.1, Myself], [40.15, Quirky], [46.35, Dance], [51.7, Parade], [57.45, Crash]];
// [시작초, 끝초, 자막]
const LYRICS = [
  [16.0, 18.95, "우당탕탕 문이 벌컥!"], [19.0, 21.65, "볼트 너트 데굴데굴"], [22.1, 23.4, "로봇! (과학!)"], [23.45, 26.3, "로봇! (과학!)"],
  [27.25, 29.5, "속도가 달라도 괜찮아"], [29.6, 31.3, "부서져도 괜찮아"], [31.35, 33.9, "붙이면 돼!"],
  [34.0, 35.55, "안 움직여도 괜찮아"], [35.6, 37.05, "찾아서 고치면 돼"], [37.15, 40.1, "스스로 할 수 있어!"],
  [40.2, 43.2, "괴짜라도 괜찮아"], [43.3, 46.3, "우리는 괴짜들!"], [46.45, 48.0, "우리는 우당탕탕!"], [48.05, 51.3, "스스로 할 수 있어!"], [51.9, 55.7, "우리는~"],
];
const fr = (s) => Math.round(s * FPS);

export const Opening2 = () => (
  <AbsoluteFill>
    <Audio src={staticFile("opening2.mp3")} />
    {CUTS.map(([a, C], i) => (
      <Sequence key={a} from={fr(a)} durationInFrames={fr(CUTS[i + 1]?.[0] ?? OPENING2_SEC) - fr(a)}><Start.Provider value={fr(a) / FPS}><C /></Start.Provider></Sequence>
    ))}
    {LYRICS.map(([a, b, text]) => (
      <Sequence key={a} from={fr(a)} durationInFrames={fr(b) - fr(a)}>
        <Box style={{ left: "50%", bottom: 30, translate: "-50% 0", background: "white", border: `6px solid ${INK}`, borderRadius: 60, padding: "10px 52px",
          fontFamily: "'Malgun Gothic', sans-serif", fontWeight: 900, fontSize: 68, color: INK, whiteSpace: "nowrap" }}>{text}</Box>
      </Sequence>
    ))}
  </AbsoluteFill>
);
