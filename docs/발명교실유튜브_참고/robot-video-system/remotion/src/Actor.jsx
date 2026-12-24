// 코드 캐릭터 공용 동작 부품. 걷기·손 흔들기·말하기 값과 방식은 claude-svg-skill 의 claudesvg/rig.py 를 옮긴 것
// (https://github.com/SyedBahjat/claude-svg-skill, MIT License, Copyright (c) claude-svg-skill authors)
// 쓰는 법: <Actor char={zoomy} x={480} y={880} scale={1.7} actions={[walk(0, 1.5, 200), say(2, "안녕!"), wave(4)]} />
import React from "react";
import { useCurrentFrame, useVideoConfig, interpolate } from "remotion";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };

// 동작 명령(시간은 초)
export const walk = (at, dur, fromX) => ({ type: "walk", at, dur, fromX }); // fromX 에서 제자리(x)까지 걸어온다
export const say = (at, text, dur = Math.max(0.8, text.replace(/[^가-힣a-zA-Z0-9]/g, "").length * 0.17)) => ({ type: "say", at, text, dur });
export const wave = (at, dur = 1.4, side = 1) => ({ type: "wave", at, dur, side });
export const happy = (at, dur = 99) => ({ type: "happy", at, dur });
export const face = (at, name, dur = 99) => ({ type: "face", at, name, dur }); // smile · surprise · worry · excited
export const turn = (at, view, dur = 99) => ({ type: "turn", at, view, dur }); // front · left · right · back
export const run = (at, dur, fromX) => ({ type: "run", at, dur, fromX });
export const jump = (at, dur = 0.9) => ({ type: "jump", at, dur });

// 몸짓(Acts.jsx 의 ACTS): 손을 몸의 한 점으로 보내고 도구를 쥔다. m.f(지난 초, 몸 치수) 가 자세를 돌려준다
//   hands: [왼손, 오른손] 갈 곳 [x, y](발바닥 가운데 기준, 없으면 null) · legs · lean · tilt · dx · sink(엉덩이를 낮추는 비율 0~1)
//   legK: 다리 길이 비율(없으면 sink 에 맞춤) · hold: [왼손, 오른손] 도구 · both: 두 손 사이 도구 · fx: 머리 옆 표시 · behind: 팔을 머리 뒤로 · under: 몸 뒤에 까는 물건(의자) · face · glad
export const act = (at, m, dur = m.dur) => ({ type: "act", at, dur, m });
// 팔 그림의 손 위치 = 첫 선의 끝점에서 조금 아래
const handOf = (html) => { const n = html.match(/ d="([^"]+)"/)[1].match(/-?\d+(\.\d+)?(e-?\d+)?/g).map(Number); return [n.at(-2), n.at(-1) + 24]; };

// 멈춘 자세 값(시트 그릴 때와 동작에서 같이 쓴다)
export const POSE = {
  run: { legs: [38, -46], arms: [-55, 70], lean: 10, lift: 14, face: "excited" },
  jump: { legs: [26, -26], arms: [112, 112], lift: 70, face: "excited" },
};

// 뒤·옆: 윤곽은 그대로 두고 한 가지 색으로 칠한다
const flatFilter = (id, color) => `<filter id="${id}" x="-600" y="-600" width="1200" height="1200" filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB">
<feComponentTransfer in="SourceAlpha" result="a"><feFuncA type="discrete" tableValues="0 1"/></feComponentTransfer><feMorphology in="a" operator="erode" radius="5" result="e"/>
<feFlood flood-color="#1f2d3d"/><feComposite in2="a" operator="in" result="edge"/><feFlood flood-color="${color}"/><feComposite in2="e" operator="in" result="fill"/>
<feMerge><feMergeNode in="edge"/><feMergeNode in="fill"/></feMerge></filter>`;

const eyebrows = (b, mood) => {
  if (!b) return "";
  if (mood === "worry") return [-1, 1].map((s) => `<path d="M${s * (b.dx + b.w)},${b.y + 5} Q${s * b.dx},${b.y + 2} ${s * (b.dx - b.w)},${b.y - 11}" fill="none" stroke="${b.ink}" stroke-width="7" stroke-linecap="round"/>`).join("");
  return `<g transform="translate(0,${mood === "surprise" ? -12 : mood === "excited" ? -5 : 0})">${b.svg}</g>`;
};
// 입 그림의 위치·크기를 읽어 이를 악문 입을 같은 자리에 그린다
const gritted = (mouths) => {
  const t = mouths.wide.match(/<g transform="[^"]*">/)?.[0] ?? '<g transform="translate(0,-48)">';
  return `${t}<path d="M-28,4 Q-14,-10 0,-4 Q14,-10 28,4 Q20,18 0,13 Q-20,18 -28,4 Z" fill="#fff" stroke="#1f2d3d" stroke-width="6" stroke-linejoin="round"/><path d="M-22,6 Q0,0 22,6 M-9,-4 V14 M9,-4 V14" fill="none" stroke="#1f2d3d" stroke-width="3"/></g>`;
};

