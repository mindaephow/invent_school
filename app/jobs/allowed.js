import { cookies } from 'next/headers'
import { createClient } from '@supabase/supabase-js'

// 승인된 선생님·본사 관리자인지 서버에서 확인한다(app/api/admin 의 requireTeacher 와 같은 조건).
export async function allowed() {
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
