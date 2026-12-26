// 화면 대본의 말풍선·소리 글자·설명·팻말·큰 자막을 투명 그림으로 뽑는다. 모양은 유튜브 화면(content.html)의 것을 그대로 읽어 쓴다
//   node render_text.mjs <편> <대본 json> <시간표 json> <나올 폴더>  → 글자.json(언제·어디·무엇 + 컷 목록) · sheet-NN.png(글자 하나가 1920x1080 한 칸, 5칸씩 세로로)
import fs from "fs"; import path from "path"; import { bundle } from "@remotion/bundler"; import { selectComposition, renderStill, openBrowser } from "@remotion/renderer"; import { shotsOf } from "./shots.mjs";
const [ep, data, tab, out] = process.argv.slice(2), read = (f) => JSON.parse(fs.readFileSync(f, "utf8")), doc = read(data), table = read(tab), dir = path.resolve(out); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
const shots = shotsOf({ ep: Number(ep), scenes: doc.scenes, table });
// 화면에서 쓰는 코드·모양을 그대로 가져온다(따로 베껴 두면 어긋난다)
const page = fs.readFileSync(path.resolve("../../../../app/youtube.html/content.html"), "utf8"), css = page.match(/<style>([\s\S]*?)<\/style>/)[1].split("\n").filter((l) => /^\s*\.(bub|comic)/.test(l)).join("\n");
const pick = (a, b) => { const i = page.indexOf(a), j = page.indexOf(b, i); if (i < 0 || j < 0) throw Error("화면 코드에서 못 찾음: " + a); return page.slice(i, j) + "\n"; };
const { bubble, saysOf } = new Function("const esc = (s) => String(s ?? '').replace(/[&<>\"']/g, (c) => '&#' + c.charCodeAt(0) + ';');" + pick("const SAY = ", "\n") + pick("const FONTS = ", "\n") + pick("const BURST = ", "\n") + pick("const CLOUD = ", "\n") + pick("const TAILS = ", "// 캐릭터·물건(장면의 a)") + ";const saysOf = (s) => s.split('\\n').map((l) => l.match(SAY)).filter(Boolean); return { bubble, saysOf };")();
const secs = (doc.script || doc.src).split(/\n(?=## )/).slice(1).map(saysOf); // secs[i] = scenes[i] 의 "- 이름: 글" 줄
const strip = (t) => t.replace(/<[^>]+>|\s*\([^)]*\)/g, "").trim(), same = (t) => strip(t).replace(/[^가-힣0-9a-zA-Z]/g, "");
const ID = { 푸우쌤: "pooh", 하린쌤: "harin", 찌릿이: "zappy", 씽씽이: "zoomy", 줄줄이: "wiry", 보드리: "boardy", 데굴이: "roller-small", "방과후 담당": "afterschool" };
const all = shots.map((q, i) => { const ref = q.ref.split(".").map(Number), s = ref[0] + 1; return { ...q, i, home: ref[0] === q.no, s, p: ref[1], b: doc.scenes[s].b.map((x, n) => ({ x, say: secs[s]?.[n] })).filter((e) => e.x[0] === ref[1] && e.say) }; });
const items = [], add = (a, b, x, say, tail = true) => b > a + 0.1 && items.push({ a, b, kind: x[5] || "", text: say[2], who: say[1], html: bubble([0, ...x.slice(1)], say, "").replace(tail ? "\0" : /<i style=[^>]*><\/i>(?=<\/span>)/, "") });
const LET = ["cap", "sfx", "sign", "title"], end = table.at(-1).끝;
// 머리 위 빈 곳: 인물이 차지하는 칸(발바닥 가운데 x, y, 배율)과 덜 겹치는 자리를 고른다
const auto = (q, who, text) => {
  const me = q.cast.find((c) => c.name === ID[who]), x0 = me ? me.x : 490, w = 440, h = 60 + 41 * Math.ceil(text.length / 14); let best;
  for (const y of [20, 60, 100]) for (const x of [x0, x0 - 130, x0 + 130, x0 - 260, x0 + 260, x0 - 330, x0 + 330].map((v) => Math.max(230, Math.min(750, v)))) {
    let cost = Math.abs(x - x0) * 6 + y * 4; for (const c of q.cast) if (!c.name.startsWith("물건:")) { const W = 330 * c.s, H = 560 * c.s, ox = Math.min(x + w / 2, c.x + W / 2) - Math.max(x - w / 2, c.x - W / 2), oy = Math.min(y + h, c.y) - Math.max(y, c.y - H); if (ox > 0 && oy > 0) cost += ox * oy * (c === me ? 2 : 1); }
    if (!best || cost < best[0]) best = [cost, x, y];
  }
  return [[0, who, best[1], best[2], x0], !!me];
};
const split = (t) => { const parts = [""]; for (const q of t.match(/[^.!?…~]+[.!?…~]*\s*|[.…]+/g) || [t]) if (parts.at(-1).length + q.length <= 40 || !parts.at(-1).trim()) parts[parts.length - 1] += q; else parts.push(q); return parts; };
// 만화는 한 칸에 말풍선을 여러 개 쌓지만 영상은 하나씩 뜬다: 위로 올리고, 화면 가운데 크게 선 푸우쌤은 얼굴 옆으로 비키고, 긴 말은 넓게 편다
const fit = (x, q, who, t) => {
  if (x[5]) return x; const me = q.cast.find((c) => c.name === ID[who]), y = [...x]; y[3] = Math.min(y[3], 60);
  if (me?.name === "pooh" && me.s > 0.7 && me.x > 380 && me.x < 620) { y[2] = 795; y[4] = 640; y[6] = 350; } else if (t.length > 34 && !y[6]) { y[6] = 620; y[2] = Math.max(320, Math.min(660, y[2])); }
  return y;
};
table.forEach((r, i) => {
  if (!r.장면) return; const nxt = table[i + 1]?.시작 ?? end, q = all.findLast((s) => s.at <= r.시작 + 0.05), here = all.filter((s) => s.no === r.장면), entries = q.b.filter((e) => !LET.includes(e.x[5]));
  if (r.누가 === "동작") { const m = r.글.match(/답장 「(.+?)」/), e = m && here.flatMap((s) => s.b).find((y) => same(y.say[2]) === same(m[1])); if (m) add(r.시작 + 0.7, Math.min(r.끝, all.find((s) => s.at > r.시작 + 2 && s.bg[0] !== q.bg[0])?.at ?? 1e9), e ? e.x : [0, "엄마 문자", 690, 130, 400, "phone"], e ? e.say : [0, "엄마 문자", m[1]]); return; }
  const text = strip(r.글); if (!text) return;
  const cut = all.find((s) => s.at > r.끝 + 0.02 && s.at < r.끝 + 0.35), to = Math.min(r.끝 + 0.35, nxt, cut ? cut.at : 1e9);
  const e = entries.find((y) => y.say[1] === r.누가 && same(y.say[2]) === same(text)) || (q.home && entries.find((y) => y.say[1] === r.누가)), [x, seen] = e ? [same(e.say[2]) === same(text) ? e.x : [0, r.누가, ...e.x.slice(2, 5)], true] : auto(q, r.누가, text), parts = split(text), room = Math.min(to, r.끝 + 0.35) - r.시작; let n = 0;
  for (const t of parts) { add(r.시작 + room * n / text.length, r.시작 + room * (n + t.length) / text.length, fit(x, q, r.누가, t), [0, r.누가, t.trim()], seen); n += t.length; }
});
const done = new Set();
for (const q of all) if (q.no && q.home) for (const e of q.b) if (LET.includes(e.x[5]) && !done.has(e.x)) {
  done.add(e.x); const word = same(e.say[2]).slice(0, 2), row = e.x[5] === "sfx" && table.find((r) => r.누가 === "동작" && r.시작 >= q.at - 0.3 && r.시작 < q.end && r.글.includes(word)), next = all[q.i + 1];
  const last = next && next.ref === q.ref ? next.end : q.end, a = Math.max(q.at, row ? row.시작 : 0) + 0.1; add(a, e.x[5] === "sfx" ? Math.min(last, a + 2) : last, e.x, e.say);
}
items.sort((a, b) => a.a - b.a); const N = 5, chromiumOptions = { gl: "angle" };
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.jsx"), publicDir: path.resolve("../../../../public/youtube/bg") }), puppeteerInstance = await openBrowser("chrome", { chromiumOptions });
for (let k = 0; k * N < items.length; k++) {
  const html = `<style>.lt *{box-sizing:border-box}.lt{font-family:'Malgun Gothic',sans-serif}${css}.lt .comic{width:1920px;height:1080px;overflow:hidden;margin:0}</style><div class="lt">` + items.slice(k * N, k * N + N).map((e) => `<span class="comic">${e.html}</span>`).join("") + "</div>";
  const inputProps = { html }, composition = await selectComposition({ serveUrl, id: "letters", inputProps, puppeteerInstance, chromiumOptions });
  await renderStill({ serveUrl, composition, inputProps, puppeteerInstance, chromiumOptions, imageFormat: "png", output: path.join(dir, `sheet-${String(k).padStart(2, "0")}.png`) });
}
await puppeteerInstance.close({ silent: true });
fs.writeFileSync(path.join(dir, "글자.json"), JSON.stringify({ items: items.map(({ html, ...e }) => e), shots: all.map(({ at, end, bg, z0, z1, o }) => ({ at, end, bg, z0, z1, zoom: o.zoom || [1, 1.035], shake: o.shake || 0 })) }));
console.log("글자", items.length, "개 · 컷", all.length, "개");
process.exit();