// 입체감: 윤곽 안쪽의 아래·오른쪽은 어둡게, 위·왼쪽은 밝게 (모든 캐릭터 공통)
const VOLUME = `<filter id="volume" x="-600" y="-600" width="1200" height="1200" filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB">
<feMorphology in="SourceAlpha" operator="erode" radius="4" result="in"/>
<feOffset in="in" dx="-13" dy="-11" result="a"/><feComposite in="in" in2="a" operator="out" result="low"/><feGaussianBlur in="low" stdDeviation="3" result="lowb"/><feComposite in="lowb" in2="in" operator="in" result="lowc"/>
<feFlood flood-color="#3a1a3a" flood-opacity="0.24"/><feComposite in2="lowc" operator="in" result="shade"/>
<feOffset in="in" dx="9" dy="9" result="b"/><feComposite in="in" in2="b" operator="out" result="high"/><feGaussianBlur in="high" stdDeviation="3" result="highb"/><feComposite in="highb" in2="in" operator="in" result="highc"/>
<feFlood flood-color="#fffbe8" flood-opacity="0.34"/><feComposite in2="highc" operator="in" result="light"/>
<feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="shade"/><feMergeNode in="light"/></feMerge></filter>`;
const Svg = ({ html, flat, ...p }) => <g {...p} dangerouslySetInnerHTML={{ __html: flat ? html : `<g filter="url(#volume)">${html}</g>` }} />;
// 0 → 1 → 0 : 동작 구간 안에서만 부드럽게 켜진다
const during = (t, a, dur, ease = 0.25) => interpolate(t, [a, a + ease, a + dur, a + dur + ease], [0, 1, 1, 0], clamp);

