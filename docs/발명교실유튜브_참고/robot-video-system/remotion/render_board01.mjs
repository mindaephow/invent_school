// 1편 만화 스토리보드: node render_board01.mjs [장면 번호들]  → episodes/ep01/스토리보드/장면0~10.jpg (0 = 맨 앞, 대사 없는 그림) + 말풍선.json (자리만). 대본과 어긋나면 멈춘다
import { bundle } from "@remotion/bundler"; import { selectComposition, renderStill } from "@remotion/renderer"; import fs from "fs"; import path from "path"; import assert from "assert";
const read = (f) => fs.readFileSync(f, "utf8"), ep = "../episodes/ep01", out = `${ep}/스토리보드`; fs.mkdirSync(out, { recursive: true });
const { SCENES } = await import("data:text/javascript;base64," + Buffer.from(read("src/ep01-cuts.js")).toString("base64"));
const lines = read(`${ep}/대본-방과후.md`).split(/\r?\n## /).slice(1).map((s) => s.split(/\r?\n/).filter((l) => l.startsWith("- ")).map((l) => l.slice(2)));
const acts = read("src/Acts.jsx") + read("src/Moves.jsx");
assert.equal(SCENES.length, lines.length, "장면 수가 대본과 다름");
SCENES.forEach((sc, i) => {
  assert.deepEqual(sc.flatMap((c) => (c.say ?? []).map((b) => b[0])), lines[i].map((_, k) => k + 1), `장면 ${i}: 대사와 말풍선이 안 맞음`);
  for (const c of sc) for (const [who, , a] of c.cast ?? []) for (const x of a) if (!/^([~^<>!]|run>?$)/.test(x)) assert(new RegExp(`^\\s*${x}: `, "m").test(acts), `장면 ${i} ${who}: 없는 동작 ${x}`);
});
// 말풍선 하나 = [칸, 말하는 이, 가운데 x, 위 y, 꼬리 x, 종류, 폭]. 순서는 대본의 대사 순서
fs.writeFileSync(`${out}/말풍선.json`, JSON.stringify(SCENES.map((sc, i) => sc.flatMap((c, k) => (c.say ?? []).map(([n, ...pos]) => [k, lines[i][n - 1].split(": ")[0], ...pos])))));
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.jsx") }), nos = process.argv.slice(2).map(Number);
for (const no of nos.length ? nos : SCENES.keys()) {
  const inputProps = { no }, composition = await selectComposition({ serveUrl, id: "board01", inputProps });
  await renderStill({ serveUrl, composition, inputProps, frame: 40, output: path.resolve(out, `장면${no}.jpg`), imageFormat: "jpeg", jpegQuality: 90 });
  console.log("장면", no);
}
