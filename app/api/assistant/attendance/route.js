// 선생님 "출석체크 대화": 말로 쓴 출석을 AI 가 표로 바꾸고, 검증한 뒤 바로 ivs_records 에 저장한다.
// POST { text }  헤더: Authorization: Bearer <선생님 access_token>
// 서버에서 로그인 선생님을 확인하고, 그 선생님의 수업·학생만 읽고 쓴다(service key 를 쓰지만 모든 질의에 teacher_id 조건).
// 환경변수: SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, GEMINI_API_KEYS(쉼표), GEMINI_MODEL, ANTHROPIC_API_KEY, ANTHROPIC_MODEL,
//           AI_POINT_LIMIT_MONTH(기본 300)·AI_POINT_LIMIT_DAY(기본 60) — 기능별 포인트(assistant-server.mjs POINT_COST), AI_LOG_TEXT(1 이면 입력 원문을 서버 로그에 남김, 기본 꺼짐)
// 사용 기록(ivs_ai_usage)에는 입력 원문·학생 이름·키 값을 남기지 않는다.

import CT from '../../../../public/course-time.js'
import { buildRoster, buildPrompt, parseAiJson, resolveAi, mergeRecord, leaveSkip, summarize, callAi, kstDate, bigChangeNote } from '../../../lib/attendance-assistant.mjs'
import { attendanceUndoItem } from '../../../lib/undo-assistant.mjs'
import { json, admin, requireTeacher, POINT_COST, pointStatus, pointBlock, pointUsage, logUsage, failAi, aiConfigured, noteGemini, markChanged } from '../../../lib/assistant-server.mjs'

export const dynamic = 'force-dynamic'
export const maxDuration = 60

const MAX_INPUT = 1000

