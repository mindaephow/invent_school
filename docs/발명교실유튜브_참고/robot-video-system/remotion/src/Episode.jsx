// 화면 대본의 칸(배경·인물)을 움직이는 장면으로. 글자와 소리는 넣지 않는다(언어판마다 따로 얹는다)
// 쓰는 법: node render_ep.mjs <편> <시간표 폴더> [장면…]
import React from "react";
import { AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig, interpolate } from "remotion";
import { Actor, act, face, happy, say, run, walk, turn } from "./Actor.jsx";
import { ACTS } from "./Acts.jsx";
import { THING } from "./web.jsx";
import { ALL } from "./chars/index.js";
import ep01 from "./ep01-shots.js";

const SHOTS = { 1: ep01 }, K = 1920 / 980;
const ID = { 푸우쌤: "pooh", 하린쌤: "harin", 찌릿이: "zappy", 씽씽이: "zoomy", 줄줄이: "wiry", 보드리: "boardy", 데굴이: "roller-small", "방과후 담당": "afterschool" };
const KIDS = (n) => ALL[n] && !ALL[n].human && n !== "pooh";

// 시간표 + 컷 → [{ at, end, scene, bg, cast, … }]
export function shotsOf({ ep, scenes, table }) {
  const out = [];
  for (const [no, list] of Object.entries(SHOTS[ep])) {
    const rows = table.filter((x) => x.장면 === Number(no)), next = table.find((x) => x.장면 === Number(no) + 1), end = next ? next.시작 : table.at(-1).끝;
    const when = (k) => { const i = Math.floor(k), a = rows[i].시작, b = rows[i + 1]?.시작 ?? end; return a + (b - a) * (k - i); };
    list.forEach(([k, ref, o = {}], i) => {
      const [s, p] = ref.split(".").map(Number), sc = scenes[s + 1], pic = sc.p[p]; // scenes 0번 = 주제가
      const cast = [...(sc.a || []).filter((a) => a[0] === p), ...(o.add || [])].filter((a) => !(o.drop || []).includes(a[1])).map((a) => ({ name: a[1], x: a[2], y: a[3], s: a[4], view: a[5], sit: a[6], act: a[7], mood: a[8], ...(KIDS(a[1]) ? o.all : {}), ...o.set?.[a[1]] }));
      out.push({ no: Number(no), ref, at: when(k), end: list[i + 1] ? when(list[i + 1][0]) : end, bg: pic[3] || [pic[0], 1, 960, 540], cast, o });
    });
  }
  const same = (p, q) => p && q && !p.o.zoom && !q.o.zoom && p.no === q.no && String(p.bg) === String(q.bg); // 같은 배경이 이어지면 확대를 끊지 않고 잇는다
  out.forEach((q, i) => { q.z0 = same(out[i - 1], q) ? out[i - 1].z0 : q.at; });
  for (let i = out.length - 1; i >= 0; i--) out[i].z1 = same(out[i], out[i + 1]) ? out[i + 1].z1 : out[i].end;
  return out;
}
const MIX = 0.27; // 컷이 바뀔 때 앞 컷 위로 겹치며 나타나는 시간(초)

