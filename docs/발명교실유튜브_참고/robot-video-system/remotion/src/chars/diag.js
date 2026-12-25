// 대각선(앞옆) 모습: 앞모습 그림을 오른쪽으로 비스듬히 돌린다. 왼쪽은 Actor 가 뒤집는다
//   납작한 몸 = 앞면을 좁히고 옆 두께를 붙인다(Actor 의 thick) · 둥근 몸 = 얼굴만 옮긴다 · 사람과 곰 = 얼굴·옷 장식을 모두 옮긴다
const num = (s) => Number(s);
// 가운데는 s 만큼 오른쪽으로, 가장자리(|x| ≥ r)는 그대로
export const bend = (r, s) => (x) => Math.abs(x) >= r ? x : x + s * (1 - (x / r) ** 2);

const SIZE = { M: 2, L: 2, T: 2, H: 1, V: 1, Q: 4, S: 4, C: 6, A: 7, Z: 0 };
export const bendPath = (d, f) => {
  const t = d.match(/[a-zA-Z]|-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?/g) ?? [];
  let i = 0, cmd = "", x = 0, y = 0, sx = 0, sy = 0, out = "";
  const r1 = (v) => Math.round(v * 10) / 10;
  while (i < t.length) {
    if (/[a-zA-Z]/.test(t[i])) cmd = t[i++];
    const C = cmd.toUpperCase(), rel = cmd !== C, n = SIZE[C];
    if (n === undefined) throw new Error(`모르는 길 명령 ${cmd}`);
    if (C === "Z") { out += "Z"; x = sx; y = sy; continue; }
    const v = t.slice(i, i + n).map(num); i += n;
    if (C === "H") { x = rel ? x + v[0] : v[0]; out += `L${r1(f(x))},${r1(y)}`; continue; }
    if (C === "V") { y = rel ? y + v[0] : v[0]; out += `L${r1(f(x))},${r1(y)}`; continue; }
    const from = C === "A" ? 5 : 0, pts = [];
    for (let k = from; k < n; k += 2) pts.push(rel ? [x + v[k], y + v[k + 1]] : [v[k], v[k + 1]]);
    [x, y] = pts.at(-1);
    out += C + (from ? v.slice(0, 5).join(" ") + " " : "") + pts.map(([a, b]) => `${r1(f(a))},${r1(b)}`).join(" ");
    if (C === "M") { sx = x; sy = y; cmd = rel ? "l" : "L"; }
  }
  return out;
};

