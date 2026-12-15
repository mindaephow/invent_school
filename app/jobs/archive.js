// 모은 공고를 Supabase 저장소(비공개)에 쌓아 둔다. 게시판에서 지워져도 남는다. (서버에서만 사용)
import { createClient } from '@supabase/supabase-js'

export const BUCKET = 'job-archive'
const FILE = 'jobs.json'

// Next 는 fetch 결과를 재사용한다. 예전 목록을 읽고 저장하면 쌓은 것이 덮어써지므로 기본은 끈다.
export const store = (cache = { cache: 'no-store' }) => createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY, {
  auth: { persistSession: false },
  global: { fetch: (url, init) => fetch(url, { ...init, ...cache }) },
}).storage

export async function readArchive() {
  const { data, error } = await store().from(BUCKET).download(FILE)
  if (error) {
    // 아직 파일이 없을 때만 빈 목록. 다른 오류를 빈 목록으로 보면 저장할 때 쌓은 것을 덮어쓴다.
    const { data: files, error: listError } = await store().from(BUCKET).list()
    if (!listError && !files.some((f) => f.name === FILE)) return []
    throw error
  }
  return JSON.parse(await data.text())
}

const idOf = (j) => `${j.links[0].source}|${j.school}|${j.title}|${j.posted}`

export async function saveArchive(jobs) {
  const created = await store().createBucket(BUCKET, { public: false })
  if (created.error && !/exist/i.test(created.error.message)) throw created.error
  const all = new Map((await readArchive()).map((j) => [idOf(j), j]))
  const before = all.size
  for (const j of jobs) all.set(idOf(j), j)
  const { error } = await store().from(BUCKET).upload(FILE, JSON.stringify([...all.values()]), { contentType: 'application/json', upsert: true })
  if (error) throw error
  return { added: all.size - before, total: all.size }
}
