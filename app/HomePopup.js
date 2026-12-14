'use client'
import { useEffect, useRef, useState } from 'react'
import { kstToday } from './lib/popups'

const hideKey = (id) => 'ivs-popup-hide-' + id
const STEP = 44 // 겹쳐 놓을 때 어긋나는 간격 = 제목 줄 높이 (뒤 팝업의 제목이 보인다)

// 게시 중인 팝업을 모두 한꺼번에 띄운다. 최신 것이 맨 앞(맨 아래쪽), 누른 것은 앞으로 온다.
export default function HomePopup() {
  const [list, setList] = useState([])
  const [front, setFront] = useState([]) // 누른 순서
  useEffect(() => {
    fetch('/api/popups')
      .then((r) => r.json())
      .then((d) => setList((d.popups || []).filter((x) => localStorage.getItem(hideKey(x.id)) !== kstToday())))
      .catch(() => {})
  }, [])

  // 처음 자리는 열 때 한 번만 정한다 — 하나를 닫아도 나머지가 움직이지 않게 id 별로 고정
  const [base, setBase] = useState({})
  useEffect(() => {
    setBase((b) => (Object.keys(b).length || !list.length ? b : Object.fromEntries(list.map((p, i) => [p.id, { at: list.length - 1 - i, n: list.length }]))))
  }, [list])

  return list.map((p, i) => base[p.id] && (
    <Popup key={p.id} p={p} {...base[p.id]}
      z={1000 + (front.includes(p.id) ? list.length + front.indexOf(p.id) : list.length - i)}
      onFront={() => setFront((f) => [...f.filter((id) => id !== p.id), p.id])}
      onClose={() => setList((l) => l.filter((x) => x.id !== p.id))} />
  ))
}

// 제목 줄을 끌면 옆으로 옮길 수 있고, 뒤 화면도 그대로 쓸 수 있다.
function Popup({ p, at, n, z, onFront, onClose }) {
  const [pos, setPos] = useState({ x: 0, y: 0 })
  const ref = useRef(null)
  const grab = useRef(null)
  useEffect(() => { if (!ref.current.open) ref.current.show() }, [])

  const down = (e) => { e.currentTarget.setPointerCapture(e.pointerId); grab.current = { x: pos.x, y: pos.y, px: e.clientX, py: e.clientY, r: ref.current.getBoundingClientRect() } }
  // 화면 밖으로 완전히 나가 다시 못 잡는 일이 없게: 가로 60px, 제목 줄 높이만큼은 남긴다
  const move = (e) => {
    const g = grab.current
    if (!g) return
    const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v))
    const dx = clamp(e.clientX - g.px, 60 - g.r.right, window.innerWidth - 60 - g.r.left)
    const dy = clamp(e.clientY - g.py, -g.r.top, window.innerHeight - 60 - g.r.top)
    setPos({ x: g.x + dx, y: g.y + dy })
  }
  const up = () => { grab.current = null }
  const spread = (n - 1) * STEP
  const shift = at * STEP - spread / 2
  const img = p.image && <img src={p.image} alt={p.title} style={{ display: 'block', width: '100%', borderRadius: 10, marginBottom: 12 }} />

  return (
    <dialog ref={ref} onPointerDownCapture={onFront} onKeyDown={(e) => { if (e.key === 'Escape') onClose() }} aria-label={p.title}
      style={{ position: 'fixed', top: '50%', left: '50%', transform: `translate(calc(-50% + ${shift + pos.x}px), calc(-50% + ${shift + pos.y}px))`, margin: 0, zIndex: z, overflow: 'auto', width: 'min(420px, calc(100vw - 32px))', maxHeight: `calc(100vh - ${spread + 32}px)`, minHeight: 0, padding: 18, border: '1px solid var(--line)', borderRadius: 16, boxShadow: '0 16px 48px rgba(0,0,0,0.3)', background: 'var(--panel)', color: 'var(--ink)' }}>
      <h2 onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up} title="끌어서 옮길 수 있어요"
        style={{ margin: '-18px -18px 12px', padding: '14px 18px', fontSize: 19, cursor: 'move', touchAction: 'none', userSelect: 'none', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>⠿ {p.title}</h2>
      {p.link ? <a href={p.link}>{img}</a> : img}
      {p.text && <p style={{ whiteSpace: 'pre-line', margin: '0 0 12px', lineHeight: 1.6 }}>{p.text}</p>}
      {p.link && <p style={{ margin: '0 0 12px' }}><a href={p.link}>자세히 보기 →</a></p>}
      <div style={{ display: 'flex', justifyContent: 'space-between', gap: 10 }}>
        <button type="button" className="btn" onClick={() => { localStorage.setItem(hideKey(p.id), kstToday()); onClose() }}>오늘 하루 보지 않기</button>
        <button type="button" className="btn" onClick={onClose}>닫기</button>
      </div>
    </dialog>
  )
}
