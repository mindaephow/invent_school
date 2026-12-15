// 한 학교의 지난 공고·과목·강사료. 저장해 둔 공고(archive)를 읽는다.
import { cookies } from 'next/headers'
import { revalidatePath } from 'next/cache'
import { readReviews, saveReview, nicknameOf, saveNickname } from './reviews'
import Unlock from './Unlock'
import Years from './Years'
import Terms from './Terms'
import Plans from './Plans'
import Region from './Region'
import { studentsOf, mapOf } from './students'
import { zoneOf } from './zone'
import { createClient } from '@supabase/supabase-js'
import { readArchive } from '../archive'
import { savedFiles, readInfo, readPrograms, docKey, pastFiles } from '../docs'
import { schoolKey, isRecruit, isUsefulNotice } from '../schoolKey'
import SCHOOLS from '../schools.json'
import { css, SiteHeader, SiteFooter } from '../../site'
import { jobsCss } from '../style'

export const dynamic = 'force-dynamic'
export const metadata = { title: '학교별 방과후 강사 공고 · 발명융합과학교실' }

// 연도별 학급 수(나이스). 학생이 느는지 주는지, 곧 동네가 어떻게 바뀌는지 보여 준다.
async function classesOf(name, region) {
  const get = async (path, query) => (await (await fetch(`https://open.neis.go.kr/hub/${path}?${new URLSearchParams({ Type: 'json', ATPT_OFCDC_SC_CODE: 'J10', ...query })}`, { next: { revalidate: 86400 }, signal: AbortSignal.timeout(10000) })).json())[path]
  try {
    const full = name.replace(/초$/, '초등학교').replace(/중$/, '중학교').replace(/고$/, '고등학교')
    const rows = (await get('schoolInfo', { SCHUL_NM: full }))?.[1]?.row || []
    const school = rows.find((r) => r.SCHUL_NM === full && (!region || r.ORG_RDNMA.includes(region.split(' ')[0])))
    if (!school) return null
    const year = new Date().getFullYear()
    const counts = await Promise.all([year - 3, year - 2, year - 1, year].map(async (y) =>
      [y, (await get('classInfo', { SD_SCHUL_CODE: school.SD_SCHUL_CODE, AY: String(y), pSize: '5' }))?.[0]?.head?.[0]?.list_total_count]))
    // 연도별 학년 학급 수: 방과후·돌봄은 저학년이 많이 듣는다.
    const years = await Promise.all(counts.filter(([, n]) => n).map(async ([y, total]) => ({
      year: y,
      total,
      grades: (await Promise.all([1, 2, 3, 4, 5, 6].map(async (g) =>
        [g, (await get('classInfo', { SD_SCHUL_CODE: school.SD_SCHUL_CODE, AY: String(y), GRADE: String(g), pSize: '5' }))?.[0]?.head?.[0]?.list_total_count || 0]))).filter(([, n]) => n),
    })))
    return { address: school.ORG_RDNMA, years }
  } catch {
    return null
  }
}

// 승인된 선생님·본사 관리자인지 서버에서 확인한다(app/api/admin 의 requireTeacher 와 같은 조건).
async function allowed() {
  const token = cookies().get('ivs_jobs')?.value
  if (!token) return false
  try {
    const sb = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY, { auth: { persistSession: false }, global: { fetch: (url, init) => fetch(url, { ...init, cache: 'no-store' }) } })
    const { data } = await sb.auth.getUser(token)
    if (!data?.user) return false
    if (data.user.app_metadata?.role === 'admin') return data.user
    const { data: teacher } = await sb.from('ivs_teachers').select('approved').eq('id', data.user.id).maybeSingle()
    return teacher?.approved ? data.user : false
  } catch {
    return false
  }
}

