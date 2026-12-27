// 본사 관리자 + (부품 카탈로그 한정) 로그인한 선생님 (서버 전용: SERVICE_ROLE 키 사용)
//
// 관리자 = Supabase Auth 사용자 중 app_metadata.role = 'admin' 인 계정 (SQL 에디터에서만 지정 가능).
// 선생님 관리 액션(list/set_approved/create_teacher/delete_teacher)은 관리자만. 부품 카탈로그·로봇
// 카테고리 액션(list_parts~delete_robot_category)은 ivs_teachers에 등록된 로그인한 선생님이면 누구나.
//
// POST { action: 'list' }                                           선생님 전체 목록 (이메일, 수업/학생 수 포함) — 관리자만
// POST { action: 'set_ai', teacherId, enabled, until? }          (until: 만료일 YYYY-MM-DD, 그날까지 사용)                    선생님의 AI 사용 켜기/끄기 — 관리자만
// POST { action: 'set_approvals', teacherId, aiEnabled, aiUntil?, subjects: {로봇,항공,발명,골드버그,일반: true|false} }   승인 한 번에 저장 — 관리자만
// POST { action: 'update_teacher', teacherId, name, nickname?, phone?, photo?, removePhoto? }   선생님 정보 수정 — 관리자만
// POST { action: 'set_progress', teacherId, enabled }              선생님의 출석부 진도 기능 켜기/끄기 — 관리자만
// POST { action: 'set_approved', teacherId, approved }              선생님 승인 / 승인 취소 — 관리자만
// POST { action: 'create_teacher', name, email, phone?, password?, photo? }   photo: data:image/jpeg;base64 (200KB 이하)
// (구) POST { action: 'create_teacher', name, email, phone?, password? } 본사에서 선생님 등록 (바로 승인됨) — 관리자만
// POST { action: 'set_profile_published', teacherId, publish, updatedAt?, badges?, afterSchoolVerified?, activeCheckedAt? } 선생님 소개·분야 인증 공개 / 공개 내리기 — 관리자만
// POST { action: 'delete_teacher', teacherId }                      선생님 삭제 (수업·학생·학생 로그인 계정·과제까지 함께 삭제) — 관리자만
// POST { action: 'popup_list' | 'popup_save', id?, title, text, link, start, end, on, image?, removeImage? | 'popup_delete', id } 홈페이지 팝업창 — 관리자만
// POST { action: 'list_parts', light?, stripSpecFiles? }                     부품 카탈로그 목록 (light: 이름·아이콘·과목만 /
//   stripSpecFiles: spec.shapes는 남기되 각 도형의 fileDataUrl만 빼서 목록 응답을 가볍게 함 — 3D 모양은 코드로 별도 구현)
// POST { action: 'get_part', partId }                                       부품 하나를 spec.shapes.fileDataUrl까지 전부 포함해 조회
//   (목록은 stripSpecFiles로 가볍게 받고, 3D를 실제로 그려야 할 때만 이걸로 그 부품 하나만 온전히 받는다)
// POST { action: 'add_part', name, icon, subject, category?, volumes?: [{volume, qty?}], color?, size? } 부품 카탈로그에 등록
//   — volumes는 이 부품이 필요한 권과 그 권에서 필요한 수량 목록(비우면 전체 공통). 이름·이미지 등은 한 번만
//     등록하고 권마다 volumes 항목만 늘려서 쓴다 — 권마다 부품 전체를 새로 등록하지 않는다.
// POST { action: 'delete_part', partId }                             부품 카탈로그에서 삭제
// POST { action: 'list_robot_categories' }                           카테고리(브랜드·권 수) 목록 — 과목 상관없이 전체
// POST { action: 'add_robot_category', name, volumes, subject?, description? }               카테고리 등록(subject 생략 시 robot)
// POST { action: 'update_robot_category', categoryId, name, volumes, subject?, description? } 카테고리 수정
// POST { action: 'delete_robot_category', categoryId }                카테고리 삭제
// 헤더: Authorization: Bearer <관리자 또는 선생님 access_token>
//
// 환경변수: SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY

import { createClient } from '@supabase/supabase-js'
import crypto from 'crypto'
import { toPublicProfile, toBadges, activeDate } from '../../teachers/profile'
import { crossCheck } from '../../teachers/crosscheck'
import { readPopups, savePopup, deletePopup } from '../../lib/popups'
import { pointStatus, lifetimePoints, POINT_COST } from '../../lib/assistant-server.mjs'
import { kstDate } from '../../lib/attendance-assistant.mjs'

export const dynamic = 'force-dynamic'
export const maxDuration = 60

function admin() {
  return createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY, {
    auth: { autoRefreshToken: false, persistSession: false },
  })
}

function json(body, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
}

async function requireAdmin(sb, request) {
  const auth = request.headers.get('authorization') || ''
  const token = auth.startsWith('Bearer ') ? auth.slice(7) : ''
  if (!token) return { error: json({ error: '로그인이 필요합니다.' }, 401) }
  const { data, error } = await sb.auth.getUser(token)
  if (error || !data?.user) return { error: json({ error: '로그인이 만료되었습니다. 다시 로그인해주세요.' }, 401) }
  if (data.user.app_metadata?.role !== 'admin') return { error: json({ error: '본사 관리자 계정이 아닙니다.' }, 403) }
  return { adminId: data.user.id }
}

// 부품 카탈로그/로봇 카테고리(부품 수리실)는 관리자가 아니어도 로그인한 선생님이면 쓸 수 있게 함
// — 사용자 지시: "버튼은 관리자에게만 보임, 링크 알면 로그인 한 선생님은 접속가능". 선생님 관리(list/
// set_approved/create_teacher/delete_teacher)는 여전히 requireAdmin으로 막아둔다.
async function requireTeacher(sb, request) {
  const auth = request.headers.get('authorization') || ''
  const token = auth.startsWith('Bearer ') ? auth.slice(7) : ''
  if (!token) return { error: json({ error: '로그인이 필요합니다.' }, 401) }
  const { data, error } = await sb.auth.getUser(token)
  if (error || !data?.user) return { error: json({ error: '로그인이 만료되었습니다. 다시 로그인해주세요.' }, 401) }
  if (data.user.app_metadata?.role === 'admin') return { userId: data.user.id }
  const { data: teacher, error: tErr } = await sb.from('ivs_teachers').select('id, approved').eq('id', data.user.id).maybeSingle()
  if (tErr) return { error: json({ error: tErr.message }, 500) }
  if (!teacher) return { error: json({ error: '선생님 계정이 아닙니다.' }, 403) }
  // 사용자 지시: "부품 저장을 승인받은 선생님도 할수있게 해줘" — 본사 승인(ivs_teachers.approved)을
  // 받은 선생님만 부품 카탈로그를 쓸 수 있게 함(승인 대기 중인 계정은 여전히 막힘).
  if (!teacher.approved) return { error: json({ error: '승인 대기 중인 선생님 계정입니다. 본사 승인 후 이용해주세요.' }, 403) }
  return { userId: data.user.id }
}

async function usersById(sb) {
  const map = {}
  for (let page = 1; page <= 20; page++) {
    const { data, error } = await sb.auth.admin.listUsers({ page, perPage: 1000 })
    if (error) throw new Error(error.message)
    const users = data?.users || []
    users.forEach((u) => { map[u.id] = { email: u.email, isAdmin: u.app_metadata?.role === 'admin' } })
    if (users.length < 1000) break
  }
  return map
}

async function inBatches(items, size, fn) {
  const out = []
  for (let i = 0; i < items.length; i += size) {
    out.push(...(await Promise.all(items.slice(i, i + size).map(fn))))
  }
  return out
}

// 선생님이 올린 증명서. 비공개 저장소라 1시간짜리 주소를 만들어 본사에게만 준다.
async function teacherDocs(sb, teacherId) {
  const store = sb.storage.from('teacher-docs')
  const { data: files } = await store.list(teacherId, { sortBy: { column: 'name', order: 'asc' } })
  if (!files?.length) return []
  const { data: signed } = await store.createSignedUrls(files.map((f) => `${teacherId}/${f.name}`), 3600)
  // hash: 저장소가 파일 내용으로 만든 값(eTag)+크기 — 크로스 체크가 같은 파일인지 비교한다
  const hashOf = Object.fromEntries(files.map((f) => [f.name, f.metadata?.eTag ? `${f.metadata.eTag}:${f.metadata.size}` : '']))
  return (signed || []).filter((s) => s.signedUrl).map((s) => { const name = s.path.split('/').pop(); return { name, url: s.signedUrl, hash: hashOf[name] || '' } })
}

