// 편의 대본·스토리보드 그림을 유튜브 화면(에피소드 탭의 그 편 안)에 등록한다. 이미 있으면 그 줄을 바꾼다
// 저장소 맨 위에서: node docs/발명교실유튜브_참고/robot-video-system/register_must.mjs <편 번호> <대본.md> [그림 폴더]  (그림 폴더를 빼면 대본만 바꾸고 그림은 그대로 둔다)
import fs from "fs"; import path from "path"; import { createClient } from "@supabase/supabase-js";
process.loadEnvFile(".env.local");
const [ep, md, dir] = process.argv.slice(2);
if (!Number(ep) || !md) throw new Error("편 번호와 대본이 필요합니다");
const sb = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY, { auth: { persistSession: false } });
const ok = ({ data, error }) => { if (error) throw error; return data; };
const old = ok(await sb.from("ivs_youtube_episodes").select("id,data").eq("data->>rowType", "must").eq("data->>ep", String(Number(ep))).is("data->>ch", null));
if (old.length > 1) throw new Error("같은 편이 두 줄 있습니다: " + old.map((r) => r.id));
const files = (dir ? fs.readdirSync(dir) : []).filter((f) => /\d+\.jpg$/.test(f)).sort((a, b) => a.match(/\d+/)[0] - b.match(/\d+/)[0]), board = [];
for (const [i, f] of files.entries()) {
  const key = `youtube-storyboard/must${ep}-${Date.now()}-${i + 1}.jpg`;
  ok(await sb.storage.from("student-works").upload(key, fs.readFileSync(path.join(dir, f)), { contentType: "image/jpeg" }));
  board.push(sb.storage.from("student-works").getPublicUrl(key).data.publicUrl);
}
const bub = dir && path.join(dir, "말풍선.json");
const was = old[0]?.data.bubbles || [], fresh = bub && fs.existsSync(bub) ? JSON.parse(fs.readFileSync(bub, "utf8")) : [];
// 선생님이 화면에서 끌어 옮긴 말풍선(끝 값 1)은 같은 칸·같은 사람이면 그 자리를 지킨다
const bubbles = !dir ? was : fresh.map((sc, i) => sc.map((b, n) => { const o = was[i]?.[n]; return o?.[7] && o[0] === b[0] && o[1] === b[1] ? o : b; }));
const data = { ...old[0]?.data, rowType: "must", ep: Number(ep), script: fs.readFileSync(md, "utf8").replace(/\r\n/g, "\n"), board: dir ? board : old[0]?.data.board || [], bubbles }, row = { no: 0, data, updated_at: new Date().toISOString() };
const t = sb.from("ivs_youtube_episodes"), [saved] = ok(await (old[0] ? t.update(row).eq("id", old[0].id) : t.insert(row)).select("id,data"));
console.log(`${ep}편 ${old[0] ? "바꿈" : "새로 등록"}: ${saved.id} · 대본 ${saved.data.script.length}자 · 그림 ${saved.data.board.length}장`);
