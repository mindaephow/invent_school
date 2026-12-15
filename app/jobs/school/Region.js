import AREA from './area.json'

// 지역 칸: 왼쪽 지도, 오른쪽 지역 분석(확인한 사실만).
export default function Region({ name, zone, map }) {
  const area = AREA[name]
  return (
    <section className="box" style={{ padding: 20 }}>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: 20 }}>
        <div>
          <iframe title={`${name} 주변 지도`} loading="lazy" scrolling="no" style={{ width: '100%', height: 392, border: 0, borderRadius: 12 }} {...map} />
          <div className="links" style={{ marginTop: 8 }}>
            <a href={`https://map.naver.com/p/search/${encodeURIComponent(name)}`} target="_blank" rel="noopener noreferrer">네이버 지도 ↗</a>
            <a href={`https://map.kakao.com/?q=${encodeURIComponent(name)}`} target="_blank" rel="noopener noreferrer">카카오맵 ↗</a>
          </div>
        </div>
        <div>
          <h2>지역 분석</h2>
          {area ? area.items.map(([title, lines]) => (
            <div className="line" key={title} style={{ display: 'block' }}>
              <b>{title}</b>
              {lines.map((l) => <div key={l}>{l}</div>)}
            </div>
          )) : zone ? zone.apartments.map((a) => <div className="line" key={a.name} style={{ display: 'block' }}><b>{a.name}</b> {a.dongs.length}개 동</div>)
            : <p className="note" style={{ margin: 0 }}>이 학교는 아직 지역 자료를 확인하지 않았습니다.</p>}
          {area && <p className="note" style={{ margin: '8px 0 0' }}>{area.checked} 기준</p>}
        </div>
      </div>
    </section>
  )
}
