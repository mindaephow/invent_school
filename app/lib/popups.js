// 홈페이지 팝업창: 목록은 Storage 'popups' 버킷의 popups-<시각>.json(SQL 실행 불필요), 이미지도 같은 버킷.
// 같은 이름을 덮어쓰면 저장소 캐시가 고치기 전 내용을 돌려준다 — 저장할 때마다 새 이름으로 쓰고 가장 새것을 읽는다.
// shortcut: 동시에 두 관리자가 저장하면 나중 것이 이긴다 — 관리자가 늘면 표(ivs_popups)로 옮긴다.
const BUCKET = 'popups'
const LIST = /^popups-\d{13}\.json$/
const IMG = /^data:image\/(png|jpeg|webp|gif);base64,([A-Za-z0-9+/=]+)$/
const DATE = /^\d{4}-\d{2}-\d{2}$/

export const kstToday = (now = Date.now()) => new Date(now + 9 * 3600e3).toISOString().slice(0, 10)

export const activePopups = (list, today = kstToday()) =>
  list.filter((p) => p.on && (!p.start || p.start <= today) && (!p.end || today <= p.end))

// 새것이 앞. list() 는 캐시 없이 DB 를 읽는다.
async function listFiles(store) {
  const { data, error } = await store.list('', { search: 'popups-', limit: 1000 })
  if (error) throw new Error(error.message)
  return (data || []).map((f) => f.name).filter((n) => LIST.test(n)).sort().reverse()
}

export async function readPopups(sb) {
  const store = sb.storage.from(BUCKET)
  const [latest] = await listFiles(store)
  if (!latest) return []
  // 읽기 실패를 빈 목록으로 보면 다음 저장이 기존 팝업을 지운다 — 그대로 오류를 낸다
  const { data, error } = await store.download(latest)
  if (error) throw new Error(error.message)
  return JSON.parse(await data.text())
}

async function writePopups(sb, list) {
  const store = sb.storage.from(BUCKET)
  const { error } = await store.upload(`popups-${Date.now()}.json`, Buffer.from(JSON.stringify(list)), { contentType: 'application/json' })
  if (error) throw new Error(error.message)
  // 바로 앞 판은 남긴다(그 사이 읽는 중인 화면이 있을 수 있다)
  const old = (await listFiles(store)).slice(2)
  if (old.length) await store.remove(old)
}

const imageName = (url) => (url ? url.split('/' + BUCKET + '/')[1] : '')

// 입력이 잘못되면 사용자에게 보일 문장을 돌려준다.
export function parsePopup(body) {
  const title = String(body.title || '').trim().slice(0, 80)
  const text = String(body.text || '').trim().slice(0, 1000)
  const link = String(body.link || '').trim().slice(0, 500)
  const start = String(body.start || '')
  const end = String(body.end || '')
  if (!title) return { error: '제목을 입력해주세요.' }
  if (link && !/^(https?:\/\/|\/(?!\/))/.test(link)) return { error: '링크는 https:// 나 / 로 시작해야 해요.' }
  if ((start && !DATE.test(start)) || (end && !DATE.test(end))) return { error: '날짜 형식이 맞지 않아요.' }
  if (start && end && start > end) return { error: '끝나는 날이 시작하는 날보다 빨라요.' }
  if (body.image && !IMG.test(body.image)) return { error: '이미지는 PNG·JPG·WEBP·GIF 만 올릴 수 있어요.' }
  if (body.image && body.image.length > 4_000_000) return { error: '이미지는 3MB 까지 올릴 수 있어요.' }
  return { popup: { title, text, link, start, end, on: body.on !== false } }
}

export async function savePopup(sb, body) {
  const { popup, error } = parsePopup(body)
  if (error) return { error }
  // 버킷은 처음 저장할 때 만든다(이미 있으면 오류가 나도 괜찮다 — 진짜 문제는 업로드에서 드러난다)
  await sb.storage.createBucket(BUCKET, { public: true })
  const list = await readPopups(sb)
  const old = body.id ? list.find((p) => p.id === body.id) : null
  if (body.id && !old) return { error: '팝업을 찾지 못했어요. 새로고침해주세요.' }
  const id = old?.id || 'pop_' + Date.now().toString(36)
  let image = body.removeImage ? '' : old?.image || ''
  if (body.image) {
    const [, ext, b64] = body.image.match(IMG)
    const name = `${id}-${Date.now()}.${ext === 'jpeg' ? 'jpg' : ext}`
    const { error: upErr } = await sb.storage.from(BUCKET).upload(name, Buffer.from(b64, 'base64'), { contentType: 'image/' + ext })
    if (upErr) throw new Error(upErr.message)
    image = sb.storage.from(BUCKET).getPublicUrl(name).data.publicUrl
  }
  const next = { id, ...popup, image }
  await writePopups(sb, old ? list.map((p) => (p.id === id ? next : p)) : [next, ...list])
  if (old?.image && old.image !== image) await sb.storage.from(BUCKET).remove([imageName(old.image)])
  return { popups: await readPopups(sb) }
}

export async function deletePopup(sb, id) {
  const list = await readPopups(sb)
  const old = list.find((p) => p.id === id)
  if (!old) return { error: '팝업을 찾지 못했어요. 새로고침해주세요.' }
  const next = list.filter((p) => p.id !== id)
  await writePopups(sb, next)
  if (old.image) await sb.storage.from(BUCKET).remove([imageName(old.image)])
  return { popups: next }
}
