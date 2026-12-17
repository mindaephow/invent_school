// 서울·경기 방과후·돌봄 강사 공고를 여러 게시판에서 읽어 하나의 목록으로 합친다. (서버에서만 사용)
// 제목·학교·지역·날짜·원문 링크만 쓰고, 작성자 이름·전화번호·본문은 가져오지 않는다.

import SCHOOLS from './schools.json'
import { subjectsOf } from './subjects'
import { schoolKey, isRecruit, isUsefulNotice } from './schoolKey'

const RECRUIT = 'https://www.goe.go.kr/recruit/ad/func/pb'
const CENTER = 'https://more.goe.go.kr/afterschool'
export const CENTER_BOARD = `${CENTER}/subList/20000000305`
const AGENT = 'invent-school-jobs/1.0'
const HOUR = 3600

async function post(url, form, revalidate = HOUR) {
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'User-Agent': AGENT, 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams(form).toString(),
    next: { revalidate },
    signal: AbortSignal.timeout(15000),
  })
  if (!res.ok) throw new Error(`${res.status} ${url}`)
  return res.text()
}

const text = (html) =>
  (html || '')
    .replace(/<!--[\s\S]*?-->/g, ' ')
    .replace(/<[^>]+>/g, ' ')
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&#0?39;/g, "'")
    .replace(/&nbsp;/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()

const isoDate = (s) => (s ? s.replace(/[./]/g, '-') : null)

const AFTERSCHOOL = /방과\s?후|늘봄|동아리|특성화|돌봄|맞춤형|특기\s?적성|위탁\s?강사|외부\s?강사/
const NOT_INSTRUCTOR = /기간제\s?교원|기간제\s?교사|전담사|자원\s?봉사|대체\s?인력|실무사|보육/

// 제목에서 학교 이름을 찾는다. '방과후학교'의 '학교'는 학교 이름이 아니다.
export function schoolOf(title) {
  const full = title.match(/([가-힣]{2,}?(?:초등학교|중학교|고등학교|유치원))/)
  if (full) return full[1]
  const special = title.match(/([가-힣]{3,}(?<!방과후|늘봄|돌봄)학교)/) // 특수학교 등
  if (special) return special[1]
  const short = title.match(/(?:^|[^가-힣])([가-힣]{2,7}(?:초|중|고))(?![가-힣])/)
  return short ? short[1] : null
}
const fullName = (name) =>
  name.replace(/초$/, '초등학교').replace(/중$/, '중학교').replace(/고$/, '고등학교')

// 나이스 교육정보 개방 포털: 학교 이름으로 해당 시·도의 주소를 찾는다.
const NEIS_CODE = { 서울: 'B10', 부산: 'C10', 대구: 'D10', 인천: 'E10', 광주: 'F10', 대전: 'G10', 울산: 'H10', 세종: 'I10', 경기: 'J10', 강원: 'K10', 충북: 'M10', 충남: 'N10', 전북: 'P10', 전남: 'Q10', 경북: 'R10', 경남: 'S10', 제주: 'T10' }

async function regionOf(school, sido) {
  const name = fullName(school.replace(/\s?병설유치원$/, ''))
  const query = new URLSearchParams({ Type: 'json', ATPT_OFCDC_SC_CODE: NEIS_CODE[sido], SCHUL_NM: name })
  try {
    const res = await fetch(`https://open.neis.go.kr/hub/schoolInfo?${query}`, {
      next: { revalidate: 30 * 24 * HOUR },
      signal: AbortSignal.timeout(10000),
    })
    const rows = (await res.json()).schoolInfo?.[1]?.row || []
    const exact = rows.filter((r) => r.SCHUL_NM === name)
    const pick = exact.length ? exact : rows
    const cities = [...new Set(pick.map((r) => {
      const [, city, gu] = (r.ORG_RDNMA || '').split(' ')
      return city && /구$/.test(gu) ? `${city} ${gu}` : city
    }).filter(Boolean))]
    return cities.length === 1 ? cities[0] : null // 같은 이름이 여러 지역이면 비워 둔다.
  } catch {
    return null
  }
}

export function parseRecruit(html) {
  return [...html.matchAll(/<li>\s*<a [^>]*data-pbanclist-pbancsn="(\d+)"[\s\S]*?<\/li>/g)].map(([block, sn]) => {
    const org = text(block.match(/<div class="cont_top">\s*<span>([\s\S]*?)<\/span>/)?.[1])
    const title = text(block.match(/<p class="cont_tit">([\s\S]*?)<\/p>/)?.[1]).replace(/^(마감임박|오늘마감)\s*/, '')
    const plain = text(block)
    const period = plain.match(/접수기간\s*([\d/]{10})\s*~\s*([\d/]{10})/)
    const region = plain.match(/경력[^|]{0,12}\|\s*([가-힣]+[시군])(?=\s)/)?.[1] || null
    const field = plain.match(/직무분야\s*(.*?)\s*(?:상세보기|$)/)?.[1] || ''
    const school = /교육지원청|교육청/.test(org) ? schoolOf(title) : org
    return {
      source: 'recruit',
      title,
      school,
      region,
      field,
      posted: isoDate(plain.match(/등록일\s*:\s*([\d/]{10})/)?.[1]),
      deadline: isoDate(period?.[2]),
      url: `${RECRUIT}/hnfpPbancInfoView.do?pbancSn=${sn}&mi=10502`,
    }
  })
}

// 같은 틀을 쓰는 교육청 게시판. 지역을 더하려면 여기에 한 줄을 더한다.
// all: 방과후 전용 게시판(제목 낱말로 거르지 않는다)
export const BOARDS = [
  { id: 'seongnam', sido: '경기', name: '성남교육지원청', city: '성남시', host: 'https://www.goesn.kr/goesn/na/ntt', mi: '23603', bbsId: '17872' },
  { id: 'incheon', sido: '인천', name: '인천 늘봄지원센터', host: 'https://www.ice.go.kr/afterschool/na/ntt', mi: '10571', bbsId: '1534', all: true },
  { id: 'busan', sido: '부산', name: '부산시교육청', host: 'https://www.pen.go.kr/main/na/ntt', mi: '30367', bbsId: '2364' },
  { id: 'chungbuk', sido: '충북', name: '충북 방과후늘봄지원센터', host: 'https://www.cbe.go.kr/after/na/ntt', mi: '14200', bbsId: '1999', all: true },
  { id: 'gyeongbuk', sido: '경북', name: '경북교육청', host: 'https://www.gbe.kr/main/na/ntt', mi: '3642', bbsId: '1892' },
]

const GYEONGBUK_SI = /^(포항|경주|김천|안동|구미|영주|영천|상주|문경|경산)$/
const cityName = (c) => (!c ? null : /[시군구]$/.test(c) && c.length > 2 ? c : `${c}${GYEONGBUK_SI.test(c) ? '시' : '군'}`)

// 게시판마다 칸 순서가 달라 표 제목으로 칸을 찾는다.
export function parseBoard(html, board) {
  const heads = [...(html.match(/<thead[\s\S]*?<\/thead>/)?.[0] || '').matchAll(/<th[^>]*>([\s\S]*?)<\/th>/g)].map((m) => text(m[1]))
  return [...html.matchAll(/<tr[^>]*>([\s\S]*?)<\/tr>/g)].flatMap(([, row]) => {
    const link = row.match(/<a [^>]*data-id="(\d+)"[^>]*>([\s\S]*?)<\/a>/)
    if (!link) return []
    const cells = [...row.replace(/<!--[\s\S]*?-->/g, '').matchAll(/<td[^>]*>([\s\S]*?)<\/td>/g)].map((m) => text(m[1]))
    const cell = (re) => cells[heads.findIndex((h) => re.test(h))] || ''
    const dates = (s) => (s.match(/\d{4}[./]\d{2}[./]\d{2}/g) || []).map(isoDate)
    const title = text(link[2]).replace(/^(제목|새글|N)\s+/g, '').replace(/^(제목|새글|N)\s+/g, '').replace(/\s*(새\s?글|새로운 글)$/, '')
    const school = cell(/학교명|기관명/) || cell(/작성자/).replace(/^작성자\s*/, '')
    return [{
      source: board.id,
      sido: board.sido,
      title,
      school: /(학교|유치원|초|중|고)$/.test(school) ? school : schoolOf(title),
      region: board.city || cityName(cell(/^지역/)),
      field: '',
      posted: dates(cell(/등록일|작성일/) || cell(/시작일/))[0] || null,
      deadline: dates(cell(/마감|종료일|접수기간/)).pop() || null,
      url: `${board.host}/selectNttInfo.do?mi=${board.mi}&bbsId=${board.bbsId}&nttSn=${link[1]}`,
    }]
  })
}

async function fetchBoard(board, since, maxPages) {
  const jobs = []
  for (let page = 1; page <= maxPages; page++) {
    const res = await fetch(`${board.host}/selectNttList.do?mi=${board.mi}&bbsId=${board.bbsId}&currPage=${page}`, {
      headers: { 'User-Agent': AGENT }, next: { revalidate: HOUR }, signal: AbortSignal.timeout(15000),
    })
    if (!res.ok) throw new Error(`${res.status} ${board.name}`)
    const rows = parseBoard(await res.text(), board)
    jobs.push(...rows.filter((j) => j.posted >= since))
    if (!rows.length || rows.some((j) => j.posted < since)) break
  }
  return jobs.filter((j) => (board.all || AFTERSCHOOL.test(j.title)) && !NOT_INSTRUCTOR.test(j.title))
}

// 학교 홈페이지 게시판(성남·안양·과천·군포·의왕). 주소 목록은 scripts/jobs_schools.py 가 만든다.
// 강사 모집 글만
const isJobPost = (title) => /강사|위탁/.test(title) && AFTERSCHOOL.test(title) && isRecruit(title)
// 학생 수강신청 안내: 지금 어떤 과목이 운영되는지 알 수 있다.
const isProgramGuide = (title) => /수강\s?(신청|생)/.test(title) && /방과\s?후|늘봄|맞춤형|돌봄/.test(title)
export const fetchPrograms = (since) => fetchSchools(since, 5, isProgramGuide)

// 한 학교는 홈페이지의 모든 게시판에서 수강신청·공개수업·만족도 글을 모은다.
// wide: 최근 3년, 게시판 20쪽까지. 보관하는 글은 isUsefulNotice 와 같은 기준(화면도 같음).
export async function fetchSchoolNotices(name, since, wide = false) {
  const school = SCHOOLS.find((s) => s.name === name)
  if (!school) return []
  const main = await (await fetch(school.home, { headers: { 'User-Agent': AGENT }, cache: 'no-store', signal: AbortSignal.timeout(20000) })).text()
  const links = [...main.matchAll(/href="([^"]*selectNttList\.do\?[^"]+)"/g)].map((m) => new URL(m[1].replace(/&amp;/g, '&'), school.home).href)
  return fetchSchools(since, wide ? 20 : 5, isUsefulNotice, [{ ...school, all: true, boards: [...new Set(links)] }])
}

async function fetchSchools(since, maxPages, keep = isJobPost, schools = SCHOOLS) {
  const boards = schools.flatMap((school) => school.boards.map((address) => {
    const url = new URL(address)
    return {
      school,
      id: 'school', all: school.all, sido: '경기', name: school.name, city: school.region,
      host: url.origin + url.pathname.replace(/\/selectNttList\.do$/, ''),
      mi: url.searchParams.get('mi'), bbsId: url.searchParams.get('bbsId'),
    }
  }))
  const found = []
  let failed = 0
  for (let i = 0; i < boards.length; i += 24) {
    const part = await Promise.allSettled(boards.slice(i, i + 24).map(async (board) =>
      (await fetchBoard(board, since, maxPages)).map((j) => ({ ...j, school: board.school.name }))))
    part.forEach((r) => (r.status === 'fulfilled' ? found.push(...r.value) : failed++))
  }
  if (failed > boards.length / 2) throw new Error('학교 홈페이지')
  return [...new Map(found.filter((j) => keep(j.title)).map((j) => [j.url, j])).values()]
}

const HOMES = new Map(SCHOOLS.map((s) => [`${schoolKey(s.name)}|${s.region.split(' ')[0]}`, s.home]))

// 서울교육일자리포털
const SEOUL = 'https://work.sen.go.kr/work/search/recInfo'

export function parseSeoul(html) {
  return html.split('<li class="flex_cont">').slice(1).flatMap((block) => {
    const sn = block.match(/q_rcrtSn=(\d+)/)?.[1]
    if (!sn) return []
    const head = text(block.match(/<span class="s_title">([\s\S]*?)<\/span>/)?.[1])
    const plain = text(block)
    return [{
      source: 'seoul',
      sido: '서울',
      title: text(block.match(/<h4 class="list_title">([\s\S]*?)<\/h4>/)?.[1]),
      school: head.split('|')[0].trim(),
      region: plain.match(/모집정보\s*([가-힣]+구)/)?.[1] || null,
      field: plain.match(/과목\(담당업무\)\s*(.*?)\s*채용인원/)?.[1] || '',
      posted: head.match(/등록일\s*:\s*(\d{4}-\d{2}-\d{2})/)?.[1] || null,
      deadline: isoDate(plain.match(/접수기간[^~]*~\s*(\d{4}\.\d{2}\.\d{2})/)?.[1]),
      url: `${SEOUL}/BD_selectRecDetail.do?q_rcrtSn=${sn}`,
    }]
  })
}

async function fetchSeoul(history, maxPages) {
  const jobs = []
  for (let page = 1; page <= maxPages; page++) {
    const res = await fetch(`${SEOUL}/BD_selectSrchRecInfo.do?q_rowPerPage=100&q_currPage=${page}${history ? '&q_recClosed=y' : ''}`, {
      headers: { 'User-Agent': AGENT }, next: { revalidate: HOUR }, signal: AbortSignal.timeout(20000),
    })
    if (!res.ok) throw new Error(`${res.status} 서울교육일자리포털`)
    const rows = parseSeoul(await res.text())
    jobs.push(...rows)
    if (rows.length < 100) break
  }
  return jobs.filter((j) => AFTERSCHOOL.test(`${j.title} ${j.field}`) && !NOT_INSTRUCTOR.test(j.title))
}

export function parseCenter(html) {
  return [...html.matchAll(/<tr>([\s\S]*?)<\/tr>/g)].flatMap(([, row]) => {
    const link = row.match(/fnView\('(\d+)'[^>]*>([\s\S]*?)<\/a>/)
    if (!link) return []
    const title = text(link[2])
    return [{
      source: 'center',
      title,
      school: schoolOf(title),
      region: null,
      field: '',
      posted: isoDate(row.match(/(\d{4}\.\d{2}\.\d{2})/)?.[1]),
      deadline: null, // 목록에 마감일이 없다.
      url: CENTER_BOARD,
    }]
  })
}

async function fetchRecruit(history, maxPages) {
  const jobs = []
  // A: 기간제·사립교원(유치원·방과후 위탁 공고가 섞여 있음), B: 시간강사(방과후 포함)
  for (const code of ['A', 'B']) {
    for (let page = 1; page <= maxPages; page++) {
      const rows = parseRecruit(await post(`${RECRUIT}/hnfpPbancList.do`, {
        mi: '10502', currPage: String(page), srchEcptDl: history ? 'N' : 'Y', srchOcptCd: code, pageIndex: '50',
      }))
      jobs.push(...rows)
      if (rows.length < 50) break
    }
  }
  return jobs.filter((j) => {
    const all = `${j.title} ${j.field}`
    return AFTERSCHOOL.test(all) && !NOT_INSTRUCTOR.test(j.title)
  })
}

async function fetchCenter(since, maxPages) {
  const jobs = []
  for (let page = 1; page <= maxPages; page++) {
    const rows = parseCenter(await post(`${CENTER}/module/ntt/unity/selectNttListAjax.do`, {
      siteSeq: '20000000016', bbsSeq: '20000001452', pageIndex: String(page), menuSeq: '20000000305',
      mngrAt: 'N', sitecntntsSeq: '20000002694',
    }))
    jobs.push(...rows.filter((j) => j.posted >= since))
    if (!rows.length || rows.some((j) => j.posted < since)) break
  }
  return jobs.filter((j) => !NOT_INSTRUCTOR.test(j.title))
}

// 학교 이름·연도·흔한 말을 빼고 남은 글자 쌍이 얼마나 겹치는지(0~1).
export function similarity(a, b) {
  const grams = (title) => {
    const core = title
      .replace(/[가-힣]+?(초등학교|중학교|고등학교|유치원)/g, '')
      .replace(/20\d\d(학년도|년)?|모집|채용|공고|안내|강사|\(.*?차\)/g, '')
      .replace(/[^가-힣A-Za-z0-9]/g, '')
    return new Set(Array.from({ length: Math.max(core.length - 1, 0) }, (_, i) => core.slice(i, i + 2)))
  }
  const x = grams(a)
  const y = grams(b)
  if (!x.size && !y.size) return 1
  const both = [...x].filter((g) => y.has(g)).length
  return both / (x.size + y.size - both || 1)
}

const days = (a, b) => Math.abs(new Date(a) - new Date(b)) / 86400000

// 같은 학교가 여러 곳에 올린 같은 공고는 하나로 묶는다. 같은 곳의 재공고는 그대로 둔다.
export function merge(...lists) {
  const merged = []
  for (const list of lists) {
    for (const item of list) {
      let best = null
      let bestScore = 0.3
      for (const j of merged) {
        if (!item.school || !j.school || item.sido !== j.sido || j.links.some((l) => l.source === item.source)) continue
        if (schoolKey(item.school) !== schoolKey(j.school) || days(item.posted, j.posted) > 4) continue
        const score = similarity(item.title, j.title)
        if (score >= bestScore) [best, bestScore] = [j, score]
      }
      if (best) {
        best.links.push({ source: item.source, url: item.url })
        best.deadline ||= item.deadline
        best.region ||= item.region
      } else {
        merged.push({ ...item, links: [{ source: item.source, url: item.url }] })
      }
    }
  }
  return merged
}

// history: 마감된 것까지 지난 1년치를 읽는다(처음 한 번 쌓을 때).
export async function loadJobs({ history = false } = {}) {
  const today = new Date(Date.now() + 9 * HOUR * 1000).toISOString().slice(0, 10) // 한국 날짜
  const since = new Date(new Date(today) - (history ? 365 : 14) * 86400000).toISOString().slice(0, 10)
  const maxPages = history ? 150 : 15
  const names = ['서울교육일자리포털', '경기 구인구직홈페이지', ...BOARDS.map((o) => o.name), '방과후·돌봄 지원센터', '학교 홈페이지']
  const results = await Promise.allSettled([fetchSeoul(history, maxPages), fetchRecruit(history, maxPages), ...BOARDS.map((o) => fetchBoard(o, since, maxPages)), fetchCenter(since, maxPages), fetchSchools(since, history ? 3 : 1)])
  const lists = results.map((r) => (r.status === 'fulfilled' ? r.value.map((j) => ({ sido: '경기', ...j })) : []))
  const jobs = merge(...lists).filter((j) => history || !j.deadline || j.deadline >= today)

  // 지역이 없거나 구까지 나뉘는 곳은 학교 주소로 확인한다.
  const needsLookup = (j) => j.school && j.sido !== '서울' && (!j.region || !/[시군구]$/.test(j.region) || /^(성남|수원|고양|용인|안양|안산|부천|청주|포항)시$/.test(j.region))
  const key = (j) => `${j.sido}|${j.school}`
  const wanted = [...new Map(jobs.filter(needsLookup).map((j) => [key(j), j])).values()]
  const regions = new Map()
  for (let i = 0; i < wanted.length; i += 8) {
    const part = wanted.slice(i, i + 8)
    const found = await Promise.all(part.map((j) => regionOf(j.school, j.sido)))
    part.forEach((j, n) => regions.set(key(j), found[n]))
  }

  return {
    today,
    failed: names.filter((_, i) => results[i].status === 'rejected'),
    jobs: jobs
      .map(({ source, url, field, ...j }) => ({
        ...j,
        region: (needsLookup(j) && regions.get(key(j))) || j.region || '지역 확인 필요',
        subjects: subjectsOf(`${j.title} ${field}`),
        field,
        home: (j.sido === '경기' && HOMES.get(`${schoolKey(j.school)}|${((needsLookup(j) && regions.get(key(j))) || j.region || '').split(' ')[0]}`)) || null,
      }))
      .sort((a, b) => (b.posted || '').localeCompare(a.posted || '')),
  }
}
