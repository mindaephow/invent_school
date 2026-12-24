// 모델 비교용 15초 장면 (Actor.jsx 기존 동작만 사용)
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { Actor, walk, say, wave, happy, face, turn, run, jump } from "../../src/Actor.jsx";
import { ALL } from "../../src/chars/index.js";

const LINE = "안녕! 나는 씽씽이야.";
const ACTIONS = [
  walk(0, 3, -130), turn(0, "right", 3),
  wave(3.2, 2), say(3.5, LINE, 2.2),
  face(6, "surprise", 3), face(9, "worry", 2),
  run(11, 1, 480), turn(11, "right", 1),
  run(12, 1, 800), turn(12, "left", 1),
  jump(13), jump(14), happy(13, 2),
];

export const Current = () => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const out = t >= 11 && t < 12; // Actor 의 run 은 fromX → x 라서, 나갔다 올 때는 x 를 바꿔 준다
  return (
    <AbsoluteFill style={{ background: "#fcf5e4" }}>
      <svg width="960" height="540">
        <line x1="0" y1="470" x2="960" y2="470" stroke="#c9b991" strokeWidth="3" />
        {/* 시작 전 동작을 넘기면 run 이 미리 위치를 덮어쓰므로 걸러낸다. 왼쪽 달리기는 좌우 반전이라 lean 을 뒤집는다 */}
        <Actor char={ALL.zoomy} x={out ? 800 : 480} y={470} scale={0.8}
          actions={ACTIONS.filter((a) => t >= a.at)} set={t >= 12 && t < 13 ? { lean: 10 } : {}} />
      </svg>
      {t >= 3.5 && t < 6 && (
        <div style={{ position: "absolute", left: "50%", top: 110, translate: "-50% 0", background: "white", border: "4px solid #1f2d3d",
          borderRadius: 40, padding: "10px 28px", font: "800 30px 'Malgun Gothic', sans-serif", whiteSpace: "nowrap" }}>
          {LINE}
          <div style={{ position: "absolute", left: "50%", bottom: -12, width: 18, height: 18, background: "white",
            borderRight: "4px solid #1f2d3d", borderBottom: "4px solid #1f2d3d", translate: "-50% 0", rotate: "45deg" }} />
        </div>
      )}
    </AbsoluteFill>
  );
};
