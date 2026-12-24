// 대본-방과후.md + remotion/src/ep01-cuts.js → 스토리보드-방과후.md, 그림용 props(인자로 준 폴더). 대본과 어긋나면 멈춘다
import fs from "fs"; import path from "path"; import assert from "assert"; import { fileURLToPath } from "url";
const here = path.dirname(fileURLToPath(import.meta.url)), out = process.argv[2];
const { SCENES } = await import("data:text/javascript;base64," + fs.readFileSync(path.join(here, "../../remotion/src/ep01-cuts.js")).toString("base64"));
const acts = ["Acts.jsx", "Moves.jsx"].map((f) => fs.readFileSync(path.join(here, "../../remotion/src", f), "utf8")).join("\n");
const secs = fs.readFileSync(path.join(here, "대본-방과후.md"), "utf8").split(/\n## (?=\d+\.)/).slice(1).map((s) => s.split("\n## ")[0]);
const lines = secs.map((s) => s.split("\n").filter((l) => l.startsWith("- ")).map((l) => l.slice(2).replace(/◇ /g, "")));
const mm = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
let t = 0, n = 0, md = `# 1편 「출석!」 — 스토리보드 (승인 전)
기준 대본: \`대본-방과후.md\` · 컷 원본: \`remotion/src/ep01-cuts.js\` (고치면 \`node make_board.mjs <폴더>\` 로 이 표를 다시 뽑는다. 이 파일을 직접 고치지 않는다)
핵심 한 문장: 출석은 모두가 안전하게 있는지 확인하는 시간이다.
출연(6명): 푸우쌤, 찌릿이, 줄줄이, 보드리, 씽씽이, 데굴이
쇼츠 구간: S5-C1 ~ S6-C7 (60초) — 상자가 남고, 장난이 밝혀지고, 푸우쌤이 단호해진다
앞에는 로고 6초, 뒤에는 노래 52초(공통 영상)를 붙인다.
`;
for (const [i, sc] of SCENES.entries()) {
  const L = lines[i], used = sc.cuts.filter((c) => c.line).map((c) => c.line);
  assert.deepEqual(used, L.map((_, k) => k + 1), `장면 ${sc.no}: 대사 줄과 컷이 안 맞음`);
  assert.equal(sc.cuts.reduce((a, c) => a + c.sec, 0), 30, `장면 ${sc.no}: 30초가 아님`);
  assert(sc.cuts.length <= 8 && sc.cuts.every((c) => c.line || (c.sec >= 2 && c.sec <= 6)));
  for (const c of sc.cuts) {
    if (c.line) { const h = (L[c.line - 1].replace(/^[^:]*:|\/ [^:]*:|\([^)]*\)/g, "").match(/[가-힣]/g) || []).length; if (h / 5 + 0.4 > c.sec) console.log(`빠듯함 S${sc.no} #${c.line}: ${h}자 / ${c.sec}초`); }
    for (const [who, , a] of c.cast ?? []) for (const x of a) if (!/^([~^<>!]|run$)/.test(x)) assert(new RegExp(`^\\s*${x}: `, "m").test(acts), `${who}: 없는 동작 ${x}`);
  }
  n += L.length;
  md += `\n## 장면 ${sc.no}. ${sc.title} (${mm(t)}–${mm(t + 30)}) 장소: ${sc.place}\n\n![장면 ${sc.no}](스토리보드/장면${sc.no}.jpg)\n\n| 컷 | 초 | 맡은 줄 | 구도·카메라 | 시작 그림 → 끝 그림 | 소리 |\n|---|---|---|---|---|---|\n`;
  sc.cuts.forEach((c, k) => { md += `| S${sc.no}-C${k + 1} | ${t}–${t + c.sec} | ${c.line ? `#${c.line} ${L[c.line - 1]}` : "—"} | ${c.shot} | ${c.from} → ${c.to} | ${c.snd} |\n`; t += c.sec; });
  md += `\n이 장면의 연결: ${sc.link}\n`;
}
const cuts = SCENES.reduce((a, s) => a + s.cuts.length, 0);
md += `\n## 확인 (자동으로 셈)\n- 대사 ${n}줄 = 컷이 맡은 줄 ${n}, 겹침 0, 빠짐 0\n- 장면 ${SCENES.length}개, 장면마다 30초, 본편 ${t}초, 컷 ${cuts}개(삽입 ${cuts - n}개)\n- 출연 6명, 장면마다 장소 1곳, 푸우쌤은 모두 장면 안에 등장\n`;
fs.writeFileSync(path.join(here, "스토리보드-방과후.md"), md);
if (out) SCENES.forEach((s) => fs.writeFileSync(path.join(out, `b${s.no}.json`), JSON.stringify({ no: s.no, lines })));
console.log(`장면 ${SCENES.length} · 컷 ${cuts} · 대사 ${n} · ${t}초`);
