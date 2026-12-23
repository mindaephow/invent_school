// 씽씽이 비교: 왼쪽 = claude-svg-skill 의 관절(CSS 애니메이션), 오른쪽 = Remotion 방식. 그림은 같다(compare/make_claude.py)
import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, interpolate, spring } from "remotion";
import data from "./compare.json";

const FPS = 30;
const FONT = "'Malgun Gothic', sans-serif";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };
const Svg = ({ html, ...p }) => <g {...p} dangerouslySetInnerHTML={{ __html: html }} />;

// claude-svg 는 CSS 키프레임이라 프레임마다 시계를 맞춰 멈춘다(스킬의 render.mjs 와 같은 방법)
const ClaudeSide = () => {
  const f = useCurrentFrame();
  const ref = useRef(null);
  useLayoutEffect(() => {
    for (const a of ref.current.getAnimations({ subtree: true })) { a.pause(); a.currentTime = (f / FPS) * 1000; }
  });
  return <div ref={ref} style={{ width: 960, height: 1080 }} dangerouslySetInnerHTML={{ __html: data.claude }} />;
};

const RemotionSide = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const talking = t >= 1 && t < 2.9;
  const happy = t >= 3.1;
  const mouth = [...data.mouthKeys].reverse().find(([at]) => at <= t)?.[1] ?? "closed";
  const blink = interpolate(f % 75, [66, 69, 72], [1, 0.1, 1], clamp);
  const bob = Math.sin(f / 8) * 4;
  const hop = spring({ frame: f - 93, fps: FPS, config: { damping: 8 } });
  const squash = interpolate(f, [88, 93, 98, 106], [0, 0.06, -0.04, 0], clamp);
  const up = interpolate(f, [93, 103, 138, 150], [0, 1, 1, 0], clamp);
  const waveArm = 6 + up * (130 + Math.sin((f - 93) / 2.6) * 18);
  const talkArm = 6 + interpolate(f, [34, 44, 66, 80], [0, 62, 62, 0], clamp);
  const lift = happy ? Math.sin(Math.min(1, hop) * Math.PI) * 26 : 0;
  const tilt = talking ? Math.sin((f - 30) / 6) * 2.5 : 0;
  return (
    <svg width="960" height="1080" viewBox="0 0 960 1080">
      <ellipse cx="480" cy="884" rx={210 - lift} ry="24" fill="#000" opacity="0.12" />
      <g transform="translate(480,880) scale(1.7)">
        {[-1, 1].map((s, i) => <Svg key={s} html={data.legs[i]} transform={`translate(${s * 34},-78)`} />)}
        <g transform={`translate(0,${bob - lift}) scale(${1 + squash},${1 - squash})`}>
          <Svg html={data.arms[0]} transform={`translate(-86,-150) rotate(${talkArm})`} />
          <Svg html={data.arms[1]} transform={`translate(86,-150) rotate(${-waveArm})`} />
          <g transform={`translate(0,-82) rotate(${tilt})`}>
            <Svg html={data.head} />
            <Svg html={happy ? data.eyesHappy : data.eyesOpen}
              transform={happy ? undefined : `translate(0,-96) scale(1,${blink}) translate(0,96)`} />
            <Svg html={data.mouths[mouth]} />
          </g>
        </g>
      </g>
    </svg>
  );
};

const Tag = ({ x, text, color }) => (
  <div style={{ position: "absolute", left: x, top: 36, translate: "-50% 0", background: color, color: "white",
    borderRadius: 50, padding: "10px 36px", font: `900 44px ${FONT}`, whiteSpace: "nowrap" }}>{text}</div>
);

export const Compare = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#fbe7c2" }}>
      <div style={{ position: "absolute", left: 0, top: 0 }}><ClaudeSide /></div>
      <div style={{ position: "absolute", left: 960, top: 0 }}><RemotionSide /></div>
      <div style={{ position: "absolute", left: 958, top: 0, width: 5, height: 1080, background: "#2b2a33" }} />
      <Tag x={480} text="① claude-svg-skill" color="#c2603b" />
      <Tag x={1440} text="② Remotion" color="#2f6fb5" />
      <div style={{ position: "absolute", left: "50%", top: 130, translate: "-50% 0", background: "#fdf5e2",
        border: "5px solid #2b2a33", borderRadius: 24, padding: 12, textAlign: "center", font: `800 28px ${FONT}` }}>
        <Img src={staticFile("zoomy.png")} style={{ height: 210, display: "block" }} />확정 시트
      </div>
      {f >= 30 && f < 90 && (
        <div style={{ position: "absolute", left: "50%", bottom: 40, translate: "-50% 0", background: "white",
          border: "6px solid #2b2a33", borderRadius: 60, padding: "14px 48px", font: `800 52px ${FONT}`, whiteSpace: "nowrap" }}>
          구경만 하면 안 돼요?
        </div>
      )}
    </AbsoluteFill>
  );
};
