import fs from 'fs'
import path from 'path'
import { unzipSync, strFromU8 } from 'fflate'
import { createClient } from '@supabase/supabase-js'

// 발명교실 유튜브 화면은 본사 관리자만 받는다(사용자 2026-12-24). 주소를 알아도 관리자가 아니면 내용 파일이 내려가지 않는다.
// 관리자 확인은 app/jobs/allowed.js 와 같은 방식: 쿠키의 로그인 토큰을 서버가 확인한다.
export const dynamic = 'force-dynamic'

const page = () => fs.readFileSync(path.join(process.cwd(), 'app/youtube.html/content.html'), 'utf8')
const html = (body, status) => new Response(body, { status, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'private, no-store' } })

async function isAdmin(token) {
  if (!token) return false
  try {
    const sb = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY, { auth: { persistSession: false }, global: { fetch: (url, init) => fetch(url, { ...init, cache: 'no-store' }) } })
    const { data } = await sb.auth.getUser(token)
    return data?.user?.app_metadata?.role === 'admin'
  } catch {
    return false
  }
}

// 확정본 zip 에서 글로 된 코드만 꺼낸다 → { 파일: 글 }
const codeTexts = (zip) => Object.fromEntries(Object.entries(unzipSync(zip, { filter: (f) => f.originalSize < 200000 && /robot-video-system\/.*(\.(jsx?|mjs|py)|음성대본\.md)$/.test(f.name) })).map(([name, raw]) => [name.split('robot-video-system/')[1], strFromU8(raw)]))

// 관리자가 아닐 때 보내는 화면: 로그인 세션은 브라우저에만 있으므로, 관리자 세션이면 쿠키에 담아 한 번 다시 연다.
function gate(content) {
  const key = (name) => content.match(new RegExp(name + " *= *'([^']+)'"))[1]
  return `<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>관리자 전용</title>
<body style="font-family:sans-serif;text-align:center;padding:60px 20px"><p id="msg">확인 중…</p><p><a href="/index.html">선생님 로그인</a></p>
<script src="/vendor/supabase.min.js"></script><script>
(async () => {
  try {
    const sb = window.supabase.createClient('${key('SUPABASE_URL')}', '${key('SUPABASE_KEY')}', { auth: { storage: sessionStorage, storageKey: 'ivs-teacher-auth', persistSession: true, autoRefreshToken: true } });
    const { data } = await sb.auth.getSession(); const s = data && data.session;
    if (s && s.user && s.user.app_metadata && s.user.app_metadata.role === 'admin' && !document.cookie.includes(s.access_token)) {
      document.cookie = 'ivs_adm=' + s.access_token + '; path=/youtube.html; max-age=60; samesite=strict' + (location.protocol === 'https:' ? '; secure' : '');
      if (document.cookie.includes(s.access_token)) return location.reload();
    }
  } catch (e) { /* 로그인 정보를 못 읽으면 관리자 아님 */ }
  document.getElementById('msg').textContent = '관리자만 볼 수 있어요.';
})();
</script></body></html>`
}

export async function GET(request) {
  const content = page(), admin = await isAdmin(request.cookies.get('ivs_adm')?.value), query = new URL(request.url).searchParams, code = query.get('code')
  if (admin && /^\d{2}$/.test(code || '')) { // 편 확정본(코드) 내려받기: 만든 PC 에만 있는 파일
    const file = path.join(process.cwd(), 'docs/발명교실유튜브_참고/확정본', code + '편.zip')
    if (query.get('view') && fs.existsSync(/*turbopackIgnore: true*/ file)) return Response.json(codeTexts(fs.readFileSync(/*turbopackIgnore: true*/ file)), { headers: { 'Cache-Control': 'private, no-store' } })
    return fs.existsSync(/*turbopackIgnore: true*/ file) ? new Response(fs.readFileSync(/*turbopackIgnore: true*/ file), { headers: { 'Content-Type': 'application/zip', 'Cache-Control': 'private, no-store' } }) : new Response('', { status: 404 })
  }
  return admin ? html(content, 200) : html(gate(content), 401)
}
