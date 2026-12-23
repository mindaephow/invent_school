// 캐릭터 시트 저장 → public/youtube/chars2d/sheets/<이름>.png
// 실행: node render_sheets.mjs [이름 …]   (이름이 없으면 전원. 먼저 render_chars.mjs 를 돌려 둔다)
import { bundle } from "@remotion/bundler";
import { selectComposition, renderStill, openBrowser } from "@remotion/renderer";
import { execFileSync } from "node:child_process";
import path from "node:path";
import fs from "node:fs";

const dir = path.resolve("../../../../public/youtube/chars2d");
const all = fs.readFileSync("src/chars/names.txt", "utf8").trim().split(/\s+/);
const names = process.argv.length > 2 ? process.argv.slice(2) : all;
// 앞모습 PNG(1.65배, 발 = y 940)에서 크기를 잰다
const sizes = JSON.parse(execFileSync("python", ["-c", `
import json,sys
from PIL import Image
r={}
for n in sys.argv[2:]:
    b=Image.open(sys.argv[1]+'/'+n+'.png').getbbox()
    r[n]={'w':round(max(400-b[0],b[2]-400)*2/1.65),'h':round((940-b[1])/1.65)}
print(json.dumps(r))`, dir, ...names]).toString());

const serveUrl = await bundle({ entryPoint: path.resolve("src/index.jsx") });
const browser = await openBrowser("chrome");
for (const name of names) {
  const inputProps = { name, ...sizes[name] };
  const composition = await selectComposition({ serveUrl, id: "sheet", inputProps, puppeteerInstance: browser });
  await renderStill({ serveUrl, composition, inputProps, output: path.join(dir, "sheets", `${name}.png`), puppeteerInstance: browser, imageFormat: "png" });
}
await browser.close({ silent: true });
console.log("저장", names.length);
