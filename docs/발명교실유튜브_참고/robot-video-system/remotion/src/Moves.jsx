// 출연진 전원이 쓰는 동작 모음 + 전원 확인 영상(cast-move)
// 쓰는 법: import { MOVES } from "./Moves.jsx";
//   <Actor char={ALL["zoomy"]} x={900} y={905} actions={[...MOVES.걷기(0, 900), ...MOVES.인사(1.5), ...MOVES.점프(3.5)]} />
//   첫 값 = 시작 초. 걷기·달리기의 둘째 값 = 멈출 자리(Actor 의 x 와 같게), 셋째 값 = 출발 자리.
//   걷기와 달리기를 한 줄에 같이 쓸 때는 뒤에 할 것을 배열 앞에 둔다(Actor 는 뒤에 적은 이동이 위치를 정한다).
import React from "react";
import { AbsoluteFill, Sequence, useCurrentFrame } from "remotion";
import { Actor, walk, run, jump, say, wave, happy, face, turn, act } from "./Actor.jsx";
import { ACTS } from "./Acts.jsx";
import { ALL } from "./chars/index.js";
import { FPS } from "./Scene1.jsx";

export const MOVES = {
  걷기: (at, x, from = x - 500) => [walk(at, 1.2, from)],
  달리기: (at, x, from = x - 700) => [run(at, 0.9, from)],
  제자리달리기: (at, x, dur = 1.2) => [run(at, dur, x - 0.01)],
  점프: (at) => [jump(at)],
  인사: (at, text = "안녕하세요") => [say(at, text, 1.2), wave(at, 1.4), happy(at, 1.6)],
  말하기: (at, text, dur) => [say(at, text, dur)],
  만세: (at) => [wave(at, 1.4, 1), wave(at, 1.4, -1), happy(at, 1.6)],
  놀람: (at) => [face(at, "surprise", 1), jump(at, 0.45)],
  당황: (at, dur = 1) => [face(at, "worry", dur)],
  돌아보기: (at) => [turn(at, "left", 0.5), turn(at + 0.5, "back", 0.5), turn(at + 1, "right", 0.5)],
};

// 확인 영상: 9명씩 여섯 쪽, 한 쪽에서 아래 순서를 모두 한다
const PLAN = [[0, "걷기"], [1.4, "인사"], [3.1, "제자리달리기"], [4.4, "점프"], [5.4, "만세"], [7.1, "놀람"], [8.1, "당황"], [9.1, "돌아보기"], [10.8, "볼트조이기"], [12.6, "바닥앉기"]];
const PAGE_SEC = 14, PER = 9, NAMES = Object.keys(ALL);
export const CAST_MOVE_SEC = Math.ceil(NAMES.length / PER) * PAGE_SEC;

const Page = ({ names }) => {
  const t = useCurrentFrame() / FPS;
  return (
    <svg width="1920" height="1080" fontFamily="Malgun Gothic" fontWeight="800" textAnchor="middle" fill="#2b2a33">
      {names.map((n, i) => {
        const x = 330 + (i % 3) * 630, y = 325 + Math.floor(i / 3) * 345;
        return (
          <React.Fragment key={n}>
            <Actor id={n} char={ALL[n]} x={x} y={y} scale={ALL[n].human ? 0.55 : 0.72} actions={PLAN.flatMap(([at, m]) => m === "걷기" ? MOVES[m](at, x, x - 300) : ACTS[m] ? [act(at, ACTS[m], 1.6)] : m === "제자리달리기" ? MOVES[m](at, x) : MOVES[m](at)).sort((a, b) => (a.type === "walk") - (b.type === "walk"))} />
            <text x={x + 215} y={y - 20} fontSize="24">{n}</text>
          </React.Fragment>
        );
      })}
      <text x="960" y="42" fontSize="36" fill="#e8543f">{PLAN.findLast(([at]) => t >= at)?.[1]}</text>
    </svg>
  );
};
export const CastMove = () => (
  <AbsoluteFill style={{ background: "#fbe7c2" }}>
    {Array.from({ length: Math.ceil(NAMES.length / PER) }, (_, p) => (
      <Sequence key={p} from={Math.round(p * PAGE_SEC * FPS)} durationInFrames={Math.round(PAGE_SEC * FPS)}><Page names={NAMES.slice(p * PER, p * PER + PER)} /></Sequence>
    ))}
  </AbsoluteFill>
);
