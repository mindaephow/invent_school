// Episode.jsx 의 컷 계산을 node 에서 그대로 쓴다(render_text.mjs·render_ep.mjs 가 같이 씀)
// 편집점(컷 번호·칸·시각)만 저장: node shots.mjs <편> <대본 json> <시간표 json> <나올 편집점 json>  → python voice/register.py <편> cuts 로 화면에 표시
import fs from "fs"; import path from "path"; import { pathToFileURL, fileURLToPath } from "url"; import { createRequire } from "module";
const esbuild = createRequire(import.meta.url)("esbuild"), tmp = path.resolve("out/shots-tmp.mjs"); fs.mkdirSync("out", { recursive: true });
await esbuild.build({ entryPoints: ["src/Episode.jsx"], bundle: true, format: "esm", platform: "node", outfile: tmp, external: ["react", "react-dom", "remotion"], loader: { ".js": "jsx" }, jsx: "automatic", logLevel: "error" });
export const { shotsOf } = await import(pathToFileURL(tmp)); fs.unlinkSync(tmp);
export const FPS = 30; // index.jsx 의 episode fps 와 같게. 15장으로 줄이면 뚝뚝 끊겨 보인다(선생님 지적 2026-12-26)
export const span = (table, no) => { const F = (t) => Math.round(t * FPS), a = F(no === 0 ? 0 : table.find((x) => x.장면 === no).시작), b = F(table.find((x) => x.장면 === no + 1)?.시작 ?? table.at(-1).끝); return { from: a / FPS, dur: (b - a) / FPS, frames: b - a }; };
export function cutsOf(base) { // 컷마다 { no 장면, k 그 장면의 몇 번째 컷(1부터), ref "장면.칸", a~b 장면 안의 장 번호(b 는 빼고) }
  const cuts = shotsOf(base).map((q, i, all) => { const k = i - all.findIndex((x) => x.no === q.no) + 1; return { no: q.no, k, ref: q.ref, a: k === 1 ? 0 : Math.ceil((q.at - span(base.table, q.no).from) * FPS - 1e-4) }; }); // a = 화면이 이 컷으로 바뀌는 첫 장
  cuts.forEach((c, i) => { c.b = cuts[i + 1]?.no === c.no ? cuts[i + 1].a : span(base.table, c.no).frames; if (c.b <= c.a) throw Error(`${c.no}-${c.k} 길이가 없어요`); }); return cuts;
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [ep, data, tab, out] = process.argv.slice(2), read = (f) => JSON.parse(fs.readFileSync(f, "utf8")), table = read(tab), at = (c, f) => Math.round((span(table, c.no).from + f / FPS) * 1000) / 1000, cuts = cutsOf({ ep: Number(ep), scenes: read(data).scenes, table });
  fs.writeFileSync(out, JSON.stringify(cuts.map((c) => [c.no, c.k, c.ref, at(c, c.a), at(c, c.b)]))); console.log("편집점", cuts.length, "개"); process.exit();
}
