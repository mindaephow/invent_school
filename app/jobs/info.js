// 첨부 서류 글자에서 강사에게 중요한 조건을 찾는다. 자동으로 읽은 것이라 화면에는 '서류에서 읽음'으로 표시한다.
import { SUBJECTS } from './subjects'

export const VERSION = 13 // 뽑는 항목이 바뀌면 올린다. 옛 것은 다시 읽는다.

const MONEY = /(?<![\d,])\d{2,3},\d{3}(?![\d,])/g
const DAY = /(^|[\s|(,·])[월화수목금토](요일)?($|[\s|),~/·:])/
const DAYS = /(?<![가-힣\d])[월화수목금토](?![가-힣])/g
const SAMPLE = /예시|보험|벌금|과태료|예산|개인정보/
// 금액 앞에 붙은 단위. 학생이 내는 수강료와 차시당 강사료는 전혀 다른 돈이라 나눈다.
const PER_STUDENT = /(?:\d+\s?(?:회|주)\s?기준[^,|]{0,10}?|1\s?명\s?당\s?)(\d{2,3},\d{3})/g
const PER_CLASS = /(?:차시|시간|1일|1회)\s?(?:\([^)]*\)\s?)?(?:당|기준)[^|]{0,12}?(\d{2,3},\d{3})/g
const num = (s) => Number(s.replace(',', ''))
const sorted = (set) => [...set].sort((a, b) => a - b)

