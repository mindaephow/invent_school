// 캐릭터 시트: 위 = 앞·앞 대각선 둘·왼옆·오른옆·뒤 대각선 둘·뒤, 아래 = 표정 4개·달리기·점프
import React from "react";
import { AbsoluteFill } from "remotion";
import { Actor, POSE } from "./Actor.jsx";
import { ALL } from "./chars/index.js";

const Label = ({ x, y, children }) => <text x={x} y={y} textAnchor="middle" fontFamily="Malgun Gothic" fontWeight="700" fontSize="24" fill="#6b6257">{children}</text>;
const FACES = [["smile", "웃음"], ["surprise", "놀람"], ["worry", "당황"], ["excited", "신남"]];

// w, h = 앞모습 크기(캐릭터 좌표) — render_sheets.mjs 가 저장해 둔 PNG 에서 잰다
export const Sheet = ({ name, w = 300, h = 400 }) => {
  const c = ALL[name];
  const k = Math.min(1.25, 440 / h, 400 / w);
  const top = Math.min(k, 205 / w); // 위 여덟 칸이 겹치지 않게
  const headH = h + c.dims.neckY + (c.human ? 60 : 40);
  return (
    <AbsoluteFill style={{ background: "#fdf5e2" }}>
      <svg width="2000" height="1125">
        {[["front", "앞"], ["front-left", "왼쪽 앞"], ["front-right", "오른쪽 앞"], ["left", "왼쪽"], ["right", "오른쪽"], ["back-left", "왼쪽 뒤"], ["back-right", "오른쪽 뒤"], ["back", "뒤"]].map(([v, label], i) => (
          <React.Fragment key={v}>
            <Actor char={c} x={125 + i * 250} y={525} scale={top} set={{ view: v }} id={`${name}-${v}`} />
            <Label x={125 + i * 250} y={580}>{label}</Label>
          </React.Fragment>
        ))}
        {FACES.map(([f, label], i) => (
          <React.Fragment key={f}>
            <svg x={20 + i * 260} y={660} width="240" height="360" viewBox={`${-w * 0.45} ${-h - 25} ${w * 0.9} ${headH}`}>
              <Actor char={c} headOnly set={{ face: f }} id={`${name}-${f}`} />
            </svg>
            <Label x={140 + i * 260} y={1080}>{label}</Label>
          </React.Fragment>
        ))}
        {[["run", "달리기", 1290], ["jump", "점프", 1750]].map(([p, label, x]) => (
          <React.Fragment key={p}>
            <Actor char={c} x={x} y={1035} scale={k * 0.85} set={{ ...POSE[p], straight: true }} id={`${name}-${p}`} />
            <Label x={x} y={1080}>{label}</Label>
          </React.Fragment>
        ))}
        <text x="30" y="44" fontFamily="Malgun Gothic" fontWeight="800" fontSize="34" fill="#2b2a33">{name}</text>
      </svg>
    </AbsoluteFill>
  );
};
