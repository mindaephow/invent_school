'use client'
import { useState } from 'react'

// 학생 수 흐름을 연도 탭으로 나눠 보여 준다. years: [{ year, total, grades: [[학년, 반 수]] }]
export default function Years({ years, elementary, students }) {
  const [picked, setPicked] = useState(years.length > 1 ? 'diff' : years.at(-1)?.year) // 분석 탭부터 연다
  const now = years.find((y) => y.year === picked)
  const grades = now?.grades || []
  const sum = grades.reduce((total, [, n]) => total + n, 0)
  const low = grades.filter(([g]) => g <= 2).reduce((total, [, n]) => total + n, 0)
  // 학생 수는 학교 홈페이지의 지금 값뿐이라 가장 최근 탭에만 보여 준다.
  const pupils = picked === years.at(-1)?.year || !years.length ? students : null
  const tile = (label, value, more) => (
    <div className={value ? 'tile' : 'tile none'}><span>{label}</span><b>{value || '자료 없음'}</b>{more && <small>{more}</small>}</div>
  )
  // 가장 최근 두 해의 차이. 학생 수(명)는 올해 것만 있어 학급 수로 비교한다.
  const [before, after] = years.length > 1 ? years.slice(-2) : []
  const classes = (y, ok) => (y?.grades || []).filter(([g]) => ok(g)).reduce((total, [, n]) => total + n, 0)
  const ratio = (y) => Math.round((classes(y, (g) => g <= 2) / classes(y, () => true)) * 100)
  const change = (a, b) => (a === b ? `${a} → ${b} (같음)` : `${a} → ${b} (${b > a ? '+' : ''}${b - a})`)
  const moved = before ? [1, 2, 3, 4, 5, 6].map((g) => [g, classes(before, (x) => x === g), classes(after, (x) => x === g)]).filter(([, a, b]) => a !== b) : []
  return (
    <>
      {years.length > 0 && (
        <div className="seg" style={{ display: 'inline-flex', marginBottom: 10 }}>
          {before && <button className={picked === 'diff' ? 'on' : ''} onClick={() => setPicked('diff')}>분석</button>}
          {[...years].reverse().map((y) => <button key={y.year} className={y.year === picked ? 'on' : ''} onClick={() => setPicked(y.year)}>{y.year}년</button>)}
        </div>
      )}
      {picked === 'diff' && before ? (
        <div className="tile">
          <span>{before.year}년 → {after.year}년 차이</span>
          <b>학급 {change(before.total, after.total)}</b>
          <small>{moved.length ? moved.map(([g, a, b]) => `${g}학년 ${a}반 → ${b}반`).join(' · ') : '학년별 학급 수는 같습니다'}</small>
          {elementary && classes(before, () => true) > 0 && classes(after, () => true) > 0 && (
            <small>1·2학년 학급 {change(classes(before, (g) => g <= 2), classes(after, (g) => g <= 2))} · 비율 {ratio(before)}% → {ratio(after)}%</small>
          )}
          <small>학생 수(명)는 올해 값만 있어 학급 수로 비교했습니다.</small>
        </div>
      ) : (
        <>
      <div className="tiles">
        {tile('전체 학생 수', pupils?.total && `${pupils.total.toLocaleString('ko-KR')}명`, pupils?.total && '학교 홈페이지 학교현황 기준')}
        {tile('학급 수', now && `${now.total}학급`)}
        {tile('1·2학년 비율', elementary && sum ? `${Math.round((low / sum) * 100)}%` : null, '학급 수 기준 · 방과후는 저학년이 많이 듣습니다')}
        {tile('남녀 비율', pupils?.boys && pupils?.girls ? `남 ${pupils.boys} · 여 ${pupils.girls}` : null)}
      </div>
      {grades.length > 0 && (
        <div className="bars">
          {grades.flatMap(([g, n]) => [
            <span key={g}>{g}학년</span>,
            <i key={`${g}i`} style={{ width: `${Math.round((n / Math.max(...grades.map(([, v]) => v))) * 100)}%` }} />,
            <span key={`${g}n`}>{n}반{pupils?.grades?.find(([x]) => x === g) ? ` · ${pupils.grades.find(([x]) => x === g)[1]}명` : ''}</span>,
          ])}
        </div>
      )}
        </>
      )}
    </>
  )
}
