'use client'
import { useEffect, useState } from 'react'

// 선생님 로그인은 브라우저 탭(sessionStorage)에만 있어 서버가 못 본다. 토큰을 쿠키로 넘기고 다시 불러온다.
export default function Unlock() {
  const [locked, setLocked] = useState(false)
  useEffect(() => {
    let token = null
    try { token = JSON.parse(sessionStorage.getItem('ivs-teacher-auth'))?.access_token } catch {}
    const cookie = `ivs_jobs=${token}`
    if (token && !document.cookie.split('; ').includes(cookie)) {
      document.cookie = `${cookie}; path=/jobs/school; SameSite=Lax`
      if (document.cookie.split('; ').includes(cookie)) return location.reload()
    }
    setLocked(true)
  }, [])
  if (!locked) return <p>확인 중입니다…</p>
  return (
    <div className="box" style={{ padding: 20 }}>
      <h2>🔒 선생님 전용</h2>
      <p>학교 분석은 승인된 선생님만 볼 수 있습니다. 로그인한 뒤 공고 목록에서 다시 눌러 주세요.</p>
      <p><a href="/index.html">선생님 로그인</a> · <a href="/jobs">공고 목록</a></p>
    </div>
  )
}
