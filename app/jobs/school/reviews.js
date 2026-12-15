// 선생님 학교 평가. 동시에 써도 덮어쓰지 않게 평가 하나를 파일 하나로 둔다. (서버에서만 사용)
import { createHash } from 'crypto'
import { createClient } from '@supabase/supabase-js'
import { store, BUCKET } from '../archive'

const folder = (school) => `reviews/${createHash('sha1').update(school).digest('hex').slice(0, 20)}`

export async function readReviews(school) {
  const { data, error } = await store().from(BUCKET).list(folder(school), { limit: 100, sortBy: { column: 'name', order: 'desc' } })
  if (error) throw error
  return Promise.all(data.map(async (f) => {
    const file = await store().from(BUCKET).download(`${folder(school)}/${f.name}`)
    if (file.error) throw file.error
    return JSON.parse(await file.data.text())
  }))
}

// userId 는 화면에 보이지 않는다. 나중에 혜택을 드릴 때 누가 남겼는지 알기 위해 둔다.
export async function saveReview(school, userId, nickname, text) {
  const at = new Date().toISOString()
  const { error } = await store().from(BUCKET).upload(`${folder(school)}/${at.replace(/[:.]/g, '-')}-${userId}.json`,
    JSON.stringify({ school, userId, nickname, text, at }), { contentType: 'application/json' })
  if (error) throw error
}

// 닉네임은 선생님 정보(ivs_teachers.data.nickname)에 둔다. 비어 있으면 처음 남길 때 적은 것을 저장한다.
const teachers = () => createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY, { auth: { persistSession: false }, global: { fetch: (url, init) => fetch(url, { ...init, cache: 'no-store' }) } }).from('ivs_teachers')

export async function nicknameOf(userId) {
  const { data } = await teachers().select('data').eq('id', userId).maybeSingle()
  return data?.data?.nickname || ''
}

export async function saveNickname(userId, nickname) {
  const { data } = await teachers().select('data').eq('id', userId).maybeSingle()
  if (!data) return
  const { error } = await teachers().update({ data: { ...data.data, nickname } }).eq('id', userId)
  if (error) throw error
}
