// ep00 장면 1 (0:00–0:30) — episodes/ep00/스토리보드.md 의 S1-C1~C6
import React from "react";
import { AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, interpolate, spring } from "remotion";

export const FPS = 30;
const FONT = "'Malgun Gothic', sans-serif";
const INK = "#2b2a33";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };
const at = (f, a, b) => interpolate(f, a.map((s) => s * FPS), b, clamp); // 초 단위 키프레임
const pop = (f, delay = 0) => spring({ frame: f - delay, fps: FPS, config: { damping: 9 } });

// 발바닥 가운데(x, y) 기준으로 캐릭터를 세운다. 숨쉬기로 살짝 늘었다 줄었다 한다
export const Char = ({ src, x, y, h, rot = 0, sx = 1, sy = 1, phase = 0, breathe = 0.012 }) => {
  const f = useCurrentFrame();
  const b = Math.sin(f / 7 + phase) * breathe;
  return (
    <Img src={staticFile(src + ".png")} style={{
      position: "absolute", left: x, bottom: 1080 - y, height: h, translate: "-50% 0",
      transformOrigin: "50% 100%", rotate: `${rot}deg`, scale: `${sx * (1 - b)} ${sy * (1 + b)}`,
    }} />
  );
};

export const Box = ({ style, children }) => <div style={{ position: "absolute", ...style }}>{children}</div>;

export const Room = ({ wall = "#fbe7c2" }) => (
  <AbsoluteFill style={{ background: wall }}>
    <Box style={{ left: 0, right: 0, top: 800, bottom: 0, background: "#c9915c", borderTop: `8px solid ${INK}` }} />
    <Box style={{ left: 0, right: 0, top: 900, height: 5, background: "#a9744a" }} />
    <Box style={{ left: 0, right: 0, top: 1000, height: 5, background: "#a9744a" }} />
  </AbsoluteFill>
);

export const Sfx = ({ text, x, y, size = 90, color = "#e8543f", delay = 0, rot = -8 }) => {
  const f = useCurrentFrame();
  if (f < delay) return null;
  return (
    <Box style={{ left: x, top: y, translate: "-50% -50%", rotate: `${rot}deg`, scale: String(pop(f, delay)),
      fontFamily: FONT, fontWeight: 900, fontSize: size, color, WebkitTextStroke: "14px white",
      paintOrder: "stroke fill", whiteSpace: "nowrap" }}>{text}</Box>
  );
};

const Line = ({ who, text, color }) => {
  const f = useCurrentFrame();
  return (
    <Box style={{ left: "50%", bottom: 34, translate: "-50% 0", scale: String(0.9 + 0.1 * pop(f)),
      display: "flex", gap: 26, alignItems: "center", background: "white", border: `6px solid ${INK}`,
      borderRadius: 60, padding: "16px 44px", fontFamily: FONT, whiteSpace: "nowrap" }}>
      <span style={{ background: color, color: "white", borderRadius: 40, padding: "4px 24px", fontSize: 40, fontWeight: 900 }}>{who}</span>
      <span style={{ fontSize: 56, fontWeight: 800, color: INK }}>{text}</span>
    </Box>
  );
};

const Popcorn = ({ x, y, s = 1 }) => (
  <svg width={130 * s} height={160 * s} viewBox="0 0 130 160" style={{ position: "absolute", left: x, top: y }}>
    {[[30, 45], [55, 28], [80, 40], [103, 48], [44, 55], [72, 58], [95, 62]].map(([cx, cy], i) => (
      <circle key={i} cx={cx} cy={cy} r="19" fill="#fff4c2" stroke={INK} strokeWidth="4" />
    ))}
    <path d="M14 60 H116 L102 155 H28 Z" fill="#fff" stroke={INK} strokeWidth="5" />
    <path d="M34 60 L42 155 H58 L55 60 Z M76 60 L73 155 H89 L97 60 Z" fill="#e8543f" />
  </svg>
);

export const Bolt = ({ x, y, s = 1, rot = 0 }) => (
  <svg width={120 * s} height={220 * s} viewBox="0 0 120 220" style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", rotate: `${rot}deg` }}>
    <rect x="40" y="55" width="40" height="155" rx="8" fill="#c3ccd6" stroke={INK} strokeWidth="6" />
    {[95, 120, 145, 170].map((v) => <path key={v} d={`M40 ${v + 12} L80 ${v}`} stroke={INK} strokeWidth="5" />)}
    <rect x="10" y="10" width="100" height="55" rx="14" fill="#e2e8ee" stroke={INK} strokeWidth="6" />
    <path d="M45 22 h30 M60 12 v24" stroke={INK} strokeWidth="7" />
  </svg>
);

