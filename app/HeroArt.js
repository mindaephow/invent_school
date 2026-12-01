// 첫 화면에서 돌아가며 보이는 수업 그림. 그림 하나당 4초(site.js 의 .hero-art 24초 = 6개 × 4초).
const SCENES = [
  // 구슬 굴리기
  <>
    <path d="M20 40 L190 96" stroke="var(--blue)" strokeWidth="10" />
    <path d="M170 132 L330 96" stroke="var(--blue)" strokeWidth="10" opacity="0.85" />
    <path d="M250 190 L410 236" stroke="var(--blue)" strokeWidth="10" opacity="0.7" />
    <circle cx="46" cy="20" r="14" fill="var(--accent)" />
    <path d="M62 30 C 96 44, 128 44, 150 56" stroke="var(--accent)" strokeWidth="3" strokeDasharray="2 9" />
    <path d="M198 106 C 214 120, 196 124, 176 128" stroke="var(--accent)" strokeWidth="3" strokeDasharray="2 9" />
    <path d="M326 108 C 344 130, 300 150, 262 184" stroke="var(--accent)" strokeWidth="3" strokeDasharray="2 9" />
    <rect x="380" y="200" width="6" height="34" rx="3" fill="var(--ink-soft)" />
    <path d="M386 200 L410 209 L386 218 Z" fill="var(--accent)" />
  </>,
  // 로켓 발사
  <>
    <path d="M40 236 H380" stroke="var(--blue)" strokeWidth="10" opacity="0.35" />
    <circle cx="70" cy="60" r="4" fill="var(--blue)" />
    <circle cx="350" cy="40" r="6" fill="var(--accent)" />
    <circle cx="372" cy="150" r="3" fill="var(--blue)" />
    <g className="move fly-rocket">
      <path d="M96 232 C 130 214, 150 196, 170 174" stroke="var(--accent)" strokeWidth="3" strokeDasharray="2 9" />
      <g transform="translate(232 112) rotate(45)">
        <path d="M-30 40 L-54 72 L-26 62 Z M30 40 L54 72 L26 62 Z" fill="var(--blue)" />
        <path d="M0 -86 C 30 -56, 36 -8, 28 62 H-28 C -36 -8, -30 -56, 0 -86 Z" fill="var(--panel)" stroke="var(--blue)" strokeWidth="8" />
        <circle cx="0" cy="-22" r="14" fill="var(--blue-soft)" stroke="var(--blue)" strokeWidth="6" />
        <path d="M-16 74 C -12 100, 0 112, 0 120 C 0 112, 12 100, 16 74 Z" fill="var(--accent)" />
      </g>
    </g>
  </>,
  // 비행기 날리기
  <>
    <path d="M50 60 h56 M300 214 h70 M330 52 h40" stroke="var(--blue)" strokeWidth="12" opacity="0.22" />
    <g className="move fly-plane">
      <path d="M40 190 C 96 214, 128 150, 178 150" stroke="var(--accent)" strokeWidth="3" strokeDasharray="2 9" />
      <path d="M180 132 L350 70 L262 190 L240 150 Z" fill="var(--panel)" stroke="var(--blue)" strokeWidth="8" />
      <path d="M240 150 L350 70" stroke="var(--blue)" strokeWidth="6" />
      <path d="M240 150 L244 196 L264 174" stroke="var(--accent)" strokeWidth="8" />
    </g>
  </>,
  // 블록 조립
  <>
    <path d="M50 232 H370" stroke="var(--blue)" strokeWidth="10" opacity="0.35" />
    <g fill="var(--blue)">
      <rect x="92" y="172" width="116" height="52" rx="8" />
      <rect x="112" y="158" width="30" height="16" rx="5" /><rect x="158" y="158" width="30" height="16" rx="5" />
      <rect x="214" y="172" width="116" height="52" rx="8" opacity="0.75" />
      <rect x="234" y="158" width="30" height="16" rx="5" opacity="0.75" /><rect x="280" y="158" width="30" height="16" rx="5" opacity="0.75" />
    </g>
    <g className="move drop-block" fill="var(--accent)">
      <rect x="153" y="105" width="116" height="52" rx="8" />
      <rect x="173" y="91" width="30" height="16" rx="5" /><rect x="219" y="91" width="30" height="16" rx="5" />
    </g>
  </>,
  // 로봇 만들기
  <>
    <path d="M50 232 H370" stroke="var(--blue)" strokeWidth="10" opacity="0.35" />
    <g className="move bob">
      <path d="M210 52 V30" stroke="var(--blue)" strokeWidth="7" />
      <circle cx="210" cy="24" r="9" fill="var(--accent)" />
      <rect x="160" y="52" width="100" height="70" rx="18" fill="var(--panel)" stroke="var(--blue)" strokeWidth="8" />
      <circle cx="188" cy="86" r="9" fill="var(--blue)" /><circle cx="232" cy="86" r="9" fill="var(--blue)" />
      <rect x="150" y="134" width="120" height="62" rx="14" fill="var(--blue)" />
      <circle cx="210" cy="165" r="12" fill="var(--accent)" />
      <path d="M150 150 L112 172 M270 150 L310 120" stroke="var(--blue)" strokeWidth="12" />
      <circle cx="176" cy="212" r="16" fill="var(--ink-soft)" /><circle cx="244" cy="212" r="16" fill="var(--ink-soft)" />
    </g>
  </>,
  // 과학 실험
  <>
    <path d="M50 232 H370" stroke="var(--blue)" strokeWidth="10" opacity="0.35" />
    <path d="M168 178 L142 222 H278 L252 178 Z" fill="var(--accent)" opacity="0.85" />
    <path d="M186 60 V138 L134 226 H286 L234 138 V60" stroke="var(--blue)" strokeWidth="8" />
    <path d="M172 60 H248" stroke="var(--blue)" strokeWidth="8" />
    <g className="move rise" fill="var(--accent)">
      <circle cx="198" cy="150" r="8" /><circle cx="222" cy="112" r="6" /><circle cx="204" cy="74" r="5" /><circle cx="226" cy="34" r="9" />
    </g>
    <path d="M322 100 V200 a16 16 0 0 0 32 0 V100 M314 100 H362" stroke="var(--blue)" strokeWidth="7" opacity="0.7" />
  </>,
]

export default function HeroArt() {
  return (
    <div className="hero-art" aria-hidden="true">
      {SCENES.map((scene, i) => (
        <svg key={i} viewBox="0 0 420 260" fill="none" strokeLinecap="round" strokeLinejoin="round" style={{ '--d': `${i * 4}s` }}>
          {scene}
        </svg>
      ))}
    </div>
  )
}
