'use client'
import { useState } from 'react'

// 수업 조건은 해마다, 과목마다 다르다. 서류의 과목 줄을 그대로 연도 탭 아래 표로 보여 준다.
// years: [{ year, lessons: [{ subject, time, fee, url }], extra: [[이름, 값]] }]
// 한 해 안은 안내글 제목의 학기로 나눈다. 학기가 안 적힌 글은 "기타".
const PERIODS = [['1학기', /1학기|상반기/], ['2학기', /2학기|하반기/], ['방학특강', /방학|특강/]]
const periodOf = (title) => (PERIODS.find(([, re]) => /방학/.test(title) ? re.source.includes('방학') : re.test(title)) || ['기타'])[0]

// 앞 학기와 다음 학기의 수강신청 시간표를 견준다. 바뀐 과목이 절반을 넘으면 이름을 늘어놓지 않는다.
const key = (l) => l.subject.replace(/\s/g, '')
// 횟수·기간이 늘어 총액만 커진 것은 변화가 아니다: 수강료는 1회당, 재료비는 텀당 금액으로 견준다.
const norm = (v, field) => {
  if (field === 'fee') {
    const m = v.match(/([\d,]+)원?\s?\((\d+)회/)
    if (m) return String(Math.round(Number(m[1].replace(/,/g, '')) / Number(m[2])))
  }
  return (field === 'material' && v.match(/텀별\s?([\d,]+)/)?.[1]) || v.replace(/\s/g, '')
}
const differs = (a, b, field) => Boolean(a && b) && norm(a, field) !== norm(b, field)
const RED = { color: '#dc2626', fontWeight: 600 }

// 1학기 → 2학기 → 방학특강을 한 표로: 달라진 과목·항목만 줄로 만든다. 방학특강은 시간·장소·재료비가 원래 달라 견주지 않는다.
const ITEMS = [['요일', 'day'], ['정원', 'max'], ['수강료', 'fee'], ['시간', 'time'], ['장소', 'place'], ['교재·재료비', 'material']]
// 총액(횟수에 따라 달라진다)은 적지 않고 텀당 금액만 보여 준다. 텀 표시가 없으면 적힌 대로.
const term = (fee) => fee?.match(/텀\s?([\d,]+)/)?.[1]
const lines = (text) => text?.replace(/ \/ /g, '\n') // A반·B반은 두 줄
const price = (fee) => (term(fee) ? `텀당 ${term(fee)}원` : fee)
// 시작~끝 시각: "A(1-2) 13:10-14:20 / B(3-6) 14:40-15:50" → "13:10~15:50".
const span = (text) => {
  const t = (text || '').match(/\d{1,2}:\d{2}/g)?.map((x) => x.padStart(5, '0')).sort()
  return t ? `${t[0]}~${t.at(-1)}` : ''
}

function changes(tables) {
  const maps = tables.map(([, lessons]) => new Map(lessons.map((l) => [key(l), l])))
  const names = [...new Map(tables.flatMap(([, lessons]) => lessons.map((l) => [key(l), l.subject])))]
  return names.flatMap(([id, subject]) => {
    const row = maps.map((m) => m.get(id))
    if (row.some((l) => !l)) return [{ subject, label: '개설', values: row.map((l, i) => (l ? '있음' : row[i - 1] ? '폐강' : '없음')), red: row.map((l, i) => i > 0 && !l && Boolean(row[i - 1])) }] // 없어진 칸
    return ITEMS.flatMap(([label, field]) => {
      const all = !['time', 'place', 'material'].includes(field)
      const seen = row.filter((l, i) => all || tables[i][0] !== '방학특강')
      if (!seen.some((l) => differs(seen[0][field], l[field], field))) return []
      return [{ subject, label, values: row.map((l) => (field === 'fee' ? price(l[field]) : l[field]) || '-'), red: row.map((l, i) => i > 0 && tables[i][0] === '2학기' && differs(row[i - 1][field], l[field], field)) }]
    })
  })
}

// 서류 본문을 담는 쪽(스크립트 없는 격리 창). 표에 줄을 그어 서류처럼 보이게 한다.
const PAGE = (html) => `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:"><style>body{font:13px/1.6 sans-serif;margin:14px;color:#111}table{border-collapse:collapse;margin:8px 0;width:100%}td,th{border:1px solid #94a3b8;padding:3px 6px;vertical-align:top}h1,h2,h3{font-size:15px}</style>${html}`

// 첨부 서류: 내려받기와 함께 "미리보기"(서류 글자를 화면에서 바로 본다. 표는 칸이 | 로 나뉜다).
function Files({ url, files }) {
  const [open, setOpen] = useState(null)
  const [views, setViews] = useState({})
  const show = async (i) => {
    if (open === i) return setOpen(null)
    setOpen(i)
    if (views[i]) return
    setViews((v) => ({ ...v, [i]: { loading: true } }))
    try {
      const r = await fetch(`/jobs/school/preview?url=${encodeURIComponent(url)}&n=${i}`)
      const data = await r.json()
      setViews((v) => ({ ...v, [i]: data }))
    } catch {
      setViews((v) => ({ ...v, [i]: { error: '불러오지 못했습니다.' } }))
    }
  }
  const view = open === null ? null : views[open]
  return (
    <div className="links" style={{ marginTop: 4 }}>
      {files.map((f, i) => (
        <span key={f.href} style={{ display: 'inline-flex', gap: 4, alignItems: 'center', marginRight: 10 }}>
          <a href={f.href}>⬇ {f.name}</a>
          <button type="button" onClick={() => show(i)} style={{ border: '1px solid #cbd5e1', borderRadius: 8, background: open === i ? '#e2e8f0' : '#fff', fontSize: 12, padding: '2px 8px', cursor: 'pointer' }}>{open === i ? '닫기' : '미리보기'}</button>
        </span>
      ))}
      {view && (
        <div style={{ marginTop: 6, flexBasis: '100%' }}>
          {view.loading ? <p className="note">불러오는 중…</p> : view.error || view.note ? <p className="note">{view.error || view.note}</p> : view.pdf ? (
            <iframe title={view.name} src={view.pdf} style={{ width: '100%', height: 560, border: '1px solid #e2e8f0', borderRadius: 8 }} />
          ) : (
            <>
              <iframe title={view.name} sandbox="" srcDoc={PAGE(view.html)} style={{ width: '100%', height: 560, border: '1px solid #e2e8f0', borderRadius: 8, background: '#fff' }} />
              {view.cut && <p className="note" style={{ margin: '4px 0 0' }}>앞부분만 보여 줍니다.</p>}
            </>
          )}
        </div>
      )}
    </div>
  )
}

export default function Terms({ years }) {
  const [picked, setPicked] = useState(years[0]?.year)
  const [part, setPart] = useState('분석')
  const now = years.find((y) => y.year === picked)
  if (!now) return <p>서류에서 읽은 자료가 아직 없습니다.</p>
  const names = [...PERIODS.map(([name]) => name), '기타'].filter((name) => now.notices.some((n) => periodOf(n.title) === name))
  const split = names.some((name) => name !== '기타')
  const tables = PERIODS.map(([name]) => [name, now.notices.find((n) => periodOf(n.title) === name && n.lessons.length)?.lessons]).filter(([, l]) => l)
  const tabs = tables.length > 1 ? ['분석', ...names] : names
  const open = tabs.includes(part) ? part : tabs[0]
  const shown = split ? now.notices.filter((n) => periodOf(n.title) === open) : now.notices
  // 2학기 표에서는 1학기와 달라진 칸을 빨갛게 칠한다. 새로 생긴 과목은 줄 전체.
  const first = tables.find(([name]) => name === '1학기')?.[1]
  const base = open === '2학기' && first ? new Map(first.map((l) => [key(l), l])) : null
  const red = (l, field) => (base && (!base.get(key(l)) || differs(base.get(key(l))[field], l[field], field)) ? RED : undefined)
  // 채용 공고(과목 표) 옆에는 지난해에 그 과목을 어떻게 운영했는지 붙인다(2학기, 없으면 1학기 안내장).
  const lastYear = String(Number(now.year) - 1)
  const lastNotices = years.find((y) => y.year === lastYear)?.notices || []
  const lastRun = ['2학기', '1학기'].map((name) => lastNotices.find((n) => periodOf(n.title) === name && n.lessons.length)).find(Boolean)
  const last = new Map((lastRun?.lessons || []).map((l) => [key(l), l]))
  const how = (l) => (l ? [l.day && `${l.day}요일`, price(l.fee), l.max && `${l.max}명`].filter(Boolean).join(' · ') + (l.time ? `\n${lines(l.time)}` : '') + (l.material ? `\n교재·재료비: ${l.material}` : '') : '-')
  const lastMax = [...new Set((lastRun?.lessons || []).map((l) => Number(l.max)).filter(Boolean))].sort((a, b) => a - b)
  const extra = now.extra.map(([label, value]) => (!value && label === '반 정원' && lastMax.length ? [label, `${lastYear}년 기준 ${lastMax.join('·')}명`] : [label, value]))
  return (
    <>
      <div className="seg" style={{ display: 'inline-flex', marginBottom: 10 }}>
        {years.map((y) => <button key={y.year} className={y.year === picked ? 'on' : ''} onClick={() => setPicked(y.year)}>{y.year}학년도</button>)}
      </div>
      {now.files.length > 0 && (
        <div className="links" style={{ marginBottom: 10 }}>
          {now.files.map((f) => <a key={f.href} href={f.href}>⬇ {f.name}</a>)}
        </div>
      )}
      {now.lessons.length > 0 ? (
        <table className="lessons">
          <thead><tr><th>과목</th><th>요일·시간</th><th>수강료(학생 1명)</th>{lastRun && <th>{lastYear}년 운영 ({periodOf(lastRun.title)})</th>}</tr></thead>
          <tbody>
            {now.lessons.map((l) => {
              // 지난해와 요일·시간, 텀당 수강료가 다르면 빨갛게.
              const was = last.get(key(l))
              const moved = was && l.time && (l.time[0] !== was.day?.[0] || span(l.time) !== span(was.time))
              const cost = was && l.fee && term(was.fee) && term(was.fee) !== l.fee
              return (
              <tr key={`${l.subject}|${l.time}|${l.fee}`}>
                <td>{l.subject}</td><td style={moved ? RED : undefined}>{l.time || '원문 확인'}</td><td style={cost ? RED : undefined}>{l.fee ? `${l.fee}원` : '원문 확인'}</td>
                {lastRun && <td style={{ whiteSpace: 'pre-line' }}>{how(was)}</td>}
              </tr>
              )
            })}
          </tbody>
        </table>
      ) : !now.notices.some((n) => n.lessons.length) && <p>과목별 표는 아직 없습니다. 안내글과 저장본을 확인해 주세요.</p>}
      <div className="tiles" style={{ marginTop: 12 }}>
        {extra.some(([, v]) => v) && extra.map(([label, value]) => (
          <div key={label} className={value ? 'tile' : 'tile none'}><span>{label}</span><b>{value || '자료 없음'}</b></div>
        ))}
      </div>
      {split && (
        <div className="seg" style={{ display: 'inline-flex', marginTop: 10 }}>
          {tabs.map((name) => <button key={name} className={name === open ? 'on' : ''} onClick={() => setPart(name)}>{name}</button>)}
        </div>
      )}
      {open === '분석' && (
        <table className="lessons" style={{ marginTop: 14 }}>
          <thead><tr><th>과목</th><th>항목</th>{tables.map(([name], i) => <th key={name}>{i > 0 && '→ '}{name}</th>)}</tr></thead>
          <tbody>
            {changes(tables).map((r) => (
              <tr key={`${r.subject}${r.label}`}>
                <td>{r.subject}</td><td>{r.label}</td>
                {r.values.map((v, i) => <td key={i} style={r.red[i] ? RED : undefined}>{v}</td>)}
              </tr>
            ))}
            {!changes(tables).length && <tr><td colSpan={tables.length + 2}>달라진 것이 없습니다.</td></tr>}
          </tbody>
        </table>
      )}
      {base && <p style={{ ...RED, fontWeight: 400, margin: '10px 0 0' }}>빨간색 = 1학기와 달라진 곳</p>}
      {shown.filter((n) => n.lessons.length > 0).map((n) => (
        <div key={n.url}>
          <h3 style={{ fontSize: 14, margin: '18px 0 4px' }}>{n.title} <small>({n.posted})</small></h3>
          <p className="note" style={{ margin: '0 0 6px' }}>{n.tableNote?.title && !n.tableNote?.basis?.includes(n.tableNote.title) && `서류의 표 제목: ${n.tableNote.title} · `}{n.tableNote?.basis ? `서류의 금액 기준: ${n.tableNote.basis}` : '금액 기준: 서류에서 확인하지 못함'}{n.tableNote?.feeHeader && ` · 서류의 금액 칸 머리글: ${n.tableNote.feeHeader}`}{/강사료/.test(n.tableNote?.feeHeader || '') && !/수강료/.test(n.tableNote.feeHeader) && <b style={RED}> ※ 이 금액은 서류에서 수강료가 아니라 강사료입니다</b>}</p>
          <table className="lessons">
            <thead><tr><th>과목</th><th>요일</th><th>반(학년)·시간</th><th>장소</th><th>수강료</th><th>교재·재료비</th><th>정원</th></tr></thead>
            <tbody>
              {n.lessons.map((l, i) => (
                <tr key={i}><td style={base && !base.get(key(l)) ? RED : undefined}>{l.subject}</td>{['day', 'time', 'place', 'fee', 'material'].map((f) => <td key={f} style={{ ...red(l, f), whiteSpace: 'pre-line' }}>{(f === 'fee' ? price(l[f]) : f === 'time' ? lines(l[f]) : l[f]) || '-'}</td>)}<td style={red(l, 'max')}>{l.max ? `${l.max}명` : '-'}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      ))}
      {shown.filter((n) => n.openClasses.length > 0).map((n) => (
        <div key={n.url}>
          <h3 style={{ fontSize: 14, margin: '18px 0 4px' }}>{n.title} <small>({n.posted})</small></h3>
          <table className="lessons">
            <thead><tr><th>과목</th><th>요일(공개수업 한 날)</th></tr></thead>
            <tbody>{n.openClasses.map((c, i) => <tr key={i}><td>{c.subject}</td><td>{c.day}</td></tr>)}</tbody>
          </table>
        </div>
      ))}
      {shown.length > 0 && (
        <>
          <h3 style={{ fontSize: 14, margin: '16px 0 4px' }}>학교 안내글 {shown.length}건</h3>
          {shown.map((n) => (
            <div className="line" key={n.url} style={{ display: 'block' }}>
              <span>{n.posted} </span><a href={n.url} target="_blank" rel="noopener noreferrer">{n.title} ↗</a>
              {n.files.length > 0 && <Files url={n.url} files={n.files} />}
            </div>
          ))}
        </>
      )}
    </>
  )
}
