// 팔꿈치·무릎이 있는 팔다리. 캐릭터가 원래 그려 둔 팔·다리 그림(문자열)을 읽어 두 마디로 다시 그린다
// 마디 0 = 어깨/골반 → 팔꿈치/무릎, 마디 1 = → 손목/발목. 그 끝에 원래 손·신발 그림을 붙인다
const add = (a, b) => [a[0] + b[0], a[1] + b[1]], sub = (a, b) => [a[0] - b[0], a[1] - b[1]], mul = (a, k) => [a[0] * k, a[1] * k];
const len = (a) => Math.hypot(a[0], a[1]), ang = (a) => (Math.atan2(a[1], a[0]) * 180) / Math.PI;
export const rot = ([x, y], deg) => { const r = (deg * Math.PI) / 180, c = Math.cos(r), s = Math.sin(r); return [x * c - y * s, x * s + y * c]; };
const mix = (a, b, k) => add(mul(a, 1 - k), mul(b, k));
const nums = (s) => s.match(/-?\d+(\.\d+)?(e-?\d+)?/g).map(Number);
const attr = (tag, n) => tag.match(new RegExp(` ${n}="([^"]+)"`))?.[1];

const cache = new Map();
// 그림에서 뽑는 값: start·mid·end(쉬는 자세의 어깨·팔꿈치·손목), 선 색과 굵기, 윗마디에 붙는 그림(소매·알통), 끝에 붙는 그림(손·신발)
export const parse = (html, legLen) => {
  const key = html + legLen;
  if (cache.has(key)) return cache.get(key);
  const tags = html.match(/<path[^>]*\/>/g);
  let r;
  if (attr(tags[0], "fill") === "none") { // 선으로 그린 팔·다리
    const [sx, sy, cx, cy, ex, ey] = nums(attr(tags[0], "d"));
    let rest = html.slice(tags[0].length + tags[1].length), upper = "";
    for (let m; (m = rest.match(/^<path[^>]*\/>/)) && nums(attr(m[0], "d"))[1] <= 5;) { upper += m[0]; rest = rest.slice(m[0].length); }
    r = { start: [sx, sy], mid: [sx / 4 + cx / 2 + ex / 4, sy / 4 + cy / 2 + ey / 4], end: [ex, ey], ink: attr(tags[0], "stroke"), w1: +attr(tags[0], "stroke-width"), color: attr(tags[1], "stroke"), w2: +attr(tags[1], "stroke-width"), upper, rest };
  } else { // 바지로 그린 사람 다리: 굽힐 때만 같은 색 굵은 선으로 바꾸고 신발은 그대로 쓴다
    const w = Math.abs(nums(attr(tags[0], "d"))[0]) * 1.75, end = [0, legLen - 34];
    r = { start: [0, 0], mid: [0, end[1] / 2], end, ink: attr(tags[0], "stroke"), w1: w + 9, color: attr(tags[0], "fill"), w2: w, upper: "", rest: html.slice(html.lastIndexOf('<g transform="translate(0,')) };
  }
  cache.set(key, r);
  return r;
};

// 관절 두 마디 풀이. to = 끝이 갈 곳, tip = 손목에서 손 가운데까지, side(점) = 팔꿈치·무릎이 갈 쪽 점수(큰 쪽을 고른다)
export const reach = (p, to, side, tip = 0, maxK = 1.6) => {
  const v = sub(to, p.start), a0 = len(sub(p.mid, p.start)), b0 = len(sub(p.end, p.mid));
  const k = Math.min(maxK, Math.max(1, (len(v) * 1.01 - tip) / (a0 + b0))), a = a0 * k, b = b0 * k + tip;
  const dist = Math.max(Math.abs(a - b) + 1, Math.min(a + b - 0.5, len(v)));
  const c = (Math.acos(Math.max(-1, Math.min(1, (a * a + dist * dist - b * b) / (2 * a * dist)))) * 180) / Math.PI;
  const base = ang(v), e = [c, -c].map((d) => add(p.start, rot([a, 0], base + d))).sort((x, y) => side(y) - side(x))[0];
  const fore = sub(add(p.start, rot([dist, 0], base)), e);
  return [e, add(e, mul(fore, (b0 * k) / len(fore)))];
};
// 쉬는 자세를 통째로 turn 만큼 돌리고 아랫마디를 flex 만큼 더 굽힌 관절 자리
export const chain = (p, turn, flex = 0) => { const e = rot(p.mid, turn); return [e, add(e, rot(sub(p.end, p.mid), turn + flex))]; };

// 관절 자리대로 그린 그림. flat = 끝 그림(신발)을 바닥과 나란히 두는 정도 0~1
export const draw = (p, [e, w], flat = 0) => {
  const s0 = p.start, up = ang(sub(e, s0)) - ang(sub(p.mid, s0)), low = ang(sub(w, e)) - ang(sub(p.end, p.mid));
  const near = (d) => ((d + 540) % 360) - 180, bend = Math.abs(near(low - up)), sharp = Math.min(1, bend / 60);
  const c = sub(mul(e, 2), mul(add(s0, w), 0.5)); // 쉬는 자세의 곡선(원래 그림과 같다)
  const pts = Array.from({ length: 17 }, (_, i) => {
    const t = i / 16, q = add(add(mul(s0, (1 - t) ** 2), mul(c, 2 * t * (1 - t))), mul(w, t * t));
    const s = Math.abs(t - 0.5) < 0.19 ? null : t < 0.5 ? mix(s0, e, t * 2) : mix(e, w, t * 2 - 1);
    const u = (t - 0.31) / 0.38, a = mix(s0, e, 0.62), b = mix(e, w, 0.38); // 관절 끝은 둥글게
    return mix(q, s ?? add(add(mul(a, (1 - u) ** 2), mul(e, 2 * u * (1 - u))), mul(b, u * u)), sharp);
  });
  const d = "M" + pts.map((v) => v.map((n) => n.toFixed(1)).join(",")).join(" L");
  const line = (col, wd) => `<path d="${d}" fill="none" stroke="${col}" stroke-width="${wd}" stroke-linecap="round" stroke-linejoin="round"/>`;
  return line(p.ink, p.w1) + line(p.color, p.w2) + (p.upper ? `<g transform="rotate(${near(up)},${s0})">${p.upper}</g>` : "")
    + `<g transform="translate(${w}) rotate(${near(low) * (1 - flat)}) translate(${mul(p.end, -1)})">${p.rest}</g>`;
};
