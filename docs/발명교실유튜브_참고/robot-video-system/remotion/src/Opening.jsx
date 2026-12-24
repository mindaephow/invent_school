// 「우당탕탕」 오프닝 — 노래(public/opening.mp3 = 3번 곡의 6.1초부터)의 가사 시간에 맞춘 컷
import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, staticFile, useCurrentFrame, interpolate, spring } from "remotion";
import { FPS, Box, Room, Sfx, Bolt } from "./Scene1.jsx";
import { Actor, walk, say, wave, happy, face, run, jump } from "./Actor.jsx";
import { ALL } from "./chars/index.js";

export const OPENING_SEC = 52;
export const INK = "#2b2a33";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };
const pop = (f) => spring({ frame: f, fps: FPS, config: { damping: 9 } });
// 팔다리가 움직이는 코드 캐릭터 한 명. (x, y) = 발바닥 가운데. 자막 윗선이 935 라서 y 는 915 를 넘기지 않는다(발이 가려짐)
export const A = ({ n, x, y = 905, s = 1, actions = [] }) => (
  <svg width="1920" height="1080" style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
    <Actor id={n} char={ALL[n]} x={x} y={y} scale={s} actions={actions} />
  </svg>
);
// 노래하기(입·손짓) + 박자마다 뛰기 + 가끔 손 흔들기
const sing = (i, dur = 14) => [say(0, "", dur), happy(3), ...Array.from({ length: 8 }, (_, k) => jump(0.4 + i * 0.22 + k * 1.5, 0.7)), wave(1.2 + i * 0.5, 1.6, i % 2 ? 1 : -1)];

// [시작초, 끝초, 자막] — 시간은 잘라낸 노래 기준
const LYRICS = [
  [6.4, 9.6, "우당탕탕 문이 벌컥!"], [9.7, 12.4, "볼트 너트 데굴데굴"],
  [12.5, 15.2, "로봇! (과학!)"], [15.3, 18.0, "로봇! (과학!)"],
  [18.4, 20.9, "속도가 달라도 괜찮아"], [21.0, 24.1, "부서져도 괜찮아, 붙이면 돼"],
  [24.2, 26.9, "안 움직여도 괜찮아"], [27.0, 30.2, "찾아서 고치면 돼, 스스로 할 수 있어!"],
  [30.3, 33.0, "괴짜라도 괜찮아"], [33.1, 36.0, "우리는 괴짜들!"],
  [36.1, 39.1, "우리는 우당탕탕!"], [39.2, 42.3, "스스로 할 수 있어!"],
  [42.4, 44.6, "(다 같이)"],
];

export const Big = ({ children, x, y, size = 280, color = "#e8543f", rot = 0 }) => (
  <Box style={{ left: x, top: y, translate: "-50% -50%", rotate: `${rot}deg`, scale: String(pop(useCurrentFrame())),
    fontFamily: "'Malgun Gothic', sans-serif", fontWeight: 900, fontSize: size, color, whiteSpace: "nowrap",
    WebkitTextStroke: "24px white", paintOrder: "stroke fill" }}>{children}</Box>
);

// 교실 칠판 배경
export const Board = () => (
  <>
    <Room />
    <Box style={{ left: 100, top: 60, width: 1676, height: 700, background: "#2f6b52", border: "22px solid #8d5a36", borderRadius: 14, outline: `7px solid ${INK}` }} />
  </>
);

// 로고 글자 네 조각이 외침 박자에 맞춰 하나씩 떨어진다. times 는 컷 시작 기준 초
const CUTX = [0.233, 0.485, 0.753];
export const Chant = ({ times, y = 345, w = 1350 }) => {
  const f = useCurrentFrame();
  const left = 960 - w / 2;
  const x = [0, ...CUTX.map((c) => left + w * c), 1920];
  return times.map((s, i) => {
    const t = f - Math.round(s * FPS);
    if (t < 0) return null;
    const fall = spring({ frame: t, fps: FPS, config: { damping: 10, mass: 0.8 } });
    return (
      <AbsoluteFill key={i} style={{ translate: `0 ${(fall - 1) * 900}px`, clipPath: `inset(-900px ${1920 - x[i + 1]}px -900px ${x[i]}px)` }}>
        <Img src={staticFile("logo.svg")} style={{ position: "absolute", left, top: y, width: w, translate: "0 -50%" }} />
      </AbsoluteFill>
    );
  });
};

