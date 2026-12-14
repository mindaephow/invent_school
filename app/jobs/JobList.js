'use client'
import { useEffect, useState } from 'react'
import { schoolKey } from './schoolKey'
import { KINDS, LEVELS, kindsOf, levelOf } from './kinds'
import { jobsCss } from './style'

const SOURCE = { school: '학교 공고문', seoul: '서울시교육청', incheon: '인천 늘봄지원센터', busan: '부산시교육청', chungbuk: '충북 방과후늘봄센터', gyeongbuk: '경북교육청', recruit: '경기도교육청', seongnam: '성남교육지원청', center: '방과후·돌봄센터' }
const PAGE = 50
// 시·도교육청 홈페이지. 광주·전남은 전남광주통합특별시교육청 하나다.
const EDU = {
  서울: 'sen.go.kr', 경기: 'goe.go.kr', 인천: 'ice.go.kr', 부산: 'pen.go.kr', 대구: 'dge.go.kr', 광주: 'jge.go.kr', 대전: 'dje.go.kr', 울산: 'use.go.kr', 세종: 'sje.go.kr',
  강원: 'gwe.go.kr', 충북: 'cbe.go.kr', 충남: 'cne.go.kr', 전북: 'jbe.go.kr', 전남: 'jge.go.kr', 경북: 'gbe.kr', 경남: 'gne.go.kr', 제주: 'jje.go.kr',
}
// 확인한 교육지원청만 둔다. jobs: 자체 강사 구인 게시판이 있는지.
const OFFICES = [
  { name: '성남', cities: ['성남시'], home: 'https://www.goesn.kr/goesn/main.do', jobs: true },
  { name: '안양과천', cities: ['안양시', '과천시'], home: 'https://www.goeay.kr/goeay/main.do', jobs: false },
  { name: '군포의왕', cities: ['군포시', '의왕시'], home: 'https://www.goegu.kr/goegu/main.do', jobs: false },
]
// 공고가 없는 시·도는 '준비 중'으로 보인다.
const SIDO = ['서울', '경기', '인천', '부산', '대구', '광주', '대전', '울산', '세종', '강원', '충북', '충남', '전북', '전남', '경북', '경남', '제주']


function Job({ job, today }) {
  const left = job.deadline ? Math.round((new Date(job.deadline) - new Date(today)) / 86400000) : null
  const level = levelOf(job.school, job.title)
  return (
    <li className="job">
      <div className="top">
        <strong>{job.school || '학교명 확인 필요'}</strong>
        {job.home && <a href={job.home} target="_blank" rel="noopener noreferrer">학교 홈페이지 ↗</a>}
        <span>{job.region}</span>
        <span className={left !== null && left <= 2 ? 'dday soon' : 'dday'}>{left === null ? '마감일 원문 확인' : left === 0 ? '오늘 마감' : `D-${left}`}</span>
      </div>
      <div className="title">{job.title}</div>
      <div className="tags">
        {[...new Set([level, ...kindsOf(job.title)])].filter((t) => !/기타/.test(t)).map((t) => <span key={t}>{t}</span>)}
      </div>
      <div className="links">
        {job.links.map((l) => (
          <a key={l.source} href={l.url} target="_blank" rel="noopener noreferrer">{SOURCE[l.source]} ↗</a>
        ))}
        {job.school && <a className="main" target="_blank" rel="opener" href={`/jobs/school?sido=${encodeURIComponent(job.sido)}&name=${encodeURIComponent(job.school)}`}>🔒 학교 분석 보기</a>}
      </div>
    </li>
  )
}