async function listTeachers(sb) {
  const [rows, courses, students, users, profiles] = await Promise.all([
    sb.from('ivs_teachers').select('id, data, approved, created_at').order('created_at', { ascending: false }),
    sb.from('ivs_courses').select('id, teacher_id, data->subject'),
    sb.from('ivs_students').select('course_id'),
    usersById(sb),
    // 소개 표가 아직 없으면(supabase/teacher_profiles.sql 실행 전) 소개 없이 목록만 보여준다
    sb.from('ivs_teacher_profiles').select('teacher_id, data, published, published_at, updated_at'),
  ])
  if (rows.error) throw new Error(rows.error.message)
  const profileOf = {}
  ;(profiles.data || []).forEach((p) => { profileOf[p.teacher_id] = p })
  const courseOwner = {}
  const courseCount = {}
  const subjectCount = {}   // 선생님별 수업 과목 개수(과목이 비어 있는 예전 수업은 로봇)
  ;(courses.data || []).forEach((c) => { courseOwner[c.id] = c.teacher_id; courseCount[c.teacher_id] = (courseCount[c.teacher_id] || 0) + 1; const sj = c.subject || '로봇'; const m = subjectCount[c.teacher_id] || (subjectCount[c.teacher_id] = {}); m[sj] = (m[sj] || 0) + 1 })
  const studentCount = {}
  ;(students.data || []).forEach((s) => { const t = courseOwner[s.course_id]; if (t) studentCount[t] = (studentCount[t] || 0) + 1 })
  const docsOf = {}
  await inBatches(Object.keys(profileOf), 10, async (id) => { docsOf[id] = await teacherDocs(sb, id) })
  const checks = crossCheck((rows.data || []).filter((r) => profileOf[r.id]).map((r) => ({
    id: r.id, name: r.data?.name || '', profile: toPublicProfile(r.data?.name, profileOf[r.id].data), docs: docsOf[r.id] || [],
  })))
  return (rows.data || []).map((r) => ({
    id: r.id,
    name: r.data?.name || '',
    nickname: r.data?.nickname || '',
    photo: typeof r.data?.photo === 'string' ? r.data.photo : '',   // 본사가 등록할 때 올린 사진(선생님 '내 소개' 사진과 별개)
    phone: r.data?.phone || '',
    email: users[r.id]?.email || '',
    isAdmin: !!users[r.id]?.isAdmin,
    approved: r.approved === true,
    aiEnabled: r.data?.aiEnabled === true,
    aiUntil: r.data?.aiUntil || '',
    subjectsApproved: r.data?.subjectsApproved || {},   // 관리자가 켜 준 선생님만 AI 비서를 쓴다
    progressEnabled: r.data?.progressEnabled === true,   // 관리자가 켜 준 선생님만 출석부 진도 기능을 쓴다
    createdAt: r.created_at,
    courseCount: courseCount[r.id] || 0,
    subjects: subjectCount[r.id] || {},
    studentCount: studentCount[r.id] || 0,
    profile: profileOf[r.id] ? {
      draft: toPublicProfile(r.data?.name, profileOf[r.id].data),
      published: !!profileOf[r.id].published,
      badges: toBadges(profileOf[r.id].published?.badges),
      changed: !profileOf[r.id].published || new Date(profileOf[r.id].updated_at) > new Date(profileOf[r.id].published_at),
      updatedAt: profileOf[r.id].updated_at,
      docs: docsOf[r.id] || [],
      checks: checks[r.id],
      afterSchoolVerified: profileOf[r.id].published?.afterSchoolVerified === true,
      activeCheckedAt: activeDate(profileOf[r.id].published?.activeCheckedAt),
      activeExpired: !!profileOf[r.id].published?.activeCheckedAt && !activeDate(profileOf[r.id].published.activeCheckedAt),
    } : null,
  }))
}

const PART_SUBJECTS = ['goldberg', 'robot', 'aviation']
const TEXTBOOK_SUBJECTS = [...PART_SUBJECTS, 'invention']   // 교재관리에만 있는 과목 "발명"(사용자 2026-11-25)

