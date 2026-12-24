// 1편 스토리보드 그림 8장: node render_board01.mjs <props 폴더> <낼 폴더> [장면 번호들]
import { bundle } from "@remotion/bundler"; import { selectComposition, renderStill } from "@remotion/renderer"; import fs from "fs"; import path from "path";
const [src, out, ...nos] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.jsx") });
for (const no of nos.length ? nos : [1, 2, 3, 4, 5, 6, 7, 8]) {
  const inputProps = JSON.parse(fs.readFileSync(path.join(src, `b${no}.json`), "utf8"));
  const composition = await selectComposition({ serveUrl, id: "board01", inputProps });
  await renderStill({ serveUrl, composition, inputProps, frame: 40, output: path.resolve(out, `장면${no}.jpg`), imageFormat: "jpeg", jpegQuality: 90 });
  console.log("장면", no);
}
