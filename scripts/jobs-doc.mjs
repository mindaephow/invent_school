// 강사공고에 저장된 학교 서류를 빠르게 열어 본다. 표는 kordoc 으로 변환하므로 칸이 그대로 보인다.
//   node --env-file=.env.local scripts/jobs-doc.mjs 문원                 → 그 학교 글 목록(번호·날짜·제목·읽힌 표 행 수)
//   node --env-file=.env.local scripts/jobs-doc.mjs 문원 3               → 3번 글의 서류를 받아 변환하고 파일 위치를 알려 줌
//   node --env-file=.env.local scripts/jobs-doc.mjs 문원 "운영 계획"       → 제목에 그 말이 든 글(여러 개면 목록)
//   node --env-file=.env.local scripts/jobs-doc.mjs 문원 3 -g 수강료      → 변환한 글에서 '수강료' 줄만(앞뒤 1줄) 보여 줌
// 변환 파일은 임시 폴더(jobs-doc)에 두며 저장소에 들어가지 않는다. 강사 연락처가 있을 수 있으니 밖으로 보내지 않는다.
import { createHash } from 'node:crypto'
import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { createClient } from '@supabase/supabase-js'

const gIdx = process.argv.indexOf('-g')
const grep = gIdx > 0 ? process.argv[gIdx + 1] : null
const [school, pick] = process.argv.slice(2).filter((_, i, all) => process.argv.indexOf(all[i], 2) !== gIdx && process.argv.indexOf(all[i], 2) !== gIdx + 1)
if (!school) { console.log('사용법: node --env-file=.env.local scripts/jobs-doc.mjs <학교 이름 일부> [글 번호 | 제목 일부] [-g 찾을 말]'); process.exit(0) }

const bucket = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY).storage.from('job-archive')
const json = async (path) => JSON.parse(await (await bucket.download(path)).data.text())
const key = (url) => createHash('sha1').update(url).digest('hex').slice(0, 20)
const [programs, info] = await Promise.all([json('programs.json'), json('info.json')])

const posts = programs.filter((p) => p.school.includes(school)).sort((a, b) => (b.posted || '').localeCompare(a.posted || ''))
const byPick = pick && !/^\d+$/.test(pick) ? posts.filter((p) => p.title.includes(pick)) : posts
const chosen = pick && /^\d+$/.test(pick) ? [posts[Number(pick)]].filter(Boolean) : byPick
if (!posts.length) { console.log(`'${school}' 학교의 글이 없습니다.`); process.exit(1) }

if (!pick || chosen.length !== 1) {
  for (const p of chosen) {
    const i = posts.indexOf(p), rows = info[key(p.links[0].url)]?.timetable?.length || 0
    console.log(String(i).padStart(3), (p.posted || '').slice(0, 10), p.title.slice(0, 50), rows ? `[표 ${rows}행]` : '')
  }
  console.log(pick ? '\n여러 글이 걸렸습니다. 번호로 다시 부르세요.' : '\n번호나 제목 일부를 뒤에 붙이면 그 글의 서류를 엽니다.')
  process.exit(0)
}

const post = chosen[0], k = key(post.links[0].url)
const out = join(tmpdir(), 'jobs-doc', k); mkdirSync(out, { recursive: true })
const { files } = await json(`docs/${k}/manifest.json`)
console.log(post.school, (post.posted || '').slice(0, 10), post.title, `\n서류 ${files.length}개 → ${out}`)
for (const f of files) {
  const src = join(out, f.name.replace(/[\\/:*?"<>|]/g, '_'))
  if (!existsSync(src)) writeFileSync(src, Buffer.from(await (await bucket.download(f.path)).data.arrayBuffer()))
  const md = src.replace(/\.[^.]+$/, '') + '.md'
  if (!existsSync(md) && /\.(hwpx?|pdf|docx?|xlsx?)$/i.test(src)) {
    try { execFileSync('npx', ['-y', 'kordoc@4.25.86', `"${src}"`, '-o', `"${md}"`], { shell: true, stdio: 'ignore' }) } catch { console.log('  변환 실패:', f.name); continue }
  }
  if (!existsSync(md)) { console.log('  변환 안 함:', f.name); continue }
  console.log('  ', f.name, '→', md)
  if (grep) {
    const lines = readFileSync(md, 'utf8').split('\n')
    lines.forEach((l, i) => { if (l.includes(grep)) console.log(`     ${i + 1}: ${l.trim().slice(0, 200)}`) })
  }
}
