// 1편 만화 스토리보드: node render_board01.mjs [장면 번호들]  → episodes/ep01/스토리보드/장면0~10.jpg (0 = 맨 앞, 글자 없는 그림) + 말풍선.json (자리만). 대본과 어긋나면 멈춘다
import { bundle } from "@remotion/bundler"; import { selectComposition, renderStill } from "@remotion/renderer"; import fs from "fs"; import path from "path"; import assert from "assert";
const read = (f) => fs.readFileSync(f, "utf8"), ep = "../episodes/ep01", out = `${ep}/스토리보드`; fs.mkdirSync(out, { recursive: true });
const { SCENES } = await import("data:text/javascript;base64," + Buffer.from(read("src/ep01-cuts.js")).toString("base64"));
const lines = read(`${ep}/대본-방과후.md`).split(/\r?\n## /).slice(1).map((s) => s.split(/\r?\n/).filter((l) => l.startsWith("- ")).map((l) => l.slice(2)));
const acts = read("src/Acts.jsx") + read("src/Moves.jsx");
assert.equal(SCENES.length, lines.length, "장면 수가 대본과 다름");
SCENES.forEach((sc, i) => {
  for (const c of sc) for (const [who, , a] of c.cast ?? []) for (const x of a) if (!/^([~^<>!]|run>?$)/.test(x)) assert(new RegExp(`^\\s*${x}: `, "m").test(acts), `장면 ${i} ${who}: 없는 동작 ${x}`);
});
// 글자 하나 = [칸, 이름, x, 위 y, 꼬리 x, 종류, 폭, 옮김, 글자 크기, 색]. 순서는 대본의 "- 이름: 글" 순서. x 는 가운데(설명만 왼쪽), 칸 크기 980x551
const Z = 980 / 1920, texts = SCENES.map((sc) => sc.flatMap((c, k) => [
  ...(c.note ? [[k, "팻말", Math.round(c.noteX * Z), 306, 0, "sign"]] : []),
  ...(c.big ? [[k, c.set === "black" ? "자막" : "소리", Math.round(c.big[0] * Z), Math.round((c.big[1] - c.big[2] * 0.64) * Z), 0, c.set === "black" ? "title" : "sfx", 0, 0, Math.round(c.big[2] * Z), c.big[3]]] : []),
  ...(c.cap ? [[k, "설명", 0, 0, 0, "cap"]] : []),
  ...(c.say ?? []).map(([, ...pos]) => [k, null, ...pos]),
  ...(c.cap2 ? [[k, "설명", 0, 497, 0, "cap"]] : []),
]));
texts.forEach((t, i) => {
  const who = lines[i].map((l) => l.split(": ")[0]); assert.equal(t.length, who.length, `장면 ${i}: 대본 줄과 그림 글자 수가 안 맞음`);
  t.forEach((b, n) => { assert(b[1] ? b[1] === who[n] : !["설명", "소리", "자막", "팻말"].includes(who[n]), `장면 ${i}: ${n + 1}번째 줄이 안 맞음`); b[1] = who[n]; });
});
fs.writeFileSync(`${out}/말풍선.json`, JSON.stringify(texts.map((b, i) => ({ n: SCENES[i].length, b }))));
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.jsx") }), args = process.argv.slice(2), dia = args.includes("대각선"), nos = args.filter((a) => a !== "대각선").map(Number); // "대각선" = 서로 마주 보는 견본(out 폴더, 등록하는 그림은 그대로)
for (const no of nos.length ? nos : SCENES.keys()) {
  const inputProps = { no, dia }, composition = await selectComposition({ serveUrl, id: "board01", inputProps });
  await renderStill({ serveUrl, composition, inputProps, frame: 40, output: path.resolve(dia ? "out" : out, `${dia ? "대각선" : "장면"}${no}.jpg`), imageFormat: "jpeg", jpegQuality: 90 });
  console.log("장면", no);
}
