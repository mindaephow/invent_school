import { createClient } from '@supabase/supabase-js'
import { css, CONTACT_PHONE, SiteHeader, SiteFooter } from '../site'
import TeacherFinder from './TeacherFinder'

export const dynamic = 'force-dynamic'

// 본사가 인증해 공개한 소개만 읽는다(서버 전용: SERVICE_ROLE 키). 표가 아직 없거나 읽지 못하면 빈 목록.
async function publishedTeachers() {
  if (!process.env.SUPABASE_URL || !process.env.SUPABASE_SERVICE_ROLE_KEY) return []
  const sb = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY, { auth: { persistSession: false } })
  const { data, error } = await sb.from('ivs_teacher_profiles').select('published').not('published', 'is', null).order('published_at')
  if (error) {
    console.error('teacher profiles:', error.message)
    return []
  }
  return data.map((r) => r.published)
}

export const metadata = {
  title: '인증선생님 | 발명융합과학교실',
  description: '아무나 지도하지 않습니다. 연수를 통해 융합적이고, 아이들의 심리를 알고, 해당 분야에 전문적인 선생님이 지도합니다.',
}

const QUALITIES = [
  ['융합적인 선생님', '한 과목에 머물지 않고 여러 분야를 연결해 가르칩니다.'],
  ['아이들의 심리를 아는 선생님', '아이의 마음과 발달을 이해하고 그에 맞춰 지도합니다.'],
  ['해당 분야에 전문적인 선생님', '맡은 분야의 전문성을 바탕으로 가르칩니다.'],
]

const PROCESS = [
  ['연수', '분야별 연수를 받습니다.'],
  ['현장 훈련', '배운 내용을 현장에서 실습하며 몸에 익힙니다.'],
  ['실전 지도', '실제로 학생들을 지도합니다.'],
  ['평가 후 인증', '지도선생님이 지도하는 모습을 평가한 뒤 인증합니다.'],
]

// 샘플 카드(사용자 지시 2026-12-01: 테스트 선생님도 그대로 업로드). 지우라고 하면 이 상수와 아래 합치기를 삭제한다.
const SAMPLE_TEACHER = {
  name: 'testssam', badges: ['심리', '발명', '과학', '로봇', '골드버그', '항공', '로켓'], intro: '(샘플 소개글) 아이들이 스스로 만들고 실패하며 답을 찾도록 돕습니다.',
  regions: ['경기'], areas: '군포, 안양, 의왕, 분당, 과천', totalStudents: 300, currentStudents: 1, career: '25년', afterSchoolCareer: '15년', certificates: ['(샘플 자격증) 발명교육 지도사'], schools: ['청계초'],
}

export default async function Teachers() {
  const teachers = [...(await publishedTeachers()), SAMPLE_TEACHER]
  return (
    <>
      <style dangerouslySetInnerHTML={{ __html: css }} />
      <SiteHeader />
      <div className="wrap">
        <section>
          <p className="eyebrow">인증선생님</p>
          <h2>아무나 지도하지 않습니다</h2>
          <p className="section-lead">연수를 통해 아래 세 가지를 갖춘 선생님이 아이들을 지도합니다.</p>
          <div className="steps three">
            {QUALITIES.map(([title, desc]) => (
              <div className="step" key={title}>
                <h3>{title}</h3>
                <p>{desc}</p>
              </div>
            ))}
          </div>
        </section>
        <section>
          <p className="eyebrow">인증 과정</p>
          <h2>이렇게 인증합니다</h2>
          <p className="section-lead">이론과 지식으로만 배우는 방식이 아니라, 현장에서 실습을 통해 훈련합니다.</p>
          <div className="steps">
            {PROCESS.map(([title, desc]) => (
              <div className="step" key={title}>
                <h3>{title}</h3>
                <p>{desc}</p>
              </div>
            ))}
          </div>
          <p className="summary" style={{ marginTop: 40 }}>
            관련 분야의 전문지식은 <em>기본</em>입니다. 여기에 <em>교육심리학적으로 증명된 데이터</em>를 바탕으로, 아이들이 <em>가장 효율적인 성과</em>를 낼 수 있는 <em>지도 방법</em>을 훈련받습니다.
          </p>
        </section>
        <section>
          <p className="eyebrow">선생님 찾기</p>
          <h2>우리 지역 선생님을 찾아보세요</h2>
          <TeacherFinder teachers={teachers} phone={CONTACT_PHONE} />
        </section>
        <SiteFooter />
      </div>
    </>
  )
}