// 그림 조각을 하나씩 옮긴다. 자리 옮김(transform)이 붙은 묶음·조각은 모양 그대로 통째로 옮긴다
export const bendSvg = (html, f) => {
  let out = "", i = 0;
  const attr = (tag, name, fn) => tag.replace(new RegExp(`(\\s${name}=")([^"]*)(")`), (_, a, v, b) => a + fn(v) + b);
  const moved = (tag) => {
    const tr = tag.match(/\stransform="([^"]*)"/)?.[1]; if (!tr) return null;
    const p = tr.match(/^translate\(\s*(-?[\d.]+)/) ?? tr.match(/^rotate\(\s*-?[\d.]+[ ,]+(-?[\d.]+)/);
    const x = p ? num(p[1]) : 0; return f(x) - x;
  };
  while (i < html.length) {
    if (html[i] !== "<") { out += html[i++]; continue; }
    const end = html.indexOf(">", i) + 1, tag = html.slice(i, end), dx = tag.startsWith("</") ? null : moved(tag);
    if (dx !== null) {
      let stop = end;
      if (tag.startsWith("<g")) for (let depth = 1; depth;) {
        const m = /<g[\s>]|<\/g>/g; m.lastIndex = stop; const h = m.exec(html); depth += h[0] === "</g>" ? -1 : 1; stop = h.index + h[0].length;
      }
      out += `<g transform="translate(${dx.toFixed(1)},0)">${html.slice(i, stop)}</g>`; i = stop; continue;
    }
    if (tag.startsWith("<path")) out += attr(tag, "d", (d) => bendPath(d, f));
    else if (/^<(circle|ellipse)/.test(tag)) {
      const cx = num(tag.match(/\scx="([^"]*)"/)?.[1] ?? 0), rx = tag.match(/\srx="([^"]*)"/)?.[1], rad = num(rx ?? tag.match(/\sr="([^"]*)"/)?.[1] ?? 0),
        at = rad > 50 ? (f(cx + rad) + f(cx - rad)) / 2 : f(cx); // 몸만큼 넓은 뚜껑은 몸 밖으로 밀리지 않게
      let one = /\scx="/.test(tag) ? attr(tag, "cx", () => at.toFixed(1)) : tag.replace(/^<\w+/, (h) => `${h} cx="${at.toFixed(1)}"`);
      if (rx) one = attr(one, "rx", () => ((f(cx + num(rx)) - f(cx - num(rx))) / 2).toFixed(1));
      out += one;
    } else if (tag.startsWith("<rect")) {
      const x = num(tag.match(/\sx="([^"]*)"/)?.[1] ?? 0), w = num(tag.match(/\swidth="([^"]*)"/)[1]);
      out += attr(attr(tag, "x", () => f(x).toFixed(1)), "width", () => (f(x + w) - f(x)).toFixed(1));
    } else out += tag;
    i = end;
  }
  return out;
};

const CHEEK = /<ellipse[^>]*rx="(?:13|14|15)" ry="(?:8|9)"[^>]*\/>/g;
const R = (x, y, w, h, r) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" stroke="#000" stroke-width="5"/>`;
const C = (y, r) => `<circle cx="0" cy="${y}" r="${r}" stroke="#000" stroke-width="5"/>`;
const ring = (y, rx, ry, w) => `<ellipse cx="0" cy="${y}" rx="${rx}" ry="${ry}" fill="none" stroke="#000" stroke-width="${w}"/>`;
const cogs = (y, r, n) => [...Array(n).keys()].map((i) => `<rect x="-17" y="${y - r - 22}" width="34" height="34" rx="9" stroke="#000" stroke-width="5" transform="rotate(${(i * 360) / n + 180 / n},0,${y})"/>`).join("") + C(y, r);
// 두께를 붙일 몸통만 적는다(전선·축·모자·리본은 두꺼워지면 안 된다). [모양, 옆면 색]. 없으면 앞모습 전체
const SOLID = {
  zoomy: [[R(-92, -172, 184, 180, 16)]], angie: [[R(-84, -188, 168, 190, 18)]], boardy: [[R(-90, -214, 180, 214, 14)]], peeper: [[R(-92, -184, 184, 186, 16)]],
  rulo: [[R(-94, -200, 188, 200, 16)]], lumi: [[C(-214, 46), "#b9c4cc"], [R(-84, -210, 168, 210, 16)]], tilty: [[R(-98, -152, 196, 152, 16)]], remo: [[R(-86, -238, 172, 240, 42)]],
  echo: [[R(-86, -194, 172, 196, 18)]], static: [[R(-96, -190, 192, 192, 20)]], steppy: [[R(-86, -184, 172, 186, 22)]], tiny: [[R(-78, -168, 156, 170, 16)]], rumble: [[R(-160, -150, 320, 130, 64)]],
  wiry: [[R(-74, -216, 148, 106, 26)]], duo: [[ring(-92, 68, 96, 40), "#d9463f"], [R(-56, -232, 112, 90, 20), "#dfe4e9"]], trio: [[ring(-66, 52, 68, 42), "#f08a24"], [R(-72, -238, 144, 106, 22), "#3f4349"]],
  "gear-small": [[cogs(0, 84, 10)]], "gear-mid": [[cogs(-98, 90, 11)]], "roller-mid": [[C(-82, 82)]],
};
// 둥근 몸에서 얼굴이 놓인 곳의 반지름(눈이 몸 밖으로 나가지 않게). 없으면 어깨 너비
const FACE_R = { shorty: 56, tally: 44, bolty: 44, wobbler: 48, pressy: 52, "mini-pressy": 62, "tall-pressy": 46, shafty: 40, twisty: 56, "uncle-grip": 70, steady: 62, blinky: 78, torky: 88, dusty: 78, unplugger: 78 };
const ROUND = ["torky", "dusty", "unplugger"]; // 옆모습이 따로 있지만 둥근 몸
export const diagonal = (c, n) => {
  if (!c.human && !ROUND.includes(n) && (c.depth ?? 0.86) < 1) return { thick: Math.round(Math.min(n === "rumble" ? 40 : 54, Math.max(24, c.depth * c.dims.shoulderX * 0.95))), solid: SOLID[n] ?? [[c.head]], ...(n === "wiry" && { near: -34, legs: 16 }) }; // 전선 친구는 몸 아래가 좁다
  const r = c.human ? 118 * (c.dims.shoulderX > 80 ? 1 : 0.8) : FACE_R[n] ?? c.dims.shoulderX, s = Math.min(24, r * 0.22), lean = n === "wobbler" ? -18 : 0, f0 = bend(r, s), f = (x) => f0(x) + lean, // 기울어진 볼트는 얼굴도 그만큼
     on = (h) => bendSvg(h ?? "", f);
  const on2 = (h) => bendSvg(h ?? "", bend(c.dims.shoulderX, c.dims.shoulderX * 0.16)); // 옷
  const cheeks = c.human ? "" : (c.head.match(CHEEK) ?? []).join("");
  return {
    thick: 0,
    head: c.human ? on(c.head) : c.head.replace(CHEEK, "") + on(cheeks),
    torso: c.human ? on2(c.torso) : c.torso,
    backHead: c.backHead && on(c.backHead), backTorso: c.backTorso && on2(c.backTorso), // 뒤 대각선
    eyesOpen: on(c.eyesOpen), eyesHappy: on(c.eyesHappy),
    mouths: Object.fromEntries(Object.entries(c.mouths).map(([k, v]) => [k, on(v)])),
    brow: c.brow && { ...c.brow, svg: on(c.brow.svg), at: s * 0.85 + lean },
  };
};
