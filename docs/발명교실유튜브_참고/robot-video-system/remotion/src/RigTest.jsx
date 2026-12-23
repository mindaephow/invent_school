// 공용 동작 부품 확인: 걸어 들어오기 → 말하기 → 손 흔들기
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Actor, walk, say, wave, happy } from "./Actor.jsx";
import zoomy from "./chars/zoomy.json";

const LINE = "구경만 하면 안 돼요?";

export const RigTest = () => {
  const t = useCurrentFrame() / 30;
  return (
    <AbsoluteFill style={{ background: "#fbe7c2" }}>
      <svg width="1920" height="1080">
        <rect x="0" y="880" width="1920" height="200" fill="#c9915c" />
        <Actor char={zoomy} x={960} y={900} scale={1.9} actions={[walk(0, 2, 2150), say(2.3, LINE), wave(4.5, 1.6), happy(4.5)]} />
      </svg>
      {t >= 2.3 && t < 4.3 && (
        <div style={{ position: "absolute", left: "50%", bottom: 40, translate: "-50% 0", background: "white", border: "6px solid #2b2a33",
          borderRadius: 60, padding: "14px 48px", font: "800 52px 'Malgun Gothic', sans-serif", whiteSpace: "nowrap" }}>{LINE}</div>
      )}
    </AbsoluteFill>
  );
};
