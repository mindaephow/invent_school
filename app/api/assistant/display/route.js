// 선생님 "조립도 띄워줘"의 PC 전달: 폰에서 말하면 요청을 이 선생님 행(ivs_teachers.data.displayRequest)에 저장하고,
// "수업 화면 받기"를 켠 교실 PC 가 몇 초마다 GET 으로 확인해 그 조립도 화면으로 바뀐다. 새 표 없음, AI 호출 없음, 삭제 경로 없음.
//  POST { assemblyId, step }  → 받는 PC 가 최근(25초) 확인한 적이 있을 때만 저장. 없으면 저장하지 않고 안내.
//  GET  ?seen=<이미 실행한 요청 id> → { request | null }. 확인 시각(displayReceiverAt)도 남긴다(12초에 한 번만 쓴다).
// 읽기·쓰기 모두 로그인한 선생님 본인 행(id = 로그인 id)만 쓴다. 조립도 id 는 모양만 확인한다(없는 id 면 화면이 기본 화면으로 간다).
import { randomUUID } from 'node:crypto'
import AS from '../../../../public/assembly-show.js'
import { json, admin, requireTeacher, logUsage } from '../../../lib/assistant-server.mjs'

export const dynamic = 'force-dynamic'

async function readData(sb, teacherId) {
  const { data, error } = await sb.from('ivs_teachers').select('data').eq('id', teacherId).maybeSingle()
  return error || !data ? null : (data.data || {})
}
const writeData = (sb, teacherId, data) => sb.from('ivs_teachers').update({ data }).eq('id', teacherId)

export async function POST(request) {
  const sb = admin()
  const who = await requireTeacher(sb, request)
  if (who.error) return who.error
  let body
  try { body = await request.json() } catch { return json({ error: '잘못된 요청입니다.' }, 400) }
  const now = Date.now()
  const req = AS.makeRequest({ assemblyId: body?.assemblyId, step: body?.step, teacherId: who.teacherId, now, reqId: randomUUID() })
  if (!req) return json({ error: '조립도 정보가 올바르지 않아요.' }, 400)
  const data = await readData(sb, who.teacherId)
  if (!data) return json({ error: '선생님 정보를 불러오지 못했어요.' }, 500)
  if (!AS.receiverActive(data, now)) {
    return json({ ok: true, sent: false, message: '받을 PC 화면이 없어요. 교실 PC 에서 "수업 화면 받기"를 켜 주세요.' })
  }
  const { error } = await writeData(sb, who.teacherId, { ...data, displayRequest: req })
  if (error) return json({ error: '보내지 못했어요. 잠시 뒤 다시 해 주세요.' }, 500)
  await logUsage(sb, { teacher_id: who.teacherId, feature: 'assembly_show', status: 'ok' })
  return json({ ok: true, sent: true, message: '보냈어요. 몇 초 안에 PC 에 떠요.' })
}

export async function GET(request) {
  const sb = admin()
  const who = await requireTeacher(sb, request)
  if (who.error) return who.error
  const now = Date.now()
  const data = await readData(sb, who.teacherId)
  if (!data) return json({ request: null })
  const seen = new URL(request.url).searchParams.get('seen') || ''
  if (AS.shouldTouchReceiver(data, now)) await writeData(sb, who.teacherId, { ...data, displayReceiverAt: now })
  return json({ request: AS.pickRequest(data, { teacherId: who.teacherId, now, seenId: seen }) })
}
