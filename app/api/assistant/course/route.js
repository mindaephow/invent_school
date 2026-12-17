// 선생님 "수업개설 대화": 말로 수업(학교·요일·수업 이름·학기제/분기제·반)을 정하면 바로 ivs_courses 에 만든다(확인 단계 없음).
// POST { text, draft?, asking? }  — 서버는 상태를 들고 있지 않다. draft·asking 은 브라우저가 매번 돌려보낸다.
// 헤더: Authorization: Bearer <선생님 access_token>. 그 선생님 수업만 읽고 쓴다(모든 질의에 teacher_id 조건).
// 환경변수는 attendance/route.js 와 같다(AI_DAILY_LIMIT_PER_TEACHER 는 출석체크와 합산, 값이 다 모이면 AI 를 부르지 않는 턴도 있다).

import { callAi, parseAiJson, kstDate } from '../../../lib/attendance-assistant.mjs'
import { bigCourseNote } from '../../../lib/attendance-assistant.mjs'
import { courseTurn, planCourses, courseSummary, withReview } from '../../../lib/course-assistant.mjs'
import { json, admin, requireTeacher, countUsed, logUsage, failAi, aiConfigured, noteGemini, markChanged } from '../../../lib/assistant-server.mjs'

export const dynamic = 'force-dynamic'
export const maxDuration = 60

const MAX_INPUT = 500
const FEATURE = 'course_create'

export async function POST(request) {
  const sb = admin()
  const who = await requireTeacher(sb, request)
  if (who.error) return who.error
  const teacherId = who.teacherId

  let body
  try { body = await request.json() } catch { return json({ error: '잘못된 요청입니다.' }, 400) }
  const text = typeof body?.text === 'string' ? body.text.trim() : ''
  if (!text) return json({ error: '내용을 입력해 주세요.' }, 400)
  if (text.length > MAX_INPUT) return json({ error: `한 번에 ${MAX_INPUT}자까지 입력할 수 있어요.` }, 400)

  const env = process.env
  const today = kstDate()
  const limit = Math.max(1, parseInt(env.AI_DAILY_LIMIT_PER_TEACHER, 10) || 50)
  const used = await countUsed(sb, teacherId, ['attendance', FEATURE], today)
  let aiMeta = null, t0 = Date.now(), aiErr = null
  // AI 가 필요한 턴에서만 한도 확인·호출한다(courseTurn 이 필요할 때만 aiFn 을 부른다)
  const aiFn = async (prompt) => {
    if (!aiConfigured(env)) { aiErr = { code: 'ai_not_configured', message: 'AI 설정 안 됨', attempts: [] }; throw aiErr }
    if (used >= limit) { aiErr = { code: 'limit' }; throw aiErr }
    t0 = Date.now()
    try { aiMeta = await callAi(prompt, env) } catch (e) { aiErr = e; throw e }
    await noteGemini(sb, { teacher_id: teacherId, feature: FEATURE }, aiMeta)
    return parseAiJson(aiMeta.text)
  }
  let r
  try {
    r = await courseTurn({ text, draft: body.draft, asking: body.asking }, aiFn)
  } catch (e) {
    if (e.code === 'limit') {
      await logUsage(sb, { teacher_id: teacherId, feature: FEATURE, status: 'limit_blocked', input_chars: text.length })
      return json({ error: `오늘 AI 사용 한도(${limit}회)를 다 썼어요. 내일 다시 쓸 수 있어요. 수업 관리에서 직접 만드셔도 돼요.`, usage: { today: used, limit } }, 429)
    }
    return failAi(sb, e, { teacher_id: teacherId, feature: FEATURE, input_chars: text.length, latency_ms: Date.now() - t0 }, { today: used + 1, limit })
  }
  const usage = { today: used + (r.usedAi ? 1 : 0), limit }
  const log = (extra) => aiMeta && logUsage(sb, {
    teacher_id: teacherId, feature: FEATURE, provider: aiMeta.provider, model: aiMeta.model, key_index: aiMeta.keyIndex,
    fallback_used: aiMeta.fallbackUsed, input_chars: text.length, output_chars: aiMeta.text.length, tokens: aiMeta.tokens, latency_ms: Date.now() - t0, status: 'ok', ...extra,
  })

  if (r.cancelled) return json({ ok: true, cancelled: true, message: r.message, usage })
  if (!r.done) { await log({}); return json({ ok: true, done: false, draft: r.draft, asking: r.asking, message: r.message, usage }) }

  // 다 모였다 → 같은 학교·요일·이름·반이 있으면 건너뛰고 나머지를 만든다
  const { data: existing, error: eErr } = await sb.from('ivs_courses').select('id, data').eq('teacher_id', teacherId)
  if (eErr) return json({ error: '수업을 불러오지 못했어요.' }, 500)
  const plan = planCourses(r.draft, existing)
  let ids = []
  if (plan.create.length) {
    const now = Date.now()
    const { data: made, error: wErr } = await sb.from('ivs_courses').insert(plan.create.map((data) => ({ teacher_id: teacherId, data: { ...data, teacherId, createdAt: now } }))).select('id')
    ids = (made || []).map((x) => x.id)
    if (wErr) {
      await log({ status: 'error', error_message: 'save_failed ' + (wErr.code || '') })
      return json({ error: '저장하지 못했어요. 잠시 뒤 다시 해 주세요.' }, 500)
    }
  }
  await log({ students_total: r.draft.sections.length, students_saved: plan.create.length })
  if (plan.create.length) await markChanged(sb, teacherId, { kind: 'course' })
  return json({ ok: true, done: true, message: plan.create.length ? withReview(courseSummary(r.draft, plan.create, plan.skipped)) + bigCourseNote(plan.create.length) : courseSummary(r.draft, plan.create, plan.skipped), courseIds: ids, created: plan.create.length, skipped: plan.skipped.length, usage })
}