export default function JobList({ jobs, today, failed, centerBoard }) {
  const [sido, setSido] = useState('서울')
  const [picked, setPicked] = useState([]) // 고른 시·군 (비면 전체)
  const [level, setLevel] = useState('')
  const [kind, setKind] = useState('')
  const [word, setWord] = useState('')
  const [bySchool, setBySchool] = useState(false)
  const [shown, setShown] = useState(PAGE)
  const [restored, setRestored] = useState(false)

  // 마지막에 고른 상태를 이 브라우저에 기억해 둔다.
  useEffect(() => {
    try {
      const last = JSON.parse(localStorage.getItem('jobs-filter'))
      if (last) {
        setSido(last.sido); setPicked(last.picked); setLevel(last.level); setKind(last.kind); setBySchool(last.bySchool)
      }
    } catch {}
    setRestored(true)
  }, [])
  useEffect(() => {
    if (restored) localStorage.setItem('jobs-filter', JSON.stringify({ sido, picked, level, kind, bySchool }))
  }, [restored, sido, picked, level, kind, bySchool])

  const cityOf = (j) => (j.region.startsWith('지역') ? j.region : j.region.split(' ')[0])
  const unique = (list) => [...new Set(list)].filter(Boolean).sort((a, b) => a.localeCompare(b, 'ko'))
  const inSido = jobs.filter((j) => j.sido === sido)
  const cities = unique(inSido.map(cityOf))
  const toggle = (list, value) => (list.includes(value) ? list.filter((v) => v !== value) : [...list, value])
  const inArea = (j) => !picked.length || picked.includes(cityOf(j))

  const list = inSido.filter((j) =>
    (!level || levelOf(j.school, j.title) === level) &&
    (!kind || kindsOf(j.title).includes(kind)) &&
    inArea(j) &&
    (!word || `${j.title} ${j.school || ''}`.includes(word.trim())))

  const schools = new Map()
  for (const j of list) {
    const name = j.school || '학교명 확인 필요'
    const key = `${cityOf(j)}|${schoolKey(name)}` // '산운초'와 '산운초등학교'는 같은 학교다.
    if (!schools.has(key)) schools.set(key, { key, name, region: j.region, jobs: [] })
    schools.get(key).jobs.push(j)
  }
  const groups = [...schools.values()]
  const total = bySchool ? groups.length : list.length
  const change = (set) => (e) => { set(e.target.value); setShown(PAGE) }

  const reset = () => { setPicked([]); setLevel(''); setKind(''); setWord(''); setShown(PAGE) }
  const row = (label, items) => (
    <div className="row"><b>{label}</b><div className="chips">{items}</div></div>
  )
  const chip = (key, on, onClick, text, count) => (
    <button key={key} aria-pressed={on} className={on ? 'on' : ''} onClick={() => { onClick(); setShown(PAGE) }}>
      {text}{count > 0 && <small>{count}</small>}
    </button>
  )

  return (
    <main className="jobs">
      <style dangerouslySetInnerHTML={{ __html: jobsCss }} />
      <h1>방과후 강사 공고</h1>
      <p className="sub">{today} 기준 · 여러 게시판의 같은 공고는 하나로 묶었습니다. 학교 홈페이지는 성남·안양·과천·군포·의왕부터 모읍니다.</p>
      {failed.length > 0 && <p className="warn">지금 불러오지 못한 곳: {failed.join(', ')}</p>}

      <div className="box">
        {row('시·도', SIDO.map((s) => chip(s, sido === s, () => { setSido(s); setPicked([]) }, s, jobs.filter((j) => j.sido === s).length)))}
        {row('교육청', (
          <span className="links">
            <a href={`https://www.${EDU[sido]}/`} target="_blank" rel="noopener noreferrer">{sido === '광주' || sido === '전남' ? '전남광주' : sido}교육청 ↗</a>
          </span>
        ))}
        {cities.length > 0 && row('시·군', [
          chip('all', !picked.length, () => setPicked([]), '전체'),
          ...cities.map((c) => chip(c, picked.includes(c), () => setPicked(toggle(picked, c)), c, inSido.filter((j) => cityOf(j) === c).length)),
        ])}
        {sido === '경기' && row('지원청', OFFICES.map((o) => (
          <span className="links" key={o.name}>
            <a href={o.home} target="_blank" rel="noopener noreferrer">{o.name}교육지원청 ↗ {o.jobs ? '' : '· 강사 구인 없음'}</a>
          </span>
        )))}
        {row('학교급', ['', ...LEVELS].map((v) => chip(v || 'all', level === v, () => setLevel(v), v || '전체')))}
        {row('유형', ['', ...KINDS.map(([name]) => name), '기타'].map((v) => chip(v || 'all', kind === v, () => setKind(v), v || '전체')))}
        <div className="tools">
          <input value={word} onChange={change(setWord)} placeholder="학교명·제목 검색" />
          <div className="seg">
            <button className={bySchool ? '' : 'on'} onClick={() => { setBySchool(false); setShown(PAGE) }}>공고별</button>
            <button className={bySchool ? 'on' : ''} onClick={() => { setBySchool(true); setShown(PAGE) }}>학교별</button>
          </div>
        </div>
      </div>

      <div className="count">
        <span>공고 <b>{list.length}</b>건{bySchool && ` · 학교 ${groups.length}곳`}</span>
        <button onClick={reset}>선택 초기화</button>
      </div>
      {bySchool ? (
        groups.slice(0, shown).map((s) => (
          <details className="box" key={s.key}>
            <summary>{s.name} <span className="sub">{s.region} · {s.jobs.length}건</span></summary>
            <ul>{s.jobs.map((j) => <Job key={j.links[0].url + j.title} job={j} today={today} />)}</ul>
          </details>
        ))
      ) : (
        <ul>{list.slice(0, shown).map((j) => <Job key={j.links[0].url + j.title} job={j} today={today} />)}</ul>
      )}
      {total === 0 && <div className="box">{inSido.length ? '조건에 맞는 공고가 없습니다.' : `${sido} 지역은 준비 중입니다.`}</div>}
      {total > shown && <button className="more" onClick={() => setShown(shown + PAGE)}>더 보기 ({total - shown}개 남음)</button>}
      {list.some((j) => j.links.some((l) => l.source === 'center')) && (
        <p className="note">방과후·돌봄센터 원문은 <a href={centerBoard} target="_blank" rel="noopener noreferrer">게시판</a>에서 제목으로 찾아야 합니다.</p>
      )}
    </main>
  )
}
