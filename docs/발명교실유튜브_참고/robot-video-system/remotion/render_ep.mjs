// 편 영상(그림만, 소리·자막 없음). node render_ep.mjs <편> <대본 json> <시간표 json> <나올 폴더> still|video|cut [장면 번호 …]
//   still: 컷마다 한가운데 그림 한 장(확인용) · video: 장면마다 mp4 한 개(고친 장면만 다시 뽑으려고 나눠 뽑고, finish_ep.py 가 통으로 합친다)
//   cut: 스토리보드 컷마다 <나올 폴더>/컷/장면-컷.mp4 로 뽑고 장면 mp4 로 잇는다. 이미 있는 컷은 건너뛴다. "3" = 3번 장면, "3-1" = 그 컷을 다시(번호는 1부터, 화면의 ✂ 번호와 같다)
import { bundle } from "@remotion/bundler"; import { selectComposition, renderStill, renderMedia, openBrowser } from "@remotion/renderer"; import path from "path"; import fs from "fs"; import { execFileSync } from "child_process"; import { FPS, cutsOf, span } from "./shots.mjs";
const [ep, data, tab, out, mode, ...only] = process.argv.slice(2), read = (f) => JSON.parse(fs.readFileSync(f, "utf8")), table = read(tab), end = table.at(-1).끝;
const base = { ep: Number(ep), scenes: read(data).scenes.map((s) => ({ p: s.p, a: s.a })), table }; fs.mkdirSync(out, { recursive: true });
const nos = [...new Set(table.map((x) => x.장면))].filter((n) => !only.length || only.includes(String(n)));
const chromiumOptions = { gl: "angle" };
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.jsx"), publicDir: path.resolve("../../../../public/youtube/bg") });
if (mode === "cut") {
  const dir = path.join(out, "컷"), two = (n) => String(n).padStart(2, "0"), cuts = cutsOf(base); fs.mkdirSync(dir, { recursive: true });
  for (const c of cuts) { c.name = `${two(c.no)}-${two(c.k)}`; c.file = path.join(dir, c.name + ".mp4"); }
  const again = only.filter((x) => x.includes("-")).map((x) => { const i = cuts.findIndex((c) => `${c.no}-${c.k}` === x); if (i < 0) throw Error("없는 컷: " + x); return i; });
  const redo = new Set(again.flatMap((i) => [i, i + 1])); // 다음 컷의 앞 0.27초에 이 컷이 겹쳐 있어 함께 다시 뽑는다
  const count = (f) => (fs.existsSync(f) ? Number(execFileSync("ffprobe", ["-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", f], { encoding: "utf8" }).replace(/\D/g, "")) : 0);
  const want = cuts.filter((c, i) => redo.has(i) || ((!only.length || only.includes(String(c.no))) && count(c.file) !== c.b - c.a));
  for (const no of [...new Set([...want.map((c) => c.no), ...(only.length ? only.filter((x) => !x.includes("-")).map(Number) : nos)])]) {
    const inputProps = { ...base, ...span(table, no) }, open = () => openBrowser("chrome", { chromiumOptions }); let puppeteerInstance = await open();
    const composition = await selectComposition({ serveUrl, id: "episode", inputProps, puppeteerInstance, chromiumOptions });
    for (const c of want.filter((x) => x.no === no)) for (let n = 1, t0 = Date.now(); ; n++) try { // 메모리가 모자라 화면이 꺼지면 이 컷만 3번까지 다시
      const part = path.join(dir, c.name + ".part.mp4"); await renderMedia({ serveUrl, composition, inputProps, puppeteerInstance, chromiumOptions, codec: "h264", crf: 20, muted: true, imageFormat: "jpeg", jpegQuality: 90, concurrency: 1, frameRange: [c.a, c.b - 1], outputLocation: part });
      if (count(part) !== c.b - c.a) throw Error(`${c.name} 장수가 달라요`); fs.renameSync(part, c.file); console.log(c.name, `(칸 ${c.ref})`, c.b - c.a, "장", Math.round((Date.now() - t0) / 1000) + "초"); break;
    } catch (e) { if (n === 3) throw e; console.log(c.name, "다시:", e.message.slice(0, 90)); await puppeteerInstance.close({ silent: true }).catch(() => {}); puppeteerInstance = await open(); }
    await puppeteerInstance.close({ silent: true });
    const mine = cuts.filter((c) => c.no === no), whole = path.join(out, two(no) + ".mp4"), list = path.join(dir, "목록.txt"); if (mine.some((c) => count(c.file) !== c.b - c.a)) { console.log(two(no), "아직 안 뽑은 컷이 있어 잇지 않음"); continue; }
    fs.writeFileSync(list, mine.map((c) => `file '${c.name}.mp4'\n`).join("")); execFileSync("ffmpeg", ["-y", "-v", "error", "-f", "concat", "-i", list, "-c", "copy", whole]); fs.unlinkSync(list);
    if (count(whole) !== span(table, no).frames) throw Error(`${two(no)} 이은 장수가 달라요`); console.log(two(no), "컷", mine.length, "개 이음", span(table, no).frames, "장");
  }
  process.exit();
}
for (const no of nos) {
  const puppeteerInstance = await openBrowser("chrome", { chromiumOptions });
  const from = no === 0 ? 0 : table.find((x) => x.장면 === no).시작, to = table.find((x) => x.장면 === no + 1)?.시작 ?? end, F = (t) => Math.round(t * FPS);
  const inputProps = { ...base, from: F(from) / FPS, dur: (F(to) - F(from)) / FPS }, composition = await selectComposition({ serveUrl, id: "episode", inputProps, puppeteerInstance, chromiumOptions }), name = String(no).padStart(2, "0"), t0 = Date.now();
  if (mode === "video") { await renderMedia({ serveUrl, composition, inputProps, puppeteerInstance, chromiumOptions, codec: "h264", crf: 20, muted: true, imageFormat: "jpeg", jpegQuality: 90, concurrency: 1, outputLocation: path.join(out, name + ".mp4") }); console.log(name, composition.durationInFrames, "장", Math.round((Date.now() - t0) / 1000) + "초"); await puppeteerInstance.close({ silent: true }); continue; }
  const rows = table.filter((x) => x.장면 === no);
  for (const [i, r] of rows.entries()) await renderStill({ puppeteerInstance, chromiumOptions, serveUrl, composition, inputProps, frame: Math.min(composition.durationInFrames - 1, Math.round(((r.시작 + (rows[i + 1]?.시작 ?? to)) / 2 - from) * FPS)), output: path.join(out, `${name}-${String(i).padStart(2, "0")}.jpg`), imageFormat: "jpeg", scale: 1 / 3 });
  console.log(name, rows.length, "장", Math.round((Date.now() - t0) / 1000) + "초"); await puppeteerInstance.close({ silent: true });
}
process.exit();
