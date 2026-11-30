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

export async function GET(request) {
  const school = (new URL(request.url).searchParams.get('school') || '').trim().slice(0, 40);
  const start = '/design.html' + (school ? '?school=' + encodeURIComponent(school) : '');
  const { label, kind } = school ? await appLook(school) : { label: '발명교실', kind: 'invent' };
  const icon = (size) => ['any', 'maskable'].map((purpose) => ({ src: `/icons/${kind}-${size}.png`, sizes: `${size}x${size}`, type: 'image/png', purpose }));
  return new Response(JSON.stringify({
    id: start,
    name: label,
    short_name: label,
    lang: 'ko',
    start_url: start,
    scope: '/',
    display: 'standalone',
    background_color: '#F4F7FB',
    theme_color: '#2D5BFF',
    icons: [...icon(192), ...icon(512)],
  }), { headers: { 'content-type': 'application/manifest+json; charset=utf-8' } });
}
