// 초등학교 통학구역: 교육지원청이 해마다 올리는 "확정 공고"의 관할구역표(xlsx)에서 그 학교의 아파트 단지와 동을 읽는다.
import { unzipSync, strFromU8 } from 'fflate'

const HOST = 'https://www.goeay.kr'
const BOARD = `${HOST}/goeay/na/ntt/selectNttList.do?mi=10173&bbsId=5143`
const OFFICE_CITIES = ['과천', '안양'] // 안양과천교육지원청이 맡는 곳. 다른 지원청은 게시판을 더해야 한다.
const get = (url) => fetch(url, { headers: { 'User-Agent': 'invent-school-jobs/1.0' }, next: { revalidate: 86400 }, signal: AbortSignal.timeout(10000) })
const text = (xml) => [...xml.matchAll(/<t[^>]*>([^<]*)<\/t>/g)].map((m) => m[1]).join('')

export function xlsxRows(bytes) {
  const files = unzipSync(new Uint8Array(bytes), { filter: (f) => /sharedStrings\.xml$|worksheets\/sheet\d+\.xml$/.test(f.name) })
  const xml = (n) => strFromU8(files[n]).replace(/<(\/?)x:/g, '<$1') // 태그에 x: 접두어가 붙은 파일이 있다.
  const shared = [...xml('xl/sharedStrings.xml').matchAll(/<si>([\s\S]*?)<\/si>/g)].map((m) => text(m[1]))
  return Object.keys(files).filter((n) => n.includes('worksheets')).flatMap((n) =>
    [...xml(n).matchAll(/<row [^>]*>([\s\S]*?)<\/row>/g)].map((r) =>
      [...r[1].matchAll(/<c [^>]*?(?:\/>|>([\s\S]*?)<\/c>)/g)].map((c) => {
        const v = c[1]?.match(/<v>([^<]*)<\/v>/)?.[1] || ''
        return / t="s"/.test(c[0]) ? shared[Number(v)] || '' : v
      })))
}

// "과천지식정보타운 과천 린파밀리에 801동 각층 1~2호" → 단지 "과천 린파밀리에", 동 "801"
export function complexes(areas) {
  const found = new Map()
  for (const area of areas) {
    const m = area.replace(/과천지식정보타운\s?/, '').match(/^(.*?)\s?(\d{2,4})동/)
    if (!m) continue
    const name = m[1].trim() || '기타'
    if (!found.has(name)) found.set(name, new Set())
    found.get(name).add(m[2])
  }
  return [...found].map(([name, dongs]) => ({ name, dongs: [...dongs].sort((a, b) => a - b) }))
}

export async function zoneOf(school, address) {
  const city = OFFICE_CITIES.find((c) => address?.includes(`${c}시`))
  if (!city) return null
  try {
    const list = await (await get(BOARD)).text()
    // 게시판은 새 글이 위에 있다: 그 시의 가장 최근 "확정 공고".
    const post = [...list.matchAll(/<tr[\s\S]*?<\/tr>/g)].map(([tr]) => ({
      id: tr.match(/data-id="(\d+)"|nttSn=(\d+)|'(\d{6,})'/)?.slice(1).find(Boolean),
      title: tr.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' '),
    })).find((p) => p.id && p.title.includes(city) && /통학구역 확정/.test(p.title))
    if (!post) return null
    const url = `${HOST}/goeay/na/ntt/selectNttInfo.do?mi=10173&bbsId=5143&nttSn=${post.id}`
    const page = await (await get(url)).text()
    const file = [...page.matchAll(/AddUploadedFile\("\w+",\s*"([^"]+)",\s*"([^"]+)"/g), ...page.matchAll(/href="([^"]+\.xlsx)"/g)]
      .map((m) => m[2] || m[1]).find((p) => /\.xlsx$/i.test(p))
    if (!file) return null
    const rows = xlsxRows(await (await get(new URL(file, url).href)).arrayBuffer())
    const head = rows.find((r) => r.includes('통학구역') && r.includes('관할구역'))
    if (!head) return null
    const [at, area] = [head.indexOf('통학구역'), head.indexOf('관할구역')]
    const short = school.replace(/초등학교$/, '초')
    const apartments = complexes(rows.filter((r) => r[at] === short).map((r) => r[area] || ''))
    return apartments.length ? { apartments, url, year: post.title.match(/(20\d\d)학년도/)?.[1] } : null
  } catch {
    return null
  }
}
