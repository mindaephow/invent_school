import React, {useLayoutEffect, useRef} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import gsap from 'gsap';

const INK = '#1f2d40';
const line = {stroke: INK, strokeWidth: 4, strokeLinejoin: 'round', strokeLinecap: 'round'};

// 팔·다리: 몸통 안쪽에서 시작하는 고무관(윤곽선 + 속) 이라 떨어져 보이지 않는다.
const Tube = ({d}) => (
  <g fill="none" strokeLinecap="round">
    <path d={d} stroke={INK} strokeWidth={22} />
    <path d={d} stroke="#454c56" strokeWidth={14} />
  </g>
);

const Leg = ({id, x}) => (
  <g id={id}>
    <Tube d={`M${x} -105 L${x} -24`} />
    <g transform={`translate(${x},0)`} fill="#fff" {...line}>
      <path d="M-30 -3 C-36 -34 -8 -38 6 -32 C24 -30 36 -20 32 -3 Z" />
      <path d="M-30 -11 Q0 -5 33 -10" fill="none" />
    </g>
  </g>
);

// side: -1 = 화면 왼팔, 1 = 오른팔
const Arm = ({id, side}) => (
  <g id={id}>
    <g transform={`scale(${side},1)`}>
      <Tube d="M70 -168 Q112 -164 114 -116" />
      <g transform="translate(115,-106)" fill="#fff" {...line}>
        <path d="M-12 -12 L12 -14 C26 -6 28 10 22 18 C18 24 12 20 12 14 C14 28 2 30 0 18 C0 30 -14 28 -12 14 C-22 16 -24 0 -12 -12 Z" />
        <path d="M-14 -13 L13 -16" strokeWidth={8} />
        <path d="M-13 -13 L12 -15.5" stroke="#fff" strokeWidth={3} />
      </g>
    </g>
  </g>
);

const SidePanel = ({id, side}) => (
  <g id={id}>
    <g transform={`scale(${side},1)`}>
      <path d="M72 -250 L112 -236 L112 -104 L72 -90 Z" fill="#9aa6b2" {...line} />
      <rect x={100} y={-180} width={36} height={18} rx={4} fill="#c5ced8" {...line} />
      <circle cx={96} cy={-171} r={13} fill="#c5ced8" {...line} />
    </g>
  </g>
);

const Eye = ({x}) => (
  <g transform={`translate(${x},-188)`}>
    <g className="blink">
      <g className="wide">
        <ellipse rx={20} ry={24} fill="#fff" {...line} />
        <g className="pupil">
          <ellipse cy={4} rx={12} ry={15} fill="#17222f" />
          <circle cx={4} cy={-3} r={4.5} fill="#fff" />
        </g>
      </g>
    </g>
  </g>
);

const MOUTHS = {
  smile: <path d="M-30 -4 Q0 26 30 -4" fill="none" {...line} strokeWidth={5} />,
  a: <g {...line}><path d="M-26 -6 Q0 -2 26 -6 Q22 30 0 30 Q-22 30 -26 -6 Z" fill="#7c2230" /><path d="M-14 22 Q0 10 14 22 Q0 32 -14 22" fill="#ef7f7a" stroke="none" /></g>,
  eo: <ellipse cy={8} rx={15} ry={14} fill="#7c2230" {...line} />,
  i: <g {...line}><path d="M-28 -2 Q0 4 28 -2 Q18 18 0 18 Q-18 18 -28 -2 Z" fill="#7c2230" /><path d="M-22 2 Q0 8 22 2" stroke="#fff" strokeWidth={5} fill="none" /></g>,
  eu: <path d="M-18 5 Q0 11 18 5" fill="none" {...line} strokeWidth={6} />,
  o: <g {...line}><ellipse cy={12} rx={17} ry={23} fill="#7c2230" /><ellipse cy={26} rx={9} ry={6} fill="#ef7f7a" stroke="none" /></g>,
  worry: <g {...line}><path d="M-32 14 Q-26 -2 0 2 Q26 -2 32 14 Q0 8 -32 14 Z" fill="#fff" /><path d="M-12 3 L-12 11 M0 3 L0 10 M12 3 L12 11" strokeWidth={2} /></g>,
  happy: <g {...line}><path d="M-36 -8 Q0 4 36 -8 Q28 34 0 34 Q-28 34 -36 -8 Z" fill="#7c2230" /><path d="M-18 26 Q0 10 18 26 Q0 36 -18 26" fill="#ef7f7a" stroke="none" /></g>,
};

