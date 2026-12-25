// 1편 만화 칸을 빈 배경 + 캐릭터·물건(장면의 a)으로 나눠 DB 에 넣는다. 배치는 remotion/src/ep01-cuts.js 그대로, 글자(b)는 건드리지 않는다
// 옛 그림 주소는 p 에 남긴다(새 코드가 배포되기 전 사이트가 그대로 보여 준다). 저장소 맨 위에서: node docs/발명교실유튜브_참고/robot-video-system/layer_ep01.mjs
import fs from "fs"; import assert from "assert"; import { createClient } from "@supabase/supabase-js";
process.loadEnvFile(".env.local");
const here = new URL(".", import.meta.url), { SCENES } = await import("data:text/javascript;base64," + fs.readFileSync(new URL("remotion/src/ep01-cuts.js", here)).toString("base64"));
const sb = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY, { auth: { persistSession: false } });
const ok = ({ data, error }) => { if (error) throw error; return data; };
const [row, extra] = ok(await sb.from("ivs_youtube_episodes").select("id,data").eq("data->>rowType", "must").eq("data->>ep", "1").is("data->>ch", null));
assert(row && !extra, "1편이 한 줄이어야 한다");
assert(!row.data.scenes.some((s) => s.a), "이미 나눈 편입니다. 화면에서 옮긴 것을 덮지 않는다");
assert.deepEqual(row.data.scenes.map((s) => s.p.length), SCENES.map((s) => s.length), "칸 수가 배치표와 다름");

const Z = 980 / 1920, MOOD = { 놀람: "surprise", 당황: "worry", 신남: "excited" }, VIEW = { "<": "left", ">": "right", "<<": "front-left", ">>": "front-right", "^<": "back-left", "^>": "back-right" };
const r1 = (v) => Math.round(v * 10) / 10, r3 = (v) => Math.round(v * 1000) / 1000;
const THING = { chair: ["의자", 985, 1], box: ["나무상자", 901, 1], stack: ["쌓은 책", 904, 1], books: ["흩어진 책", 858, 1] };
const scenes = row.data.scenes.map((sc, i) => {
  const a = [], p = sc.p.map((old, k) => {
    const c = SCENES[i][k], [cx, cy, z] = c.cam ?? [960, 540, 1], X = Math.min(1920 - 960 / z, Math.max(960 / z, cx)), Y = Math.min(1080 - 540 / z, Math.max(540 / z, cy));
    const put = (name, x, y, s, view = "front", sit = "", act = "", mood = "smile") => a.push([k, name, r1((z * (x - X) + 960) * Z), r1((z * (y - Y) + 540) * Z), r3(s * Z * z), view, sit, act, mood]);
    if (c.adults) for (const x of [230, 980, 1790]) put("물건:어른", x, 740, 1 / 1.2);
    for (const [kind, x] of c.props ?? []) { const [name, y] = THING[kind]; put("물건:" + name, x, y, 1); }
    for (const [n, x, acts, o] of c.cast ?? []) {
      const turn = acts.find((t) => VIEW[t]), face = acts.find((t) => t[0] === "!"), sit = acts.find((t) => t === "의자앉기" || t === "바닥앉기") ?? "";
      const act = acts.includes("run") || acts.includes("run>") ? "달리기" : acts.find((t) => t !== sit && !VIEW[t] && !/^([~^!]|run>?$)/.test(t)) ?? "";
      put(n, x, o.y ?? 905, (n === "pooh" ? 1.05 : 1) * (o.s ?? 1), turn ? VIEW[turn] : "front", sit, act, face ? MOOD[face.slice(1)] : acts.includes("^") ? "happy" : acts.includes("~") ? "say" : "smile");
    }
    if (c.fly) put("물건:나비", c.fly[0], c.fly[1] + 60, 1 / 1.3);
    return [old[0], old[1], old[2], [`/youtube/bg/${c.set || "class"}.jpg`, z, X, Y]];
  });
  return { ...sc, p, a };
});
fs.writeFileSync(new URL("episodes/ep01/나누기전.json", here), JSON.stringify(row.data));
ok(await sb.from("ivs_youtube_episodes").update({ data: { ...row.data, scenes }, updated_at: new Date().toISOString() }).eq("id", row.id));
console.log("1편 장면", scenes.length, "칸", scenes.reduce((n, s) => n + s.p.length, 0), "캐릭터·물건", scenes.reduce((n, s) => n + s.a.length, 0));
