// 학교 홈페이지 "학교현황" 표에서 지금 학생 수를 읽는다(나이스에는 학생 수가 없다). 못 읽으면 null.
const get = async (url) => (await fetch(url, { headers: { 'User-Agent': 'invent-school-jobs/1.0' }, next: { revalidate: 86400 }, signal: AbortSignal.timeout(8000) })).text()
const plain = (s) => s.replace(/<[^>]+>/g, '').replace(/&nbsp;|\s+/g, '')

export function parseStudents(html) {
  for (const [table] of html.replace(/<!--[\s\S]*?-->/g, '').matchAll(/<table[\s\S]*?<\/table>/g)) {
    const rows = [...table.matchAll(/<tr[\s\S]*?<\/tr>/g)].map(([tr]) => [...tr.matchAll(/<t[hd][^>]*>([\s\S]*?)<\/t[hd]>/g)].map((m) => plain(m[1])))
    const head = rows.find((r) => r.includes('1학년'))
    if (!head) continue
    const cols = head.slice(head.indexOf('1학년')) // 1학년 … 계
    const sum = cols.findIndex((h) => /^(계|합계|총계)$/.test(h))
    // "학생수" 줄부터: 한 줄이면 그 줄, 남·여·계로 나뉘면 각 줄.
    const start = rows.findIndex((r) => /^학생(수)?$|^학생수/.test(r[0] || ''))
    if (sum < 0 || start < 0) continue
    const found = {}
    for (const r of rows.slice(start, start + 4)) {
      if (r.length < cols.length) continue
      const label = r.slice(0, r.length - cols.length).join('')
      const values = r.slice(-cols.length).map((v) => Number(v.replace(/[,명]/g, '')))
      const key = /남/.test(label) ? 'boys' : /여/.test(label) ? 'girls' : /계|학생/.test(label) ? 'all' : null
      if (key && values[sum] > 0 && values.every(Number.isInteger)) found[key] = values // 소수는 학급당 평균 줄이다.
    }
    const all = found.all || (found.boys && found.girls && found.boys.map((n, i) => n + found.girls[i]))
    if (!all) continue
    return {
      total: all[sum],
      boys: found.boys?.[sum] || null,
      girls: found.girls?.[sum] || null,
      grades: cols.flatMap((h, i) => (/^[1-6]학년$/.test(h) ? [[Number(h[0]), all[i]]] : [])),
    }
  }
  return null
}

export async function studentsOf(home) {
  if (!home) return null
  try {
    const main = await get(home)
    const link = [...main.matchAll(/<a [^>]*href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/g)].find((m) => /^(학교현황|학생현황)$/.test(plain(m[2])))
    if (!link) return null
    const url = new URL(link[1].replace(/&amp;/g, '&'), home).href
    return { url, ...parseStudents(await get(url)) } // 표를 못 읽어도 학교현황 주소는 돌려준다.
  } catch {
    return null
  }
}

// 학교 홈페이지 "오시는길"의 카카오 지도(학교 핀)를 가리키는 값. 없으면 null.
export async function mapOf(home) {
  if (!home) return null
  try {
    const main = await get(home)
    const link = [...main.matchAll(/<a [^>]*href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/g)].find((m) => /^(오시는길|찾아오시는길|학교위치)$/.test(plain(m[2])))
    if (!link) return null
    const page = await get(new URL(link[1].replace(/&amp;/g, '&'), home).href)
    const timestamp = page.match(/"timestamp"\s*:\s*"(\d+)"/)?.[1]
    const key = page.match(/"key"\s*:\s*"(\w+)"/)?.[1]
    return timestamp && key ? { timestamp, key } : null
  } catch {
    return null
  }
}