export const Actor = ({ char, x, y, scale = 1, actions = [], set = {}, headOnly = false, id = "c" }) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const d = char.dims;
  let px = x, bob = Math.sin(t * 3.6) * 3, tilt = 0, mouth = "closed", glad = false;
  let view = "front", mood = "smile", lift = 0, lean = 0;
  const leg = [0, 0], arm = [6, 6];
  let sink = 0, legK, hands = [null, null], handK = [0, 0], hold = [null, null], both = null, fx = null, behind = false, under = null; // 몸짓(act)
  for (const a of actions) {
    const on = t >= a.at && t < a.at + a.dur;
    if (a.type === "walk") {
      if (t < a.at + a.dur) px = interpolate(t, [a.at, a.at + a.dur], [a.fromX, x], clamp);
      if (on) { // rig.py GAITS["walk"]: 주기 0.56초, 다리 22도, 팔 14도, 들썩임 5
        const ph = Math.sin(((t - a.at) / 0.56) * 2 * Math.PI);
        leg[0] = -22 * ph; leg[1] = 22 * ph;
        arm[0] = 6 + 16 * Math.max(ph, 0); arm[1] = 6 + 16 * Math.max(-ph, 0);
        bob = -5 * Math.abs(ph);
      }
    }
    if (a.type === "wave") { // rig.py wave: 125~150도를 0.25초마다
      const up = during(t, a.at, a.dur, 0.2), i = a.side > 0 ? 1 : 0;
      arm[i] = arm[i] * (1 - up) + up * (137 + 13 * Math.sin((t - a.at) * 4 * Math.PI));
    }
    if (a.type === "say") { // 음성 파일이 없을 때: 글자 박자에 맞춘 입모양 + 고개 끄덕임 + 손짓 한 번
      if (on) {
        const beat = Math.floor((t - a.at) * 9);
        mouth = ["small", "wide", "small", "o", "wide", "closed"][beat % 6];
        tilt = Math.sin((t - a.at) * 5) * 3;
      }
      const g = during(t, a.at + 0.15, Math.min(a.dur - 0.25, 1.4));
      arm[0] = Math.max(arm[0], 6 + g * 60);
    }
    if (a.type === "happy" && on) glad = true;
    if (a.type === "face" && on) mood = a.name;
    if (a.type === "turn" && on) view = a.view;
    if (a.type === "run") {
      if (t < a.at + a.dur) px = interpolate(t, [a.at, a.at + a.dur], [a.fromX, x], clamp);
      if (on) {
        const ph = Math.sin(((t - a.at) / 0.34) * 2 * Math.PI);
        leg[0] = 42 * ph; leg[1] = -42 * ph; arm[0] = 65 * ph; arm[1] = -65 * ph;
        bob = -12 * Math.abs(ph); lean = a.fromX > x ? -10 : 10; mood = "excited";
      }
    }
    if (a.type === "act" && on) {
      const k = Math.min(1, (t - a.at) / 0.2, (a.at + a.dur - t) / 0.2);
      const p = a.m.f(t - a.at, { sx: d.shoulderX, sy: d.shoulderY, cy: d.shoulderY + 60, fy: d.neckY + d.eyeY, hip: d.hipY }, a.dur);
      p.hands?.forEach((h, i) => { if (h) { hands[i] = h; handK[i] = k; } });
      p.hold?.forEach((h, i) => { if (h) hold[i] = h; });
      if (p.legs) { leg[0] += (p.legs[0] - leg[0]) * k; leg[1] += (p.legs[1] - leg[1]) * k; }
      if (p.sink !== undefined) sink = p.sink * k;
      if (p.legK !== undefined) legK = 1 + (p.legK - 1) * k;
      lean += (p.lean ?? 0) * k; tilt += (p.tilt ?? 0) * k; px += (p.dx ?? 0) * k; lift += (p.lift ?? 0) * k;
      both = p.both ?? both; fx = p.fx ?? fx; behind = p.behind ?? behind; under = p.under ?? under; mood = p.face ?? mood; glad = p.glad ?? glad; mouth = p.mouth ?? mouth;
    }
    if (a.type === "jump" && on) {
      const h = Math.sin(((t - a.at) / a.dur) * Math.PI);
      lift = 90 * h; arm[0] = 6 + 106 * h; arm[1] = 6 + 106 * h; leg[0] = 26 * h; leg[1] = -26 * h; mood = "excited";
    }
  }
  if (set.legs) { leg[0] = set.legs[0]; leg[1] = set.legs[1]; }
  if (set.arms) { arm[0] = set.arms[0]; arm[1] = set.arms[1]; }
  view = set.view ?? view; mood = set.face ?? mood; lift = set.lift ?? lift; lean = set.lean ?? lean;
  if (mood === "surprise") mouth = mouth === "closed" ? "o" : mouth;
  if (mood === "excited") mouth = mouth === "closed" ? "wide" : mouth;
  const blink = interpolate(t % 3.2, [2.9, 2.98, 3.06], [1, 0.1, 1], clamp);
  const side = view === "left" || view === "right", back = view === "back";
  const sv = side ? char.sideView : null; // 따로 그린 옆모습
  const depth = side && !sv ? char.depth ?? 0.86 : 1;
  const painted = ((back && !char.backHead) || (back && char.human) || (side && !sv && depth < 1)) && char.backColor; // 한 가지 색으로 칠하는 몸
  const faceless = back || (sv ? !sv.eyesOpen && sv.face === undefined : side && painted); // 납작한 옆면과 뒤에는 얼굴이 없다
  const look = sv?.eyesOpen ? sv : char;
  const worryBrow = look.brow?.at === undefined ? "" : `translate(${look.brow.at},0)`; // 옆얼굴 눈썹은 눈 위로 // 사람 옆얼굴은 눈·입이 따로 있다
  const shift = side && !faceless ? (sv ? sv.face ?? 0 : 24) : 0;
  const fid = `flat-${id}`;
  const body = (html) => painted ? <g filter="url(#volume)"><g filter={`url(#${fid})`} dangerouslySetInnerHTML={{ __html: html }} /></g> : <Svg html={html} />;
  const armPart = (i, atX) => {
    const s = i ? 1 : -1;
    if (hands[i]) { // 손을 갈 곳으로: 어깨에서 돌리고 조금 늘이거나 줄인다
      const html = (char.upArms ?? char.arms)[i], [hx, hy] = handOf(html), tx = hands[i][0] - atX, ty = hands[i][1] - d.shoulderY, k = handK[i];
      const base = -s * arm[i], deg = (v, w) => (Math.atan2(w, v) * 180) / Math.PI;
      const to = ((deg(tx, ty) - deg(hx, hy) - base + 540) % 360) - 180;
      const rot = base + to * k, len = 1 + (Math.min(1.45, Math.max(0.7, Math.hypot(tx, ty) / Math.hypot(hx, hy))) - 1) * k;
      return <g key={i} transform={`translate(${atX},${d.shoulderY}) rotate(${rot}) scale(${len})`}><g transform={`translate(${hx},${hy}) scale(${1 / len}) rotate(${-rot})`}>{hold[i]}</g><Svg html={html} /></g>;
    }
    // 허리·주머니 자세의 팔은 들거나 손짓할 때 곧은 팔(upArms)로 바꾼다
    const raised = Math.abs(arm[i] - 6) > 14, straight = raised || side || back || set.straight;
    const posed = char.posed?.[i] && !straight;
    return <Svg key={i} html={(straight && char.upArms ? char.upArms : char.arms)[i]} transform={`translate(${atX},${d.shoulderY + (side && !char.human ? 36 : 0)}) rotate(${-s * (posed ? arm[i] - 6 : arm[i])})`} />;
  };
  const headGroup = (
    <g transform={`translate(0,${d.neckY}) rotate(${tilt})`}>
      <g transform={`scale(${depth},1)`}>
        {back && char.backHead ? <Svg html={char.backHead} /> : sv ? <Svg html={sv.head} /> : body(char.head)}
        {painted && char.keep !== undefined ? <g clipPath={`url(#keep-${id})`}><Svg html={char.head} /></g> : null}
        {back && !char.backHead && char.backDeco ? <Svg html={char.backDeco} /> : null}
      </g>
      {faceless ? null : (
        <g transform={`translate(${shift},0) scale(${side && !sv?.eyesOpen ? 0.8 : 1},1)`}>
          <g transform={mood === "worry" ? worryBrow : undefined}><Svg flat html={eyebrows(look.brow, mood)} /></g>
          <Svg flat html={glad ? look.eyesHappy : look.eyesOpen}
            transform={glad ? undefined : `translate(0,${d.eyeY}) scale(${mood === "surprise" ? 1.12 : 1},${mood === "surprise" ? 1.18 : blink}) translate(0,${-d.eyeY})`} />
          <Svg flat html={mood === "worry" && mouth === "closed" ? gritted(look.mouths) : look.mouths[mouth]} />
        </g>
      )}
    </g>
  );
  const defs = <defs dangerouslySetInnerHTML={{ __html: VOLUME + (char.backColor ? flatFilter(fid, char.backColor) : "")
    + (char.keep !== undefined ? `<clipPath id="keep-${id}"><rect x="-500" y="-900" width="1000" height="${900 + char.keep}"/></clipPath>` : "") }} />;
  if (headOnly) return <g>{defs}{headGroup}</g>;
  const legX = side ? 7 : d.legX;
  const drop = sink * -d.hipY, legLen = (i) => legK ?? (sink ? Math.max(0.35, Math.min(1, (1 - sink) / Math.max(0.2, Math.cos((leg[i] * Math.PI) / 180)))) : 1);
  const moving = hands[0] || hands[1], reach = moving && !behind; // 몸짓 중에는 팔이 얼굴 앞으로 온다
  const mid = moving && [0, 1].map((j) => ((hands[0] ?? hands[1])[j] + (hands[1] ?? hands[0])[j]) / 2);
  return (
    <g transform={`translate(${px},${y}) scale(${view === "left" ? -scale : scale},${scale})`}>
      {defs}
      <ellipse cx="0" cy="3" rx={122 - lift * 0.6} ry="14" fill="#000" opacity="0.12" />
      {under}
      <g transform={`translate(0,${drop - lift}) rotate(${lean},0,${d.hipY})`}>
        {[-1, 1].map((s, i) => <Svg key={s} html={char.legs[side ? 1 : i]} transform={`translate(${s * legX},${d.hipY}) rotate(${leg[i]}) scale(1,${legLen(i)})`} />)}
        <g transform={`translate(0,${bob})`}>
          {side ? armPart(0, -6) : null}
          <g transform={`scale(${depth},1)`}>{sv ? <Svg html={sv.torso ?? ""} /> : body(char.torso ?? "")}{back && char.backTorso ? <Svg html={char.backTorso} /> : null}</g>
          {side || reach ? null : [behind && both && <g key="b" transform={`translate(${mid[0]},${mid[1]})`}>{both}</g>, armPart(0, -d.shoulderX), armPart(1, d.shoulderX)]}
          <Svg flat html={side || back ? "" : char.yoke ?? ""} />
          {headGroup}
          {side ? armPart(1, 0) : null}
          {reach && !side ? <>{both && <g transform={`translate(${mid[0]},${mid[1]})`}>{both}</g>}{armPart(0, -d.shoulderX)}{armPart(1, d.shoulderX)}</> : null}
          {fx && <text x={d.shoulderX + 48} y={d.neckY + d.eyeY - 60} fontSize="64" textAnchor="middle">{fx}</text>}
        </g>
      </g>
    </g>
  );
};
