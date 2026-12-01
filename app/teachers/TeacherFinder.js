'use client'

import { useState } from 'react'
import { REGIONS } from './profile'

// 분야별 아이콘. 본사가 인증한 분야만 사진 옆에 이름과 함께 보인다. 키는 profile.js 의 BADGES.
const BADGE_ICONS = {
  심리: <path d="M24 38 C12 30 9 24 9 18.5 C9 13.5 12.8 10 17 10 C20.2 10 22.6 11.8 24 14.4 C25.4 11.8 27.8 10 31 10 C35.2 10 39 13.5 39 18.5 C39 24 36 30 24 38 Z" fill="#FF5C77" />,
  발명: (
    <>
      <path d="M24 12 C17.4 12 13 16.8 13 22.6 C13 26.6 15.2 29 17.4 31 C18.8 32.4 19 33.6 19 35 H29 C29 33.6 29.2 32.4 30.6 31 C32.8 29 35 26.6 35 22.6 C35 16.8 30.6 12 24 12 Z" fill="#FFD23F" stroke="#E0A100" strokeWidth="2" />
      <path d="M20 39 H28 M21.5 43 H26.5" stroke="var(--ink-2)" strokeWidth="3" />
      <path d="M24 7 V3 M11 12 L8 9 M37 12 L40 9 M8 23 H4 M40 23 H44" stroke="#F2B705" strokeWidth="3" />
    </>
  ),
  과학: (
    <>
      <path d="M15.5 28 L11 37 C10 39.5 11.5 41 14 41 H34 C36.5 41 38 39.5 37 37 L32.5 28 Z" fill="#2FB57C" />
      <path d="M20 8 V20 L11 37 C10 39.5 11.5 41 14 41 H34 C36.5 41 38 39.5 37 37 L28 20 V8" stroke="var(--blue)" strokeWidth="3" />
      <path d="M17 8 H31" stroke="var(--blue)" strokeWidth="3" />
      <circle cx="22" cy="34" r="2" fill="#fff" />
      <circle cx="26.5" cy="23" r="1.8" fill="#2FB57C" />
    </>
  ),
  로봇: (
    <>
      <path d="M24 14 V9" stroke="var(--blue)" strokeWidth="3" />
      <circle cx="24" cy="8" r="3" fill="var(--accent)" />
      <rect x="11" y="15" width="26" height="22" rx="7" fill="var(--blue)" />
      <circle cx="18.5" cy="24" r="3.2" fill="#fff" />
      <circle cx="29.5" cy="24" r="3.2" fill="#fff" />
      <path d="M19 31 H29 M7 23 V29 M41 23 V29" stroke="#fff" strokeWidth="2.5" />
      <path d="M7 23 V29 M41 23 V29" stroke="var(--blue)" strokeWidth="3" />
    </>
  ),
  골드버그: (
    <>
      <path d="M8 17 L30 25 M18 34 L40 28" stroke="var(--blue)" strokeWidth="4" />
      <circle cx="13" cy="11" r="5.5" fill="var(--accent)" />
      <path d="M33 31 C38 36 32 40 25 40" stroke="var(--accent)" strokeWidth="2" strokeDasharray="1 5" />
    </>
  ),
  항공: <path d="M24 7 C26.2 7 27.5 9.5 27.5 13 V19 L41 27 V31 L27.5 27 V34 L31.5 37.5 V40.5 L24 38.5 L16.5 40.5 V37.5 L20.5 34 V27 L7 31 V27 L20.5 19 V13 C20.5 9.5 21.8 7 24 7 Z" fill="var(--blue)" />,
  로켓: (
    <g transform="rotate(35 24 24)">
      <path d="M17 29 L11 37 L18 35 Z M31 29 L37 37 L30 35 Z" fill="var(--blue)" />
      <path d="M24 6 C32 13 33 25 30 35 H18 C15 25 16 13 24 6 Z" fill="var(--blue)" />
      <circle cx="24" cy="20" r="4" fill="#fff" />
      <path d="M20 37 C21 42 24 44 24 46 C24 44 27 42 28 37 Z" fill="var(--accent)" />
    </g>
  ),
}

function BadgeIcon({ name }) {
  return (
    <svg className="teacher-icon" viewBox="0 0 48 48" fill="none" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {BADGE_ICONS[name]}
    </svg>
  )
}

// teachers: toPublicProfile() 모양의 목록
export default function TeacherFinder({ teachers, phone }) {
  const [region, setRegion] = useState('')
  const shown = region ? teachers.filter((t) => t.regions.includes(region)) : teachers
  return (
    <>
      <label className="region-pick">
        지역 선택
        <select value={region} onChange={(e) => setRegion(e.target.value)}>
          <option value="">전체 지역</option>
          {REGIONS.map((r) => <option key={r}>{r}</option>)}
        </select>
      </label>
      {shown.length === 0 ? (
        <p className="card" role="status">
          {region ? `${region} 지역에 등록된 인증선생님이 아직 없습니다.` : '등록된 인증선생님이 아직 없습니다.'}
        </p>
      ) : (
        <div className="teacher-list">
          {shown.map((t, i) => (
            <article className="card" key={region + i}>
              <div className="teacher-top">
                {t.photo ? (
                  <img className="teacher-photo" src={t.photo} alt={`${t.name} 선생님`} />
                ) : (
                  <svg className="teacher-photo" viewBox="0 0 96 96" aria-hidden="true">
                    <circle cx="48" cy="36" r="17" fill="var(--ink-3)" opacity="0.5" />
                    <path d="M16 90 C20 64 34 58 48 58 C62 58 76 64 80 90 Z" fill="var(--ink-3)" opacity="0.5" />
                  </svg>
                )}
                {t.badges?.length > 0 && (
                  <ul className="teacher-badges">
                    {t.badges.map((b) => (
                      <li key={b} aria-label={`${b} 인증`}><BadgeIcon name={b} />{b}</li>
                    ))}
                  </ul>
                )}
              </div>
              <h3>{t.name} 선생님</h3>
              <dl>
                <dt>활동 지역</dt><dd>{[t.regions.join(', '), t.areas].filter(Boolean).join(' - ') || '-'}</dd>
              </dl>
              {/* 활동 지역까지만 보여주고 나머지는 눌러서 편다 */}
              {t.activeCheckedAt && (
                <p className="teacher-active"><strong>현직 방과후 강사</strong> ({t.activeCheckedAt.slice(0, 7).replace('-', '.')} 확인)<br />성범죄·아동학대 관련 범죄 전력 조회 대상</p>
              )}
              <details className="teacher-more">
                <summary />
                <dl>
                  <dt>누적 지도 수</dt><dd>{t.totalStudents ? `${t.totalStudents}명` : '-'}</dd>
                  <dt>현 지도 수</dt><dd>{t.currentStudents ? `${t.currentStudents}명` : '-'}</dd>
                  <dt>지도 경력</dt><dd>{t.career || '-'}</dd>
                  <dt>방과후 경력</dt><dd>{t.afterSchoolCareer || '-'}</dd>
                  <dt>보유 자격증</dt><dd>{t.certificates.join(', ') || '-'}</dd>
                  <dt>출강 이력</dt><dd>{t.schools.join(' / ') || '-'}</dd>
                </dl>
                <p className="teacher-intro">{t.intro}</p>
                {/* 선생님 연락처는 공개하지 않고 문의는 본사가 받는다 */}
                <a className="teacher-ask" href={'tel:' + phone.replace(/-/g, '')}>수업 문의는 본사로 {phone}</a>
              </details>
            </article>
          ))}
        </div>
      )}
    </>
  )
}
