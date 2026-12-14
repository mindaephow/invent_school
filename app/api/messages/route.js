import { createClient } from '@supabase/supabase-js'

// 학생의 '확인했어요': 학생은 자기 행을 읽기만 할 수 있어, 서버가 토큰으로 본인을 확인하고 readAt 만 적는다.
// POST { id }  헤더: Authorization: Bearer <학생 access_token>
export async function POST(request) {
  const token = (request.headers.get('authorization') || '').replace(/^Bearer /, '')
  if (!token) return Response.json({ error: 'unauthorized' }, { status: 401 })
  const sb = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY, { auth: { autoRefreshToken: false, persistSession: false } })
  const { data: auth, error: authError } = await sb.auth.getUser(token)
  if (authError || !auth?.user) return Response.json({ error: 'unauthorized' }, { status: 401 })
  const { id } = await request.json().catch(() => ({}))
  const { data: rows, error } = await sb.from('ivs_students').select('id, data').eq('user_id', auth.user.id)
  if (error) return Response.json({ error: error.message }, { status: 500 })
  const row = rows.find((r) => (r.data.messages || []).some((m) => m.id === id))
  if (!row) return Response.json({ error: 'not found' }, { status: 404 })
  // shortcut: 읽고-고치기라 선생님이 같은 순간 보내면 한쪽이 덮일 수 있다. 잦아지면 전달 전용 표로 옮긴다.
  const messages = row.data.messages.map((m) => (m.id === id && !m.readAt ? { ...m, readAt: Date.now() } : m))
  const { error: saveError } = await sb.from('ivs_students').update({ data: { ...row.data, messages } }).eq('id', row.id)
  if (saveError) return Response.json({ error: saveError.message }, { status: 500 })
  return Response.json({ ok: true })
}
