'use client'
import { useEffect, useRef, useState } from 'react'

// 학교 이름 제목. 화면을 내려 제목이 사라지면 사이트 머리글 바로 아래에 학교 이름 바가 붙어 있는다.
export default function SchoolTitle({ name }) {
  const ref = useRef(null)
  const [top, setTop] = useState(null) // null = 제목이 보이는 중
  useEffect(() => {
    const bar = () => document.querySelector('.topbar')?.getBoundingClientRect().height || 0
    const io = new IntersectionObserver(([e]) => setTop(e.isIntersecting ? null : bar()), { rootMargin: `-${bar()}px 0px 0px 0px` })
    io.observe(ref.current)
    return () => io.disconnect()
  }, [])
  return (
    <>
      <h1 ref={ref}>{name}</h1>
      {top !== null && (
        <div style={{ position: 'fixed', top, left: 0, right: 0, zIndex: 40, background: 'rgba(255,255,255,.94)', backdropFilter: 'blur(10px)', borderBottom: '1px solid #e2e8f0' }}>
          <div style={{ maxWidth: 1080, margin: '0 auto', padding: '7px 24px', display: 'flex', gap: 12, alignItems: 'baseline' }}>
            <strong style={{ fontSize: 15 }}>{name}</strong>
            <a href="/jobs" style={{ fontSize: 12 }}>← 공고 목록</a>
          </div>
        </div>
      )}
    </>
  )
}
