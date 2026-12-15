// 수업 시간 순수 함수(브라우저·서버·node 시험 공용). 네트워크·DOM·시계 없음(시각은 인자로 받는다) → scripts/test-course-time.mjs 로 시험.
// 브라우저: <script src="/course-time.js"> → window.CourseTime / node·Next 서버: require 또는 default import.
// 시간 모양: data.startTime·endTime = "HH:MM"(24시간, 한국 시간). 없으면 시간 기능을 쓰지 않는 수업이다.
(function (root) {
  const DAY_NAMES = '일월화수목금토'
  const WORDS = { 한: 1, 두: 2, 세: 3, 네: 4, 다섯: 5, 여섯: 6, 일곱: 7, 여덟: 8, 아홉: 9, 열: 10, 열한: 11, 열두: 12 }
  // 한 시각: [오전/오후]? 숫자|한글수 + (시 [반|N분])? | HH:MM   → 그룹 4개(ampm, 숫자, 반/분, 콜론분)
  const T = '(오전|오후|아침|저녁|밤|낮)?\\s*(\\d{1,2}|열두|열한|열|다섯|여섯|일곱|여덟|아홉|한|두|세|네)\\s*(?:시(?:\\s*(반|\\d{1,2}\\s*분))?|:(\\d{2}))'
  const SEP = '\\s*(?:부터|~|〜|-|–|에서)\\s*'
  const NOTIME = /^\s*(없음|없어요|없어|시간\s*없이(\s*만들기)?|건너뛰기|건너뜀|패스)\s*[.!]?\s*$/
  const HM = /^([01]\d|2[0-3]):([0-5]\d)$/
  const pad = (n) => String(n).padStart(2, '0')
  const toMin = (hm) => { const m = HM.exec(hm || ''); return m ? +m[1] * 60 + +m[2] : null }

  // 그룹 → {min, ampm}. 방과후 수업이라 오전/오후가 없으면 1~6시는 오후, 7~11시는 오전, 12시는 정오, 13시 이상은 24시간으로 본다.
  function fromGroups(ap, num, half, colon) {
    let h = /^\d/.test(num) ? +num : WORDS[num]
    const m = colon != null ? +colon : half === '반' ? 30 : half ? parseInt(half, 10) : 0
    if (!(h >= 0 && h <= 23) || !(m >= 0 && m <= 59)) return null
    if (ap === '오전' || ap === '아침') h = h % 12
    else if (ap) h = h < 12 ? h + 12 : h
    else if (h >= 1 && h <= 6) h += 12
    return { min: h * 60 + m, ampm: !!ap }
  }
  const fmt = (min) => pad(Math.floor(min / 60)) + ':' + pad(min % 60)

  // 한 시각만 읽는다("3시 반"·"15:30"). 못 읽으면 null.
  function parseOneTime(text) {
    const g = new RegExp(T).exec(String(text || ''))
    const r = g && fromGroups(g[1], g[2], g[3], g[4])
    return r ? fmt(r.min) : null
  }

  // 글 속의 모든 "시작~종료"를 위치와 함께 찾는다. 종료가 시작 이하면 error:'order'.
  function findRanges(text) {
    const re = new RegExp(T + SEP + T, 'g'), s = String(text || ''), out = []
    let g
    while ((g = re.exec(s))) {
      const a = fromGroups(g[1], g[2], g[3], g[4]), b = fromGroups(g[5], g[6], g[7], g[8])
      if (!a || !b) continue
      let end = b.min
      if (!g[5] && end <= a.min && end < 12 * 60) end += 12 * 60   // "오후 6시~8시" 처럼 뒤에 오전/오후가 없으면 앞 시각 뒤로
      const o = { index: g.index, length: g[0].length, start: fmt(a.min), end: end < 24 * 60 ? fmt(end) : null }
      if (!o.end || end <= a.min) o.error = 'order'
      out.push(o)
    }
    return out
  }

  function validateTimes(start, end) {
    const a = toMin(start), b = toMin(end)
    if (a == null || b == null) return { ok: false, error: '시간은 14:30 같은 모양이어야 해요.' }
    if (b <= a) return { ok: false, error: '종료 시간이 시작 시간보다 늦어야 해요.' }
    return { ok: true }
  }
  const fmtRange = (s, e) => `${s}~${e}`

  // 말에서 반별 시간을 읽는다. sections 는 지금 알려진 반(없어도 됨). 반환:
  // {noTime:true} | {times:{'A반':{start,end} | '*':{start,end}}, error?} | {} (시간 말 없음)
  function assignTimes(text, sections) {
    const s = String(text || '')
    const ranges = findRanges(s)
    if (!ranges.length) return s.split('/').some((seg) => NOTIME.test(seg)) ? { noTime: true } : {}
    const bad = ranges.find((r) => r.error)
    if (bad) return { error: '종료 시간이 시작 시간보다 늦어야 해요.' }
    const times = {}
    let prevEnd = 0
    for (const r of ranges) {
      const labels = []
      for (const m of s.slice(prevEnd, r.index).matchAll(/([A-Da-d])\s*반/g)) { const l = m[1].toUpperCase() + '반'; if (!labels.includes(l)) labels.push(l) }
      if (labels.length) labels.forEach((l) => { times[l] = { start: r.start, end: r.end } })
      else if (ranges.length === 1) times['*'] = { start: r.start, end: r.end }
      else return { error: '시간이 여러 개예요. 반을 붙여 말씀해 주세요. (예: A반 2시~3시, B반 3시~4시)' }
      prevEnd = r.index + r.length
    }
    return { times }
  }
  const timeOf = (times, section) => (times && (times[section] || times['*'])) || null

  // ---- 지금 수업 ----
  function kstParts(now) {
    const d = new Date(now + 9 * 3600 * 1000)
    return { date: d.toISOString().slice(0, 10), day: DAY_NAMES[d.getUTCDay()], min: d.getUTCHours() * 60 + d.getUTCMinutes() }
  }
  const hasTime = (c) => validateTimes(c && c.startTime, c && c.endTime).ok
  const isClosed = (closed, school, date) => ((closed && closed[school]) || []).some((c) => (c && c.date ? c.date : c) === date)
  const courseLabel = (c) => `${c.school || ''} ${c.section || ''}`.trim() + (hasTime(c) ? `(${c.day || ''} ${fmtRange(c.startTime, c.endTime)})` : '')

  // courses: [{id, school, section, day, startTime?, endTime?}], closed: {학교: [날짜 또는 {date}]}
  // 반환 {match:[지금 수업(시작 10분 전 ~ 종료 10분 뒤)], noTime:[오늘 요일인데 시간 없는 수업], closed:[오늘 휴강인 수업]}
  function currentCourse(courses, now, closed) {
    const p = kstParts(now), out = { match: [], noTime: [], closed: [] }
    for (const c of courses || []) {
      if (c.day !== p.day) continue
      if (isClosed(closed, c.school, p.date)) { out.closed.push(c); continue }
      if (!hasTime(c)) { out.noTime.push(c); continue }
      if (p.min >= toMin(c.startTime) - 10 && p.min <= toMin(c.endTime) + 10) out.match.push(c)
    }
    return out
  }

  // 출석체크 말에서 학교·반을 말했는지(말했으면 말한 것이 우선) / 지난 날짜 말인지
  const schoolStem = (s) => String(s || '').replace(/(초등학교|초)$/, '')
  function mentionsCourse(text, courses) {
    const s = String(text || '')
    if (/[A-Da-d]\s*반/.test(s)) return true
    return (courses || []).some((c) => c.school && (s.includes(c.school) || (schoolStem(c.school).length >= 2 && s.includes(schoolStem(c.school)))))
  }
  const PAST = /어제|그제|그저께|엊그제|지난|\d+\s*월\s*\d+\s*일/

  // 출석체크용 자동 선택. 반환 {mode:'none'|'single'|'ask', course?, candidates?, note?}
  function pickAuto(text, courses, now, closed) {
    if (mentionsCourse(text, courses) || PAST.test(String(text || ''))) return { mode: 'none' }
    const cur = currentCourse(courses, now, closed)
    if (cur.match.length === 1) return { mode: 'single', course: cur.match[0] }
    if (cur.match.length > 1) return { mode: 'ask', candidates: cur.match }
    if (cur.noTime.length) return { mode: 'none', note: '시간이 없는 수업은 지금 수업으로 자동 선택하지 못해요. 학교와 반을 말씀해 주세요.' }
    return { mode: 'none' }
  }

  // ---- 먼저 말 걸기 ----
  // 시작 시각부터 10분 안 → 'start', 종료 5분 전부터 종료 전 → 'end'. fired: 이미 띄운 key 목록(하루 한 번).
  function dueNotices(courses, now, fired, closed) {
    const p = kstParts(now), done = new Set(fired || []), out = []
    for (const c of courses || []) {
      if (c.day !== p.day || !hasTime(c) || isClosed(closed, c.school, p.date)) continue
      const a = toMin(c.startTime), b = toMin(c.endTime)
      const add = (kind, text) => { const key = `${p.date}|${c.id}|${kind}`; if (!done.has(key)) out.push({ key, kind, course: c, text }) }
      if (p.min >= a && p.min < a + 10) add('start', `${courseLabel(c)} 출석 체크할까요? ("비서야, 전원 출석"처럼 말씀하세요)`)
      if (p.min >= b - 5 && p.min < b) add('end', `${courseLabel(c)} 일찍 나간 친구가 있나요? (조퇴는 "비서야, 민수 조퇴"라고 말씀하세요)`)
    }
    return out
  }

  // ---- 조퇴 메모 ----
  const MEMO_MAX = 200
  // 기존 메모를 지키며 "HH:MM 조퇴(사유)"를 덧붙인다. 같은 조퇴 문구가 있으면 그대로. 200자를 넘으면 사유부터 뺀다. 못 붙이면 null.
  function appendLeaveMemo(memo, time, reason) {
    const base = typeof memo === 'string' ? memo : ''
    const head = time ? `${time} 조퇴` : '조퇴'
    if (base.includes(head)) return base
    for (const add of reason ? [`${head}(${reason})`, head] : [head]) {
      const v = base ? `${base} / ${add}` : add
      if (v.length <= MEMO_MAX) return v
    }
    return null
  }

  const isTimeIntent = (t) => /시간\s*(등록|수정|변경|바꿔|바꾸|설정|입력|넣어)/.test(String(t || ''))

  const api = { isTimeIntent, parseOneTime, findRanges, validateTimes, fmtRange, assignTimes, timeOf, kstParts, hasTime, currentCourse, courseLabel, mentionsCourse, pickAuto, dueNotices, appendLeaveMemo, toMin, schoolStem, NOTIME }
  if (typeof module === 'object' && module.exports) module.exports = api
  else root.CourseTime = api
})(typeof self !== 'undefined' ? self : globalThis)
