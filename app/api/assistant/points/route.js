// 선생님 AI 포인트 조회(AI 호출·기록 없음). GET → { usage: { today, limit, month, monthLimit, monthLeft } }
// GET ?month=YYYY-MM → { days: { 'YYYY-MM-DD': 그날 쓴 포인트 }, items: [{ date, time, feature, pts }] } (출석부 달력 표시·날짜별 내역용)
import { kstDate } from '../../../lib/attendance-assistant.mjs'
import { json, admin, requireTeacher, pointStatus, pointUsage, pointDays } from '../../../lib/assistant-server.mjs'

export const dynamic = 'force-dynamic'

export async function GET(request) {
  const sb = admin()
  const who = await requireTeacher(sb, request, { ai: 'peek' })
  if (who.error) return who.error
  const ym = new URL(request.url).searchParams.get('month')
  if (ym) return /^\d{4}-(0[1-9]|1[0-2])$/.test(ym) ? json(await pointDays(sb, who.teacherId, ym)) : json({ error: '월 형식이 올바르지 않아요.' }, 400)
  return json({ usage: pointUsage(await pointStatus(sb, who.teacherId, kstDate(), process.env, who)) })
}
