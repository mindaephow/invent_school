import { CAST } from "./cast.js";
import { PARTS } from "./parts.js";
import { TURNS } from "./turns.js";
import { diagonal } from "./diag.js";
export const ALL = { ...CAST, ...PARTS };

// 옆·뒤 모습 설정. [바탕색, 옆 두께(1 = 둥근 몸: 앞모습 그대로 두고 얼굴만 돌림), 뒤에 남길 장식]
const S = "#c3ccd4", V = "#5d5470", I = "#1f2d3d";
const c = (x, y, r, f) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" stroke="${I}" stroke-width="4"/>`;
const corners = (w, top, bot = -16) => [[-w, top], [w, top], [-w, bot], [w, bot]].map(([x, y]) => c(x, y, 7, "#e6ecf1")).join("");
const holes = (xs, ys) => xs.flatMap((x) => ys.map((y) => c(x, y, 9, "#fbf6e6"))).join("");
const hub = (y, r) => c(0, y, r, "#e6ecf1") + c(0, y, r * 0.4, "#97a3ae");
const VIEW = {
  zoomy: [S, 0.62, corners(58, -136, -28)], plato: ["#b4bec8", 0.3, holes([-90, -45, 0, 45, 90], [-90, 90]) + holes([-90, 90], [-45, 0, 45])],
  "gear-small": ["#f6c945", 0.36, c(0, 0, 30, "#fbda6e")], angie: ["#4a94cc", 0.6, corners(64, -170)],
  boardy: ["#3f9a5f", 0.3, corners(72, -196)], peeper: ["#3f4349", 0.45, corners(72, -164, -20)], rulo: ["#3b82c4", 0.3, corners(76, -182)],
  lumi: ["#8b5fa8", 0.3, corners(68, -190)], tilty: ["#2fa6a0", 0.3, corners(80, -134)], remo: ["#6b7179", 0.55, corners(52, -200, -40)],
  echo: ["#e0524a", 0.3, corners(68, -176)], tappy: ["#4aa8e0", 0.45, ""],
  zappy: ["#6bbf4e", 1, ""], drainer: ["#5b5070", 1, ""], torky: ["#f6c530", 0.8, ""], duo: ["#d9463f", 0.45, ""], trio: ["#f08a24", 0.45, ""],
  wiry: ["#d9dde1", 0.7, ""], steady: ["#efd29a", 1, ""], blinky: ["#ffd93d", 1, ""], unplugger: [V, 0.7, ""], static: ["#5d626b", 0.55, corners(72, -166)],
  overheater: ["#8a2f55", 1, ""], slippy: ["#5b2a78", 1, ""], wobbler: ["#6b6a86", 1, ""], dusty: ["#a79bab", 0.85, ""], tangler: ["#6f5f82", 0.9, ""],
  shorty: [S, 1, ""], tally: [S, 1, ""], bolty: [S, 1, ""], nutty: [S, 0.45, c(0, -92, 56, "#97a3ae") + c(0, -92, 40, "#fbf6e6")],
  pressy: [S, 1, ""], "mini-pressy": [S, 1, ""], "tall-pressy": [S, 1, ""], shafty: [S, 1, ""], washy: [S, 0.25, c(0, -112, 54, "#97a3ae") + c(0, -112, 44, "#fbf6e6")],
  twisty: ["#e0524a", 1, ""], wrenchy: [S, 0.35, ""], "uncle-grip": ["#dca845", 1, ""],
  bendo: [S, 0.3, holes([-58, -20, 20, 58], [-214]) + holes([-58, 58], [-172, -130, -88])], lanky: [S, 0.3, holes([-26, 26], [-286, -130, -92, -54, -18])],
  tiny: [S, 0.3, corners(58, -148, -18)], "gear-big": ["#6cbab5", 0.36, hub(-112, 40)], "gear-mid": ["#f5953f", 0.36, hub(-98, 34)],
  "roller-big": ["#3b4047", 0.5, hub(-108, 52)], "roller-mid": ["#3b4047", 0.5, hub(-82, 40)], "roller-small": ["#3b4047", 0.5, hub(-60, 30)],
  zigzag: ["#f08a24", 0.45, hub(-112, 48)], steppy: [S, 0.62, corners(68, -166)], rumble: ["#4a4f57", 0.45, ""],
};
for (const [n, [color, depth, deco]] of Object.entries(VIEW)) Object.assign(ALL[n], { backColor: color, depth, backDeco: deco });

// 이 높이(머리 좌표)보다 위는 옆·뒤에서도 제 모양 그대로 보인다
const KEEP = { zoomy: -158, angie: -190, boardy: -214, tilty: -154, remo: -238, echo: -195, zappy: -238, drainer: -238, torky: -257, wiry: -217,
  unplugger: -183, static: -191, wobbler: -192, shorty: -139, tally: -255, bolty: -181, pressy: -198, "mini-pressy": -108, "tall-pressy": -278,
  "gear-mid": -188, "roller-mid": -162, tiny: -168, rumble: -152, steppy: -185, "gear-small": -60 };
for (const [n, y] of Object.entries(KEEP)) ALL[n].keep = y;

// 캐릭터별로 그린 옆·뒤 모습
for (const [n, v] of Object.entries(TURNS(ALL))) {
  ALL[n].backHead = v.back;
  if (v.side) ALL[n].sideView = v.side;
  else ALL[n].depth = 1; // 둥근 몸: 앞 몸통에 얼굴만 돌린다
}
for (const [n, c] of Object.entries(ALL)) c.diag = diagonal(c, n); // 대각선 모습
