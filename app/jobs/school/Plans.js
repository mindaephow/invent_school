// 학교가 올린 계획안 파일만 학년도별로 접어서 보여 준다. years: [{ year, items: [{ posted, title, files }] }]
export default function Plans({ years }) {
  return (
    <section className="box" style={{ padding: 20 }}>
      <h2>계획안</h2>
      {years.map((y) => (
        <details key={y.year} style={{ marginBottom: 8 }}>
          <summary><b>{y.year}학년도</b> <small>{y.items.length}건</small></summary>
          {y.items.map((n, i) => (
            <div key={i} style={{ margin: '12px 0' }}>
              <div>{n.posted} · {n.title}</div>
              <div className="links" style={{ marginTop: 4 }}>
                {n.files.map((f) => <a key={f.href} href={f.href}>⬇ {f.name}</a>)}
              </div>
            </div>
          ))}
        </details>
      ))}
    </section>
  )
}
