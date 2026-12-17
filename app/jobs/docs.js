// 게시판에서 지워지기 전에 공고문(원문 화면)과 첨부 서류를 비공개 저장소에 보관한다. (서버에서만 사용)
import { createHash } from 'crypto'
import { store, BUCKET } from './archive'
import { textOf } from './extract'
import { infoOf, VERSION } from './info'

const AGENT = 'invent-school-jobs/1.0'
const MAX_BYTES = 20 * 1024 * 1024
const EXT = /\.(hwp|hwpx|pdf|docx?|xlsx?|pptx?|zip|jpe?g|png)$/i

export const docKey = (url) => createHash('sha1').update(url).digest('hex').slice(0, 20)

// 게시판 세 가지의 첨부 표기: 학교·교육청 게시판, 경기 구인구직, 서울 일자리포털
export function filesOf(html, pageUrl) {
  const found = [
    ...[...html.matchAll(/AddUploadedFile\("\w+",\s*"([^"]+)",\s*"([^"]+)"/g)].map((m) => [m[1], m[2]]),
    ...[...html.matchAll(/data-filelist-filekey="(\d+)"[^>]*>\s*다운로드\s*<\/button>\s*<span>([^<]+)/g)].map((m) => [m[2], `/recruit/comm/fileDownload.do?fileKey=${m[1]}`]),
    ...[...html.matchAll(/href="(\/component\/file\/ND_fileDownload\.do\?[^"]+)"\s+title="([^"]+?) Download"/g)].map((m) => [m[2], m[1].replace(/&amp;/g, '&')]),
  ]
  const origin = new URL(pageUrl).origin
  return found
    .map(([name, path]) => ({ name: name.trim(), url: new URL(path, pageUrl).href }))
    .filter((f) => EXT.test(f.name) && new URL(f.url).origin === origin) // 그 게시판 안의 파일만
}

const get = (url) => fetch(url, { headers: { 'User-Agent': AGENT }, cache: 'no-store', signal: AbortSignal.timeout(15000) })

async function upload(path, body, type) {
  const { error } = await store().from(BUCKET).upload(path, body, { contentType: type, upsert: true })
  if (error) throw error
}

async function saveOne(job, link) {
  const dir = `docs/${docKey(link.url)}`
  const res = await get(link.url)
  if (!res.ok) throw new Error(`${res.status} ${link.url}`)
  const html = await res.text()
  await upload(`${dir}/page.html`, html, 'text/html')
  const files = []
  for (const [i, file] of filesOf(html, link.url).entries()) {
    const got = await get(file.url)
    const bytes = got.ok && Number(got.headers.get('content-length') || 0) <= MAX_BYTES ? Buffer.from(await got.arrayBuffer()) : null
    if (!bytes || bytes.length > MAX_BYTES || /text\/html/.test(got.headers.get('content-type') || '')) continue // 오류 화면은 서류가 아니다
    const path = `${dir}/f${i}.${file.name.split('.').pop().toLowerCase()}`
    await upload(path, bytes, 'application/octet-stream')
    files.push({ name: file.name, path, size: bytes.length })
  }
  // 목록 파일을 마지막에 쓴다. 중간에 끊기면 다음에 다시 저장한다.
  await upload(`${dir}/manifest.json`, JSON.stringify({ title: job.title, school: job.school, url: link.url, posted: job.posted, saved: new Date().toISOString(), files }), 'application/json')
  return files
}

export async function savedKeys() {
  const keys = new Set()
  for (let offset = 0; ; offset += 1000) {
    const { data, error } = await store().from(BUCKET).list('docs', { limit: 1000, offset })
    if (error) throw error
    data.forEach((d) => keys.add(d.name))
    if (data.length < 1000) return keys
  }
}

export async function saveDocs(jobs, budgetMs = 30000) {
  const done = await savedKeys()
  const todo = jobs.flatMap((job) => job.links
    .filter((l) => l.source !== 'center' && !done.has(docKey(l.url))) // 방과후센터는 글마다 주소가 없다
    .map((link) => ({ job, link })))
  const started = Date.now()
  const result = { pages: 0, files: 0, bytes: 0, failed: 0, left: 0 }
  for (let i = 0; i < todo.length; i += 6) {
    if (Date.now() - started > budgetMs) { result.left = todo.length - i; break }
    const part = await Promise.allSettled(todo.slice(i, i + 6).map(({ job, link }) => saveOne(job, link)))
    for (const r of part) {
      if (r.status !== 'fulfilled') { result.failed++; continue }
      result.pages++
      result.files += r.value.length
      result.bytes += r.value.reduce((sum, f) => sum + f.size, 0)
    }
  }
  return result
}

// 보관한 서류의 1시간짜리 내려받기 주소
export async function savedFiles(url) {
  const { data } = await store().from(BUCKET).download(`docs/${docKey(url)}/manifest.json`)
  if (!data) return null
  const { files } = JSON.parse(await data.text())
  return Promise.all(files.map(async (f) => {
    const signed = await store().from(BUCKET).createSignedUrl(f.path, 3600, { download: f.name })
    return { name: f.name, href: signed.data?.signedUrl }
  }))
}

// 서류에서 읽은 내용을 info.json 한 파일에 모은다. 아직 안 읽은 서류만 읽는다.
export async function readInfo(cache) {
  const { data, error } = await store(cache).from(BUCKET).download('info.json')
  if (data) return JSON.parse(await data.text())
  const { data: files, error: listError } = await store().from(BUCKET).list()
  if (!listError && !files.some((f) => f.name === 'info.json')) return {}
  throw error
}

export async function updateInfo(budgetMs = 20000) {
  const info = await readInfo()
  const todo = [...(await savedKeys())].filter((key) => info[key]?.v !== VERSION)
  const started = Date.now()
  const result = { read: 0, unreadable: 0, left: 0 }
  const load = async (path) => {
    const { data, error } = await store().from(BUCKET).download(path)
    if (error) throw error
    return data
  }
  for (let i = 0; i < todo.length; i += 6) {
    if (Date.now() - started > budgetMs) { result.left = todo.length - i; break }
    await Promise.all(todo.slice(i, i + 6).map(async (key) => {
      try {
        const { files } = JSON.parse(await (await load(`docs/${key}/manifest.json`)).text())
        let text = ''
        for (const file of files) {
          if (/제출\s?서류|이력서|지원서|자기소개/.test(file.name)) continue // 강사가 내는 서식이라 학교 정보가 아니다
          try {
            text += `\n${await textOf(Buffer.from(await (await load(file.path)).arrayBuffer()), file.name)}`
          } catch {
            result.unreadable++ // 깨졌거나 그림만 있는 파일
          }
        }
        info[key] = infoOf(text)
        result.read++
      } catch {
        result.left++ // 저장이 덜 끝난 항목은 다음에 읽는다.
      }
    }))
  }
  const { error } = await store().from(BUCKET).upload('info.json', JSON.stringify(info), { contentType: 'application/json', upsert: true })
  if (error) throw error
  return result
}

// 수강신청 안내 목록(운영 중인 과목의 근거)
export async function readPrograms() {
  const { data, error } = await store().from(BUCKET).download('programs.json')
  if (data) return JSON.parse(await data.text())
  const { data: files, error: listError } = await store().from(BUCKET).list()
  if (!listError && !files.some((f) => f.name === 'programs.json')) return []
  throw error
}

export async function savePrograms(items) {
  const all = new Map((await readPrograms()).map((p) => [p.links[0].url, p]))
  items.forEach((p) => all.set(p.links[0].url, p))
  const { error } = await store().from(BUCKET).upload('programs.json', JSON.stringify([...all.values()]), { contentType: 'application/json', upsert: true })
  if (error) throw error
  return all.size
}

// 선생님이 모아 둔 지난 학교 서류(전화번호를 지운 사본). past/index.json 에 학교·연도가 있다.
export async function pastFiles(school, address) {
  const { data } = await store().from(BUCKET).download('past/index.json')
  if (!data) return []
  // 같은 이름의 학교가 여러 시에 있으면 city 로 가른다.
  const mine = JSON.parse(await data.text()).filter((f) => f.school === school && (!f.city || address?.includes(f.city)))
  return Promise.all(mine.map(async (f) => {
    const signed = await store().from(BUCKET).createSignedUrl(f.path, 3600, { download: f.name })
    return { year: f.year, name: f.name, href: signed.data?.signedUrl }
  }))
}