// 부품 수리실에서 확정한 정확한 치수(외측 팔1/팔2/두께) — 자유 텍스트 size 문자열을 매번 다시 해석하지 않고
// 이 숫자를 그대로 저장해서 불러올 때마다 항상 똑같이 재현되게 함(사용자 지적: "불러올때마다 달라서 불편해").
function parseSpec(body) {
  const spec = body && body.spec
  if (!spec || typeof spec !== 'object') return null
  const armLen1 = Number(spec.armLen1), armLen2 = Number(spec.armLen2), armWidth = Number(spec.armWidth)
  const hasArmDims = [armLen1, armLen2, armWidth].every((n) => Number.isFinite(n) && n > 0)
  const holeLabels = Array.isArray(spec.holeLabels) && spec.holeLabels.every((s) => typeof s === 'string') ? spec.holeLabels : null
  // 도형 에디터(부품 수리실 스케치북 자리) — 도형 하나 이상의 위치·크기를 그대로 저장. svg 없이도 이
  // 숫자만으로 모양이 재현됨(브라켓의 armLen1/armLen2/armWidth와 같은 목적).
  // parts-lab-box-editor.js의 SHAPE_TYPES/BOX_LIKE/RADIUS_ONLY와 반드시 같이 맞춰야 한다.
  const SHAPE_TYPES = ['box', 'wheel', 'gear', 'sphere', 'cone', 'pyramid', 'torus', 'hexprism', 'icosahedron', 'dome', 'wedge', 'ring', 'star', 'heart', 'text', 'duplo', 'knexRod', 'knexConnector', 'technicBeam', 'import']
  const BOX_LIKE = ['box', 'wedge', 'duplo', 'technicBeam']
  const RADIUS_ONLY = ['sphere', 'icosahedron', 'dome']
  // op: 'add'(더하기)|'subtract'(빼기/뚫기) — 목록 순서대로 앞 결과에 CSG로 합치거나 깎아낸다. 첫 도형은
  // 기준(베이스)이라 op 의미가 없지만 필드는 그대로 두고 프론트에서 무시한다.
  // shapes가 아예 안 왔는지(다른 화면에서 저장 — 건드리지 않음) vs 빈 배열로 왔는지(부품 수리실에서
  // 도형을 전부 지우고 저장 — 실제로 비움)를 구분해야 한다. 길이만 보면 후자를 앞의 "아예 안 보냄"과
  // 똑같이 취급해서 예전 도형이 안 지워지고 그대로 남는 문제가 있었다(사용자 지적: "3d 디지인중에 처음부터
  // 도형이 있는 경우가 어디있어????? " — 빈 캔버스에서 시작해 도형을 0개까지 지울 수 있어야 함).
  const shapesProvided = Array.isArray(spec.shapes)
  const shapes = shapesProvided
    ? spec.shapes.map((s) => {
        if (!s || typeof s !== 'object' || !SHAPE_TYPES.includes(s.type)) return null
        const x = Number(s.x), y = Number(s.y), z = Number(s.z)
        if (![x, y, z].every(Number.isFinite)) return null
        const op = s.op === 'subtract' ? 'subtract' : 'add'
        // rx/ry/rz(라디안) — 마우스로 돌린 회전값. 없던 부품(예전에 저장된 도형)은 0으로 취급.
        const rx = Number.isFinite(Number(s.rx)) ? Number(s.rx) : 0
        const ry = Number.isFinite(Number(s.ry)) ? Number(s.ry) : 0
        const rz = Number.isFinite(Number(s.rz)) ? Number(s.rz) : 0
        // 색상 팔레트로 고른 색(color)·밝기(brightness) — 2026-09-29 발견: 이 필드들이 여기 화이트리스트에
        // 아예 없어서, 도형마다 색을 골라 저장해도 서버가 조용히 걸러 항상 기본 팔레트 색으로 되돌아가고
        // 있었다('import' 타입이 빠졌던 것과 같은 종류의 버그). 유효한 값일 때만 포함한다.
        const colorHex = typeof s.color === 'string' && /^#[0-9a-fA-F]{6}$/.test(s.color) ? s.color : null
        const brightnessNum = Number(s.brightness)
        // paint: true 는 "색칠 조각" — 모양을 합치지 않고 부품 위에 자기 색으로 얹는다(예: DC모터의 축 결합 자리 빨강). 화이트리스트에 없으면 서버가 걸러 버린다.
        const colorFields = Object.assign(
          { brightness: Number.isFinite(brightnessNum) && brightnessNum >= 100 && brightnessNum <= 200 ? brightnessNum : 100 },
          colorHex ? { color: colorHex } : {},
          s.paint === true ? { paint: true } : {}
        )
        if (BOX_LIKE.includes(s.type)) {
          const w = Number(s.w), h = Number(s.h), d = Number(s.d)
          if (![w, h, d].every((n) => Number.isFinite(n) && n > 0)) return null
          return Object.assign({ type: s.type, op, x, y, z, rx, ry, rz, w, h, d }, colorFields)
        }
        // GLB/GLTF·STL·OBJ로 불러온 도형(나누기·붙이기·테두리 만들기 결과 포함, 전부 이 타입) — 숫자로
        // 계산하는 다른 도형과 달리 파일 원본(fileDataUrl, base64)을 그대로 저장해서 다시 열 때 지오메트리를
        // 재생성한다. w/h/d도 radius/width도 없으니 그 검증들을 타면 안 되므로 여기서 먼저 처리하고 return.
        // 2026-09-29 발견: 이 분기가 아예 없어서 SHAPE_TYPES에도 'import'가 빠져있었고, 그 결과 나누기·
        // 붙이기·테두리·3D 파일 불러오기 저장이 전부 "성공" 메시지는 뜨지만 실제로는 shapes가 조용히
        // 빈 배열로 저장되는 버그가 있었음(사용자 지적: "115프레임은 등록했는데 왜 안보여?").
        if (s.type === 'import') {
          const fileDataUrl = typeof s.fileDataUrl === 'string' && s.fileDataUrl.startsWith('data:') ? s.fileDataUrl : null
          if (!fileDataUrl) return null
          const fileName = typeof s.fileName === 'string' && s.fileName ? s.fileName.slice(0, 200) : 'model'
          return Object.assign({ type: 'import', op, x, y, z, rx, ry, rz, fileName, fileDataUrl }, colorFields)
        }
        const radius = Number(s.radius)
        if (!Number.isFinite(radius) || radius <= 0) return null
        if (RADIUS_ONLY.includes(s.type)) return Object.assign({ type: s.type, op, x, y, z, rx, ry, rz, radius }, colorFields)
        const width = Number(s.width)
        if (!Number.isFinite(width) || width <= 0) return null
        const out = Object.assign({ type: s.type, op, x, y, z, rx, ry, rz, radius, width }, colorFields)
        if (s.type === 'gear') {
          const teeth = Number(s.teeth)
          out.teeth = Number.isFinite(teeth) && teeth >= 4 ? Math.round(teeth) : 12
        }
        if (s.type === 'text') out.text = String(s.text || 'A').trim().slice(0, 10) || 'A'
        if (s.type === 'knexConnector') {
          const holes = Number(s.holes)
          out.holes = Number.isFinite(holes) && holes >= 3 && holes <= 8 ? Math.round(holes) : 6
        }
        return out
      }).filter(Boolean)
    : []
  if (!hasArmDims && !holeLabels && !shapesProvided) return null
  const result = hasArmDims ? { armLen1, armLen2, armWidth } : {}
  if (shapesProvided) result.shapes = shapes
  // 구멍 번호(위에서 본 모습 기준 왼→오=숫자·위→아래=소문자, 브라켓은 정면A/뒷면B도 붙음) — 부품 수리실에서
  // 계산해서 넘겨준 값을 그대로 저장. 브라켓이 아닌 부품(프레임 등)도 팔 치수 없이 이 값만 올 수 있음.
  if (holeLabels) result.holeLabels = holeLabels
  // 여백·피치·구멍 반지름·두께 — 예전엔 코드에만 하드코딩돼 있고 저장은 안 됐음(사용자 지적: "구멍사이즈
  // 피치 테두리 간격 높이... 저장한게 없으니 뭐가 맞는지 알아?"). 부품 수리실이 계산해서 넘겨주면 그대로 저장.
  ;['thickness', 'margin', 'pitch', 'boreRadius', 'maxHolesPerArm'].forEach((key) => {
    const n = Number(spec[key])
    if (Number.isFinite(n) && n > 0) result[key] = n
  })
  // 라벨 문자열뿐 아니라 그 좌표(x,z,face)도 저장(사용자 지시: "넘버링 좌표도/구멍좌표도 모두 부품내역에
  // 다 저장해") — 각 항목이 {label, x, z, face} 형태인지만 검증.
  if (Array.isArray(spec.holeCoords)) {
    const holeCoords = spec.holeCoords
      .filter((h) => h && typeof h === 'object' && typeof h.label === 'string' && Number.isFinite(Number(h.x)) && Number.isFinite(Number(h.z)))
      .map((h) => ({ label: h.label, x: Number(h.x), z: Number(h.z), face: typeof h.face === 'string' ? h.face : null }))
    if (holeCoords.length) result.holeCoords = holeCoords
  }
  return result
}

// 확정된 렌더링 결과를 실제 이미지로도 같이 저장 — 숫자(spec)만이 아니라 눈으로 보이는 모습 자체를 남겨서
// 나중에 누가 다시 보더라도 재해석 없이 바로 확인 가능하게 함(사용자 지시: "설계도 보면 모든사람들이 다
// 알지?? 그렇게 저장을 하라고" / "수치랑 모든걸 저장하라고").
function parseOneSnapshot(snap) {
  if (typeof snap !== 'string' || !snap.startsWith('data:image/')) return null
  if (snap.length > 2_000_000) return null // 대략 1.5MB 넘는 이미지는 거절(비정상 입력 방지)
  return snap
}
// 위/정면/뒷면 3컷을 각각 저장 — 사용자 지시: "위에서 본거 정면 뒷면 모두 저장하고 스샷도 다 저장해놔,
// 불러올때 항상 똑같이". body.snapshots = { top, front, back } 형태로 오고, 각 값은 개별 검증한다.
function parseSnapshots(body) {
  const snaps = body && body.snapshots
  if (!snaps || typeof snaps !== 'object') return null
  const result = {}
  ;['top', 'front', 'back'].forEach((key) => {
    const s = parseOneSnapshot(snaps[key])
    if (s) result[key] = s
  })
  return Object.keys(result).length ? result : null
}

