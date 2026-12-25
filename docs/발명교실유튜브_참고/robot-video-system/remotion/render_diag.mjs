// 대각선 모습 확인판: node render_diag.mjs [back] [sit] [이름 …] → out/diag<번호>.jpg (back = 뒤 대각선, sit = 의자에 앉은 모습)
import { bundle } from "@remotion/bundler"; import { selectComposition, renderStill, openBrowser } from "@remotion/renderer"; import path from "path"; import fs from "fs"; import assert from "assert";
import { bend, bendPath } from "./src/chars/diag.js";
assert.equal(bendPath("M-10,0 h20 v5 Z", (x) => x + 1), "M-9,0L11,0L11,5Z"); assert.equal(bend(100, 20)(0), 20); assert.equal(bend(100, 20)(100), 100);
const args = process.argv.slice(2), sit = args.includes("sit"), side = args.includes("back") ? "back" : "front", names = args.filter((a) => a !== "sit" && a !== "back"), total = fs.readFileSync("src/chars/names.txt", "utf8").trim().split(/\s+/).length;
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.jsx") }), browser = await openBrowser("chrome");
for (let from = 0; from < (names.length || total); from += 12) {
  const inputProps = { from, sit, side, names: names.length ? names.slice(from, from + 12) : null }, composition = await selectComposition({ serveUrl, id: "cast-diag", inputProps, puppeteerInstance: browser });
  await renderStill({ serveUrl, composition, inputProps, frame: 30, output: path.resolve(`out/diag${side === "back" ? "_back" : ""}${sit ? "_sit" : ""}${from / 12}.jpg`), imageFormat: "jpeg", jpegQuality: 88, puppeteerInstance: browser });
}
await browser.close({ silent: true }); console.log("저장");
