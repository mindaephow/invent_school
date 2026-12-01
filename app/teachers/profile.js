// 선생님 소개의 공개 형태. public/index.html 의 지역 목록과 같아야 한다.
export const REGIONS = ['서울', '부산', '대구', '인천', '광주', '대전', '울산', '세종', '경기', '강원', '충북', '충남', '전북', '전남', '경북', '경남', '제주']

// 본사가 선생님에게 주는 분야별 인증. public/admin.html 의 목록과 같아야 한다.
export const BADGES = ['심리', '발명', '과학', '로봇', '골드버그', '항공', '로켓']
export const toBadges = (v) => BADGES.filter((b) => Array.isArray(v) && v.includes(b))

const text = (v, max) => String(v ?? '').trim().slice(0, max)
const count = (v) => Math.min(Math.max(Math.floor(Number(v) || 0), 0), 100000)
const list = (v, max = 30) => (Array.isArray(v) ? v : []).map((x) => text(x, 100)).filter(Boolean).slice(0, max)

// 사진은 선생님 화면에서 400px JPEG 로 줄여 data 주소로 저장한다. 그 형식만 받는다(외부 주소 차단).
const photo = (v) => (typeof v === 'string' && v.length <= 200000 && /^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(v) ? v : '')

// 현직 방과후 강사 확인은 매년 다시 한다: 본사가 확인한 날짜(YYYY-MM-DD, 한국 날짜)에서 1년이 안 지났으면 그 날짜, 아니면 ''
export function activeDate(v, now = Date.now()) {
  const today = new Date(now + 9 * 3600e3).toISOString().slice(0, 10)
  const yearAgo = (Number(today.slice(0, 4)) - 1) + today.slice(4)
  return typeof v === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(v) && v > yearAgo && v <= today ? v : ''
}

// 선생님이 적은 내용은 믿지 않고 정해진 항목만 골라 담는다(전화번호 등은 담지 않는다)
export function toPublicProfile(name, data) {
  return {
    name: text(name, 40),
    photo: photo(data?.photo),
    intro: text(data?.intro, 1000),
    regions: list(data?.regions).filter((r) => REGIONS.includes(r)),
    areas: text(data?.areas, 200),
    totalStudents: count(data?.totalStudents),
    currentStudents: count(data?.currentStudents),
    career: text(data?.career, 100),
    afterSchoolCareer: text(data?.afterSchoolCareer, 100),
    certificates: list(data?.certificates),
    schools: list(data?.schools, 100),
  }
}
