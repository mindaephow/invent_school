// 편의 대본·스토리보드 그림을 유튜브 화면(에피소드 탭의 그 편 안)에 등록한다. 이미 있으면 그 줄을 바꾼다
// 저장소 맨 위에서: node docs/발명교실유튜브_참고/robot-video-system/register_must.mjs <편 번호> <대본.md> [그림 폴더]  (그림 폴더를 빼면 대본만 바꾸고 그림은 그대로 둔다)
// 화면에서 고친 것이 있으면 덮지 않고 멈춘다. 먼저 받는다: node …/register_must.mjs <편 번호> <대본.md> --받기
import fs from "fs"; import path from "path"; import { createClient } from "@supabase/supabase-js";
process.loadEnvFile(".env.local");
const [ep, md, dir] = process.argv.slice(2);
if (!Number(ep) || !md) throw new Error("편 번호와 대본이 필요합니다");
const sb = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY, { auth: { persistSession: false } });
const ok = ({ data, error }) => { if (error) throw error; return data; };
const old = ok(await sb.from("ivs_youtube_episodes").select("id,data").eq("data->>rowType", "must").eq("data->>ep", String(Number(ep))).is("data->>ch", null));
if (old.length > 1) throw new Error("같은 편이 두 줄 있습니다: " + old.map((r) => r.id));
const was = old[0]?.data ?? {}, script = fs.existsSync(md) ? fs.readFileSync(md, "utf8").replace(/\r\n/g, "\n") : "", save = async (data) => ok(await (old[0] ? sb.from("ivs_youtube_episodes").update({ no: 0, data, updated_at: new Date().toISOString() }).eq("id", old[0].id) : sb.from("ivs_youtube_episodes").insert({ no: 0, data })).select("id,data"))[0];
if (dir === "--받기") { fs.writeFileSync(md, was.script); await save({ ...was, src: was.script }); console.log(`${ep}편 화면의 대본을 ${md} 로 받았습니다`); process.exit(); }
if (was.script !== was.src && was.script !== script) throw new Error("화면에서 고친 대본이 있습니다. --받기 로 먼저 받으세요");
const count = (t) => t.split(/\n## /).slice(1).map((s) => s.split("\n").filter((l) => /^- [^:]{1,8}: /.test(l)).length);
const fresh = dir ? JSON.parse(fs.readFileSync(path.join(dir, "말풍선.json"), "utf8")) : [];
// 배경·캐릭터를 따로 놓은 편은 새 만화 그림을 올리면 캐릭터가 두 번 보인다
if (dir && was.scenes?.some((s) => s.a)) throw new Error("화면에서 배경·캐릭터를 따로 놓은 편입니다. 그림 폴더를 빼고 대본만 등록하세요");
// 화면에서 고친 장면(e)은 글자 자리를 지킨다. 칸이나 글자를 넣고 뺀 장면이면 멈춘다
fresh.forEach((f, i) => { const o = was.scenes?.[i]; if (o?.e && !(o.p.length === f.n && o.p.every((p, k) => p[2] === f.n && p[1] === k) && o.b.map((b) => b[1]).join() === f.b.map((b) => b[1]).join())) throw new Error(`장면 ${i} 는 화면에서 칸이나 글자를 바꿨습니다. ep 컷 표를 먼저 맞추세요`); });
const files = (dir ? fs.readdirSync(dir) : []).filter((f) => /\d+\.jpg$/.test(f)).sort((a, b) => a.match(/\d+/)[0] - b.match(/\d+/)[0]), board = [];
for (const [i, f] of files.entries()) {
  const key = `youtube-storyboard/must${ep}-${Date.now()}-${i + 1}.jpg`;
  ok(await sb.storage.from("student-works").upload(key, fs.readFileSync(path.join(dir, f)), { contentType: "image/jpeg" }));
  board.push(sb.storage.from("student-works").getPublicUrl(key).data.publicUrl);
}
const scenes = dir ? fresh.map((f, i) => ({ p: Array.from({ length: f.n }, (_, k) => [board[i], k, f.n]), b: was.scenes?.[i]?.e ? was.scenes[i].b : f.b, ...(was.scenes?.[i]?.e && { e: 1 }) })) : was.scenes ?? [];
if (scenes.length && count(script).join() !== scenes.map((s) => s.b.length).join()) throw new Error("대본의 글자 줄 수와 만화의 글자 수가 다릅니다");
const { board: _b, bubbles: _u, ...rest } = was, saved = await save({ ...rest, rowType: "must", ep: Number(ep), script, src: script, scenes });
console.log(`${ep}편 ${old[0] ? "바꿈" : "새로 등록"}: ${saved.id} · 대본 ${saved.data.script.length}자 · 장면 ${saved.data.scenes.length}개`);