// 여럿이 같은 몸짓이면 친구마다 조금씩 다른 몸짓으로 나눈다(모두 똑같이 움직이지 않게)
const VARY = { 배꼽잡고웃기: ["배꼽잡고웃기", "박수", "배꼽잡고웃기", "부끄러워", "만세"], 만세: ["만세", "손들기", "만세", "박수", "춤추기"], 으쓱: ["으쓱", "머리긁적", "도리도리", "으쓱", "생각하기"], 볼트조이기: ["볼트조이기", "망치질", "부품살펴보기", "스패너조이기", "부품고르기"] };
const FUN = ["끄덕끄덕", "박수", "귀기울이기", "엄지척", "부끄러워"]; // 신난 채 앉아 있을 때 가끔 하는 몸짓
const JOY = ["배꼽잡고웃기", "박수", "만세", "부끄러워", "춤추기"]; // 신난 컷이 길면 두어 초마다 다음 몸짓으로(한 자세로 굳어 있지 않게)
const chain = (list, len, lag) => ({ f: (u, b) => { // 손이 앞 몸짓에서 다음 몸짓으로 0.5초 동안 부드럽게 옮겨 간다. 두 손을 다 쓰는 몸짓만 넣는다
  const g = u + lag, n = Math.floor(g / len), e = Math.max(0, (g - n * len - len + 0.5) / 0.5), w = e * e * (3 - 2 * e), p = list[n % list.length].f(u, b), q = list[(n + 1) % list.length].f(u, b), mix = (x = 0, y = 0) => x + (y - x) * w;
  return { ...(w < 0.5 ? p : q), hands: [0, 1].map((j) => [0, 1].map((m) => mix(p.hands[j][m], q.hands[j][m]))), legs: [0, 1].map((j) => mix(p.legs?.[j], q.legs?.[j])), lean: mix(p.lean, q.lean), tilt: mix(p.tilt, q.tilt), dx: mix(p.dx, q.dx), sink: mix(p.sink, q.sink) };
} });
const no = (n) => [...n].reduce((q, ch) => (q * 31 + ch.charCodeAt(0)) % 997, 7); // 이름마다 정해진 수
const One = ({ c, i, d, at, table, o, many }) => {
  const t = useCurrentFrame() / useVideoConfig().fps, extra = o.extra?.[c.name]?.(d, c.x) || [];
  if (c.name.startsWith("물건:")) {
    const slide = extra.find((e) => e.type === "slide"), fly = c.name === "물건:나비";
    const dx = (slide ? interpolate(t, [0, slide.dur], [slide.from, 0], { extrapolateRight: "clamp" }) : 0) + (fly ? Math.sin(t * 2.1) * 9 : 0), dy = fly ? Math.sin(t * 3.7) * 8 : 0;
    return <g transform={`translate(${(c.x + dx) * K},${(c.y + dy) * K}) scale(${c.s * K * (fly ? 0.82 + 0.18 * Math.sin(t * 16) : 1)},${c.s * K})`}>{THING[c.name.slice(3)]}</g>;
  }
  let x = c.x, a = [];
  a.push(turn(0, c.view));
  a.push(c.mood === "happy" || c.mood === "laugh" ? happy(0) : face(0, c.mood === "say" ? "smile" : c.mood));
  // 동작은 컷 앞에서 이미 시작해 끝까지 한 번에 잇는다(되풀이하면 팔이 툭 내려갔다 올라온다)
  const h = no(c.name), ph = (h % 37) * 0.31, pace = 0.82 + (h % 7) * 0.06, kids = many && KIDS(c.name), kind = kids && VARY[c.act] ? VARY[c.act][i % 5] : c.act;
  const cheer = { dur: 3, f: (u, b) => ({ behind: true, glad: true, hands: [[-b.sx - 46 - 10 * Math.sin(u * 7 + i), b.sy - 100], [b.sx + 46 + 10 * Math.sin(u * 7 + i), b.sy - 100]] }) }, pick = (n) => (n === "만세" ? cheer : ACTS[n]), from = JOY.indexOf(kind);
  const m0 = kids && d > 3 && !c.sit && from >= 0 ? chain([0, 1, 2, 3, 4].map((n) => pick(JOY[(from + n) % 5])), 2.3 + (h % 5) * 0.25, (h % 7) * 0.2) : pick(kind);
  const serious = ["worry", "stern", "surprise"].includes(c.mood); // 걱정·단호·놀람은 몸짓의 웃는 얼굴보다 앞선다
  const keep = m0 && { ...m0, f: (u, b) => { const v = kids ? u * pace + ph : u, q = m0.f(m0.f.length > 2 ? u : v, b, m0.dur); return { ...q, ...(serious ? { glad: false, face: c.mood } : {}), ...(serious || c.act === "출석부르기" || c.act === "전화하기" ? { mouth: undefined } : {}) }; } }; // 출석·전화는 말할 때만 입을 움직인다
  if (c.act === "달리기" && !c.sit) { const go = c.view.endsWith("left") ? -1 : 1; x = c.x + go * 620; a.push(run(kids ? -(h % 9) * 0.05 : 0, d + (kids ? (h % 9) * 0.05 : 0), c.x - go * 520)); }
  else if (c.act === "걷기") a.push(walk(0, d, c.x - 200));
  else if (keep) { const late = kids && ["손들기", "만세", "박수", "춤추기"].includes(kind) ? (h % 8) * 0.09 : -1; a.push(act(late, keep, d + 3)); } // 여럿이면 손이 저마다 다른 때 올라간다
  if (KIDS(c.name)) { // 가만히 있을 때도 친구마다 다르게: 고개 갸웃·몸 흔들기. 시간은 편 전체로 재서 컷이 바뀌어도 이어진다
    const calm = c.mood === "smile" || serious ? 0.35 : 1;
    a.push(act(-1, { f: (u) => { const g = (at - 1 + u) * pace + ph; return { tilt: calm * (5 * Math.sin(g * 1.3) + 2.5 * Math.sin(g * 2.9)), lean: calm * 2.6 * Math.sin(g * 0.8 + ph) }; } }, d + 3));
    if (c.sit && !keep && calm === 1) for (let n = Math.floor(at / 6) - 1, g; (g = n * 6 + (h % 12) * 0.5) < at + d; n++) if (g + 1.7 > at) a.push(act(g - at, ACTS[FUN[(n + h) % 5 < 0 ? 0 : (n + h) % 5]], 1.7));
  }
  if (c.sit) a.push(act(-1, ACTS[c.sit], 999)); // 앉기가 마지막: 앉은 다리가 이긴다
  a.push(...extra);
  const lines = table.filter((r) => r.누가 !== "동작" && r.끝 > at && r.시작 < at + d && (ID[r.누가] === c.name || (r.누가 === "아이들" && KIDS(c.name))));
  // Actor 는 글자 수로 입 길이를 정하므로 길이를 직접 준다
  for (const r of lines) a.push(say(r.시작 - at + (r.누가 === "아이들" ? (h % 7) * 0.05 : 0), "", r.끝 - r.시작));
  a = a.map((e) => (e.fromX === undefined ? e : { ...e, fromX: e.fromX * K })); // 화면 대본 너비 980 → 1920
  return <Actor id={`${c.name}${i}-${Math.round(at * 100)}`} char={ALL[c.name]} x={x * K} y={c.y * K} scale={c.s * K} actions={a} phase={ph} />;
};