const Intro = () => (
  <AbsoluteFill>
    <Board />
    <Chant times={[0.2, 1.1, 2.0, 3.4]} />
  </AbsoluteFill>
);

const Door = () => {
  const f = useCurrentFrame();
  const open = interpolate(f, [1.6 * FPS, 2.0 * FPS], [0, -440], clamp);
  return (
    <AbsoluteFill>
      <Room />
      <Box style={{ left: 740, top: 110, width: 460, height: 690, background: "#bfe4f5", border: `10px solid ${INK}`, overflow: "hidden" }}>
        <Box style={{ left: open, top: 0, width: 440, height: 670, background: "#8d5a36", borderRight: `10px solid ${INK}` }} />
      </Box>
      {f > 1.8 * FPS && <A n="pooh" x={970} y={905} s={1.15} actions={[walk(1.8, 0.8, 1020), wave(2.1, 1.2), say(2.1, "안녕!", 1.1)]} />}
      <Sfx text="벌컥!" x={1450} y={250} size={180} delay={1.9 * FPS} />
    </AbsoluteFill>
  );
};

const Roll = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Room wall="#cfeaf6" />
      {[["gear-big", 1.05], ["gear-mid", 0.9], ["gear-small", 0.75]].map(([n, s], i) => (
        <A key={n} n={n} x={1650 - i * 520} s={s} actions={[run(0, 2.4 + i * 0.2, -250 - i * 420)]} />
      ))}
      {[0, 1, 2, 3].map((i) => <Bolt key={i} x={2100 - f * 20 + i * 260} y={230 + (i % 2) * 130} rot={-f * 11 + i * 50} />)}
    </AbsoluteFill>
  );
};

// 선생님이 "로봇!" → 아이들이 "과학!"
const Shout = () => {
  const sec = useCurrentFrame() / FPS;
  const t = sec < 5.6 ? sec % 2.8 : 2.8;
  const kids = t >= 1.1;
  return (
    <AbsoluteFill>
      <Room wall={kids ? "#ffd9a0" : "#cfeaf6"} />
      <A n="pooh" x={420} s={1.15} actions={[say(0.1, "로봇", 0.8), say(2.9, "로봇", 0.8), wave(0, 0.9), wave(2.8, 0.9)]} />
      {["zoomy", "boardy", "gear-mid"].map((n, i) => (
        <A key={n} n={n} x={1100 + i * 310} s={0.95} actions={[say(1.2, "과학", 1), say(4, "과학", 1), jump(1.2 + i * 0.08), jump(4 + i * 0.08)]} />
      ))}
      {kids ? <Big key="k" x={1420} y={220} size={210} color="#3b7ac2">과학!</Big> : <Big key="t" x={520} y={170} size={210}>로봇!</Big>}
    </AbsoluteFill>
  );
};

// 속도가 달라도 괜찮아
const Speed = () => (
  <AbsoluteFill>
    <Room />
    <A n="zoomy" x={1650} y={855} actions={[run(0, 1.5, -200)]} />
    <A n="boardy" x={1100} y={885} actions={[run(0, 2.8, -200)]} />
    <A n="gear-mid" x={520} y={915} s={0.85} actions={[walk(0, 2.8, -150), say(0.5, "천천히 가도 돼", 2)]} />
    <Sfx text="슝!" x={1500} y={220} delay={20} />
  </AbsoluteFill>
);

// 부서져도 붙이면 돼: 흩어진 부품이 제자리로 모인다
const Fix = () => {
  const f = useCurrentFrame();
  const k = interpolate(f, [0.9 * FPS, 2.2 * FPS], [1, 0], clamp);
  return (
    <AbsoluteFill>
      <Room wall="#f6d9b0" />
      {[["gear-big", -600, -350, 960], ["gear-mid", 650, -400, 1420], ["gear-small", -450, 100, 520]].map(([n, dx, dy, x]) => (
        <A key={n} n={n} x={x + dx * k} y={905 + dy * k} actions={k === 0 ? [jump(2.3), happy(2.3), wave(2.4)] : [face(0, "surprise")]} />
      ))}
      {k > 0 && <Sfx text="와장창!" x={380} y={230} delay={2} />}
      <Sfx text="착!" x={1500} y={300} size={180} color="#2f8f5b" delay={2.2 * FPS} />
    </AbsoluteFill>
  );
};

