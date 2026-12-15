import { loadJobs, CENTER_BOARD } from './sources'
import JobList from './JobList'
import { readArchive } from './archive'
import { css, SiteHeader, SiteFooter } from '../site'

export const dynamic = 'force-dynamic'
export const metadata = { title: '전국 방과후 강사 공고 · 발명융합과학교실' }

// 게시판을 매번 읽으면 1분까지 걸려, 저장해 둔 공고(/jobs/collect 가 모은다)를 보여 준다. 저장본을 못 읽을 때만 직접 읽는다.
async function savedJobs() {
  const all = await readArchive().catch(() => [])
  if (!all.length) return loadJobs()
  const day = (ago) => new Date(Date.now() + 9 * 3600000 - ago * 86400000).toISOString().slice(0, 10) // 한국 날짜
  const today = day(0)
  const since = day(14)
  const open = all.filter((j) => (j.deadline ? j.deadline >= today : j.posted >= since))
    .map((j) => ({ ...j, title: j.title.replace(/\s*새로운 글$/, '') }))
  const jobs = [...new Map(open.map((j) => [`${j.links[0].url}|${j.title}`, j])).values()]
    .sort((a, b) => (b.posted || '').localeCompare(a.posted || ''))
  return { jobs, today, failed: [] }
}

export default async function JobsPage() {
  const { jobs, today, failed } = await savedJobs()
  return (
    <>
      <style dangerouslySetInnerHTML={{ __html: css }} />
      <SiteHeader homeOnly />
      <div className="wrap">
        <JobList jobs={jobs} today={today} failed={failed} centerBoard={CENTER_BOARD} />
        <SiteFooter />
      </div>
    </>
  )
}