// C1 0–6: 문이 드르륵 열리고 부품들이 줄줄이 들어온다
const C1 = () => {
  const f = useCurrentFrame();
  const door = at(f, [0.3, 1.3], [0, -360]);
  const cast = [["zoomy", 470, 1.8], ["boardy", 450, 2.3], ["gear_big", 340, 2.8], ["gear_mid", 320, 3.2], ["gear_small", 230, 3.6]];
  const stop = [1180, 870, 620, 420, 240];
  return (
    <AbsoluteFill>
      <Room />
      <Box style={{ left: 1420, top: 150, width: 380, height: 650, background: "#bfe4f5", border: `10px solid ${INK}`, overflow: "hidden" }}>
        <Box style={{ left: door, top: 0, width: 360, height: 630, background: "#8d5a36", borderRight: `10px solid ${INK}` }}>
          <Box style={{ left: 300, top: 330, width: 34, height: 34, borderRadius: 20, background: "#f2c14e", border: `5px solid ${INK}` }} />
        </Box>
      </Box>
      {cast.map(([src, h, start], i) => {
        const x = at(f, [start, start + 1.8], [1610, stop[i]]);
        const walking = f > start * FPS && f < (start + 1.8) * FPS;
        const hop = walking ? Math.abs(Math.sin((f - start * FPS) / 4)) * 38 : 0;
        return f < start * FPS ? null : <Char key={src} src={src} h={h} x={x} y={900 - hop} rot={walking ? Math.sin(f / 4) * 4 : 0} phase={i} />;
      })}
      <Sfx text="드르륵!" x={1610} y={100} delay={10} />
      <Sfx text="타닥 타닥" x={760} y={300} size={64} color="#5a7fc2" delay={90} />
    </AbsoluteFill>
  );
};

// C2 6–10: 의자에 털썩 눕고 팝콘을 집어 든다 (좌→우 팬)
const Seat = ({ src, x, h, delay, tilt }) => {
  const f = useCurrentFrame();
  const fall = spring({ frame: f - delay, fps: FPS, config: { damping: 8 } });
  const chew = f > delay + 40 ? Math.abs(Math.sin(f / 4)) * 8 : 0;
  return (
    <>
      <Box style={{ left: x - 150, top: 500, width: 300, height: 340, background: "#e8a15a", border: `7px solid ${INK}`, borderRadius: "40px 40px 10px 10px" }} />
      <Char src={src} h={h} x={x} y={830 - (1 - fall) * 240} rot={fall * tilt} />
      <Box style={{ left: x - 210, top: 800, width: 420, height: 46, background: "#8d5a36", border: `7px solid ${INK}`, borderRadius: 12 }} />
      <Popcorn x={x + 60} y={at(f, [(delay + 30) / FPS, (delay + 48) / FPS], [660, 590]) - chew} />
    </>
  );
};
const C2 = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Room />
      <Box style={{ left: at(f, [0, 4], [0, -500]), top: 0, width: 2420, height: 1080 }}>
        <Seat src="zoomy" x={330} h={440} delay={6} tilt={-15} />
        <Seat src="boardy" x={930} h={420} delay={18} tilt={13} />
        <Seat src="gear_mid" x={1530} h={330} delay={30} tilt={-18} />
        <Seat src="gear_small" x={2120} h={250} delay={42} tilt={16} />
      </Box>
      <Sfx text="털썩!" x={500} y={220} delay={20} />
      <Sfx text="바삭 바삭" x={1350} y={260} size={70} color="#d38b16" delay={70} rot={6} />
    </AbsoluteFill>
  );
};

const Watchers = () => {
  const f = useCurrentFrame();
  return (
    <>
      {[["zoomy", 1510, 290], ["boardy", 1710, 270], ["gear_mid", 1855, 210]].map(([src, x, h], i) => (
        <React.Fragment key={src}>
          <Char src={src} x={x} h={h} y={960 - Math.abs(Math.sin(f / 6 + i)) * 6} rot={i % 2 ? 8 : -8} phase={i} />
          <Popcorn x={x + 40} y={820} s={0.8} />
        </React.Fragment>
      ))}
    </>
  );
};

