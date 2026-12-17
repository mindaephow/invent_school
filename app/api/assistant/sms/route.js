// 문자 자동 발송(솔라피). 키가 없으면 enabled:false 라 화면은 지금처럼 "내 문자 앱으로 열기"만 쓴다.
// GET  → { enabled, dayLimit, today }   POST { to, text } → { ok, left }
// 환경변수: SOLAPI_API_KEY, SOLAPI_API_SECRET, SOLAPI_SENDER(솔라피에 등록·승인된 발신번호), SMS_LIMIT_DAY(선생님당 하루 건수, 기본 30)
import crypto from 'crypto'
import { kstDate } from '../../../lib/attendance-assistant.mjs'
import { json, admin, requireTeacher, logUsage } from '../../../lib/assistant-server.mjs'

export const dynamic = 'force-dynamic'
export const maxDuration = 30

const configured = () => !!(process.env.SOLAPI_API_KEY && process.env.SOLAPI_API_SECRET && process.env.SOLAPI_SENDER)
const dayLimit = () => { const n = parseInt(process.env.SMS_LIMIT_DAY, 10); return Number.isFinite(n) && n > 0 ? n : 30 }
async function sentToday(sb, teacherId) {
  const start = new Date(kstDate() + 'T00:00:00+09:00').toISOString()
  const { count } = await sb.from('ivs_ai_usage').select('id', { count: 'exact', head: true }).eq('teacher_id', teacherId).eq('feature', 'sms').eq('status', 'ok').gte('created_at', start)
  return count || 0
}

export async function GET(request) {
  const sb = admin()
  const who = await requireTeacher(sb, request)
  if (who.error) return who.error
  return json({ enabled: configured(), dayLimit: dayLimit(), today: configured() ? await sentToday(sb, who.teacherId) : 0 })
}

export async function POST(request) {
  const sb = admin()
  const who = await requireTeacher(sb, request)
  if (who.error) return who.error
  if (!configured()) return json({ error: '문자 자동 발송이 아직 설정되지 않았어요. 내 문자 앱으로 열기를 써 주세요.' }, 503)
  let body
  try { body = await request.json() } catch { return json({ error: '잘못된 요청입니다.' }, 400) }
  const to = String(body?.to || '').replace(/[^0-9]/g, '')
  const text = String(body?.text || '').trim()
  if (!/^01[0-9]{8,9}$/.test(to)) return json({ error: '받는 번호가 올바르지 않아요(휴대폰 번호만 가능).' }, 400)
  if (!text || text.length > 1000) return json({ error: '문구는 1~1000자로 적어 주세요.' }, 400)
  const used = await sentToday(sb, who.teacherId)
  if (used >= dayLimit()) { await logUsage(sb, { teacher_id: who.teacherId, feature: 'sms', status: 'limit_blocked' }); return json({ error: `오늘 문자 발송 한도(${dayLimit()}건)를 다 썼어요. 내일 다시 보내거나 내 문자 앱으로 열기를 써 주세요.` }, 429) }
  const date = new Date().toISOString(), salt = crypto.randomBytes(16).toString('hex')
  const signature = crypto.createHmac('sha256', process.env.SOLAPI_API_SECRET).update(date + salt).digest('hex')
  try {
    const res = await fetch('https://api.solapi.com/messages/v4/send', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `HMAC-SHA256 apiKey=${process.env.SOLAPI_API_KEY}, date=${date}, salt=${salt}, signature=${signature}` },
      body: JSON.stringify({ message: { to, from: String(process.env.SOLAPI_SENDER).replace(/[^0-9]/g, ''), text } }),
    })
    const r = await res.json().catch(() => ({}))
    if (!res.ok) { await logUsage(sb, { teacher_id: who.teacherId, feature: 'sms', status: 'error', error_message: r.errorCode || String(res.status) }); return json({ error: '문자를 보내지 못했어요: ' + (r.errorMessage || res.status) }, 502) }
    await logUsage(sb, { teacher_id: who.teacherId, feature: 'sms', status: 'ok', input_chars: text.length })
    return json({ ok: true, left: dayLimit() - used - 1 })
  } catch (e) {
    await logUsage(sb, { teacher_id: who.teacherId, feature: 'sms', status: 'error', error_message: 'network' })
    return json({ error: '문자 서버에 연결하지 못했어요. 잠시 뒤 다시 해 주세요.' }, 502)
  }
}