// 수강신청 안내장의 "시간표 및 수강료" 표. 한글(hwp)은 칸이 줄마다 떨어져 있어 순번(1, 2, 3 …)으로 줄을 나눈다.
export function timetableOf(lines) {
  let start = lines.findIndex((l) => /시간표\s?및\s?수강료/.test(l))
  // 다른 양식: 머리줄이 "번호 · 부서명 · … · 요일 · … · 수강료".
  if (start < 0) start = lines.findIndex((l, i) => /^번호/.test(l) && /수강료/.test(lines.slice(i, i + 12).join(' ')))
  if (start < 0) return plainTimetableOf(lines)
  const cells = lines.slice(start + 1).flatMap((l) => l.split('|')).map((c) => c.trim()).filter(Boolean)
  const isDay = (c) => /^[월화수목금토]([,·/][월화수목금토])*$/.test(c)
  const starts = []
  let next = 1
  cells.forEach((c, i) => { if (c === String(next) && /[가-힣]/.test(cells[i + 1] || '') && cells.slice(i + 1, i + 7).some((x) => isDay(x) || /^[A-Z]\(\d-\d\)$/.test(x))) { starts.push(i); next++ } })
  let above = null // 합쳐진 요일 칸
  const rows = starts.flatMap((at, n) => {
    const block = cells.slice(at + 1, starts[n + 1] ?? at + 30)
    let d = block.findIndex(isDay)
    const merged = d < 1
    if (merged) d = 1
    if (merged && !above) return []
    if (!merged) above = block[d]
    const all = block.join(' ')
    const times = [...new Set(all.match(/\d{1,2}:\d{2}\s?[-~∼]\s?\d{1,2}:\d{2}/g) || [])]
    // 반(학년)마다 시간이 다르다: "A(1-2) 13:10-14:20".
    const classes = block.flatMap((c, i) => (/^[A-Z]\(\d-\d\)$/.test(c) && /\d:\d\d/.test(block[i + 1] || '') ? [`${c} ${block[i + 1]}`] : []))
    const feeAt = block.findIndex((c) => /\d,\d{3}원?\s?\(\d+회/.test(c))
    const endAt = block.findIndex((c, i) => i > feeAt && /^(최대|정원)/.test(c))
    return [{
      merged,
      place: block.slice(merged ? d : d + 1, feeAt < 0 ? d + 1 : feeAt).find((c) => /실|교실|체육관|센터|강당/.test(c)) || null,
      material: feeAt >= 0 && endAt > feeAt ? block.slice(feeAt + 1, endAt).join(' ') : null,
      subject: block.slice(0, d).filter((c) => !/^주\s?\d회$|^\d+분$/.test(c)).join(' '),
      day: above,
      time: (classes.length ? classes : times).join(' / ') || null,
      fee: all.match(/\d{1,3},\d{3}원?\s?\(\d+회\)(\s?\(텀 [\d,]+\))?/)?.[0] || (all.match(/(\d{1,3},\d{3})원?\s?\*\s?\d텀/) ? `텀 ${all.match(/(\d{1,3},\d{3})원?\s?\*\s?\d텀/)[1]}` : null),
      max: all.match(/(?:최대|정원)\s?(\d{1,2})(?!\d)/)?.[1] || null,
    }]
  })
  // 합쳐진 줄(로봇과학/코딩)은 비어 있는 장소·수강료·정원을 윗줄에서 잇는다.
  const table = rows.map(({ merged, ...row }, i) => (merged && i ? { ...row, place: row.place || rows[i - 1].place, fee: row.fee || rows[i - 1].fee, max: row.max || rows[i - 1].max } : row))
  return table.length ? table : plainTimetableOf(lines)
}

// 순번이 없는 표. 과목 이름 뒤 몇 칸 안에 요일·시간과 수강료가 함께 있을 때만 적힌 대로 옮긴다.
const FEE = /^(\d{2},\d{3})원?(\s?[x×*]\s?\d텀)?$/
const ONE_LINE = /^(.*?)\s?\d{1,2}\s([월화수목금토])\sA반.*?\((\d{1,2}:\d{2}-\d{1,2}:\d{2})\)\s(\d{2},\d{3})원/
export function plainTimetableOf(lines) {
  const cells = lines.flatMap((l) => l.split('|')).map((c) => c.trim()).filter(Boolean)
  const isName = (c) => c.length >= 2 && c.length <= 15 && !/[0-9,:원▪■※○ㅇ]|수강|학년|프로그램|방과|교실|강사|요일|신청|운영|안내|실$/.test(c.replace(/3D/i, '')) && SUBJECTS.some(([name, re]) => name !== '돌봄·맞춤형' && re.test(c))
  const found = new Map()
  cells.forEach((c, i) => {
    const one = c.match(ONE_LINE)
    if (one) {
      // 이름이 두 줄로 갈라진 칸은 윗줄을 붙인다.
      const head = /^[가-힣&+ ]{2,10}[&+]?$/.test(cells[i - 1] || '') && !/학년|시간|강사|장소/.test(cells[i - 1]) ? cells[i - 1] : ''
      const subject = `${head} ${one[1]}`.trim()
      if (subject && !found.has(subject)) found.set(subject, { subject, day: one[2], time: [one[3], cells.slice(i + 1, i + 3).join(' ').match(/B반.*?\((\d{1,2}:\d{2}-\d{1,2}:\d{2})\)/)?.[1]].filter(Boolean).join(' / '), fee: `${one[4]}원` })
      return
    }
    if (!isName(c)) return
    // '&'로 시작하면 윗칸에서 갈라진 이름이다.
    const subject = c.startsWith('&') ? `${cells[i - 1]}${c}` : c
    if (found.has(subject)) return
    const after = cells.slice(i + 1, i + 9)
    const end = after.findIndex(isName)
    const block = end < 0 ? after : after.slice(0, end)
    const fee = block.find((x) => FEE.test(x) && num(x.match(FEE)[1]) >= 15000 && num(x.match(FEE)[1]) <= 90000)
    const when = block.join(' ').match(/(?:([월화수목금토])\s+)?(\d{1,2}:\d{2}\s?[-~∼]\s?\d{1,2}:\d{2})/)
    // A반·B반 시간은 모두 적는다.
    const times = [...new Set(block.join(' ').match(/\d{1,2}:\d{2}\s?[-~∼]\s?\d{1,2}:\d{2}/g))].join(' / ')
    if (fee && when) found.set(subject, { subject, day: when[1] || block.find((x) => /^[월화수목금토]$/.test(x)) || null, time: times, fee: /원/.test(fee) ? fee : `${fee}원` })
  })
  // 몇 줄만 걸리면 표가 아니라 본문일 수 있다.
  return found.size < 5 ? [] : [...found.values()].map((r) => ({ ...r, place: null, material: null, max: null }))
}

// 공개수업 계획안: "프로그램명 … 일시 …(월요일)". 안내문이 막힌 학교도 어떤 과목이 무슨 요일인지 알 수 있다. 강사 이름은 옮기지 않는다.
export function openClassesOf(text) {
  const found = new Map()
  for (const part of text.replace(/\s+/g, ' ').split(/프\s?로\s?그\s?램\s?명/).slice(1)) {
    const subject = part.split(/강\s?사|장\s?소|일\s?시|운\s?영\s?일/)[0].replace(/[|:]/g, '').trim()
    const days = [...new Set([...part.slice(0, 250).matchAll(/([월화수목금토])\s?요일/g)].map((m) => m[1]))]
    if (subject && subject.length <= 30 && days.length) found.set(`${subject}|${days.join()}`, { subject, day: days.join('·') })
  }
  return [...found.values()]
}

// 계절별로 적힌 방학 운영: "(여름방학: 운영 안함, 겨울방학: 1월 특강 운영)".
export function seasonsOf(lines) {
  for (const line of lines) {
    const parts = [...line.matchAll(/(여름|겨울)\s?방학(?:\s*[::]\s*|\s*(?=미운영|운영|미정|추후))([^,)\]]+)/g)].map((m) => `${m[1]}방학 ${m[2].trim()}`)
    if (parts.length) return parts.join(' · ')
  }
  return null
}