// spec.shapes 중 'import'(3D 파일 불러오기) 도형의 fileDataUrl(base64 STL/GLB/OBJ 원본)이 부품 하나당
// 수백 KB~몇 MB까지 나간다 — 실측: 부품 69개 spec 합계 16MB(썸네일 97KB·SVG 218KB와 비교가 안 됨). "부품
// 관리" 목록 화면은 이 원본 파일이 필요 없다(has3d 여부·이미 저장된 thumbnail3d만 보여줌 — 3D 편집은
// "부품 수리실"에서 따로 함) — 그런데도 탭을 열 때마다 카탈로그 전체의 원본 파일까지 통째로 받아와서
// "큐보 부품리스트를 불러오는데 시간이 좀 걸리는" 원인이었다(사용자 지적). stripSpecFiles가 true면 도형
// 목록·개수(has3d 판정에 필요)는 그대로 두고 fileDataUrl만 빼서 응답을 가볍게 만든다.
function stripSpecFileData(spec) {
  if (!spec || !Array.isArray(spec.shapes)) return spec
  return Object.assign({}, spec, {
    shapes: spec.shapes.map((s) => {
      if (!s || typeof s !== 'object' || !s.fileDataUrl) return s
      const { fileDataUrl, ...rest } = s
      return rest
    }),
  })
}
function mapPartRow(r, { light = false, stripSpecFiles = false } = {}) {
  const base = { id: r.id, name: r.data?.name || '', icon: r.data?.icon || '', subject: r.data?.subject || '', category: r.data?.category || '', volumes: Array.isArray(r.data?.volumes) ? r.data.volumes : [], color: r.data?.color || '', size: r.data?.size || '', thumbKey: r.data?.thumbKey || '', printFile: r.data?.print?.file || '', printSkinFile: r.data?.printSkin?.file || '', createdAt: r.created_at }
  // 교재관리처럼 이름·과목만 필요한 화면용 — 부품마다 수십 KB인 SVG/스냅샷/spec은 빼서 응답을 가볍게 한다.
  if (light) return base
  const spec = stripSpecFiles ? stripSpecFileData(r.data?.spec || null) : (r.data?.spec || null)
  return Object.assign(base, { imageSvg: r.data?.image_svg || '', imageSvgDiagonal: r.data?.image_svg_diagonal || '', primaryImage: r.data?.primary_image === 'diagonal' ? 'diagonal' : 'front', spec, snapshot: r.data?.snapshot || null, snapshots: r.data?.snapshots || null, thumbnail3d: r.data?.thumbnail3d || null })
}
async function listParts(sb, light = false, stripSpecFiles = false, ids = null) {   // ids: 이 id 의 부품만(접속 때 바뀐 부품만 받을 때)
  // light·stripSpecFiles 목록은 spec(3D 원본, 부품 50개 합쳐 24MB)이 필요 없다 — data 통째로 읽으면 응답은 작아도
  // DB→서버로 24MB가 넘어와서 목록이 3초 넘게 걸렸다(실측: 필요한 열만 읽으면 367KB). 그래서 DB에서 필요한
  // 항목만 골라 읽고, spec은 "3D 모양 있음" 표시(첫 도형의 type)만 받는다. 실제 도형은 get_part로 따로 받는다.
  if (light || stripSpecFiles) {
    const base = 'id, created_at, name:light->>name, icon:light->>icon, subject:light->>subject, category:light->>category, volumes:light->volumes, color:light->>color, size:light->>size, thumb_key:light->>thumbKey, print_file:data->print->>file, print_skin_file:data->printSkin->>file'
    const extra = ', image_svg:light->>image_svg, image_svg_diagonal:light->>image_svg_diagonal, primary_image:light->>primary_image, snapshot:data->snapshot, snapshots:data->snapshots, thumbnail3d:light->thumbnail3d, spec_type:data->spec->shapes->0->>type'
    // 전부 한 번에 읽으면 큰 data(3D 원본)를 푸느라 DB 제한 시간을 넘긴다(2026-12-19) — id 만 먼저 받고 25개씩 나눠 읽는다.
    let want = ids
    if (!Array.isArray(want)) {
      const all = await sb.from('ivs_part_catalog').select('id').order('created_at', { ascending: true })
      if (all.error) throw new Error(all.error.message)
      want = (all.data || []).map((r) => r.id)
    }
    const data = []
    for (let i = 0; i < want.length; i += 25) {
      const part = await sb.from('ivs_part_catalog').select(light ? base : base + extra).in('id', want.slice(i, i + 25)).order('created_at', { ascending: true })
      if (part.error) throw new Error(part.error.message)
      data.push(...(part.data || []))
    }
    data.sort((a, b) => (a.created_at < b.created_at ? -1 : a.created_at > b.created_at ? 1 : 0))
    return (data || []).map((r) => {
      const out = { id: r.id, name: r.name || '', icon: r.icon || '', subject: r.subject || '', category: r.category || '', volumes: Array.isArray(r.volumes) ? r.volumes : [], color: r.color || '', size: r.size || '', thumbKey: r.thumb_key || '', printFile: r.print_file || '', printSkinFile: r.print_skin_file || '', createdAt: r.created_at }
      if (light) return out
      return Object.assign(out, { imageSvg: r.image_svg || '', imageSvgDiagonal: r.image_svg_diagonal || '', primaryImage: r.primary_image === 'diagonal' ? 'diagonal' : 'front', spec: r.spec_type ? { shapes: [{ type: r.spec_type }], partial: true } : null, snapshot: r.snapshot || null, snapshots: r.snapshots || null, thumbnail3d: r.thumbnail3d || null })
    })
  }
  const { data, error } = await sb.from('ivs_part_catalog').select('id, data, created_at').order('created_at', { ascending: true })
  if (error) throw new Error(error.message)
  return (data || []).map((r) => mapPartRow(r, {}))
}
async function getPart(sb, partId) {
  const { data, error } = await sb.from('ivs_part_catalog').select('id, data, created_at').eq('id', partId).maybeSingle()
  if (error) throw new Error(error.message)
  if (!data) return null
  return mapPartRow(data, {}) // light/stripSpecFiles 둘 다 기본값(false) — fileDataUrl까지 전부 포함해서 돌려준다.
}

// 부품 하나가 여러 권에 걸쳐 쓰이는 걸 표현 — 이름·아이콘·이미지 등 "부품 자체"는 한 번만 등록하고, 어느
// 권에서 몇 개가 필요한지만 이 배열에 쌓는다(권마다 전체를 다시 등록하던 예전 구조를 대체 — 사용자 지적:
// "부품 하나를 수정하면 모든 곳에 적용이 되어야 하는데 그게 아닌 방식").
function parseVolumes(body) {
  const raw = body && body.volumes
  if (raw == null) return { volumes: [] }
  if (!Array.isArray(raw)) return { error: '권 정보가 올바르지 않습니다.' }
  const out = []
  for (const v of raw) {
    if (!v || typeof v !== 'object') return { error: '권 정보가 올바르지 않습니다.' }
    const volumeRaw = v.volume
    if (volumeRaw === '' || volumeRaw == null) continue
    const volume = Number(volumeRaw)
    if (!Number.isInteger(volume) || volume < 1) return { error: '권은 1 이상 정수로 입력해주세요.' }
    const qtyRaw = v.qty
    const qty = qtyRaw === '' || qtyRaw == null ? null : Number(qtyRaw)
    if (qty != null && (!Number.isInteger(qty) || qty < 1)) return { error: '수량은 1 이상 정수로 입력해주세요.' }
    out.push({ volume, qty })
  }
  out.sort((a, b) => a.volume - b.volume)
  return { volumes: out }
}

async function listRobotCategories(sb) {
  const { data, error } = await sb.from('ivs_robot_categories').select('id, data, created_at').order('created_at', { ascending: true })
  if (error) throw new Error(error.message)
  return (data || []).map((r) => ({ id: r.id, name: r.data?.name || '', volumes: r.data?.volumes || 0, subject: r.data?.subject || 'robot', plans: r.data?.plans || null, guides: r.data?.guides || null, files: r.data?.files || null, lessons: r.data?.lessons || null, description: r.data?.description || '', createdAt: r.created_at }))
}

const TEACHER_ACTIONS = new Set([
  'list_parts', 'get_part', 'add_part', 'update_part', 'delete_part',
  'list_robot_categories', 'add_robot_category', 'update_robot_category', 'delete_robot_category',
  'list_textbooks', 'add_textbook', 'update_textbook', 'delete_textbook',
])

async function listTextbooks(sb) {
  const { data, error } = await sb.from('ivs_textbooks').select('id, data, created_at').order('created_at', { ascending: true })
  if (error) throw new Error(error.message)
  return (data || []).map((r) => ({
    id: r.id,
    subject: r.data?.subject || '',
    category: r.data?.category || null,
    volume: r.data?.volume != null ? Number(r.data.volume) : null,
    name: r.data?.name || '',
    files: Array.isArray(r.data?.files) ? r.data.files : [],
    chapters: Array.isArray(r.data?.chapters) ? r.data.chapters : [],
    createdAt: r.created_at,
  }))
}
// 교재 안 차시 배열을 검증한다 — 제목·필요 부품(partId+수량)·첨부파일(fileUrl/fileName) 정도만 저장.
// 차시 목록은 항상 "전체를 통째로" 다시 보내는 방식(위/아래 이동·중간 삽입·삭제 전부 클라이언트에서
// 배열을 다시 만든 뒤 한 번에 저장 — 서버는 순서만 그대로 믿고 저장).
function parseChapters(raw) {
  if (!Array.isArray(raw)) return []
  return raw.map((c) => {
    if (!c || typeof c !== 'object') return null
    const title = String(c.title || '').trim()
    const id = typeof c.id === 'string' && c.id ? c.id : ('ch_' + Math.random().toString(36).slice(2, 10))
    const parts = Array.isArray(c.parts) ? c.parts.map((p) => {
      const partId = typeof p?.partId === 'string' ? p.partId : null
      const qty = Number(p?.qty)
      if (!partId) return null
      return { partId, qty: Number.isFinite(qty) && qty > 0 ? Math.round(qty) : 1 }
    }).filter(Boolean) : []
    // 사용자 지시: "파일업로드는 pdf,워드,엑셀,ppt가 되게끔, 여러개 가능" — 차시 하나에 파일 하나만
    // (fileUrl/fileName)이 아니라 여러 개(files 배열)를 붙일 수 있어야 한다.
    const files = parseFileList(c.files)
    // 조립시간(★ 개수)·학습테마 — EQ키즈처럼 교재에 있는 값(사용자 2026-11-25). 없으면 넣지 않는다.
    const level = typeof c.level === 'string' ? c.level.trim().slice(0, 10) : ''
    const theme = typeof c.theme === 'string' ? c.theme.trim().slice(0, 60) : ''
    // 비고(예: "DC모터 1개 사용")·추가모델 차시 표시(sub) — 저장할 때 지워지지 않게 그대로 둔다(사용자 2026-11-25).
    const note = typeof c.note === 'string' ? c.note.trim().slice(0, 60) : ''
    return { id, title, parts, files, ...(level ? { level } : {}), ...(theme ? { theme } : {}), ...(note ? { note } : {}), ...(c.sub === true ? { sub: true } : {}) }
  }).filter(Boolean)
}
function parseFileList(raw) {
  if (!Array.isArray(raw)) return []
  return raw.map((f) => {
    const url = typeof f?.url === 'string' && f.url ? f.url : null
    if (!url) return null
    const name = typeof f?.name === 'string' && f.name ? f.name.slice(0, 200) : '파일'
    return { url, name }
  }).filter(Boolean).slice(0, 30)
}