export async function POST(request) {
  const sb = admin()
  const who = await requireTeacher(sb, request, { ai: true })
  if (who.error) return who.error
  const teacherId = who.teacherId

  let body
  try { body = await request.json() } catch { return json({ error: '잘못된 요청입니다.' }, 400) }
  const text = typeof body?.text === 'string' ? body.text.trim() : ''
  if (!text) return json({ error: '출석 내용을 입력해 주세요.' }, 400)
  if (text.length > MAX_INPUT) return json({ error: `한 번에 ${MAX_INPUT}자까지 입력할 수 있어요.` }, 400)

  const env = process.env
  if (!aiConfigured(env)) return json({ error: 'AI 설정 안 됨 — 본사에 문의해 주세요.' }, 503)

  const today = kstDate()
  const st = await pointStatus(sb, teacherId, today, env, who)
  const blocked = pointBlock(st, POINT_COST.attendance, ' 출석부에서 직접 체크하셔도 돼요.')
  if (blocked) {
    await logUsage(sb, { teacher_id: teacherId, status: 'limit_blocked', input_chars: text.length })
    return json({ error: blocked, usage: pointUsage(st) }, 429)
  }

  // 이 선생님의 수업·학생만 (AI 에는 코드·학교·반·이름·번호만 보낸다)
  const { data: cs, error: cErr } = await sb.from('ivs_courses').select('id, data').eq('teacher_id', teacherId)
  if (cErr) return json({ error: '수업을 불러오지 못했어요.' }, 500)
  if (!cs?.length) return json({ error: '등록된 수업이 없어요.' }, 400)
  const { data: ss, error: sErr } = await sb.from('ivs_students').select('id, course_id, data').in('course_id', cs.map((c) => c.id))
  if (sErr) return json({ error: '학생을 불러오지 못했어요.' }, 500)
  const num = (s) => parseInt(String(s.data?.number ?? '').replace(/\D/g, ''), 10) || 0
  const courses = cs.map((c) => ({
    id: c.id, school: c.data?.school, section: c.data?.section || c.data?.name, day: c.data?.day, startTime: c.data?.startTime, endTime: c.data?.endTime,
    students: (ss || []).filter((s) => s.course_id === c.id).sort((a, b) => num(a) - num(b)).map((s) => ({ id: s.id, name: s.data?.name, number: s.data?.number })),
  }))
  // 학교·반을 말하지 않았으면 서버 시계(한국 시간)로 "지금 수업"을 정한다. 말했으면 말한 것이 우선(전체 수업에서 AI 가 찾는다).
  const nowMs = Date.now()
  const schools = [...new Set(courses.map((c) => c.school).filter(Boolean))]
  const closed = {}
  if (schools.length) {
    const { data: cal } = await sb.from('ivs_school_calendars').select('data').eq('teacher_id', teacherId).in('data->>school', schools)
    ;(cal || []).forEach((x) => { if (x.data?.school) closed[x.data.school] = x.data.closedDates || [] })
  }
  const auto = CT.pickAuto(text, courses, nowMs, closed)
  if (auto.mode === 'ask') return json({ ok: true, saved: 0, unresolved: [], message: `지금 시간에 수업이 여러 개예요: ${auto.candidates.map(CT.courseLabel).join(' / ')}. 학교와 반을 함께 말씀해 주세요.`, usage: pointUsage(st) })
  const picked = auto.mode === 'single' ? auto.course : null
  const roster = buildRoster(picked ? courses.filter((c) => c.id === picked.id) : courses)
  const prompt = buildPrompt(roster, text, today)
  if (env.AI_LOG_TEXT === '1') console.log('ai-attendance input', text)

  const t0 = Date.now()
  let ai
  try {
    ai = await callAi(prompt, env)
  } catch (e) {
    return failAi(sb, e, { teacher_id: teacherId, input_chars: text.length, latency_ms: Date.now() - t0 }, pointUsage(st, POINT_COST.attendance))
  }

  await noteGemini(sb, { teacher_id: teacherId }, ai)
  const kp = CT.kstParts(nowMs)
  const r = resolveAi(parseAiJson(ai.text), roster, today, `${String(Math.floor(kp.min / 60)).padStart(2, '0')}:${String(kp.min % 60).padStart(2, '0')}`)

  // 기존 기록을 읽어 말한 필드만 덮는다
  const ids = r.items.map((i) => i.studentId)
  const existing = {}
  if (ids.length) {
    const { data: recs } = await sb.from('ivs_records').select('student_id, data').eq('date', r.date).in('student_id', ids)
    ;(recs || []).forEach((x) => { existing[x.student_id] = x.data })
  }
  const now = Date.now()
  const rows = [], saved = [], undoItems = [], skipLeave = []
  const nameOf = new Map(courses.flatMap((c) => c.students.map((s) => [s.id, s.name])))
  for (const it of r.items) {
    const data = mergeRecord(it, r.date, existing[it.studentId], now)
    if (!data) {
      const why = leaveSkip(it, existing[it.studentId])
      if (why) skipLeave.push(`${nameOf.get(it.studentId) || '학생'}(${why === 'absent' ? '결석으로 기록돼 있어 조퇴를 적지 않았어요' : '메모가 길어 조퇴를 적지 못했어요'})`)
      continue
    }
    rows.push({ course_id: it.courseId, student_id: it.studentId, date: r.date, data })
    saved.push(it)
    undoItems.push(attendanceUndoItem(it, data, existing[it.studentId]))
  }
  if (rows.length) {
    const { error: wErr } = await sb.from('ivs_records').upsert(rows, { onConflict: 'student_id,date' })
    if (wErr) {
      await logUsage(sb, { teacher_id: teacherId, provider: ai.provider, model: ai.model, key_index: ai.keyIndex, status: 'error', fallback_used: ai.fallbackUsed, input_chars: text.length, output_chars: ai.text.length, latency_ms: Date.now() - t0, error_message: 'save_failed ' + (wErr.code || '') })
      return json({ error: '저장하지 못했어요. 잠시 뒤 다시 해 주세요.' }, 500)
    }
  }

  const unresolved = [...r.unresolved, ...skipLeave]
  await logUsage(sb, {
    teacher_id: teacherId, provider: ai.provider, model: ai.model, key_index: ai.keyIndex,
    status: unresolved.length ? 'unresolved' : 'ok', fallback_used: ai.fallbackUsed,
    input_chars: text.length, output_chars: ai.text.length, tokens: ai.tokens, latency_ms: Date.now() - t0,
    students_total: r.items.length + unresolved.length, students_saved: saved.length, students_unresolved: unresolved.length,
  })
  const usage = pointUsage(st, POINT_COST.attendance)
  if (saved.length) await markChanged(sb, teacherId, { kind: 'attendance', studentIds: saved.map((s) => s.studentId) })
  return json({ ok: true, message: (picked && saved.length ? `${CT.courseLabel(picked)}으로 ` : '') + summarize(saved, unresolved, r.date, usage) + (picked && !saved.length ? ` (${CT.courseLabel(picked)} 수업으로 정했어요)` : '') + (auto.note ? ' ' + auto.note : '') + bigChangeNote(saved, roster), undo: saved.length ? { kind: 'attendance', date: r.date, items: undoItems } : null, date: r.date, courseIds: [...new Set(saved.map((s) => s.courseId))], saved: saved.length, unresolved, usage })
}
