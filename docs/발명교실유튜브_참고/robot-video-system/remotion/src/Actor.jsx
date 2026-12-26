// 코드 캐릭터 공용 동작 부품. 걷기·손 흔들기·말하기 값과 방식은 claude-svg-skill 의 claudesvg/rig.py 를 옮긴 것
// (https://github.com/SyedBahjat/claude-svg-skill, MIT License, Copyright (c) claude-svg-skill authors)
// 쓰는 법: <Actor char={zoomy} x={480} y={880} scale={1.7} actions={[walk(0, 1.5, 200), say(2, "안녕!"), wave(4)]} />
import React from "react";
import { useCurrentFrame, useVideoConfig, interpolate } from "remotion";
import { parse, reach as solve, chain, draw, rot } from "./limb.js";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };

// 동작 명령(시간은 초)
export const walk = (at, dur, fromX) => ({ type: "walk", at, dur, fromX }); // fromX 에서 제자리(x)까지 걸어온다
export const say = (at, text, dur = Math.max(0.8, text.replace(/[^가-힣a-zA-Z0-9]/g, "").length * 0.17)) => ({ type: "say", at, text, dur });
export const wave = (at, dur = 1.4, side = 1) => ({ type: "wave", at, dur, side });
export const happy = (at, dur = 99) => ({ type: "happy", at, dur });
export const face = (at, name, dur = 99) => ({ type: "face", at, name, dur }); // smile · surprise · worry · excited
export const turn = (at, view, dur = 99) => ({ type: "turn", at, view, dur }); // front · left · right · back · 대각선 front-left · front-right
export const run = (at, dur, fromX) => ({ type: "run", at, dur, fromX });
export const jump = (at, dur = 0.9) => ({ type: "jump", at, dur });

// 몸짓(Acts.jsx 의 ACTS): 손을 몸의 한 점으로 보내고 도구를 쥔다. m.f(지난 초, 몸 치수) 가 자세를 돌려준다
//   hands: [왼손, 오른손] 갈 곳 [x, y](발바닥 가운데 기준, 없으면 null) · legs · lean · tilt · dx · sink(엉덩이를 낮추는 비율 0~1)
//   발은 바닥에 붙어 있고 무릎이 저절로 굽는다. free: true 면 발을 떼고 legs·knees(무릎 각도)대로 둔다
//   hold: [왼손, 오른손] 도구 · both: 두 손 사이 도구 · fx: 머리 옆 표시 · behind: 팔을 머리 뒤로 · under: 몸 뒤에 까는 물건(의자) · face · glad
export const act = (at, m, dur = m.dur) => ({ type: "act", at, dur, m });
const HAND = 24; // 손목에서 손 가운데까지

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