// 발화: [초, 입모양] — 안 녕 / 나 는 / 씽 씽 이 야
const TALK = [
  [3.6, 'a'], [3.82, 'eu'], [3.9, 'eo'], [4.14, 'smile'],
  [4.4, 'a'], [4.6, 'eu'], [4.82, 'i'], [5.02, 'eu'], [5.08, 'i'], [5.3, 'eu'], [5.36, 'i'], [5.56, 'a'], [5.82, 'smile'],
];

function buildTimeline() {
  const tl = gsap.timeline({paused: true, defaults: {ease: 'sine.inOut'}});
  const to = (sel, vars, at, dur = 0.25) => tl.to(sel, {duration: dur, ...vars}, at);
  const mouth = (name, at) => {
    tl.set('.mouth', {opacity: 0}, at);
    tl.set('#m-' + name, {opacity: 1}, at);
  };
  const legs = (l, r, at, dur) => {
    to('#legL', {rotation: l}, at, dur);
    to('#legR', {rotation: r}, at, dur);
  };
  const arms = (l, r, at, dur) => {
    to('#armL', {rotation: l}, at, dur);
    to('#armR', {rotation: r}, at, dur);
  };
  // dir: 1 오른쪽, -1 왼쪽, 0 정면. 진행 방향으로 얼굴을 밀고 뒤쪽 옆면을 보여 준다.
  const turn = (dir, at, dur = 0.3) => {
    to('#face', {x: dir * 22}, at, dur);
    to('#sideL', {scaleX: dir === 1 ? 1 : 0}, at, dur);
    to('#sideR', {scaleX: dir === -1 ? 1 : 0}, at, dur);
  };
  // 발걸음: 다리 교차, 팔 반대로, 몸 위아래
  const gait = (start, step, count, leg, arm, lift) => {
    for (let i = 0; i < count; i++) {
      const at = start + i * step;
      const s = i % 2 ? -1 : 1;
      legs(s * leg, -s * leg, at, step);
      arms(s * arm, s * arm, at, step);
      to('#body', {y: -lift, ease: 'sine.out'}, at, step / 2);
      to('#body', {y: 0, ease: 'sine.in'}, at + step / 2, step / 2);
    }
  };

  // 0-3 걸어 들어오기
  tl.fromTo('#mover', {x: -140}, {x: 480, duration: 3, ease: 'none'}, 0);
  gait(0, 0.3, 10, 24, 22, 8);
  // 3 멈추고 정면
  legs(0, 0, 3, 0.2);
  arms(0, 0, 3, 0.2);
  turn(0, 3, 0.4);
  // 손 흔들기 + 말하기
  to('#armR', {rotation: -112, ease: 'back.out(1.6)'}, 3.3, 0.35);
  for (let i = 0; i < 9; i++) to('#armR', {rotation: i % 2 ? -112 : -82}, 3.65 + i * 0.22, 0.22);
  to('#armR', {rotation: 0}, 5.65, 0.3);
  to('#armL', {rotation: -14}, 3.3, 0.3);
  to('#armL', {rotation: 0}, 5.65, 0.3);
  TALK.forEach(([at, m]) => mouth(m, at));
  tl.to('#bubble', {opacity: 1, scale: 1, duration: 0.3, ease: 'back.out(2)'}, 3.45);
  to('#bubble', {opacity: 0, scale: 0.6}, 5.95, 0.2);

  // 6-9 놀람
  mouth('o', 6);
  to('.wide', {scale: 1.22, ease: 'back.out(3)'}, 6, 0.2);
  to('.pupil', {scale: 0.65}, 6, 0.2);
  to('#brows', {y: -18}, 6, 0.15);
  arms(52, -52, 6, 0.2);
  legs(12, -12, 6, 0.2);
  to('#body', {y: -55, ease: 'power2.out'}, 6, 0.22);
  to('#body', {y: 0, ease: 'power2.in'}, 6.22, 0.22);
  to('#body', {scaleX: 1.08, scaleY: 0.92}, 6.44, 0.08);
  to('#body', {scaleX: 1, scaleY: 1}, 6.52, 0.18);
  to('#mark', {opacity: 1}, 6.05, 0.1);
  to('#mark', {opacity: 0}, 8.5, 0.3);

  // 9-11 걱정
  mouth('worry', 9);
  to('.wide', {scale: 1}, 9);
  to('.pupil', {scale: 0.95, y: 4}, 9);
  to('#brows', {y: -4}, 9);
  to('#browL', {rotation: -24}, 9);
  to('#browR', {rotation: 24}, 9);
  arms(-18, 18, 9, 0.35);
  legs(-4, 4, 9, 0.3);
  to('#sweat', {opacity: 1}, 9.2, 0.2);
  to('#sweat', {y: 30, ease: 'none'}, 9.2, 1.7);
  for (let i = 0; i < 18; i++) to('#shake', {x: i % 2 ? -3 : 3}, 9.2 + i * 0.09, 0.09);
  to('#shake', {x: 0}, 10.82, 0.1);
  to('#sweat', {opacity: 0}, 10.9, 0.1);

  // 11-13 오른쪽으로 달렸다가 가운데로
  mouth('happy', 11);
  to('.pupil', {scale: 1, y: 0}, 11, 0.2);
  to('#brows', {y: 0}, 11, 0.2);
  to('#browL', {rotation: 0}, 11, 0.2);
  to('#browR', {rotation: 0}, 11, 0.2);
  turn(1, 11, 0.15);
  to('#lean', {rotation: 11}, 11, 0.15);
  gait(11, 0.16, 6, 42, 55, 18);
  to('#mover', {x: 790, ease: 'power1.inOut'}, 11.05, 0.9);
  turn(-1, 11.96, 0.14);
  to('#lean', {rotation: -11}, 11.96, 0.14);
  gait(11.96, 0.16, 6, 42, 55, 18);
  to('#mover', {x: 480, ease: 'power1.inOut'}, 12.05, 0.87);
  to('#speedR', {opacity: 1}, 11.15, 0.1);
  to('#speedR', {opacity: 0}, 11.85, 0.1);
  to('#speedL', {opacity: 1}, 12.15, 0.1);
  to('#speedL', {opacity: 0}, 12.82, 0.1);
  turn(0, 12.9, 0.12);
  to('#lean', {rotation: 0}, 12.9, 0.12);
  legs(0, 0, 12.93, 0.09);
  arms(0, 0, 12.93, 0.09);

  // 13-15 기쁨 점프 두 번
  to('#brows', {y: -8}, 13, 0.15);
  [13.02, 14.0].forEach((t) => {
    to('#body', {scaleX: 1.1, scaleY: 0.86}, t, 0.16);
    to('#body', {scaleX: 0.95, scaleY: 1.06, y: -100, ease: 'power2.out'}, t + 0.16, 0.32);
    arms(118, -118, t + 0.16, 0.28);
    legs(24, -24, t + 0.16, 0.28);
    to('#shadow', {scale: 0.6}, t + 0.16, 0.32);
    to('#body', {scaleX: 1, scaleY: 1, y: 0, ease: 'power2.in'}, t + 0.48, 0.3);
    to('#shadow', {scale: 1}, t + 0.48, 0.3);
    legs(0, 0, t + 0.55, 0.23);
    arms(90, -90, t + 0.55, 0.23);
    to('#body', {scaleX: 1.08, scaleY: 0.9}, t + 0.78, 0.08);
    to('#body', {scaleX: 1, scaleY: 1}, t + 0.86, 0.12);
  });

  // 눈 깜빡임 · 숨쉬기
  [1.2, 2.7, 4.3, 5.7, 7.6, 8.7, 10.3, 13.9].forEach((t) => {
    to('.blink', {scaleY: 0.08}, t, 0.07);
    to('.blink', {scaleY: 1}, t + 0.07, 0.09);
  });
  for (let i = 0; i < 15; i++) to('#breath', {scaleY: i % 2 ? 1 : 1.018}, i, 1);

  return tl;
}

