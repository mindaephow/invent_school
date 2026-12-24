// 캐릭터 전원을 투명 PNG 로 저장 → public/youtube/chars2d/<이름>.png, 전원 확인판 → out/cast_all.png
// 실행: node render_chars.mjs
import { bundle } from "@remotion/bundler";
import { selectComposition, renderStill, openBrowser } from "@remotion/renderer";
import path from "node:path";
import fs from "node:fs";

const out = path.resolve("../../../../public/youtube/chars2d");
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.jsx") });
const browser = await openBrowser("chrome");
const save = async (id, inputProps, output, frame = 0) => {
  const composition = await selectComposition({ serveUrl, id, inputProps, puppeteerInstance: browser });
  await renderStill({ serveUrl, composition, inputProps, output, frame, puppeteerInstance: browser, imageFormat: "png" });
};
// 이름 목록은 코드에서 읽는다(webpack 없이 키만)
const names = fs.readFileSync("src/chars/names.txt", "utf8").trim().split(/\s+/);
for (const name of names) await save("char", { name }, path.join(out, `${name}.png`));
await save("cast-show", {}, path.resolve("out/cast_all.png"), 10);
await browser.close({ silent: true });
console.log("저장", names.length);
