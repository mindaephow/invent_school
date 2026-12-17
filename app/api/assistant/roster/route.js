// 선생님 "명단등록": 수업을 말로 정하고(학교·반) 사진 또는 엑셀 명단을 올리면 ivs_students 에 학생을 만든다(확인 단계 없음).
// POST { text }                         → 수업 정하기: {status:'ok', courseId, label} 또는 {status:'ask', message}
// POST { courseId, rows:[...] }          → 엑셀: 화면이 읽은 행(rowToStudent 결과)을 검증해 저장. AI 를 부르지 않는다.
// POST { courseId, images:[dataURL...] } → 사진: AI(Gemini → Claude Haiku)가 이름을 읽고 서버가 검증해 저장.
// 로그인 계정·QR 은 여기서 만들지 않는다. 화면이 저장 뒤 기존 issueAccountsFor() 를 부른다(학생 추가와 같은 흐름).
// 환경변수: 공통(attendance/route.js) + AI_DAILY_LIMIT_PHOTO_PER_TEACHER(사진 하루 한도, 기본 10).
// 사용 기록에는 이름·사진·원문을 남기지 않는다. 사진·이름은 읽는 동안 외부 AI(Gemini/Claude)로 전송된다.

import { callAi, parseAiJson, kstDate } from '../../../lib/attendance-assistant.mjs'
import { validateRoster, rosterSummary, buildRosterPrompt, checkImages, resolveCourse, pickCourse, studentData, MAX_ROSTER } from '../../../lib/roster-assistant.mjs'
import { withReview } from '../../../lib/course-assistant.mjs'
import { json, admin, requireTeacher, countUsed, logUsage, failAi, aiConfigured, noteGemini, markChanged } from '../../../lib/assistant-server.mjs'

export const dynamic = 'force-dynamic'
export const maxDuration = 60

const MAX_ROWS = 300