export const Montage = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const root = useRef(null);
  const timeline = useRef(null);

  useLayoutEffect(() => {
    const ctx = gsap.context(() => {
      gsap.set('#armL', {svgOrigin: '-72 -168'});
      gsap.set('#armR', {svgOrigin: '72 -168'});
      gsap.set('#legL', {svgOrigin: '-36 -105'});
      gsap.set('#legR', {svgOrigin: '36 -105'});
      gsap.set(['#body', '#lean', '#shadow'], {svgOrigin: '0 0'});
      gsap.set('#breath', {svgOrigin: '0 -90'});
      gsap.set('#sideL', {svgOrigin: '-72 -170', scaleX: 1});
      gsap.set('#sideR', {svgOrigin: '72 -170', scaleX: 0});
      gsap.set('#face', {x: 22});
      gsap.set('#browL', {svgOrigin: '-34 -226'});
      gsap.set('#browR', {svgOrigin: '34 -226'});
      gsap.set(['.blink', '.wide', '.pupil'], {transformOrigin: '50% 50%'});
      gsap.set('#bubble', {svgOrigin: '590 195', scale: 0.6});
      const tl = buildTimeline();
      // 모든 트윈의 시작값을 순서대로 확정해 두어야 임의 프레임 seek 가 항상 같다.
      tl.progress(1).progress(0);
      timeline.current = tl;
    }, root);
    return () => ctx.revert();
  }, []);

  useLayoutEffect(() => {
    timeline.current.seek(frame / fps, false);
  }, [frame, fps]);

  return (
    <AbsoluteFill style={{background: '#fdf3df'}}>
      <svg ref={root} viewBox="0 0 960 540" width="100%" height="100%">
        <path d="M0 470 H960" {...line} stroke="#b59a70" />
        <g transform="translate(0,470)">
          <g id="mover">
            <ellipse id="shadow" cy={3} rx={110} ry={12} fill="#000" opacity={0.13} />
            <g id="speedR" opacity={0} {...line} stroke="#8b97a5"><path d="M-200 -200 H-140 M-220 -150 H-150 M-190 -60 H-130" /></g>
            <g id="speedL" opacity={0} {...line} stroke="#8b97a5"><path d="M200 -200 H140 M220 -150 H150 M190 -60 H130" /></g>
            <g id="shake">
              <g id="lean">
                <g id="body">
                  <Leg id="legL" x={-36} />
                  <Leg id="legR" x={36} />
                  <g id="breath">
                    <Arm id="armL" side={-1} />
                    <Arm id="armR" side={1} />
                    <g fill="none" strokeLinecap="round">
                      {[['M-44 -245 C-48 -316 20 -316 22 -245', '#d8434a'], ['M-16 -245 C-12 -316 56 -316 46 -245', '#39414c']].map(([d, c]) => (
                        <g key={c}>
                          <path d={d} stroke={INK} strokeWidth={14} />
                          <path d={d} stroke={c} strokeWidth={8} />
                        </g>
                      ))}
                    </g>
                    <g fill="#d9a845" {...line} strokeWidth={3}>
                      <rect x={-53} y={-265} width={18} height={17} rx={3} />
                      <rect x={37} y={-265} width={18} height={17} rx={3} />
                    </g>
                    <SidePanel id="sideL" side={-1} />
                    <SidePanel id="sideR" side={1} />
                    <rect x={-80} y={-252} width={160} height={164} rx={14} fill="#c3ccd6" {...line} />
                    <rect x={-66} y={-238} width={132} height={136} rx={12} fill="#d5dde5" stroke="#8d99a7" strokeWidth={3} />
                    <path d="M-60 -170 L-4 -234 L22 -234 L-60 -140 Z" fill="#fff" opacity={0.35} />
                    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([sx, sy]) => (
                      <g key={`${sx}${sy}`} transform={`translate(0,-170) scale(${sx},${sy})`}>
                        <path d="M50 82 L68 82 Q80 82 80 68 L80 50 L66 50 L66 62 Q66 68 60 68 L50 68 Z" fill="#4c9bd6" {...line} />
                        <circle cx={55} cy={57} r={4} fill="#8d99a7" stroke={INK} strokeWidth={2} />
                      </g>
                    ))}
                    <g id="face">
                      <Eye x={-34} />
                      <Eye x={34} />
                      <g id="brows" fill="none" {...line} strokeWidth={8}>
                        <path id="browL" d="M-52 -220 Q-36 -234 -18 -224" />
                        <path id="browR" d="M18 -224 Q36 -234 52 -220" />
                      </g>
                      <g transform="translate(0,-142)">
                        {Object.entries(MOUTHS).map(([name, shape]) => (
                          <g key={name} id={'m-' + name} className="mouth" opacity={name === 'smile' ? 1 : 0}>{shape}</g>
                        ))}
                      </g>
                    </g>
                    <path id="sweat" opacity={0} d="M62 -236 Q76 -214 68 -208 Q58 -203 54 -212 Q52 -220 62 -236 Z" fill="#8fd0f5" {...line} strokeWidth={3} />
                  </g>
                </g>
              </g>
            </g>
            <g id="mark" opacity={0} fill="#e8534a" {...line}>
              <path d="M118 -350 L142 -346 L128 -298 L120 -299 Z" />
              <circle cx={120} cy={-278} r={9} />
            </g>
          </g>
        </g>
        <g id="bubble" opacity={0}>
          <path d="M580 62 H880 Q902 62 902 84 V142 Q902 164 880 164 H660 L590 195 L622 164 H580 Q558 164 558 142 V84 Q558 62 580 62 Z" fill="#fff" {...line} />
          <text x={730} y={123} textAnchor="middle" fontFamily="'Malgun Gothic', sans-serif" fontWeight={700} fontSize={28} fill={INK}>안녕! 나는 씽씽이야.</text>
        </g>
      </svg>
    </AbsoluteFill>
  );
};