// C3 10–15: 푸우쌤이 칠판의 '만들기!' 를 가리킨다 (#1)
const C3 = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Room />
      <Box style={{ left: 120, top: 90, width: 1000, height: 560, background: "#2f6b52", border: "22px solid #8d5a36", borderRadius: 14, outline: `7px solid ${INK}` }}>
        <Box style={{ left: 0, right: 0, top: 150, textAlign: "center", fontFamily: FONT, fontWeight: 900, fontSize: 210, color: "#fdfdf2", scale: String(pop(f, 8)) }}>만들기!</Box>
      </Box>
      <Char src="pooh_wave" x={1270 + at(f, [0, 0.6], [260, 0])} y={950} h={600} rot={at(f, [1.2, 1.5, 2.2, 2.5], [0, -5, -5, 0])} />
      <Watchers />
      <Line who="푸우쌤" text="오늘은 만들기를 해 볼 거예요!" color="#3f8f93" />
    </AbsoluteFill>
  );
};

// C4 15–21: 씽씽이가 팝콘을 쥔 채 손을 흔든다 (#2)
const C4 = () => {
  const f = useCurrentFrame();
  const up = spring({ frame: f - 8, fps: FPS, config: { damping: 10 } });
  const shake = f > 40 ? Math.sin(f / 3) : 0;
  return (
    <AbsoluteFill>
      <Room wall="#f6d9b0" />
      <Box style={{ left: 560, top: 250, width: 800, height: 640, background: "#e8a15a", border: `9px solid ${INK}`, borderRadius: "90px 90px 16px 16px" }} />
      <Char src="zoomy" x={960 + shake * 8} y={950 - up * 30} h={720} rot={-22 + up * 18 + shake * 3} />
      <Box style={{ left: 480, top: 880, width: 960, height: 90, background: "#8d5a36", border: `9px solid ${INK}`, borderRadius: 18 }} />
      <Box style={{ left: 1300 + shake * 45, top: 480 - up * 60, rotate: `${shake * 14}deg` }}><Popcorn x={0} y={0} s={1.7} /></Box>
      <Line who="씽씽이" text="구경만 하면 안 돼요?" color="#3b7ac2" />
    </AbsoluteFill>
  );
};

// C5 21–26: 작업대의 볼트를 팝콘인 줄 알고 입에 넣는다
const C5 = () => {
  const f = useCurrentFrame();
  const bx = at(f, [1.2, 2.4, 3.6], [1300, 1250, 700]);
  const by = at(f, [1.2, 2.4, 3.6], [800, 420, 600]);
  return (
    <AbsoluteFill style={{ background: "#f3d3a3" }}>
      <Box style={{ left: 0, right: 0, top: 740, bottom: 0, background: "#b77b48", borderTop: `10px solid ${INK}` }} />
      <Char src="zoomy_smile" x={620} y={900} h={720} rot={at(f, [2.6, 3.6], [-6, 6])} />
      <Popcorn x={1420} y={560} s={2} />
      {f < 3.8 * FPS && <Bolt x={bx} y={by} s={1.3} rot={at(f, [1.2, 3.6], [90, -40])} />}
      <Sfx text="냠!" x={1050} y={330} size={130} delay={3.6 * FPS} />
      <Sfx text="꿀꺽" x={1120} y={520} size={90} color="#5a7fc2" delay={4.3 * FPS} />
    </AbsoluteFill>
  );
};

// C6 26–30: 표정이 굳고 → 퉤! 볼트가 날아간다
const C6 = () => {
  const f = useCurrentFrame();
  const spit = 1.7 * FPS;
  const face = f < 0.8 * FPS ? "zoomy_shock" : "zoomy_yuck";
  const shake = f < spit ? Math.sin(f * 2) * 7 : 0;
  const kick = f >= spit ? 1 - spring({ frame: f - spit, fps: FPS, config: { damping: 7 } }) : 0;
  return (
    <AbsoluteFill style={{ background: f < spit ? "#bcd3e8" : "#ffd9a0" }}>
      <Char src={f < spit ? face : "zoomy_shock"} x={820 + shake - kick * 90} y={1020} h={880 * at(f, [0, 1.7], [1, 1.06])} rot={-kick * 14} />
      {f >= spit && <Bolt x={at(f, [1.7, 2.9], [1000, 2100])} y={at(f, [1.7, 2.2, 2.9], [640, 250, 420])} s={1.3} rot={(f - spit) * 40} />}
      <Sfx text="…?!" x={1450} y={330} size={150} color="#3b5f9e" delay={10} />
      <Sfx text="퉤!" x={1400} y={700} size={240} delay={spit} rot={10} />
    </AbsoluteFill>
  );
};

const CUTS = [[0, 6, C1], [6, 10, C2], [10, 15, C3], [15, 21, C4], [21, 26, C5], [26, 30, C6]];

export const Scene1 = () => (
  <AbsoluteFill>
    {CUTS.map(([a, b, C]) => (
      <Sequence key={a} from={a * FPS} durationInFrames={(b - a) * FPS}><C /></Sequence>
    ))}
  </AbsoluteFill>
);
