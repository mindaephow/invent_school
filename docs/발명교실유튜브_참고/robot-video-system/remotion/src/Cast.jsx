// CharStill: 캐릭터 한 명(투명 배경 PNG 저장용) · CastShow: 전원이 말하고 손 흔드는 확인 영상
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Actor, say, wave, happy, turn, act } from "./Actor.jsx";
import { ACTS } from "./Acts.jsx";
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

// 대각선 모습 확인판: 한 명마다 왼쪽·오른쪽. 한 장에 12명. --props='{"from":12,"sit":true}' 또는 {"names":["pooh"]}
export const DiagShow = ({ from = 0, names, sit, side = "front" }) => (
  <AbsoluteFill style={{ background: "#fbe7c2" }}>
    <svg width="1960" height="1500">
      {(names ?? Object.keys(ALL).slice(from, from + 12)).map((n, i) => {
        const x = 130 + (i % 4) * 490, y = 440 + Math.floor(i / 4) * 490;
        return (
          <React.Fragment key={n}>
            {[`${side}-left`, `${side}-right`].map((v, k) => <Actor key={v} id={`${n}-${k}`} char={ALL[n]} x={x + k * 230} y={y} scale={0.72} actions={[turn(0, v), ...(sit ? [act(0, ACTS.의자앉기, 3)] : [])]} />)}
            <text x={x + 115} y={y + 42} textAnchor="middle" fontFamily="Malgun Gothic" fontWeight="800" fontSize="24" fill="#2b2a33">{n}</text>
          </React.Fragment>
        );
      })}
    </svg>
  </AbsoluteFill>
);