export async function POST(request) {
  const sb = admin()
  const who = await requireTeacher(sb, request)
  if (who.error) return who.error
  const teacherId = who.teacherId

  if (Number(request.headers.get('content-length') || 0) > 4_400_000) return json({ error: '올린 파일이 너무 커요. 사진 장수를 줄여 주세요.' }, 413)
  let body
  try { body = await request.json() } catch { return json({ error: '잘못된 요청입니다.' }, 400) }

  const { data: cs, error: cErr } = await sb.from('ivs_courses').select('id, data').eq('teacher_id', teacherId)
  if (cErr) return json({ error: '수업을 불러오지 못했어요.' }, 500)
  const courses = (cs || []).map((c) => ({ id: c.id, school: c.data?.school, section: c.data?.section, day: c.data?.day, name: c.data?.name }))

  // 1) 수업 정하기
  if (typeof body?.text === 'string' && !body.courseId) {
    if (!courses.length) return json({ error: '등록된 수업이 없어요. 먼저 수업을 만들어 주세요.' }, 400)
    const r = resolveCourse(courses, body.text.slice(0, 500))
    return json(r.status === 'ok' ? { ok: true, status: 'ok', courseId: r.course.id, label: r.label } : { ok: true, status: 'ask', message: r.message })
  }

  // 2) 등록: 수업 id 는 이 선생님 수업 목록 안에서만 인정
  const course = pickCourse(courses, body?.courseId)
  if (!course) return json({ error: '이 수업을 찾을 수 없어요.' }, 403)
  const label = `${course.school || ''} ${course.section || ''}`.trim()
  const { data: ss, error: sErr } = await sb.from('ivs_students').select('data').eq('course_id', course.id)
  if (sErr) return json({ error: '학생을 불러오지 못했어요.' }, 500)
  const existingNames = (ss || []).map((s) => ({ name: s.data?.name, number: s.data?.number }))

  const today = kstDate()
  let rows, mode, rowsRead, ai = null, t0 = Date.now(), photoUsed = 0, photoLimit = 0
  if (Array.isArray(body.rows)) {
    mode = 'excel'
    if (body.rows.length > MAX_ROWS) return json({ error: `엑셀은 ${MAX_ROWS}줄까지 읽을 수 있어요.` }, 400)
    rows = body.rows; rowsRead = rows.length
  } else {
    mode = 'photo'
    const ck = checkImages(body.images)
    if (ck.error) return json({ error: ck.error }, 400)
    const env = process.env
    if (!aiConfigured(env)) return json({ error: 'AI 설정 안 됨 — 본사에 문의해 주세요.' }, 503)
    photoLimit = Math.max(1, parseInt(env.AI_DAILY_LIMIT_PHOTO_PER_TEACHER, 10) || 10)
    photoUsed = await countUsed(sb, teacherId, ['roster_photo'], today)
    if (photoUsed >= photoLimit) {
      await logUsage(sb, { teacher_id: teacherId, feature: 'roster_photo', status: 'limit_blocked' })
      return json({ error: `오늘 사진 읽기 한도(${photoLimit}회)를 다 썼어요. 엑셀로 올리거나 내일 다시 해 주세요.`, usage: { today: photoUsed, limit: photoLimit } }, 429)
    }
    try {
      ai = await callAi({ ...buildRosterPrompt(ck.images.length), images: ck.images, maxTokens: 4000 }, env)
    } catch (e) {
      return failAi(sb, e, { teacher_id: teacherId, feature: 'roster_photo', input_chars: 0, latency_ms: Date.now() - t0 }, { today: photoUsed + 1, limit: photoLimit })
    }
    await noteGemini(sb, { teacher_id: teacherId, feature: 'roster_photo' }, ai)
    const j = parseAiJson(ai.text)
    rows = Array.isArray(j?.students) ? j.students : []
    rowsRead = rows.length
  }

  const v = validateRoster(rows, existingNames)
  const usageLog = (extra) => logUsage(sb, mode === 'photo'
    ? { teacher_id: teacherId, feature: 'roster_photo', provider: ai.provider, model: ai.model, key_index: ai.keyIndex, fallback_used: ai.fallbackUsed, output_chars: ai.text.length, tokens: ai.tokens, latency_ms: Date.now() - t0, students_total: rowsRead, ...extra }
    : { teacher_id: teacherId, feature: 'roster_excel', status: 'ok', students_total: rowsRead, ...extra })
  if (v.tooMany) { await usageLog({ status: 'unresolved', students_unresolved: rowsRead }); return json({ error: `한 번에 ${MAX_ROSTER}명까지만 등록할 수 있어요. 나눠서 올려 주세요.` }, 400) }
  let ids = []
  if (v.add.length) {
    const now = Date.now()
    const { data: made, error: wErr } = await sb.from('ivs_students').insert(v.add.map((s) => ({ course_id: course.id, data: studentData(s, course.id, now) }))).select('id')
    ids = (made || []).map((x) => x.id)
    if (wErr) { await usageLog({ status: 'error', error_message: 'save_failed ' + (wErr.code || '') }); return json({ error: '저장하지 못했어요. 잠시 뒤 다시 해 주세요.' }, 500) }
  }
  const skippedN = v.dup.length + v.bad + v.unsure
  await usageLog({ status: skippedN ? 'unresolved' : 'ok', students_saved: v.add.length, students_unresolved: skippedN })
  if (v.add.length) await markChanged(sb, teacherId, { kind: 'roster', studentIds: ids })
  const message = v.add.length ? withReview(rosterSummary(label, v, mode, rowsRead)) : skippedN ? rosterSummary(label, v, mode, rowsRead) : '읽은 이름이 없어요. 사진을 더 선명하게 찍어 다시 올려 주세요.'
  return json({ ok: true, message, courseId: course.id, studentIds: ids, saved: v.add.length, skippedDup: v.dup.length, skippedBad: v.bad, unsure: v.unsure, usage: mode === 'photo' ? { today: photoUsed + 1, limit: photoLimit } : null })
}
