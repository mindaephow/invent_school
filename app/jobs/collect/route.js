// 공고를 읽어 저장한다. 매일 한 번 Vercel cron 이 부른다. 처음 한 번은 ?history=1 로 지난 1년치를 담는다.
import { loadJobs, fetchPrograms, fetchSchoolNotices } from '../sources'
import { saveArchive } from '../archive'
import { saveDocs, updateInfo, savePrograms } from '../docs'

// 서류까지 보관하는 지역. 넓힐 때 여기에 더한다.
const DOC_CITIES = /^(성남|안양|과천|군포|의왕)시/

export const dynamic = 'force-dynamic'
export const maxDuration = 60

export async function GET(request) {
  const secret = process.env.CRON_SECRET
  const allowed = process.env.NODE_ENV === 'development' || (secret && request.headers.get('authorization') === `Bearer ${secret}`)
  if (!allowed) return Response.json({ error: 'unauthorized' }, { status: 401 })
  const budget = (ms) => (process.env.NODE_ENV === 'development' ? 500000 : ms)
  // ?programs=1: 학교의 수강신청 안내문을 모은다(운영 중인 과목 파악).
  if (new URL(request.url).searchParams.get('programs') === '1') {
    // &wide=1: 최근 3년, 방과후 밖의 글(교육과정·학사 등)까지.
    const wide = new URL(request.url).searchParams.get('wide') === '1'
    const since = new Date(Date.now() - (wide ? 3 * 365 : 365) * 86400000).toISOString().slice(0, 10)
    // &school=학교이름: 그 학교의 안내글을 모든 게시판에서 모은다.
    const only = new URL(request.url).searchParams.get('school')
    const items = (await (only ? fetchSchoolNotices(only, since, wide) : fetchPrograms(since))).map((p) => ({ school: p.school, region: p.region, title: p.title, posted: p.posted, links: [{ source: 'school', url: p.url }] }))
    const total = await savePrograms(items)
    const docs = await saveDocs(items, budget(25000))
    return Response.json({ programs: items.length, total, docs, info: await updateInfo(budget(10000)) })
  }
  const history = new URL(request.url).searchParams.get('history') === '1'
  const { jobs, failed } = await loadJobs({ history })
  const archive = await saveArchive(jobs)
  const local = jobs.filter((j) => j.sido === '경기' && DOC_CITIES.test(j.region))
  const docs = await saveDocs(local, process.env.NODE_ENV === 'development' ? 500000 : 25000)
  const info = await updateInfo(process.env.NODE_ENV === 'development' ? 500000 : 10000)
  return Response.json({ collected: jobs.length, failed, ...archive, docs, info })
}