// 안 움직여도 → 찾아서 고치면 돼
const Repair = () => {
  const f = useCurrentFrame();
  const fixed = f > 4.2 * FPS;
  return (
    <AbsoluteFill>
      <Room wall={fixed ? "#d8f0c8" : "#bcd3e8"} />
      <A n="zoomy" x={960} y={905} s={1.4} actions={[face(0, "worry", 4.2), happy(4.2), jump(4.3), jump(5.2), walk(0.2, 0.9, 960), wave(4.6, 1.3)]} />
      {!fixed && f > 2.8 * FPS && (
        <Box style={{ left: 1060 + Math.sin(f / 6) * 90, top: 430 + Math.cos(f / 6) * 90, width: 210, height: 210, borderRadius: 200, border: `24px solid ${INK}`, background: "rgba(255,255,255,0.35)" }} />
      )}
      {!fixed && <Sfx text="멈칫…" x={420} y={260} color="#3b5f9e" delay={8} />}
      <Sfx text="찾았다!" x={1500} y={260} size={150} color="#2f8f5b" delay={4.2 * FPS} />
    </AbsoluteFill>
  );
};

const CAST = [["pooh", 230, 1.05], ["zoomy", 640, 0.95], ["boardy", 1030, 0.95], ["gear-big", 1420, 0.95], ["gear-mid", 1740, 0.8]];
const Party = ({ logo = false }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Board />
      {[0, 1, 2, 3, 4, 5].map((i) => <Bolt key={i} s={0.6} x={160 + i * 320} y={((f * (6 + i) + i * 190) % 1300) - 120} rot={f * 8} />)}
      {CAST.map(([n, x, s], i) => <A key={n} n={n} x={x} y={905} s={logo ? s * 0.85 : s} actions={sing(i)} />)}
    </AbsoluteFill>
  );
};

const Finale = () => (
  <AbsoluteFill>
    <Sequence durationInFrames={Math.round(2.2 * FPS)}><Party /></Sequence>
    <Sequence from={Math.round(2.2 * FPS)}>
      <Party logo />
      <Chant times={[0.4, 1.9, 2.6, 3.4]} y={300} w={1100} />
    </Sequence>
  </AbsoluteFill>
);

const CUTS = [[0, 6.4, Intro], [6.4, 9.7, Door], [9.7, 12.4, Roll], [12.4, 18.2, Shout], [18.2, 21, Speed], [21, 24.2, Fix], [24.2, 30.3, Repair], [30.3, 42.4, Party], [42.4, OPENING_SEC, Finale]];

export const Opening = () => (
  <AbsoluteFill>
    <Audio src={staticFile("opening.mp3")} />
    {CUTS.map(([a, b, C]) => (
      <Sequence key={a} from={Math.round(a * FPS)} durationInFrames={Math.round(b * FPS) - Math.round(a * FPS)}><C /></Sequence>
    ))}
    {LYRICS.map(([a, b, text]) => (
      <Sequence key={a} from={Math.round(a * FPS)} durationInFrames={Math.round((b - a) * FPS)}>
        <Box style={{ left: "50%", bottom: 30, translate: "-50% 0", background: "white", border: `6px solid ${INK}`, borderRadius: 60, padding: "10px 52px",
          fontFamily: "'Malgun Gothic', sans-serif", fontWeight: 900, fontSize: 68, color: INK, whiteSpace: "nowrap" }}>{text}</Box>
      </Sequence>
    ))}
  </AbsoluteFill>
);

// "우당탕탕"만: 로고 글자가 떨어지는 짧은 판
export const Title = () => (
  <AbsoluteFill>
    <Board />
    <Audio src={staticFile("opening.mp3")} volume={(n) => interpolate(n, [6.0 * FPS, 6.4 * FPS], [1, 0], clamp)} />
    <Chant times={[0.2, 1.1, 2.0, 3.4]} />
  </AbsoluteFill>
);
