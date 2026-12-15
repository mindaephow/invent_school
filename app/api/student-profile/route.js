import { createClient } from '@supabase/supabase-js'
import crypto from 'crypto'

// 학부모가 학생 접속 화면에서 답하는 안내·귀가 정보. 학생은 자기 행을 읽기만 할 수 있어, 서버가 토큰으로 본인을 확인하고
// 허용한 항목만 검사해서 적는다(선생님이 적은 특이사항 notes 등 다른 항목은 건드리지 않는다).
// POST { contactVia:['sms','kakao','push'], phone, goHomeMethod, earlyLeave:{on,time}, careType, parentNote }
// 헤더: Authorization: Bearer <학생 access_token>
export const dynamic = 'force-dynamic'

const VIA = ['sms', 'kakao', 'push']
const clean = (v, n) => String(v == null ? '' : v).replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, n)

export async function POST(request) {
  const token = (request.headers.get('authorization') || '').replace(/^Bearer /, '')
  if (!token) return Response.json({ error: 'unauthorized' }, { status: 401 })
  const sb = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY, { auth: { autoRefreshToken: false, persistSession: false } })
  const { data: auth, error: authError } = await sb.auth.getUser(token)
  if (authError || !auth?.user) return Response.json({ error: 'unauthorized' }, { status: 401 })
  if (auth.user.app_metadata?.role !== 'student') return Response.json({ error: '학생 계정만 쓸 수 있어요.' }, { status: 403 })
  const body = await request.json().catch(() => ({}))

  // 보호자 메뉴 잠금(숫자 4자리). 코드는 서버만 아는 키로 해시해 저장하므로 아이가 값을 읽어도 코드를 알 수 없다.
  // { guard: { action: 'set', code } } 처음 한 번 / { guard: { action: 'verify', code } } 열기. 5번 틀리면 10분 잠긴다.
  // shortcut: 화면 잠금이다(데이터 자체는 아이 계정으로 읽힐 수 있다). 완전한 분리가 필요하면 학부모 전용 계정으로 나눈다.
  if (body.guard) {
    const g = body.guard
    const code = String(g.code || '')
    if (!/^\d{4}$/.test(code)) return Response.json({ error: '숫자 4자리를 넣어 주세요.' }, { status: 400 })
    const { data: me } = await sb.from('ivs_students').select('id, data').eq('user_id', auth.user.id).maybeSingle()
    if (!me) return Response.json({ error: 'not found' }, { status: 404 })
    const key = crypto.hkdfSync('sha256', process.env.SUPABASE_SERVICE_ROLE_KEY, 'invent-school', 'parent-guard', 32)
    const hash = crypto.createHmac('sha256', Buffer.from(key)).update(me.id + ':' + code).digest('hex')
    const pg = me.data?.parentGuard
    if (g.action === 'set') {
      if (pg?.h) return Response.json({ error: '이미 정해져 있어요. 선생님께 초기화를 요청해 주세요.' }, { status: 409 })
      const { error: e3 } = await sb.from('ivs_students').update({ data: { ...me.data, parentGuard: { h: hash, setAt: Date.now(), noticeAt: Date.now(), fail: 0, lockUntil: 0 } } }).eq('id', me.id)
      if (e3) return Response.json({ error: e3.message }, { status: 500 })
      return Response.json({ ok: true })
    }
    if (!pg?.h) return Response.json({ error: 'not set' }, { status: 404 })
    if (pg.lockUntil && pg.lockUntil > Date.now()) return Response.json({ error: '여러 번 틀려서 잠시 잠겼어요. 10분 뒤 다시 해 주세요.' }, { status: 429 })
    const ok = pg.h.length === hash.length && crypto.timingSafeEqual(Buffer.from(pg.h), Buffer.from(hash))
    const fail = ok ? 0 : (pg.fail || 0) + 1
    await sb.from('ivs_students').update({ data: { ...me.data, parentGuard: { ...pg, fail: fail >= 5 ? 0 : fail, lockUntil: fail >= 5 ? Date.now() + 10 * 60 * 1000 : 0 } } }).eq('id', me.id)
    if (!ok) return Response.json({ error: fail >= 5 ? '5번 틀려서 10분 잠겼어요.' : `번호가 달라요. (${fail}/5)` }, { status: 401 })
    return Response.json({ ok: true })
  }

  // 내 수업 정보(읽기 전용): 학생은 수업 표를 직접 못 읽어서 서버가 대신 알려 준다. { info: true }
  if (body.info) {
    const { data: me } = await sb.from('ivs_students').select('course_id, data').eq('user_id', auth.user.id).maybeSingle()
    if (!me) return Response.json({ error: 'not found' }, { status: 404 })
    const { data: c } = await sb.from('ivs_courses').select('data').eq('id', me.course_id).maybeSingle()
    const cd = c?.data || {}
    return Response.json({ school: cd.school || '', name: cd.name || '', section: cd.section || '', day: cd.day || '', startTime: cd.startTime || '', endTime: cd.endTime || '', place: cd.place || '', emergencyPhone: cd.emergencyPhone || '', grade: me.data?.grade || '', classLabel: me.data?.classLabel || '', number: me.data?.number || '' })
  }

  // 상담 요청: 학부모가 선생님께 남긴다. 최근 10개만 둔다. { consult: { text, way } }
  if (body.consult) {
    const text = clean(body.consult.text, 300)
    if (!text) return Response.json({ error: '상담할 내용을 적어 주세요.' }, { status: 400 })
    const way = ['전화', '문자', '방문'].includes(body.consult.way) ? body.consult.way : '전화'
    const { data: me } = await sb.from('ivs_students').select('id, data').eq('user_id', auth.user.id).maybeSingle()
    if (!me) return Response.json({ error: 'not found' }, { status: 404 })
    const consults = [{ id: 'c' + Date.now(), text, way, createdAt: Date.now(), doneAt: null }, ...(me.data?.consults || [])].slice(0, 10)
    const { error: e2 } = await sb.from('ivs_students').update({ data: { ...me.data, consults } }).eq('id', me.id)
    if (e2) return Response.json({ error: e2.message }, { status: 500 })
    return Response.json({ ok: true, consults })
  }

  const contactVia = [...new Set((Array.isArray(body.contactVia) ? body.contactVia : []).filter((v) => VIA.includes(v)))]
  const phone = clean(body.phone, 20)
  if (phone && !/^[0-9+\-\s]{7,20}$/.test(phone)) return Response.json({ error: '전화번호는 숫자와 - 만 적어 주세요.' }, { status: 400 })
  if (contactVia.some((v) => v === 'sms' || v === 'kakao') && !phone) return Response.json({ error: '문자·카카오톡으로 받으려면 번호를 적어 주세요.' }, { status: 400 })
  const early = body.earlyLeave && body.earlyLeave.on ? { on: true, time: /^([01]\d|2[0-3]):[0-5]\d$/.test(String(body.earlyLeave.time || '')) ? body.earlyLeave.time : '' } : { on: false, time: '' }
  const emergencyContacts = (Array.isArray(body.emergencyContacts) ? body.emergencyContacts : []).slice(0, 3)
    .map((c) => ({ rel: clean(c && c.rel, 10), phone: clean(c && c.phone, 20) })).filter((c) => c.phone)
  if (emergencyContacts.some((c) => !/^[0-9+\-\s]{7,20}$/.test(c.phone))) return Response.json({ error: '긴급 전화번호는 숫자와 - 만 적어 주세요.' }, { status: 400 })
  // 학생 기본 정보(이름·학년·반·번호): 학부모가 바로잡을 수 있다. 이름은 비울 수 없다.
  const si = body.student || null
  const idPatch = {}
  if (si) {
    const name = clean(si.name, 20)
    if (!name) return Response.json({ error: '학생 이름을 적어 주세요.' }, { status: 400 })
    idPatch.name = name
    idPatch.grade = clean(si.grade, 3).replace(/[^0-9]/g, '')
    idPatch.classLabel = clean(si.classLabel, 4).replace(/[^0-9a-zA-Z가-힣]/g, '')
    idPatch.number = clean(si.number, 4).replace(/[^0-9]/g, '')
  }
  const patch = {
    ...idPatch,
    emergencyContacts,
    contactVia, phone,
    goHomeMethod: clean(body.goHomeMethod, 40),
    earlyLeave: early,
    careType: clean(body.careType, 20) || '일반',
    parentNote: clean(body.parentNote, 300),
    parentAnsweredAt: Date.now(),
  }

  const { data: rows, error } = await sb.from('ivs_students').select('id, data').eq('user_id', auth.user.id)
  if (error) return Response.json({ error: error.message }, { status: 500 })
  const row = rows && rows[0]
  if (!row) return Response.json({ error: 'not found' }, { status: 404 })
  // 바뀐 항목을 적어 둔다 → 선생님 출석부에 '🔄 학부모 변경'으로 보이고, 선생님이 열어 보면 지워진다.
  const LABELS = { name: '이름', grade: '학년', classLabel: '반', number: '번호', phone: '번호', contactVia: '안내 방법', goHomeMethod: '귀가 방법', earlyLeave: '일찍 귀가', careType: '상태', emergencyContacts: '긴급 연락처', parentNote: '전할 말' }
  const changed = Object.keys(LABELS).filter((k) => k in patch && JSON.stringify(patch[k] ?? '') !== JSON.stringify(row.data[k] ?? (k === 'earlyLeave' ? { on: false, time: '' } : '')) && !(Array.isArray(patch[k]) && !patch[k].length && !(row.data[k] || []).length))
  const prev = row.data.parentChange && !row.data.parentChange.seenAt ? row.data.parentChange.labels || [] : []
  const labels = [...new Set([...prev, ...(row.data.parentAnsweredAt ? [] : ['처음 입력']), ...changed.map((k) => LABELS[k])])]
  const parentChange = labels.length ? { at: Date.now(), labels, seenAt: null } : row.data.parentChange
  // shortcut: 읽고-고치기라 같은 순간 선생님이 고치면 한쪽이 덮일 수 있다(messages 라우트와 같은 방식).
  const { error: saveError } = await sb.from('ivs_students').update({ data: { ...row.data, ...patch, parentChange } }).eq('id', row.id)
  if (saveError) return Response.json({ error: saveError.message }, { status: 500 })
  return Response.json({ ok: true, saved: patch })
}
