// 학생 "바로가기 설치"용 설정(web app manifest). 학교마다 아이콘을 누르면 그 학교 첫 화면이 열리게 start_url 을 다르게 준다.
import { createClient } from '@supabase/supabase-js';

export const dynamic = 'force-dynamic';

const SUBJECT_LABELS = { goldberg: '골드버그', robot: '로봇', aviation: '항공', rocket: '로켓' }; // design.html 과 같은 이름
const PUBLIC_KEY = 'sb_publishable_0Nsga8WVTqBcBS6kcUytrg_UB-1FtnK'; // design.html 의 공개 키(school_subjects 는 이 권한으로만 열려 있다)

// 아이콘 아래 이름 "학교명 과목명"(예: 내동초 로봇)과 과목 아이콘. 과목이 셋 이상이거나 못 읽으면 학교 이름만, 아이콘은 한 과목이 로봇·골드버그일 때만 그 그림이고 나머지는 발명.
async function appLook(school) {
  let keys = [];
  try {
    const db = createClient(process.env.SUPABASE_URL, PUBLIC_KEY, { auth: { persistSession: false } });
    const { data } = await db.rpc('school_subjects', { p_school: school });
    keys = Object.keys(SUBJECT_LABELS).filter((k) => data?.includes(k));
  } catch { /* 못 읽으면 기본값 */ }
  return {
    label: keys.length && keys.length < 3 ? `${school} ${keys.map((k) => SUBJECT_LABELS[k]).join('·')}` : school,
    kind: keys.length === 1 && (keys[0] === 'robot' || keys[0] === 'goldberg') ? keys[0] : 'invent',
  };
}

// ?school=학교&subject=과목키&role=teacher — 학교·과목·(학생/선생님)마다 다른 앱으로 설치되게 id·이름·시작 주소를 모두 다르게 준다.
// subject 가 없으면 예전처럼 학교 하나짜리(허용 과목으로 이름·아이콘을 정함). role=teacher 는 선생님 전용 첫 화면(teacher.html)으로 연다.
export async function GET(request) {
  const q = new URL(request.url).searchParams;
  const school = (q.get('school') || '').trim().slice(0, 40);
  const subject = (q.get('subject') || '').trim().toLowerCase();
  const teacher = q.get('role') === 'teacher';
  const me = q.get('me') === '1';   // 학생 개인 화면용: 학교 주소 없이 열어야 로그인 유지된 개인 화면이 뜬다(이름·아이콘은 학교 규칙 그대로)
  const params = new URLSearchParams();
  if (school) params.set('school', school);
  if (SUBJECT_LABELS[subject]) params.set('subject', subject);
  const qs = params.toString() ? '?' + params.toString() : '';
  // 범위(scope)가 겹치면 이미 깔린 앱이 있을 때 새 학교가 설치되지 않는다 → 학교·과목·역할마다 전용 주소를 범위로 준다
  const scope = school ? `/app/${me ? 'me' : teacher ? 'teacher' : 'student'}/${encodeURIComponent(school)}/${me || !SUBJECT_LABELS[subject] ? 'all' : subject}/` : '/';
  const start = scope + (me ? 'design.html?me=1' : (teacher ? 'teacher.html' : 'design.html') + qs);   // 선생님용은 선생님 전용 첫 화면(teacher.html)으로 연다
  let { label, kind } = school ? await appLook(school) : { label: '발명교실', kind: 'invent' };
  if (SUBJECT_LABELS[subject]) {
    label = `${school || '발명교실'} ${SUBJECT_LABELS[subject]}`;
    kind = subject === 'robot' || subject === 'goldberg' ? subject : 'invent';
  }
  if (teacher) label += ' 선생님';
  const icon = (size) => ['any', 'maskable'].map((purpose) => ({ src: `/icons/${kind}-${size}.png`, sizes: `${size}x${size}`, type: 'image/png', purpose }));
  return new Response(JSON.stringify({
    id: start,
    name: label,
    short_name: label,
    lang: 'ko',
    start_url: start,
    scope,
    display: 'standalone',
    background_color: '#F4F7FB',
    theme_color: '#2D5BFF',
    icons: [...icon(192), ...icon(512)],
  }), { headers: { 'content-type': 'application/manifest+json; charset=utf-8' } });
}