// 눈 밑에서 흘러내리는 눈물 두 줄기 (b = 눈썹 자리, y = 눈 높이)
const tears = (b, y) => [-1, 1].map((s) => `<path transform="translate(${s * b.dx},${y + 22})" d="M-7,0 Q-11,26 -12,38 A13,13 0 1 0 12,38 Q11,26 7,0 Z" fill="#7fd0ff" stroke="#1f2d3d" stroke-width="4" stroke-linejoin="round"/>`).join("");
const eyebrows = (b, mood) => {
  if (!b) return "";
  if (mood === "worry") return [-1, 1].map((s) => `<path d="M${s * (b.dx + b.w)},${b.y + 5} Q${s * b.dx},${b.y + 2} ${s * (b.dx - b.w)},${b.y - 11}" fill="none" stroke="${b.ink}" stroke-width="7" stroke-linecap="round"/>`).join("");
  if (mood === "stern") return [-1, 1].map((s) => `<path d="M${s * (b.dx + b.w)},${b.y - 14} L${s * (b.dx - b.w)},${b.y + 9}" fill="none" stroke="${b.ink}" stroke-width="10" stroke-linecap="round"/>`).join("");
  return `<g transform="translate(0,${mood === "surprise" ? -12 : mood === "excited" ? -5 : 0})">${b.svg}</g>`;
};
// 입 그림의 위치·크기를 읽어 이를 악문 입을 같은 자리에 그린다. 비스듬한 모습·옆모습은 위치가 두 겹이라 모두 읽는다(한 겹만 읽어 입이 발 쪽에 그려진 적이 있다)
const mouthAt = (mouths, path) => { const g = mouths.wide.match(/<g transform="[^"]*">/g) ?? ['<g transform="translate(0,-48)">']; return g.join("") + path + "</g>".repeat(g.length); };
const gritted = (mouths) => {
  return mouthAt(mouths, `<path d="M-28,4 Q-14,-10 0,-4 Q14,-10 28,4 Q20,18 0,13 Q-20,18 -28,4 Z" fill="#fff" stroke="#1f2d3d" stroke-width="6" stroke-linejoin="round"/><path d="M-22,6 Q0,0 22,6 M-9,-4 V14 M9,-4 V14" fill="none" stroke="#1f2d3d" stroke-width="3"/>`);
};

// 단호: 꾹 다문 입(양 끝이 내려간 선)
const firm = (mouths) => mouthAt(mouths, `<path d="M-24,12 Q0,-4 24,12" fill="none" stroke="#1f2d3d" stroke-width="7" stroke-linecap="round"/>`);

// 입체감: 윤곽 안쪽의 아래·오른쪽은 어둡게, 위·왼쪽은 밝게 (모든 캐릭터 공통)
const VOLUME = `<filter id="volume" x="-1.5" y="-1" width="4" height="3" color-interpolation-filters="sRGB">
<feMorphology in="SourceAlpha" operator="erode" radius="4" result="in"/>
<feOffset in="in" dx="-13" dy="-11" result="a"/><feComposite in="in" in2="a" operator="out" result="low"/><feGaussianBlur in="low" stdDeviation="3" result="lowb"/><feComposite in="lowb" in2="in" operator="in" result="lowc"/>
<feFlood flood-color="#3a1a3a" flood-opacity="0.24"/><feComposite in2="lowc" operator="in" result="shade"/>
<feOffset in="in" dx="9" dy="9" result="b"/><feComposite in="in" in2="b" operator="out" result="high"/><feGaussianBlur in="high" stdDeviation="3" result="highb"/><feComposite in="highb" in2="in" operator="in" result="highc"/>
<feFlood flood-color="#fffbe8" flood-opacity="0.34"/><feComposite in2="highc" operator="in" result="light"/>
<feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="shade"/><feMergeNode in="light"/></feMerge></filter>`;
const Svg = ({ html, flat, ...p }) => <g {...p} dangerouslySetInnerHTML={{ __html: flat ? html : `<g filter="url(#volume)">${html}</g>` }} />;
// 0 → 1 → 0 : 동작 구간 안에서만 부드럽게 켜진다
const during = (t, a, dur, ease = 0.25) => interpolate(t, [a, a + ease, a + dur, a + dur + ease], [0, 1, 1, 0], clamp);

export const Actor = ({ char, x, y, scale = 1, actions = [], set = {}, headOnly = false, id = "c", phase = 0 }) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const d = char.dims;
  let px = x, bob = Math.sin((t + phase) * (3.6 - (phase % 1))) * 3, tilt = 0, mouth = "closed", glad = false;
  let view = "front", mood = "smile", lift = 0, lean = 0;
  const leg = [0, 0], arm = [6, 6];
  const elbow = [0, 0], knee = [0, 0]; // 팔꿈치·무릎을 더 굽히는 각도(+ 는 화면에서 시계 방향)
  let elbowOut = false;
  let gait = false, free = false, acting = false; // 걷기·달리기·점프 중 / 발을 뗀 몸짓 / 몸짓 중
  let sink = 0, hands = [null, null], handK = [0, 0], hold = [null, null], both = null, fx = null, behind = false, under = null; // 몸짓(act)
  for (const a of actions) {
    const on = t >= a.at && t < a.at + a.dur;
    if (a.type === "walk") {
      if (t < a.at + a.dur) px = interpolate(t, [a.at, a.at + a.dur], [a.fromX, x], clamp);
      if (on) { // rig.py GAITS["walk"]: 주기 0.56초, 다리 22도, 팔 14도, 들썩임 5
        const ph = Math.sin(((t - a.at) / 0.56) * 2 * Math.PI);
        const go = a.fromX > x ? -1 : 1, sw = Math.cos(((t - a.at) / 0.56) * 2 * Math.PI) * go; // 앞으로 나가는 다리만 무릎을 굽힌다
        leg[0] = -22 * ph; leg[1] = 22 * ph; gait = true;
        knee[0] = go * 42 * Math.max(0, sw); knee[1] = go * 42 * Math.max(0, -sw);
        arm[0] = 6 + 16 * Math.max(ph, 0); arm[1] = 6 + 16 * Math.max(-ph, 0);
        elbow[0] = elbow[1] = -go * 22;
        bob = -5 * Math.abs(ph);
      }
    }
    if (a.type === "wave") { // rig.py wave: 125~150도를 0.25초마다
      const up = during(t, a.at, a.dur, 0.2), i = a.side > 0 ? 1 : 0;
      arm[i] = arm[i] * (1 - up) + up * 112; // 윗팔은 들고, 팔꿈치 아래를 흔든다
      elbow[i] = elbow[i] * (1 - up) - (i ? 1 : -1) * up * (34 + 26 * Math.sin((t - a.at) * 4 * Math.PI));
    }
    if (a.type === "say") { // 음성 파일이 없을 때: 글자 박자에 맞춘 입모양 + 고개 끄덕임 + 손짓 한 번
      if (on) {
        const beat = Math.floor((t - a.at) * 9);
        mouth = ["small", "wide", "small", "o", "wide", "closed"][beat % 6];
        tilt = Math.sin((t - a.at) * 5) * 3;
      }
      const g = during(t, a.at + 0.15, Math.max(0.3, Math.min(a.dur - 0.25, 1.4)));
      const i = actions.some((b) => b.type === "turn" && b.view.startsWith("front-") && t >= b.at && t < b.at + b.dur) ? 1 : 0; // 대각선이면 보는 쪽 손을 내민다
      arm[i] = Math.max(arm[i], 6 + g * 12); elbow[i] += (i ? -1 : 1) * g * 84;
    }
    if (a.type === "happy" && on) glad = true;
    if (a.type === "face" && on) mood = a.name;
    if (a.type === "turn" && on) view = a.view;
    if (a.type === "run") {
      if (t < a.at + a.dur) px = interpolate(t, [a.at, a.at + a.dur], [a.fromX, x], clamp);
      if (on) {
        const ph = Math.sin(((t - a.at) / 0.34) * 2 * Math.PI);
        const go = a.fromX > x ? -1 : 1, sw = Math.cos(((t - a.at) / 0.34) * 2 * Math.PI) * go;
        leg[0] = 42 * ph; leg[1] = -42 * ph; arm[0] = arm[1] = 48 * ph; gait = true;
        knee[0] = go * (14 + 72 * Math.max(0, -sw)); knee[1] = go * (14 + 72 * Math.max(0, sw));
        elbow[0] = elbow[1] = -go * 78;
        bob = -12 * Math.abs(ph); lean = a.fromX > x ? -10 : 10; mood = "excited";
      }
    }
    if (a.type === "act" && on) {
      const k = Math.min(1, (t - a.at) / 0.2, (a.at + a.dur - t) / 0.2);
      const p = a.m.f(t - a.at, { sx: d.shoulderX, sy: d.shoulderY, cy: d.shoulderY + 60, fy: d.neckY + d.eyeY, hip: d.hipY }, a.dur);
      elbowOut = elbowOut || !!p.out;
      p.hands?.forEach((h, i) => { if (h) { hands[i] = h; handK[i] = k; } });
      p.hold?.forEach((h, i) => { if (h) hold[i] = h; });
      if (p.legs) { leg[0] += (p.legs[0] - leg[0]) * k; leg[1] += (p.legs[1] - leg[1]) * k; }
      if (p.sink !== undefined) sink = p.sink * k;
      if (p.knees) { knee[0] += p.knees[0] * k; knee[1] += p.knees[1] * k; }
      free = free || !!p.free; acting = true;
      lean += (p.lean ?? 0) * k; tilt += (p.tilt ?? 0) * k; px += (p.dx ?? 0) * k; lift += (p.lift ?? 0) * k;
      both = p.both ?? both; fx = p.fx ?? fx; behind = p.behind ?? behind; under = p.under ?? under; mood = p.face ?? mood; glad = p.glad ?? glad; mouth = p.mouth ?? mouth;
    }
    if (a.type === "jump" && on) {
      const h = Math.sin(((t - a.at) / a.dur) * Math.PI);
      lift = 90 * h; arm[0] = 6 + 106 * h; arm[1] = 6 + 106 * h; leg[0] = 44 * h; leg[1] = -44 * h; knee[0] = -62 * h; knee[1] = 62 * h; gait = true; mood = "excited";
    }
  }
  if (set.legs) { leg[0] = set.legs[0]; leg[1] = set.legs[1]; }
  if (set.arms) { arm[0] = set.arms[0]; arm[1] = set.arms[1]; }
  if (set.elbows) { elbow[0] = set.elbows[0]; elbow[1] = set.elbows[1]; }
  if (set.knees) { knee[0] = set.knees[0]; knee[1] = set.knees[1]; }
  view = set.view ?? view; mood = set.face ?? mood; lift = set.lift ?? lift; lean = set.lean ?? lean;
  if (mood === "surprise") mouth = mouth === "closed" ? "o" : mouth;
  if (mood === "excited") mouth = mouth === "closed" ? "wide" : mouth;
  const crying = mood === "cry"; if (crying) { mood = "worry"; if (mouth === "closed") mouth = "o"; }
  const blink = interpolate((t + phase) % (3.2 + (phase % 1)), [2.9, 2.98, 3.06], [1, 0.1, 1], clamp);
  const side = view === "left" || view === "right", back = view.startsWith("back");
  const rear = view === "back-left" || view === "back-right"; // 뒤 대각선: 앞 대각선의 틀을 뒤집어 쓴다(옆면이 보는 쪽에 온다)
  const dia = rear || view === "front-left" || view === "front-right" ? char.diag : null, D = dia?.thick ?? 0; // 대각선: D 는 옆 두께
  const sv = side ? char.sideView : null; // 따로 그린 옆모습
  const depth = side && !sv ? char.depth ?? 0.86 : 1;
  const painted = ((back && !char.backHead) || (back && char.human) || (side && !sv && depth < 1)) && char.backColor; // 한 가지 색으로 칠하는 몸
  const faceless = back || (sv ? !sv.eyesOpen && sv.face === undefined : side && painted); // 납작한 옆면과 뒤에는 얼굴이 없다
  const look = sv?.eyesOpen ? sv : dia?.eyesOpen ? dia : char;
  const worryBrow = look.brow?.at === undefined ? "" : `translate(${look.brow.at},0)`; // 옆얼굴 눈썹은 눈 위로 // 사람 옆얼굴은 눈·입이 따로 있다
  const shift = side && !faceless ? (sv ? sv.face ?? 0 : 24) : 0;
  const fid = `flat-${id}`;
  const body = (html) => painted ? <g filter="url(#volume)"><g filter={`url(#${fid})`} dangerouslySetInnerHTML={{ __html: html }} /></g> : <Svg html={html} />;
  const armPart = (i, atX) => {
    const s = i ? 1 : -1;
    const bent = hands[i] || Math.abs(elbow[i]) > 1;
    if (bent) { // 손을 갈 곳으로 보내면 팔꿈치가 저절로 굽는다
      const p = parse((char.upArms ?? char.arms)[i], 0), dir = ([e, w], k) => { const v = [w[0] - e[0], w[1] - e[1]], l = Math.hypot(...v); return [w[0] + (v[0] / l) * k, w[1] + (v[1] / l) * k]; };
      let j = chain(p, -s * arm[i], elbow[i]);
      if (hands[i]) {
        const c = dir(j, HAND), k = handK[i], to = [hands[i][0] - atX, hands[i][1] - d.shoulderY];
        j = solve(p, [c[0] + (to[0] - c[0]) * k, c[1] + (to[1] - c[1]) * k], (e) => (side ? -e[0] : elbowOut ? s * e[0] : to[1] < 0.7 * s * to[0] ? 3 * e[1] : s * e[0] + 0.35 * e[1]), HAND);
      }
      const h = dir(j, HAND);
      return <g key={i} transform={`translate(${atX},${d.shoulderY})`}>{hold[i] && <g transform={`translate(${h[0]},${h[1]})`}>{hold[i]}</g>}<Svg html={draw(p, j)} /></g>;
    }
    // 허리·주머니 자세의 팔은 들거나 손짓할 때 곧은 팔(upArms)로 바꾼다
    const raised = Math.abs(arm[i] - 6) > 14, straight = raised || side || back || dia || set.straight;
    const posed = char.posed?.[i] && !straight;
    return <Svg key={i} html={(straight && char.upArms ? char.upArms : char.arms)[i]} transform={`translate(${atX},${d.shoulderY + (side && !char.human ? 36 : 0)}) rotate(${-s * (posed ? arm[i] - 6 : arm[i])})`} />;
  };
  const headGroup = (
    <g transform={`translate(0,${d.neckY}) rotate(${tilt})`}>
      {D ? dia.solid.map(([shape], k) => <g key={k} filter={`url(#side-${id}-${k})`} transform={`translate(${D / 2},0) scale(0.86,1)`} dangerouslySetInnerHTML={{ __html: shape }} />) : null}
      <g transform={D ? `translate(${D / 2},0) scale(0.86,1)` : `scale(${depth},1)`}>
        {back && char.backHead ? <Svg flat={char.flatHead} html={dia?.backHead ?? char.backHead} /> : sv ? <Svg flat={char.flatHead} html={sv.head} /> : char.flatHead ? <Svg flat html={dia?.head ?? char.head} /> : body(dia?.head ?? char.head)}
        {painted && char.keep !== undefined ? <g clipPath={`url(#keep-${id})`}><Svg html={char.head} /></g> : null}
        {back && !char.backHead && char.backDeco ? <Svg html={char.backDeco} /> : null}
      </g>
      {faceless ? null : (
        <g transform={dia ? `translate(${D / 2 + (char.human ? 10 : 24)},0) scale(0.78,1)` : `translate(${shift},0) scale(${side && !sv?.eyesOpen ? 0.8 : 1},1)`}>
          <g transform={mood === "worry" ? worryBrow : undefined}><Svg flat html={eyebrows(look.brow, mood)} /></g>
          <Svg flat html={glad ? look.eyesHappy : look.eyesOpen}
            transform={glad ? undefined : `translate(0,${d.eyeY}) scale(${mood === "surprise" ? 1.12 : 1},${mood === "surprise" ? 1.18 : mood === "stern" ? blink * 0.8 : blink}) translate(0,${-d.eyeY})`} />
          <Svg flat html={mood === "worry" && mouth === "closed" ? gritted(look.mouths) : mood === "stern" && mouth === "closed" ? firm(look.mouths) : look.mouths[mouth]} />
          {crying && <Svg flat html={tears({ dx: look.brow?.dx ?? 30 }, d.eyeY)} />}
        </g>
      )}
    </g>
  );
  const defs = <defs dangerouslySetInnerHTML={{ __html: VOLUME + (char.backColor ? flatFilter(fid, char.backColor) : "")
    + (char.keep !== undefined ? `<clipPath id="keep-${id}"><rect x="-500" y="-900" width="1000" height="${900 + char.keep}"/></clipPath>` : "") }} />;
  const thickDefs = D ? <defs dangerouslySetInnerHTML={{ __html: dia.solid.map(([, color], k) => `<filter id="side-${id}-${k}" x="-600" y="-600" width="1200" height="1200" filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB"><feComponentTransfer in="SourceAlpha" result="a"><feFuncA type="discrete" tableValues="0 1"/></feComponentTransfer>
<feMorphology in="a" operator="dilate" radius="${D / 2 / 0.86} 0" result="w"/><feOffset in="w" dx="${-D / 2 / 0.86}" result="b"/><feMorphology in="b" operator="erode" radius="5" result="e"/><feFlood flood-color="#1f2d3d"/><feComposite in2="b" operator="in" result="edge"/>
<feFlood flood-color="${color ?? char.backColor ?? "#c3ccd4"}"/><feComposite in2="e" operator="in" result="fill"/><feFlood flood-color="#2a1a4a" flood-opacity="0.26"/><feComposite in2="e" operator="in" result="dark"/><feMerge><feMergeNode in="edge"/><feMergeNode in="fill"/><feMergeNode in="dark"/></feMerge></filter>`).join("") }} /> : null;
  if (headOnly) return <g>{defs}{headGroup}</g>;
  const legX = side ? 7 : dia ? d.legX * 0.8 : d.legX;
  const nearX = dia?.near ?? -d.shoulderX * (dia?.torso && char.human ? 0.92 : D ? 0.84 : 0.8), farX = D / 2 + d.shoulderX * (char.human ? 0.88 : 0.84); // 대각선의 가까운 팔·먼 팔
const drop = sink * -d.hipY;
  const legPart = (s, i) => {
    const html = char.legs[rear ? 0 : side || dia ? 1 : i], at = [s * legX + (dia?.legs ?? 0), d.hipY], p = parse(html, -d.hipY);
    const planted = acting && !gait && !free && (drop > 3 || Math.abs(lean) > 2 || Math.abs(leg[i]) > 3);
    if (!planted && Math.abs(knee[i]) < 4) return <Svg key={s} html={html} transform={`translate(${at}) rotate(${leg[i]})`} />;
    let j = chain(p, leg[i], knee[i]);
    if (planted) { // 발목은 바닥 그대로, 엉덩이가 움직인 만큼 무릎을 굽힌다
      const spread = -Math.sin((leg[i] * Math.PI) / 180) * Math.hypot(...p.end);
      const q = rot([at[0] + p.end[0] + spread, p.end[1] - drop + lift], -lean);
      j = solve(p, [q[0] - at[0], q[1]], (e) => (rear ? -e[0] : side || dia ? e[0] : s * e[0] - 0.4 * e[1]), 0, 1.35);
    }
    return <Svg key={s} html={draw(p, j, planted ? 1 : 0.35)} transform={`translate(${at})`} />;
  };
  const moving = hands[0] || hands[1], reach = moving && !behind; // 몸짓 중에는 팔이 얼굴 앞으로 온다
  const mid = moving && [0, 1].map((j) => ((hands[0] ?? hands[1])[j] + (hands[1] ?? hands[0])[j]) / 2);
  return (
    <g transform={`translate(${px},${y}) scale(${(rear ? view === "back-right" : view.endsWith("left")) ? -scale : scale},${scale})`}>
      {defs}{thickDefs}
      <ellipse cx="0" cy="3" rx={122 - lift * 0.6} ry="14" fill="#000" opacity="0.12" />
      {under}
      <g transform={`translate(0,${drop - lift}) rotate(${lean},0,${d.hipY})`}>
        {dia ? [legPart(1, 1), legPart(-1, 0)] : [-1, 1].map(legPart)}
        <g transform={`translate(0,${bob})`}>
          {rear && reach ? <>{both && <g transform={`translate(${mid[0]},${mid[1]})`}>{both}</g>}{armPart(1, farX)}{armPart(0, nearX)}</> : null}
          {side ? armPart(0, -6) : dia && !reach ? armPart(1, farX) : null}
          <g transform={`scale(${depth},1)`}>{sv ? <Svg html={sv.torso ?? ""} /> : body(dia?.torso ?? char.torso ?? "")}{back && char.backTorso ? <Svg html={dia?.backTorso ?? char.backTorso} /> : null}</g>
          {dia && char.human && !reach ? armPart(0, nearX) : null}
          {side || dia || reach ? null : [behind && both && <g key="b" transform={`translate(${mid[0]},${mid[1]})`}>{both}</g>, armPart(0, -d.shoulderX), armPart(1, d.shoulderX)]}
          <Svg flat html={side || back ? "" : char.yoke ?? ""} />
          {headGroup}
          {side ? armPart(1, 0) : dia && !char.human && !reach ? armPart(0, nearX) : null}
          {reach && !side && !rear ? <>{both && <g transform={`translate(${mid[0]},${mid[1]})`}>{both}</g>}{armPart(1, dia ? farX : d.shoulderX)}{armPart(0, dia ? nearX : -d.shoulderX)}</> : null}
          {fx && <text x={d.shoulderX + 48} y={d.neckY + d.eyeY - 60} fontSize="64" textAnchor="middle">{fx}</text>}
        </g>
      </g>
    </g>
  );
};