export function infoOf(text) {
  const lines = text.split('\n').map((l) => l.replace(/\s+/g, ' ').replace(/^[|\s]+|[|\s]+$/g, '')).filter(Boolean)
  const rows = []
  const fees = new Set()
  const perStudent = new Set()
  const perClass = new Set()
  const seats = new Set()
  const days = new Set()
  const vacation = []
  lines.forEach((line, i) => {
    if (SAMPLE.test(line)) return
    for (const m of line.matchAll(PER_STUDENT)) if (num(m[1]) >= 10000 && num(m[1]) <= 90000) perStudent.add(num(m[1]))
    for (const m of line.matchAll(PER_CLASS)) if (num(m[1]) >= 20000 && num(m[1]) <= 100000) perClass.add(num(m[1]))
    // 정원: 강사 수(1명)와 섞이지 않게 8명 이상만 본다.
    if (/정원|[월화수목금]\s?\||\d{2}:\d{2}/.test(line) && !/미만|폐강/.test(line)) {
      for (const m of line.matchAll(/(?:(\d{1,2})\s?[~∼-]\s?)?(?<![\d,])(\d{1,2})\s?명(?!당)/g)) {
        for (const n of [m[1], m[2]]) if (n && Number(n) >= 8 && Number(n) <= 40) seats.add(Number(n))
      }
    }
    if (/방학/.test(line) && /운영|수업|실시|포함|제외|미정|추후|협의/.test(line)) vacation.push(line.slice(0, 100))
    if (/강사료|수강료|차시당|시간당|시수당/.test(line)) for (const m of `${line} ${lines[i + 1] || ''}`.match(MONEY) || []) fees.add(num(m))
    // "… | 금(13:50~16:20) | 26,000" 꼴의 시간표 줄은 과목 이름을 몰라도 가져간다.
    const timetable = /[월화수목금토]\s?\(\d{1,2}:\d{2}[^|]*\|\s*\d{2,3},\d{3}/.test(line)
    if (line.length > 160 || (!timetable && !SUBJECTS.some(([name, re]) => name !== '돌봄·맞춤형' && re.test(line)))) return
    // 한글(hwp)은 표의 칸이 줄마다 떨어져 있어, 과목 이름만 있는 줄은 뒤의 몇 칸을 붙인다.
    const row = line.length < 15 ? lines.slice(i, i + 6).join(' | ') : line
    if ((DAY.test(row) || row.match(MONEY)) && !rows.includes(row) && rows.length < 40) rows.push(row.slice(0, 120))
  })
  for (const row of rows) {
    for (const m of row.match(MONEY) || []) fees.add(num(m))
    if (DAY.test(row)) for (const d of row.match(DAYS) || []) days.add(d)
  }
  const off = vacation.some((l) => /미운영|운영하지|운영되지|운영 안|제외|없음/.test(l))
  const on = vacation.some((l) => /(방학[^,]{0,20}(운영\s?(시간|:|예정)|수업|실시|포함))|방학 중 운영/.test(l) && !/미운영|되지|하지/.test(l.replace(/\(수요[^)]*\)/g, '')))
  const all = lines.join(' ')
  const term = /분기\s?(제|별|당)|[1-4]\s?\/\s?4\s?분기|[1-4]분기/.test(all) ? '분기제'
    : /학기\s?(제|별|당)|기별\s?\(학기/.test(all) ? '학기제' : null
  const period = all.match(/20\s?\d\s?\d\s?[.년]\s?3\s?[.월][^~∼]{0,12}[~∼]\s?20\s?\d\s?\d\s?[.년]\s?\d{1,2}\s?[.월]?/)?.[0] || null
  const due = lines.find((l) => /(접수|제출).{0,90}?(\d{1,2}:\d{2}|\d{1,2}시)/.test(l) && /\d{1,2}(월|\.)\s?\d{1,2}/.test(l))
  return {
    v: VERSION,
    timetable: timetableOf(lines),
    openClasses: openClassesOf(text),
    rows,
    fees: sorted(fees).filter((n) => n >= 10000 && n <= 200000),
    perStudent: sorted(perStudent),
    perClass: sorted(perClass),
    seats: sorted(seats),
    days: [...'월화수목금토'].filter((d) => days.has(d)),
    term,
    period,
    vacation: seasonsOf(vacation) || (vacation.some((l) => /미정|추후|협의/.test(l)) ? '방학 미정' : off && on ? '과정마다 다름' : off ? '방학 미운영' : on ? '방학 운영' : null),
    vacationLines: [...new Set(vacation)].slice(0, 2),
    due: due ? due.slice(0, 110) : null,
  }
}
