// 홈페이지가 읽는 공개 팝업 목록(켜져 있고 게시 기간 안인 것만). 서버 전용 키 사용.
import { createClient } from '@supabase/supabase-js'
import { readPopups, activePopups } from '../../lib/popups'

export const dynamic = 'force-dynamic'
// Next 가 저장소 요청 응답을 저장해 두면 만료된 서명 주소(400)·고치기 전 목록을 다시 쓴다
export const fetchCache = 'force-no-store'

export async function GET() {
  try {
    const sb = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY, { auth: { autoRefreshToken: false, persistSession: false } })
    return Response.json({ popups: activePopups(await readPopups(sb)) }, { headers: { 'Cache-Control': 'no-store' } })
  } catch (e) {
    console.error('popups', e.message)
    return Response.json({ popups: [] })
  }
}
