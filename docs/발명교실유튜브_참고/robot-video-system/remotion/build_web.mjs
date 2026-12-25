// 유튜브 화면의 만화 편집기가 쓰는 캐릭터 코드와 배경 그림 만들기. 캐릭터·동작(src/chars, Actor, Acts)을 고치면 다시 돌린다
//   node build_web.mjs        → public/youtube/cast.js
//   node build_web.mjs 배경    → public/youtube/bg/*.jpg 도 다시 그린다
import { build } from "esbuild"; import path from "path"; import fs from "fs"; import assert from "assert";
const pub = path.resolve("../../../../public/youtube");
await build({ entryPoints: ["src/web.jsx"], bundle: true, minify: true, format: "iife", globalName: "CAST", outfile: `${pub}/cast.js`, alias: { remotion: path.resolve("src/web-remotion.js") }, define: { "process.env.NODE_ENV": '"production"' }, loader: { ".json": "json" }, jsx: "transform", charset: "utf8" });
// 확인: 모든 캐릭터·동작·물건이 그려지고 숫자가 깨지지 않는다
const CAST = new Function("MessageChannel", fs.readFileSync(`${pub}/cast.js`, "utf8") + ";return CAST")(globalThis.MessageChannel), names = Object.values(CAST.GROUPS).flatMap((g) => Object.keys(g));
const ok = (s, w) => assert(s.length > 200 && !/NaN|undefined/.test(s), `그림이 깨짐: ${w}`);
for (const n of names) for (const view of Object.keys(CAST.VIEWS)) for (const sit of Object.keys(CAST.SITS)) ok(CAST.svg(n, { view, sit }), `${n} ${view} ${sit}`);
for (const act of CAST.POSES) for (const mood of Object.keys(CAST.MOODS)) ok(CAST.svg("zoomy", { act, mood, view: "front-left" }), `${act} ${mood}`);
for (const t of [...CAST.THINGS, ...CAST.TOOLS]) ok(CAST.svg("물건:" + t), t);
console.log("cast.js", Math.round(fs.statSync(`${pub}/cast.js`).size / 1024) + "KB", "캐릭터", names.length, "동작", CAST.POSES.length, "물건", CAST.THINGS.length);
if (process.argv.includes("배경")) {
  const { bundle } = await import("@remotion/bundler"), { selectComposition, renderStill } = await import("@remotion/renderer");
  const serveUrl = await bundle({ entryPoint: path.resolve("src/index.jsx") }); fs.mkdirSync(`${pub}/bg`, { recursive: true });
  for (const [file, set] of [["class", ""], ["lab", "lab"], ["battle", "battle"], ["safety", "safety"], ...["class-back", "class-left", "class-right", "lab-left", "lab-right"].map((n) => [n, n]), ["door", "door"], ["hall", "hall"], ["garden", "garden"], ["black", "black"]]) {
    const inputProps = { c: { set, cast: [] } }, composition = await selectComposition({ serveUrl, id: "bg", inputProps });
    await renderStill({ serveUrl, composition, inputProps, output: `${pub}/bg/${file}.jpg`, imageFormat: "jpeg", jpegQuality: 88 }); console.log("배경", file);
  }
}