export async function POST(request) {
  const sb = admin()

  let body
  try { body = await request.json() } catch { return json({ error: '잘못된 요청입니다.' }, 400) }

  const who = await (TEACHER_ACTIONS.has(body?.action) ? requireTeacher(sb, request) : requireAdmin(sb, request))
  if (who.error) return who.error

  try {
    if (body?.action === 'list') return json({ teachers: await listTeachers(sb) })

    // 선생님 상세(관리자 화면에서 줄을 누르면): 수업·과목 목록 + AI 포인트 사용량(이번 달·평생·기능별). 원문·학생 이름은 없다.
    if (body?.action === 'teacher_detail') {
      if (typeof body.teacherId !== 'string') return json({ error: '잘못된 요청입니다.' }, 400)
      const { data: cs, error: cErr } = await sb.from('ivs_courses').select('id, data').eq('teacher_id', body.teacherId)
      if (cErr) throw new Error(cErr.message)
      const { data: ss } = await sb.from('ivs_students').select('course_id').in('course_id', (cs || []).map((c) => c.id))
      const n = {}; (ss || []).forEach((s) => { n[s.course_id] = (n[s.course_id] || 0) + 1 })
      const st = await pointStatus(sb, body.teacherId, kstDate())
      const { data: us } = await sb.from('ivs_ai_usage').select('feature').eq('teacher_id', body.teacherId).in('status', ['ok', 'unresolved']).limit(5000)
      const byFeature = {}; (us || []).forEach((u) => { if (POINT_COST[u.feature]) byFeature[u.feature] = (byFeature[u.feature] || 0) + 1 })
      return json({
        courses: (cs || []).map((c) => ({ id: c.id, school: c.data?.school || '', section: c.data?.section || '', name: c.data?.name || '', subject: c.data?.subject || '로봇', day: c.data?.day || '', term: c.data?.term || '', students: n[c.id] || 0 })),
        usage: { today: st.day, month: st.month, lifetime: await lifetimePoints(sb, body.teacherId), byFeature },
      })
    }

    // AI 도우미 사용량(supabase/ai_usage.sql): 최근 14일, 선생님별·날짜별 집계 view
    if (body?.action === 'ai_usage') {
      const since = new Date(Date.now() + 9 * 3600 * 1000 - 14 * 86400000).toISOString().slice(0, 10)
      const { data, error } = await sb.from('ivs_ai_usage_daily').select('*').gte('day', since).order('day', { ascending: false })
      if (error) return json({ error: 'ivs_ai_usage_daily 를 읽지 못했어요. supabase/ai_usage.sql 을 실행했는지 확인해 주세요.' }, 500)
      const { data: ts } = await sb.from('ivs_teachers').select('id, data')
      const names = {}
      ;(ts || []).forEach((t) => { names[t.id] = t.data?.name || t.data?.nickname || t.id.slice(0, 8) })
      return json({ rows: (data || []).map((r) => ({ ...r, teacherName: names[r.teacher_id] || r.teacher_id.slice(0, 8) })) })
    }

    if (body?.action === 'popup_list') return json({ popups: await readPopups(sb) })
    if (body?.action === 'popup_save' || body?.action === 'popup_delete') {
      const out = body.action === 'popup_save' ? await savePopup(sb, body) : await deletePopup(sb, body.id)
      return out.error ? json(out, 400) : json(out)
    }

    // 선생님 정보 수정(성함·닉네임·전화·사진) — 관리자만. photo: data:image/jpeg(바꿀 때만), removePhoto: true 면 사진 삭제
    // 수업 하나의 과목 바꾸기(상세 창 수업 표) — 관리자만. 그 선생님의 수업인지 확인한다.
    if (body?.action === 'set_course_subject') {
      if (typeof body.teacherId !== 'string' || typeof body.courseId !== 'string') return json({ error: '잘못된 요청입니다.' }, 400)
      if (!['로봇', '항공', '발명', '골드버그', '일반'].includes(body.subject)) return json({ error: '과목이 올바르지 않아요.' }, 400)
      const { data: c, error: cErr } = await sb.from('ivs_courses').select('data').eq('id', body.courseId).eq('teacher_id', body.teacherId).maybeSingle()
      if (cErr) throw new Error(cErr.message)
      if (!c) return json({ error: '수업을 찾지 못했어요.' }, 404)
      const { error: uErr } = await sb.from('ivs_courses').update({ data: { ...(c.data || {}), subject: body.subject } }).eq('id', body.courseId).eq('teacher_id', body.teacherId)
      if (uErr) throw new Error(uErr.message)
      return json({ ok: true })
    }

    if (body?.action === 'update_teacher') {
      if (typeof body.teacherId !== 'string') return json({ error: '잘못된 요청입니다.' }, 400)
      const name = String(body.name || '').trim()
      if (!name) return json({ error: '성함을 입력해주세요.' }, 400)
      const photo = typeof body.photo === 'string' ? body.photo : ''
      if (photo && !(photo.length <= 200000 && /^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(photo))) return json({ error: '사진 형식이 맞지 않아요. 다시 골라 주세요.' }, 400)
      const { data: row, error: rErr } = await sb.from('ivs_teachers').select('data').eq('id', body.teacherId).maybeSingle()
      if (rErr) throw new Error(rErr.message)
      if (!row) return json({ error: '선생님을 찾지 못했어요.' }, 404)
      const next = { ...(row.data || {}), name, nickname: String(body.nickname || '').trim().slice(0, 20), phone: String(body.phone || '').trim() }
      if (photo) next.photo = photo; else if (body.removePhoto === true) delete next.photo
      const { error: uErr } = await sb.from('ivs_teachers').update({ data: next }).eq('id', body.teacherId)
      if (uErr) throw new Error(uErr.message)
      return json({ ok: true, teachers: await listTeachers(sb) })
    }

    // 승인 한 번에 저장(상세 창의 드롭다운): AI 사용·만료일·과목별 승인. 로봇 과목 승인 = 진도 기능(progressEnabled)
    if (body?.action === 'set_approvals') {
      if (typeof body.teacherId !== 'string') return json({ error: '잘못된 요청입니다.' }, 400)
      const SUBJ = ['로봇', '항공', '발명', '골드버그', '일반']
      const until = body.aiEnabled === true && typeof body.aiUntil === 'string' ? body.aiUntil : ''
      if (until && (!/^\d{4}-\d{2}-\d{2}$/.test(until) || new Date(until + 'T00:00:00Z').toISOString().slice(0, 10) !== until)) return json({ error: '만료일 형식이 올바르지 않아요(예: 2026-12-31).' }, 400)
      const sub = {}; SUBJ.forEach((k) => { sub[k] = body.subjects?.[k] === true })
      const { data: row, error: rErr } = await sb.from('ivs_teachers').select('data').eq('id', body.teacherId).maybeSingle()
      if (rErr) throw new Error(rErr.message)
      if (!row) return json({ error: '선생님을 찾지 못했어요.' }, 404)
      const { error: uErr } = await sb.from('ivs_teachers').update({ data: { ...(row.data || {}), aiEnabled: body.aiEnabled === true, aiUntil: until || null, subjectsApproved: sub, progressEnabled: sub['로봇'] } }).eq('id', body.teacherId)
      if (uErr) throw new Error(uErr.message)
      return json({ ok: true, teachers: await listTeachers(sb) })
    }

    if (body?.action === 'set_progress' || body?.action === 'set_ai') {   // 진도 기능 / AI 사용 켜기·끄기 — 관리자만. data 의 다른 값은 그대로 둔다
      const key = body.action === 'set_ai' ? 'aiEnabled' : 'progressEnabled'
      const until = body.action === 'set_ai' && body.enabled && typeof body.until === 'string' && body.until ? body.until : ''   // AI 사용 만료일(YYYY-MM-DD, 그날까지), 비우면 기한 없음
      if (until && (!/^\d{4}-\d{2}-\d{2}$/.test(until) || new Date(until + 'T00:00:00Z').toISOString().slice(0, 10) !== until)) return json({ error: '만료일 형식이 올바르지 않아요(예: 2026-12-31).' }, 400)
      if (typeof body.teacherId !== 'string' || typeof body.enabled !== 'boolean') return json({ error: '잘못된 요청입니다.' }, 400)
      const { data: row, error: gErr } = await sb.from('ivs_teachers').select('data').eq('id', body.teacherId).maybeSingle()
      if (gErr) throw new Error(gErr.message)
      if (!row) return json({ error: '선생님을 찾지 못했습니다.' }, 404)
      const { error } = await sb.from('ivs_teachers').update({ data: { ...(row.data || {}), [key]: body.enabled, ...(body.action === 'set_ai' ? { aiUntil: until || null } : {}) } }).eq('id', body.teacherId)
      if (error) throw new Error(error.message)
      return json({ ok: true, teachers: await listTeachers(sb) })
    }

    if (body?.action === 'set_approved') {
      if (typeof body.teacherId !== 'string' || typeof body.approved !== 'boolean') return json({ error: '잘못된 요청입니다.' }, 400)
      const { data, error } = await sb.from('ivs_teachers').update({ approved: body.approved }).eq('id', body.teacherId).select('id').maybeSingle()
      if (error) throw new Error(error.message)
      if (!data) return json({ error: '선생님을 찾지 못했습니다.' }, 404)
      return json({ ok: true, teachers: await listTeachers(sb) })
    }

    if (body?.action === 'set_profile_published') {
      const { teacherId, publish, updatedAt } = body
      if (typeof teacherId !== 'string' || typeof publish !== 'boolean') return json({ error: '잘못된 요청입니다.' }, 400)
      let change = { published: null, published_at: null }
      if (publish) {
        const [t, p] = await Promise.all([
          sb.from('ivs_teachers').select('data, approved').eq('id', teacherId).maybeSingle(),
          sb.from('ivs_teacher_profiles').select('data, updated_at').eq('teacher_id', teacherId).maybeSingle(),
        ])
        if (t.error || p.error) throw new Error((t.error || p.error).message)
        if (!t.data?.approved || !p.data) return json({ error: '승인된 선생님의 소개만 공개할 수 있어요.' }, 400)
        // 본사가 읽은 뒤에 선생님이 고쳤으면, 보지 않은 내용이 공개되지 않게 막는다
        if (p.data.updated_at !== updatedAt) return json({ error: '선생님이 방금 내용을 고쳤어요. 새로고침해서 다시 확인해주세요.' }, 409)
        // 분야별 인증은 본사만 정한다(선생님이 적은 data 에서는 읽지 않는다)
        const profile = toPublicProfile(t.data.data?.name, p.data.data)
        // 방과후 경력은 본사가 경력증명서를 확인했다고 표시한 것만 공개한다
        const afterSchoolVerified = body.afterSchoolVerified === true
        if (!afterSchoolVerified) profile.afterSchoolCareer = ''
        // 현직 확인 날짜: 비우면 표시하지 않는다. 1년이 지났거나 앞날인 날짜는 받지 않는다
        const activeCheckedAt = activeDate(body.activeCheckedAt)
        if (body.activeCheckedAt && !activeCheckedAt) return json({ error: '현직 확인 날짜는 오늘까지의 최근 1년 안이어야 해요.' }, 400)
        change = { published: { ...profile, afterSchoolVerified, activeCheckedAt, badges: toBadges(body.badges) }, published_at: new Date().toISOString() }
      }
      const { data, error } = await sb.from('ivs_teacher_profiles').update(change).eq('teacher_id', teacherId).select('teacher_id').maybeSingle()
      if (error) throw new Error(error.message)
      if (!data) return json({ error: '소개를 찾지 못했습니다.' }, 404)
      return json({ ok: true, teachers: await listTeachers(sb) })
    }

    if (body?.action === 'create_teacher') {
      const name = String(body.name || '').trim()
      const email = String(body.email || '').trim().toLowerCase()
      const phone = String(body.phone || '').trim()
      const nickname = String(body.nickname || '').trim().slice(0, 20)
      const password = String(body.password || '')
      const photo = typeof body.photo === 'string' && body.photo ? body.photo : ''
      if (photo && !(photo.length <= 200000 && /^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(photo))) return json({ error: '사진 형식이 맞지 않아요. 다시 골라 주세요.' }, 400)
      if (!name) return json({ error: '성함을 입력해주세요.' }, 400)
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return json({ error: '이메일 형식이 맞지 않아요.' }, 400)
      if (password && password.length < 6) return json({ error: '비밀번호는 6자 이상이어야 해요.' }, 400)
      // 비밀번호를 비워두면 아무도 모르는 임의 비밀번호로 만든다 (구글 로그인 전용). 같은 이메일의 구글 계정으로 로그인하면 이 계정과 연결된다.
      const { data, error } = await sb.auth.admin.createUser({
        email,
        password: password || crypto.randomBytes(24).toString('base64url'),
        email_confirm: true,
        user_metadata: { name, phone },
      })
      if (error) {
        if (/already|registered|exists/i.test(error.message)) return json({ error: '이미 등록된 이메일이에요.' }, 409)
        throw new Error(error.message)
      }
      const { error: insErr } = await sb.from('ivs_teachers').insert({ id: data.user.id, data: { name, phone, nickname, ...(photo ? { photo } : {}), createdAt: Date.now() }, approved: true })
      if (insErr) {
        await sb.auth.admin.deleteUser(data.user.id)
        throw new Error(insErr.message)
      }
      return json({ ok: true, teacherId: data.user.id, teachers: await listTeachers(sb) })
    }

    if (body?.action === 'delete_teacher') {
      const teacherId = body.teacherId
      if (typeof teacherId !== 'string') return json({ error: '잘못된 요청입니다.' }, 400)
      if (teacherId === who.adminId) return json({ error: '본인 계정은 삭제할 수 없어요.' }, 400)
      const [{ data: t }, { data: target }, { data: courses }] = await Promise.all([
        sb.from('ivs_teachers').select('id').eq('id', teacherId).maybeSingle(),
        sb.auth.admin.getUserById(teacherId),
        sb.from('ivs_courses').select('id').eq('teacher_id', teacherId),
      ])
      if (!t) return json({ error: '선생님을 찾지 못했습니다.' }, 404)
      if (target?.user?.app_metadata?.role === 'admin') return json({ error: '본사 관리자 계정은 삭제할 수 없어요.' }, 400)

      // 학생 로그인 계정(Auth 사용자)은 DB 연쇄 삭제로 지워지지 않으므로 먼저 지운다 (프로젝트도 함께 삭제됨)
      const courseIds = (courses || []).map((c) => c.id)
      if (courseIds.length) {
        const { data: students } = await sb.from('ivs_students').select('user_id').in('course_id', courseIds).not('user_id', 'is', null)
        await inBatches(students || [], 10, (s) => sb.auth.admin.deleteUser(s.user_id))
      }
      // 저장소의 증명서 파일은 DB 연쇄 삭제로 지워지지 않으므로 먼저 지운다
      const docs = await teacherDocs(sb, teacherId)
      if (docs.length) await sb.storage.from('teacher-docs').remove(docs.map((d) => `${teacherId}/${d.name}`))
      // 선생님 계정 삭제 → 수업, 학생, 출석·과제 기록, 커리큘럼이 연쇄 삭제됨
      const { error } = await sb.auth.admin.deleteUser(teacherId)
      if (error) throw new Error(error.message)
      return json({ ok: true, teachers: await listTeachers(sb) })
    }

    if (body?.action === 'list_parts') return json({ parts: await listParts(sb, body.light === true, body.stripSpecFiles === true, Array.isArray(body.ids) ? body.ids.filter((x) => typeof x === 'string').slice(0, 500) : null) })
    // 부품별 행 버전(ctid) — 행을 고칠 때마다 바뀐다. 큰 3D 원본(data)을 읽지 않아 디스크 입출력이 거의 없다. 접속할 때 이 컴퓨터에 저장해 둔 것과 비교해 바뀐 부품만 받는 데 쓴다(사용자 2026-10-30).
    // 행 버전 = ctid + '#' + xmin — xmin(그 행을 마지막에 고친 거래 번호)을 더해 정리(VACUUM) 뒤 같은 위치가 다시 쓰여도 같은 값이 나오지 않게 한다(사용자 2026-10-31).
    if (body?.action === 'parts_versions') {   // 한 번에 1000행까지만 오므로 나눠 읽는다(부품 1000개를 넘어 40개가 빠졌다, 2026-12-22)
      const data = []
      for (let from = 0; ; from += 1000) { let q = sb.from('ivs_part_catalog').select('id, ctid, xmin').order('id')   // category·subject·q: 화면에서 고른 것만
        if (typeof body.category === 'string') q = q.eq('light->>category', body.category); else if (typeof body.subject === 'string') q = q.eq('light->>subject', body.subject)
        if (Number.isInteger(body.volume)) q = q.filter('light->volumes', 'cs', JSON.stringify([{ volume: body.volume }]))
        if (Number.isInteger(body.volume)) for (let v = 1; v < body.volume && v < 20; v++) q = q.not('light->volumes', 'cs', JSON.stringify([{ volume: v }]))   // 그 권에서 새로 나온 것만
        if (typeof body.q === 'string') q = q.ilike('light->>name', '%' + Array.from(body.q).map((ch) => ch.replace(/[%_\\]/g, '\\$&')).join('%') + '%')
        const r = await q.range(from, from + 999); if (r.error) throw new Error(r.error.message); data.push(...(r.data || [])); if ((r.data || []).length < 1000) break }
      return json({ versions: data.map((r) => ({ id: r.id, ctid: r.ctid + '#' + (r.xmin || '') })) })
    }

    if (body?.action === 'get_part') {
      const partId = body.partId
      if (typeof partId !== 'string') return json({ error: '잘못된 요청입니다.' }, 400)
      const part = await getPart(sb, partId)
      if (!part) return json({ error: '부품을 찾을 수 없어요.' }, 404)
      return json({ part })
    }

    // 출력용 STL 한 개(gzip+base64) — 관리자 전용(TEACHER_ACTIONS 에 없음). kind: 'print'(원래 디자인) | 'printSkin'(꽉 채운 판 — 채움).
    // 본문이 부품당 수백 KB~1MB 라서 목록(list_parts)에는 파일 이름만 싣고, 받기 버튼을 누를 때만 이 액션으로 하나씩 가져간다.
    if (body?.action === 'get_print_stl') {
      const partId = body.partId, kind = body.kind === 'printSkin' ? 'printSkin' : 'print'
      if (typeof partId !== 'string') return json({ error: '잘못된 요청입니다.' }, 400)
      const { data, error } = await sb.from('ivs_part_catalog').select('print:data->' + kind).eq('id', partId).maybeSingle()
      if (error) throw new Error(error.message)
      if (!data || !data.print || !data.print.stlGzBase64) return json({ error: '이 부품에는 등록된 출력용 파일이 없어요.' }, 404)
      return json({ file: data.print.file, stlGzBase64: data.print.stlGzBase64, extras: (data.print.extras || []).map((x) => ({ file: x.file, stlGzBase64: x.stlGzBase64 })), 보정: data.print.보정 || '', spec: { 목지름: data.print.목지름, 입구지름: data.print.입구지름, 고리벽: data.print.고리벽, 목두께: data.print.목두께, 총두께: data.print.총두께, 막: data.print.막 } })
    }

    if (body?.action === 'add_part') {
      const name = String(body.name || '').trim()
      const icon = String(body.icon || '').trim()
      const subject = String(body.subject || '')
      const category = String(body.category || '').trim()
      const color = String(body.color || '').trim()
      const size = String(body.size || '').trim()
      const imageSvg = String(body.imageSvg || '').trim()
      const imageSvgDiagonal = String(body.imageSvgDiagonal || '').trim()
      const primaryImage = body.primaryImage === 'diagonal' ? 'diagonal' : 'front'
      const spec = parseSpec(body)
      const snapshot = parseOneSnapshot(body.snapshot)
      const snapshots = parseSnapshots(body)
      const thumbnail3d = parseOneSnapshot(body.thumbnail3d)
      const { volumes, error: volErr } = parseVolumes(body)
      if (!name) return json({ error: '부품 이름을 입력해주세요.' }, 400)
      if (!PART_SUBJECTS.includes(subject)) return json({ error: '과목을 선택해주세요.' }, 400)
      if (volErr) return json({ error: volErr }, 400)
      const { error } = await sb.from('ivs_part_catalog').insert({ data: { name, icon, subject, category: category || null, volumes, color: color || null, size: size || null, image_svg: imageSvg || null, image_svg_diagonal: imageSvgDiagonal || null, primary_image: primaryImage, spec, snapshot, snapshots, thumbnail3d, createdAt: Date.now() } })
      if (error) throw new Error(error.message)
      return json({ ok: true, parts: await listParts(sb) })
    }

    if (body?.action === 'update_part') {
      const partId = body.partId
      if (typeof partId !== 'string') return json({ error: '잘못된 요청입니다.' }, 400)
      const name = String(body.name || '').trim()
      const icon = String(body.icon || '').trim()
      const subject = String(body.subject || '')
      const category = String(body.category || '').trim()
      const color = String(body.color || '').trim()
      const size = String(body.size || '').trim()
      const imageSvg = String(body.imageSvg || '').trim()
      const imageSvgDiagonal = String(body.imageSvgDiagonal || '').trim()
      const primaryImage = body.primaryImage === 'diagonal' ? 'diagonal' : 'front'
      const spec = parseSpec(body)
      const snapshot = parseOneSnapshot(body.snapshot)
      const snapshots = parseSnapshots(body)
      const thumbnail3d = parseOneSnapshot(body.thumbnail3d)
      const { volumes, error: volErr } = parseVolumes(body)
      if (!name) return json({ error: '부품 이름을 입력해주세요.' }, 400)
      if (!PART_SUBJECTS.includes(subject)) return json({ error: '과목을 선택해주세요.' }, 400)
      if (volErr) return json({ error: volErr }, 400)
      const thumbKey = typeof body.thumbKey === 'string' ? body.thumbKey.slice(0, 64) : '' // 썸네일을 그릴 때의 도형 지문 — 도형이 바뀌었는지 비교하는 데 쓴다
      const { data: existing, error: fetchErr } = await sb.from('ivs_part_catalog').select('data').eq('id', partId).maybeSingle()
      if (fetchErr) throw new Error(fetchErr.message)
      if (!existing) return json({ error: '부품을 찾을 수 없어요.' }, 404)
      const createdAt = existing.data?.createdAt ?? Date.now()
      // spec/snapshot을 안 보내면(예: 다른 화면에서 저장) 기존 값을 그대로 유지 — 부품 수리실에서 한 번
      // 확정해둔 정확한 치수·이미지가 다른 저장 경로 때문에 사라지지 않게 함. snapshots(위/정면/뒷면)도
      // 마찬가지 — 사용자 지시: "위에서 본거 정면 뒷면 모두 저장하고 스샷도 다 저장해놔, 불러올때 항상 똑같이".
      // thumbnail3d(부품관리 목록용 저장된 3D 썸네일)도 같은 원칙 — 매번 다시 그리지 않고 저장해둔 걸
      // 그대로 보여주기 위한 것(사용자 지시: "썸네일을 매번그리지 말고 썸네일을 저장해두고 그데로 보여줘").
      // 다만 잘못 저장된 3D 모델(예: CSG 버그로 깨진 지오메트리)을 지우고 싶을 때도 있어서(사용자 지시:
      // "3D 잘못저장된거 삭제할수 있어야 하는데"), body.clearSpec===true면 "안 보냄"이 아니라 "확실히
      // 지움"으로 취급해 spec/thumbnail3d를 null로 되돌린다. snapshot(들)은 부품 수리실과 무관한 옛
      // SVG/스냅샷 체계라 그대로 둔다.
      const clearSpec = body.clearSpec === true
      const nextSpec = clearSpec ? null : (spec || existing.data?.spec || null)
      const nextSnapshot = snapshot || existing.data?.snapshot || null
      const nextSnapshots = snapshots || existing.data?.snapshots || null
      const nextThumbnail3d = clearSpec ? null : (thumbnail3d || existing.data?.thumbnail3d || null)
      // volumes도 안 보내면(예: 부품 수리실에서 스펙만 저장) 기존 권 배정을 그대로 유지한다.
      const nextVolumes = Array.isArray(body.volumes) ? volumes : (Array.isArray(existing.data?.volumes) ? existing.data.volumes : [])
      // connectors(돌기·구멍 연결점)는 body.connectors 로 주면 기록하고, 안 주면 기존 값을 그대로 이어 붙인다 — 안 그러면 부품을 수정할 때마다 지워진다.
      const { error } = await sb.from('ivs_part_catalog').update({ data: { ...(existing.data || {}), name, icon, subject, category: category || null, volumes: nextVolumes, color: color || null, size: size || null, image_svg: imageSvg || null, image_svg_diagonal: imageSvgDiagonal || null, primary_image: primaryImage, spec: nextSpec, snapshot: nextSnapshot, snapshots: nextSnapshots, thumbnail3d: nextThumbnail3d, createdAt, ...(thumbKey ? { thumbKey } : (existing.data?.thumbKey ? { thumbKey: existing.data.thumbKey } : {})), ...((body.connectors && typeof body.connectors === 'object') ? { connectors: body.connectors } : (existing.data?.connectors ? { connectors: existing.data.connectors } : {})), ...(existing.data?.print ? { print: existing.data.print } : {}), ...(existing.data?.printSkin ? { printSkin: existing.data.printSkin } : {}) } }).eq('id', partId) // ...existing.data: 이 함수가 모르는 항목(detail 부품 상세내역·print·printSkin 출력용 STL 등)은 부품을 수정·썸네일 저장해도 지워지지 않게 그대로 이어 붙인다(2026-11-05 부시 썸네일 저장이 detail 을 지웠다 — 새 항목을 만들어도 여기를 또 고칠 필요 없다)
      if (error) throw new Error(error.message)
      if (body.skipList === true) return json({ ok: true }) // 썸네일을 여러 개 연달아 저장할 때: 응답으로 전체 부품 목록(26MB)을 매번 다시 만들지 않는다(DB 시간 초과 원인)
      return json({ ok: true, parts: await listParts(sb) })
    }

    if (body?.action === 'delete_part') {
      const partId = body.partId
      if (typeof partId !== 'string') return json({ error: '잘못된 요청입니다.' }, 400)
      const { error } = await sb.from('ivs_part_catalog').delete().eq('id', partId)
      if (error) throw new Error(error.message)
      return json({ ok: true, parts: await listParts(sb) })
    }

    if (body?.action === 'list_robot_categories') return json({ categories: await listRobotCategories(sb) })

    if (body?.action === 'add_robot_category') {
      const name = String(body.name || '').trim()
      const volumes = Number(body.volumes)
      const subject = String(body.subject || 'robot')
      const description = String(body.description || '').trim()
      if (!name) return json({ error: '카테고리 이름을 입력해주세요.' }, 400)
      if (!Number.isInteger(volumes) || volumes < 1) return json({ error: '권 수를 1 이상 정수로 입력해주세요.' }, 400)
      if (!PART_SUBJECTS.includes(subject)) return json({ error: '과목을 선택해주세요.' }, 400)
      const { error } = await sb.from('ivs_robot_categories').insert({ data: { name, volumes, subject, description: description || null, createdAt: Date.now() } })
      if (error) throw new Error(error.message)
      return json({ ok: true, categories: await listRobotCategories(sb) })
    }

    if (body?.action === 'update_robot_category') {
      const categoryId = body.categoryId
      const name = String(body.name || '').trim()
      const volumes = Number(body.volumes)
      const subject = String(body.subject || 'robot')
      const description = String(body.description || '').trim()
      if (typeof categoryId !== 'string') return json({ error: '잘못된 요청입니다.' }, 400)
      if (!name) return json({ error: '카테고리 이름을 입력해주세요.' }, 400)
      if (!Number.isInteger(volumes) || volumes < 1) return json({ error: '권 수를 1 이상 정수로 입력해주세요.' }, 400)
      if (!PART_SUBJECTS.includes(subject)) return json({ error: '과목을 선택해주세요.' }, 400)
      const { data: row, error: getErr } = await sb.from('ivs_robot_categories').select('data').eq('id', categoryId).maybeSingle()
      if (getErr) throw new Error(getErr.message)
      if (!row) return json({ error: '카테고리를 찾지 못했습니다.' }, 404)
      const { error } = await sb.from('ivs_robot_categories').update({ data: { ...row.data, name, volumes, subject, description: description || null, updatedAt: Date.now() } }).eq('id', categoryId)
      if (error) throw new Error(error.message)
      return json({ ok: true, categories: await listRobotCategories(sb) })
    }

    if (body?.action === 'delete_robot_category') {
      const categoryId = body.categoryId
      if (typeof categoryId !== 'string') return json({ error: '잘못된 요청입니다.' }, 400)
      const { error } = await sb.from('ivs_robot_categories').delete().eq('id', categoryId)
      if (error) throw new Error(error.message)
      return json({ ok: true, categories: await listRobotCategories(sb) })
    }

    if (body?.action === 'list_textbooks') return json({ textbooks: await listTextbooks(sb) })

    if (body?.action === 'add_textbook') {
      const subject = String(body.subject || '')
      const name = String(body.name || '').trim()
      const category = String(body.category || '').trim()
      const volumeNum = Number(body.volume)
      const volume = Number.isFinite(volumeNum) && volumeNum > 0 ? Math.round(volumeNum) : null
      if (!name) return json({ error: '교재 이름을 입력해주세요.' }, 400)
      if (!TEXTBOOK_SUBJECTS.includes(subject)) return json({ error: '과목을 선택해주세요.' }, 400)
      const files = parseFileList(body.files)
      const { error } = await sb.from('ivs_textbooks').insert({ data: { subject, category: category || null, volume, name, files, chapters: [], createdAt: Date.now() } })
      if (error) throw new Error(error.message)
      return json({ ok: true, textbooks: await listTextbooks(sb) })
    }

    if (body?.action === 'update_textbook') {
      const textbookId = body.textbookId
      if (typeof textbookId !== 'string') return json({ error: '잘못된 요청입니다.' }, 400)
      const { data: existing, error: fetchErr } = await sb.from('ivs_textbooks').select('data').eq('id', textbookId).maybeSingle()
      if (fetchErr) throw new Error(fetchErr.message)
      if (!existing) return json({ error: '교재를 찾을 수 없어요.' }, 404)
      const name = body.name != null ? String(body.name).trim() : existing.data?.name || ''
      if (!name) return json({ error: '교재 이름을 입력해주세요.' }, 400)
      const subject = existing.data?.subject
      const nextChapters = Array.isArray(body.chapters) ? parseChapters(body.chapters) : (Array.isArray(existing.data?.chapters) ? existing.data.chapters : [])
      const nextFiles = Array.isArray(body.files) ? parseFileList(body.files) : (Array.isArray(existing.data?.files) ? existing.data.files : [])
      const { error } = await sb.from('ivs_textbooks').update({ data: { subject, category: existing.data?.category || null, volume: existing.data?.volume ?? null, name, files: nextFiles, chapters: nextChapters, createdAt: existing.data?.createdAt ?? Date.now() } }).eq('id', textbookId)
      if (error) throw new Error(error.message)
      return json({ ok: true, textbooks: await listTextbooks(sb) })
    }

    if (body?.action === 'delete_textbook') {
      const textbookId = body.textbookId
      if (typeof textbookId !== 'string') return json({ error: '잘못된 요청입니다.' }, 400)
      const { error } = await sb.from('ivs_textbooks').delete().eq('id', textbookId)
      if (error) throw new Error(error.message)
      return json({ ok: true, textbooks: await listTextbooks(sb) })
    }

    return json({ error: '알 수 없는 요청입니다.' }, 400)
  } catch (e) {
    return json({ error: e.message || '처리 중 오류가 발생했습니다.' }, 500)
  }
}
