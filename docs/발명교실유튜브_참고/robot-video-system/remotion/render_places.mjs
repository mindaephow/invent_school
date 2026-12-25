// 장소 배경 34장 → public/youtube/bg/place/NN.jpg, 이름 목록 = place/list.json
import { bundle } from "@remotion/bundler"; import { selectComposition, renderStill } from "@remotion/renderer"; import path from "path"; import fs from "fs";
const src = fs.readFileSync("src/Places.jsx", "utf8"), names = [...src.matchAll(/^  "([^"]+)": \[/gm)].map((m) => m[1]);
const out = path.resolve("../../../../public/youtube/bg/place"); fs.mkdirSync(out, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.jsx") }), list = [], bad = [];
for (let i = 0; i < names.length; i++) {
  const file = String(i + 1).padStart(2, "0") + ".jpg", inputProps = { c: { set: "p:" + names[i], cast: [] } };
  try { const composition = await selectComposition({ serveUrl, id: "bg", inputProps });
    await renderStill({ serveUrl, composition, inputProps, output: path.join(out, file), imageFormat: "jpeg", jpegQuality: 85 }); list.push([names[i], file]); }
  catch (e) { bad.push(names[i] + ": " + e.message.slice(0, 120)); }
}
fs.writeFileSync(path.join(out, "list.json"), JSON.stringify(list));
console.log("그림", list.length, "/", names.length, bad.join(" | ")); process.exit();