export default async function SchoolPage({ searchParams }) {
  const me = await allowed()
  if (!me) {
    return (
      <>
        <style dangerouslySetInnerHTML={{ __html: css }} />
        <SiteHeader homeOnly />
        <div className="wrap"><main className="jobs"><Unlock /></main><SiteFooter /></div>
      </>
    )
  }
  const name = String(searchParams.name || '')
  const sido = String(searchParams.sido || '경기')
  const reviews = await readReviews(name).catch(() => null)
  const myNickname = await nicknameOf(me.id)
  async function addReview(form) {
    'use server'
    const user = await allowed()
    const text = String(form.get('text') || '').trim().slice(0, 2000)
    if (!user || !text) return
    const saved = await nicknameOf(user.id)
    const nickname = saved || String(form.get('nickname') || '').trim().slice(0, 20)
    if (!nickname) return
    if (!saved) await saveNickname(user.id, nickname)
    await saveReview(name, user.id, nickname, text)
    revalidatePath('/jobs/school')
  }
  const all = await readArchive().catch(() => null)
  const jobs = (all || []).filter((j) => j.sido === sido && j.school && schoolKey(j.school) === schoolKey(name) && isRecruit(j.title))
    .map((j) => ({ ...j, title: j.title.replace(/\s*새로운 글$/, '') }))
    .sort((a, b) => (b.posted || '').localeCompare(a.posted || ''))
  // 보관 서류는 위에서 잠금을 통과한 승인 선생님에게만 내려보낸다.
  const docs = await Promise.all(jobs.slice(0, 20).map((j) => savedFiles(j.links[0].url).catch(() => null)))
  const home = jobs.find((j) => j.home)?.home || SCHOOLS.find((s) => sido === '경기' && schoolKey(s.name) === schoolKey(name))?.home

  const programs = (await readPrograms().catch(() => [])).filter((p) => sido === '경기' && schoolKey(p.school) === schoolKey(name))

  const classes = sido === '경기' ? await classesOf(name, jobs[0]?.region?.startsWith('지역') ? '' : jobs[0]?.region) : null
  const info = await readInfo().catch(() => ({}))
  const jobYear = (j) => j.title.match(/(20\d\d)\s*학년도/)?.[1] || (j.posted || '').slice(0, 4)
  // 수업 조건: 학년도별로 묶고, 과목 줄("번호 | 과목 | 반 | 요일(시간) | 수강료")은 서류에 적힌 그대로 쓴다.
  const byYear = new Map()
  for (const j of jobs) {
    const year = jobYear(j)
    for (const l of j.links) {
      const i = info[docKey(l.url)]
      const y = byYear.get(year) || { lessons: new Map(), docs: [], urls: new Set() }
      byYear.set(year, y)
      y.urls.add(l.url)
      if (!i) continue
      y.docs.push(i)
      for (const row of i.rows || []) {
        const cells = row.split('|').map((c) => c.trim()).filter(Boolean)
        const time = cells.find((c) => /^[월화수목금토]([,·/ ]*[월화수목금토])*\s*(\(|\d|$)/.test(c)) || null
        const fee = cells.find((c) => /^\d{2,3},\d{3}원?$/.test(c))?.replace('원', '') || null
        const subject = cells.find((c) => c !== time && /[가-힣]{2,}/.test(c) && c.length <= 30)
        if (!subject || (!time && !fee)) continue
        const key = `${subject}|${time}|${fee}`
        if (!y.lessons.has(key)) y.lessons.set(key, { subject, time, fee, url: l.url })
      }
    }
  }
  // 수강신청 안내도 학년도별로 모은다(그 해에 어떤 수업이 얼마에 열렸는지 원문에 있다).
  for (const p of programs.filter((x) => isUsefulNotice(x.title))) {
    const year = p.title.match(/(20\d\d)\s*학년도/)?.[1] || (p.posted || '').slice(0, 4)
    const y = byYear.get(year) || { lessons: new Map(), docs: [], urls: new Set() }
    byYear.set(year, y)
    y.urls.add(p.links[0].url)
    ;(y.notices ||= []).push({ title: p.title, posted: p.posted, url: p.links[0].url })
  }
  const terms = await Promise.all([...byYear].sort(([a], [b]) => b.localeCompare(a)).map(async ([year, y]) => {
    // 그 학년도의 저장본. 게시판에서 지워져도 남는다.
    const saved = (await Promise.all([...y.urls].filter((u) => !(y.notices || []).some((n) => n.url === u)).map((u) => savedFiles(u).catch(() => null)))).flatMap((f) => f || [])
    const words = (key) => [...new Set(y.docs.map((i) => i[key]).filter(Boolean))].join(' / ') || null
    const seats = [...new Set(y.docs.flatMap((i) => i.seats || []))].sort((a, b) => a - b)
    return {
      year,
      lessons: [...y.lessons.values()],
      notices: await Promise.all((y.notices || []).sort((a, b) => (a.posted || '').localeCompare(b.posted || ''))
        .map(async (n) => ({ ...n, lessons: info[docKey(n.url)]?.timetable || [], openClasses: (info[docKey(n.url)]?.openClasses || []).map((c) => ({ ...c, subject: c.subject.replace(/\0/g, ' ').replace(/\s+/g, ' ').trim() })), files: (await savedFiles(n.url).catch(() => null)) || [] }))),
      files: [...new Map(saved.map((f) => [f.name, f])).values()],
      extra: [
        ['반 정원', seats.length ? `${seats.length > 1 ? `${seats[0]}~${seats.at(-1)}` : seats[0]}명` : null],
        ['분기/학기', words('term')],
        ['방학', words('vacation')],
      ],
    }
  }))
  const shownTerms = terms.filter((t) => t.files.length || t.lessons.length || t.notices.length)
  // 계획안은 학교가 올린 파일만 학년도별로 모은다.
  const planYears = shownTerms.map((t) => ({
    year: t.year,
    items: t.notices.map((n) => ({ posted: n.posted, title: n.title, files: n.files.filter((f) => /계획|지도안|과정안/.test(f.name)) })).filter((n) => n.files.length),
  })).filter((y) => y.items.length)
  // 학교 홈페이지의 지도를 그대로 쓴다(학교에 핀이 찍혀 있다). 없으면 주소로 연다.
  const pin = await mapOf(home)
  const mapDoc = pin && `<meta charset="utf-8"><body style="margin:0"><div id="daumRoughmapContainer${pin.timestamp}" class="root_daum_roughmap root_daum_roughmap_landing" style="width:100%"></div><script charset="UTF-8" src="https://ssl.daumcdn.net/dmaps/map_js_init/roughmapLoader.js"></script><script>new daum.roughmap.Lander({timestamp:"${pin.timestamp}",key:"${pin.key}",mapHeight:"360"}).render()</script>`
  const zone = sido === '경기' ? await zoneOf(name, classes?.address) : null
  const students = sido === '경기' ? await studentsOf(home) : null
  const address = classes?.address || SCHOOLS.find((s) => schoolKey(s.name) === schoolKey(name))?.region
  const past = sido === '경기' ? await pastFiles(schoolKey(name), address).catch(() => []) : []
  const read = jobs.flatMap((j) => j.links.map((l) => info[docKey(l.url)]).filter(Boolean))

  const tile = (label, value, more) => (
    <div className={value ? 'tile' : 'tile none'}><span>{label}</span><b>{value || '자료 없음'}</b>{more && <small>{more}</small>}</div>
  )

  return (
    <><style dangerouslySetInnerHTML={{ __html: css + jobsCss }} /><SiteHeader homeOnly /><div className="wrap">
      <main className="jobs">
        <p className="sub" style={{ marginBottom: 8 }}><a href="/jobs">← 공고 목록</a></p>
        <h1>{name}</h1>
        <p className="sub">
          {classes?.address}
          {home && <> · <a href={home} target="_blank" rel="noopener noreferrer">학교 홈페이지 ↗</a></>}
        </p>
        <p className="warn">분석은 항상 맞는 것이 아닙니다. 믿지만 말고 참고만 해주세요.</p>
        {all === null && <p className="warn">저장해 둔 공고를 지금 읽지 못했습니다.</p>}

        <section className="box" style={{ padding: 20, marginBottom: 16 }}>
          <h2>선생님 학교 평가</h2>
          <p style={{ margin: '0 0 10px' }}>학교에 대한 평가는 감정이 아니라 냉정하게 해주시길 부탁드립니다.</p>
          <form action={addReview}>
            {myNickname
              ? <p style={{ margin: '0 0 6px' }}>닉네임 <b>{myNickname}</b></p>
              : <input name="nickname" required maxLength={20} placeholder="닉네임 (선생님 정보에 저장됩니다)" style={{ width: 280, padding: '8px 12px', marginBottom: 6, border: '1px solid #e5e7eb', borderRadius: 10, font: 'inherit' }} />}
            <textarea key={reviews?.length} name="text" rows={5} required maxLength={2000} placeholder="이 학교에서 수업한 선생님이 평가를 적는 곳입니다." style={{ width: '100%', padding: 12, border: '1px solid #e5e7eb', borderRadius: 12, font: 'inherit', resize: 'vertical' }} />
            <button type="submit" style={{ marginTop: 6, padding: '8px 18px', border: 0, borderRadius: 10, background: '#2563eb', color: '#fff', font: 'inherit', cursor: 'pointer' }}>평가 남기기</button>
          </form>
          <p className="note" style={{ margin: '6px 0 0' }}>솔직한 평가를 남겨 주시는 선생님께는 추후 혜택을 드릴 예정입니다. 화면에는 닉네임만 보입니다.</p>
          <h3 style={{ margin: '16px 0 6px', fontSize: 15 }}>선생님들이 남긴 평가</h3>
          {reviews === null && <p className="warn">평가를 지금 읽지 못했습니다.</p>}
          {reviews?.length === 0 && <p className="note" style={{ margin: 0 }}>아직 남긴 평가가 없습니다.</p>}
          {reviews?.map((r) => (
            <div className="line" key={r.at + r.userId} style={{ display: 'block' }}>
              <b>{r.nickname}</b> <small>{new Date(r.at).toLocaleDateString('sv-SE', { timeZone: 'Asia/Seoul' })}</small>
              <div style={{ whiteSpace: 'pre-wrap' }}>{r.text}</div>
            </div>
          ))}
        </section>

        <Region name={name} zone={zone} map={mapDoc ? { srcDoc: mapDoc } : { src: `https://maps.google.com/maps?q=${encodeURIComponent(classes?.address || name)}&z=16&hl=ko&output=embed` }} />

        <section className="box" style={{ padding: 20 }}>
          <h2>학생 수 흐름</h2>
          <Years years={classes?.years || []} elementary={/초/.test(name)} students={students} />
        </section>

        <section className="box" style={{ padding: 20 }}>
          <h2>수업 조건</h2>
          <Terms years={shownTerms} />
          <p className="note">저장한 서류 {read.length}건에서 자동으로 읽었습니다.</p>
        </section>

        {planYears.length > 0 && <Plans years={planYears} />}

        {past.length > 0 && (
          <section className="box" style={{ padding: 20, marginTop: 16 }}>
            <h2>지난 자료</h2>
            <p className="note">선생님이 모아 둔 지난 안내장·공고입니다. 전화번호는 지웠습니다.</p>
            {[...new Set(past.map((f) => f.year))].sort((a, b) => b.localeCompare(a)).map((year) => (
              <details key={year} style={{ marginBottom: 8 }}>
                <summary><b>{year}년</b> <small>{past.filter((f) => f.year === year).length}건</small></summary>
                <div className="links" style={{ marginTop: 8 }}>
                  {past.filter((f) => f.year === year).map((f) => <a key={f.href} href={f.href}>⬇ {f.name}</a>)}
                </div>
              </details>
            ))}
          </section>
        )}


        <h2 style={{ margin: '24px 4px 10px' }}>지난 공고 {jobs.length}건</h2>
        <ul>
          {[...new Set(jobs.map(jobYear))].sort((a, b) => b.localeCompare(a)).map((year) => (
            <div key={year}>
              <h3 style={{ margin: '14px 4px 6px', fontSize: 14 }}>{year}학년도</h3>
          {jobs.filter((j) => jobYear(j) === year).map((j, i) => (
            <li className="job" key={j.links[0].url + j.title}>
              <div className="top"><span>등록 {j.posted}</span><span className="dday">{j.deadline ? `마감 ${j.deadline}` : '마감일 원문 확인'}</span></div>
              <div className="title">{j.title}</div>
              <div className="links">
                <a href={j.links[0].url} target="_blank" rel="noopener noreferrer">원문 ↗</a>
                {docs[i]?.map((f) => <a key={f.href} href={f.href}>⬇ {f.name}</a>)}
              </div>
            </li>
          ))}
            </div>
          ))}
        </ul>
      </main>
      <SiteFooter /></div></>
  )
}
