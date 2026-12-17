// 보관한 서류(한글·워드·엑셀)를 표까지 읽어 HTML 로 바꿔 docs/<키>/prev-N.html 로 저장한다(학교 화면 "미리보기"가 읽는다).
// 사용: node --env-file=.env.local scripts/jobs-preview.mjs [학교 일부]   (이미 만든 것은 건너뜀, 새로 만들려면 --다시)
// kordoc 는 네이티브 OCR 때문에 서버에 올릴 수 없어 이 PC 에서만 돌린다. 수집(/jobs/collect) 뒤에 돌린다.
import { createHash } from 'node:crypto'
import { createClient } from '@supabase/supabase-js'
import MarkdownIt from 'markdown-it'
import { parse } from 'kordoc'

const redo = process.argv.includes('--다시')
const only = process.argv.slice(2).find((a) => a !== '--다시')
const bucket = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY).storage.from('job-archive')
const md = new MarkdownIt({ html: true, breaks: true })
const key = (url) => createHash('sha1').update(url).digest('hex').slice(0, 20)
const programs = JSON.parse(await (await bucket.download('programs.json')).data.text())
const posts = programs.filter((p) => p.links?.[0]?.url && (!only || p.school.includes(only)))
const seen = new Set()
let made = 0, skipped = 0, failed = 0, i = 0

for (const p of posts) {
  const dir = `docs/${key(p.links[0].url)}`
  if (seen.has(dir)) continue
  seen.add(dir)
  i++
  const m = await bucket.download(`${dir}/manifest.json`)
  if (!m.data) continue
  const files = JSON.parse(await m.data.text()).files
  const have = new Set((await bucket.list(dir)).data?.map((f) => f.name))
  for (let n = 0; n < files.length; n++) {
    const f = files[n]
    if (!/\.(hwpx?|docx|xlsx?)$/i.test(f.name) || /제출\s?서류|이력서|지원서|자기소개/.test(f.name)) continue
    if (!redo && have.has(`prev-${n}.html`)) { skipped++; continue }
    try {
      const buf = Buffer.from(await (await bucket.download(f.path)).data.arrayBuffer())
      const r = await parse(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength))
      if (!r.success || !r.markdown?.trim()) { failed++; continue }
      await bucket.upload(`${dir}/prev-${n}.html`, Buffer.from(md.render(r.markdown.slice(0, 400000).replace(/!\[[^\]]*\]\([^)]*\)/g, ''))), { contentType: 'text/html', upsert: true })
      made++
    } catch { failed++ }
  }
  if (i % 25 === 0) console.log(`${i}/${posts.length}글 · 만듦 ${made} · 건너뜀 ${skipped} · 못함 ${failed}`)
}
console.log(`끝: 만듦 ${made} · 건너뜀 ${skipped} · 못함 ${failed}`)