export const Episode = (props) => {
  const { fps } = useVideoConfig(), f = useCurrentFrame(), t = (props.from || 0) + f / fps, shots = React.useMemo(() => shotsOf(props), [props]);
  const i = Math.max(0, shots.findLastIndex((q) => t >= q.at - 1e-6)), s = shots[i], k = Math.min(1, (t - s.at) / MIX);
  const lay = (q, o) => <Sequence key={q.at} from={Math.round((q.at - (props.from || 0)) * fps)}><AbsoluteFill style={{ opacity: o }}><Shot s={q} table={props.table} /></AbsoluteFill></Sequence>; // 컷마다 시계가 0부터
  return <>{i > 0 && k < 1 ? lay(shots[i - 1], 1) : null}{lay(s, i > 0 ? k : 1)}</>;
};
const Shot = ({ s, table }) => {
  const t = useCurrentFrame() / useVideoConfig().fps, d = s.end - s.at, [url, z, X, Y] = s.bg, [z0, z1] = s.o.zoom || [1, 1.035], g = z0 + (z1 - z0) * Math.min(1, Math.max(0, (s.at + t - s.z0) / (s.z1 - s.z0)));
  const q = s.o.shake && t < s.o.shake ? 14 * (1 - t / s.o.shake) : 0, sx = q * Math.sin(t * 70), sy = q * Math.cos(t * 53);
  const many = s.cast.filter((c) => KIDS(c.name)).length > 3;
  return (
    <AbsoluteFill style={{ background: "#000", transform: `translate(${sx}px,${sy}px) scale(${g})`, transformOrigin: "50% 20%" }}>
      <Img src={staticFile(url.replace("/youtube/bg/", ""))} style={{ position: "absolute", width: 1920 * z, height: 1080 * z, left: 960 - X * z, top: 540 - Y * z }} />
      <svg width="1920" height="1080" style={{ position: "absolute", overflow: "visible" }}>
        {[...s.cast].sort((a, b) => (a.name === "물건:책상") - (b.name === "물건:책상")).map((c, i) => <One key={i} c={c} i={i} d={d} at={s.at} table={table} o={s.o} many={many} />)}
      </svg>
    </AbsoluteFill>
  );
};
