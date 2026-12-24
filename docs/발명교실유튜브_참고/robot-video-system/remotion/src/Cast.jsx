// CharStill: 캐릭터 한 명(투명 배경 PNG 저장용) · CastShow: 전원이 말하고 손 흔드는 확인 영상
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Actor, say, wave, happy } from "./Actor.jsx";
import { ALL } from "./chars/index.js";

export const CharStill = ({ name }) => (
  <svg width="800" height="1000"><Actor char={ALL[name]} x={400} y={940} scale={1.65} /></svg>
);

// 전원 확인판: 화면에서 한눈에 비교한다
export const CastShow = () => {
  const names = Object.keys(ALL);
  return (
    <AbsoluteFill style={{ background: "#fbe7c2" }}>
      <svg width="2400" height="2240">
        {names.map((n, i) => {
          const x = 130 + (i % 9) * 267, y = 440 + Math.floor(i / 9) * 340;
          return (
            <React.Fragment key={n}>
              <Actor char={ALL[n]} x={x} y={y} scale={0.68} actions={[say(0.3 + (i % 9) * 0.2, "안녕하세요"), wave(2, 2), happy(4.5)]} />
              <text x={x} y={y + 40} textAnchor="middle" fontFamily="Malgun Gothic" fontWeight="800" fontSize="24" fill="#2b2a33">{n}</text>
            </React.Fragment>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};
