// 큐보 서보혼(막대형)과 둥근서보혼을 자르기 없이 삼각형으로 직접 짠다. 규격은 cubo-part-maker.js 의 CUBO_FRAME_STD(판 3·테두리 1·구멍 구조·간격 10).
// 구멍 종류:
//  - through : 프레임 구멍 그대로(입구 반지름 3.5 깊이 1 → 가장 좁은 곳 2.75)
//  - pilot   : 위만 열린 얕은 홈(입구 반지름 3.5)에 나사 구멍(반지름 1.1)만 뚫림, 바닥 두께 1 로 막힘(교재 3쪽 서보혼 3·4번째 구멍)
//  - post    : pilot 구멍(위 홈 + 나사 구멍 반지름 1.1)을 그대로 두고, 아래 면(육각의 반대쪽)에서 -y 로 속 빈 원통 돌기(길이 5, 규격 돌기 단면: 밑동 3.4·몸통 2.9·끝 2.4)가 솟는다. 나사 구멍은 돌기 끝까지 뚫려 있다(사용자 2026-12-11 "3·4번에 돌기, 원래 있던 홀은 막지 않는다").
//  - hex     : 육각큰기어의 육각 구멍(등록된 육각큰기어 3D 를 직접 쟀다: 꼭짓점 반지름 2.5 정육각형)을 위 면에 깊이 4 로 내고,
//              바닥(두께 1)에는 나사 구멍(반지름 1.1)만 뚫는다. 아래 면은 막힘.
// 좌표: x·z 가운데가 0, 높이 y 는 바닥 0~5(프레임과 같은 방향).
import { CUBO_FRAME_STD as S, CUBO_BLOCK_STD } from './cubo-part-maker.js'
import { makeKit, trianglesToStl } from './cubo-mesh-kit.js'
import { ringFace, circlePts } from './cubo-face-mesh.js'
import { conformTJunctions } from './cubo-mesh-repair.js'

export { trianglesToStl }

export const HORN_STD = { pilotR: 1.1, hexR: 2.5, hexDepth: 4, hexAngle: 30 } // 육각 꼭짓점 반지름·깊이·첫 꼭짓점 각도(도)

const RO = S.rimOuterR - 0.01
const E = S.edgeWall
const Y0 = 0, Y1 = S.rimHeight, Y4 = S.rimHeight + S.plate, Y5 = S.total

function hexPts(cx, cz) {
  return Array.from({ length: 6 }, (_, k) => {
    const a = ((HORN_STD.hexAngle + 60 * k) * Math.PI) / 180
    return [cx + HORN_STD.hexR * Math.cos(a), cz + HORN_STD.hexR * Math.sin(a)]
  })
}

// 구멍 하나(테두리 고리·벽·좁은 구멍). 판 바깥 윤곽과 안쪽 면은 buildPlate 가 그린다.
// pilot·hex 는 위 면만 열려 있고 아래 면은 막혀 있다(반대편이 막히고 나사로 조이는 작은 구멍만 아래까지 뚫림).
function addHole(kit, cx, cz, type) {
  const { quad, P, seg } = kit
  const screwR = HORN_STD.pilotR
  kit.cyl(cx, cz, RO, Y4, Y5, 1); kit.cyl(cx, cz, RO, Y0, Y1, 1)
  if (type === 'hex') {
    const hex = hexPts(cx, cz), Yf = Y5 - HORN_STD.hexDepth // 육각 구멍 바닥 높이
    ringFace(kit, circlePts(cx, cz, RO, seg), [hex], Y5, 1) // 위 면: 육각 구멍 둘레 고리
    for (let k = 0; k < 6; k++) { // 육각 구멍 벽(구멍 안쪽을 향함)
      const a = hex[k], b = hex[(k + 1) % 6]
      quad(P(a[0], Yf, a[1]), P(b[0], Yf, b[1]), P(b[0], Y5, b[1]), P(a[0], Y5, a[1]), cx - (a[0] + b[0]) / 2, 0, cz - (a[1] + b[1]) / 2)
    }
    ringFace(kit, hex, [circlePts(cx, cz, screwR, seg)], Yf, 1) // 육각 구멍 바닥(나사 구멍만 뚫림)
    kit.cyl(cx, cz, screwR, Y0, Yf, -1)
    kit.annulus(cx, cz, screwR, RO, Y0, -1) // 아래 면은 막힘
    return
  }
  kit.annulus(cx, cz, S.rimInnerR, RO, Y5, 1)
  if (type === 'post') { // pilot 과 같은 위 구조 + 아래 면의 속 빈 원통 돌기
    const g = CUBO_BLOCK_STD.peg, L = g.len
    kit.cyl(cx, cz, S.rimInnerR, Y1, Y5, -1)
    kit.annulus(cx, cz, screwR, S.rimInnerR, Y1, 1)
    kit.cyl(cx, cz, screwR, -L, Y1, -1) // 나사 구멍: 돌기 끝까지 관통
    kit.annulus(cx, cz, g.collarR, RO, Y0, -1)
    const st = [[0, g.collarR], [-g.collarLen, g.collarR], [-g.collarLen, g.shaftR], [-g.shaftEnd, g.shaftR]]
    for (let k = 1; k <= 3; k++) { const f = k / 3; st.push([-(g.shaftEnd + f * (L - g.shaftEnd)), g.shaftR - (g.shaftR - g.tipR) * (1 - Math.sqrt(1 - f * f))]) }
    for (let i = 0; i + 1 < st.length; i++) { // 바깥 벽(원뿔 조각 포함): 단면 (r,y) 선분의 바깥쪽 법선
      const [y0, r0] = st[i], [y1, r1] = st[i + 1], nr = -(y1 - y0), ny = r1 - r0
      for (let q = 0; q < seg; q++) {
        const a0 = (2 * Math.PI * q) / seg, a1 = (2 * Math.PI * (q + 1)) / seg, am = (a0 + a1) / 2, c = (a, r) => [cx + r * Math.cos(a), cz + r * Math.sin(a)]
        const p00 = c(a0, r0), p10 = c(a1, r0), p11 = c(a1, r1), p01 = c(a0, r1)
        quad(P(p00[0], y0, p00[1]), P(p10[0], y0, p10[1]), P(p11[0], y1, p11[1]), P(p01[0], y1, p01[1]), nr * Math.cos(am), ny, nr * Math.sin(am))
      }
    }
    kit.annulus(cx, cz, screwR, g.tipR, -L, -1)
    return
  }
  if (type === 'pilot') { // 위에서 바닥(두께 1)까지 파인 홈 + 나사 구멍
    kit.cyl(cx, cz, S.rimInnerR, Y1, Y5, -1)
    kit.annulus(cx, cz, screwR, S.rimInnerR, Y1, 1)
    kit.cyl(cx, cz, screwR, Y0, Y1, -1)
    kit.annulus(cx, cz, screwR, RO, Y0, -1) // 아래 면은 막힘
    return
  }
  kit.cyl(cx, cz, S.rimInnerR, Y4, Y5, -1)
  kit.annulus(cx, cz, S.rimInnerR, RO, Y0, -1)
  kit.cyl(cx, cz, S.rimInnerR, Y0, Y1, -1)
  kit.annulus(cx, cz, S.boreR, S.rimInnerR, Y1, -1)
  kit.annulus(cx, cz, S.boreR, S.rimInnerR, Y4, 1)
  kit.cyl(cx, cz, S.boreR, Y1, Y4, -1)
}

// 반시계 윤곽 O(바깥)·I(테두리 안쪽, 같은 점 수)로 판을 짠다: 바깥 옆벽, 위·아래 테두리 면, 테두리 안쪽 벽, 구멍 둘레 면.
function buildPlate(kit, O, I, holes) {
  const { quad, P, seg } = kit
  const m = O.length
  for (let i = 0; i < m; i++) {
    const j = (i + 1) % m
    const dx = O[j][0] - O[i][0], dz = O[j][1] - O[i][1], l = Math.hypot(dx, dz)
    const px = dz / l, pz = -dx / l // 바깥쪽 법선
    quad(P(O[i][0], Y0, O[i][1]), P(O[j][0], Y0, O[j][1]), P(O[j][0], Y5, O[j][1]), P(O[i][0], Y5, O[i][1]), px, 0, pz)
    for (const [y, ny] of [[Y0, -1], [Y5, 1]]) quad(P(O[i][0], y, O[i][1]), P(O[j][0], y, O[j][1]), P(I[j][0], y, I[j][1]), P(I[i][0], y, I[i][1]), 0, ny, 0)
    for (const [y0, y1] of [[Y0, Y1], [Y4, Y5]]) quad(P(I[i][0], y0, I[i][1]), P(I[j][0], y0, I[j][1]), P(I[j][0], y1, I[j][1]), P(I[i][0], y1, I[i][1]), -px, 0, -pz)
  }
  const rims = holes.map((h) => circlePts(h.cx, h.cz, RO, seg))
  ringFace(kit, I, rims, Y1, -1); ringFace(kit, I, rims, Y4, 1)
  for (const h of holes) addHole(kit, h.cx, h.cz, h.type)
}

// 돌기 끝의 일직선 점 3개가 만드는 넓이 0 삼각형을 버리고, 그 점이 놓인 이웃 변을 쪼개 모서리를 맞춘다(돌기가 없는 부품은 그대로).
function mend(tris) {
  const keep = []
  for (let i = 0; i < tris.length; i += 9) {
    const [ax, ay, az, bx, by, bz, cx, cy, cz] = tris.subarray(i, i + 9)
    const ux = bx - ax, uy = by - ay, uz = bz - az, vx = cx - ax, vy = cy - ay, vz = cz - az
    if (Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) > 1e-6) keep.push(...tris.subarray(i, i + 9))
  }
  return conformTJunctions(Float32Array.from(keep))
}

// 서보혼(막대형): 15프레임과 같은 크기(50×10), 구멍 5개. 끝부터 1·2번 보통 구멍 · 3·4번 돌기(아래 면, 육각 반대쪽) · 5번 육각 구멍(교재 3권 3쪽·steercar 18쪽).
export function servoHornTriangles(seg = 20) {
  const kit = makeKit(seg)
  const hx = (5 * S.pitch) / 2, hz = S.width / 2
  // 육각 끝(+x)만 반원(육각 구멍 중심에서 가장자리까지 5) — 교재 minidump 24. 반대 끝(리벳 쪽)은 네모 그대로.
  const outline = (a, b) => [[-a, -b], ...Array.from({ length: seg / 2 + 1 }, (_, k) => {
    const t = (2 * Math.PI * k) / seg - Math.PI / 2
    return [hx - hz + b * Math.cos(t), b * Math.sin(t)]
  }), [-a, b]]
  const types = ['through', 'through', 'post', 'post', 'hex'] // -x 쪽부터: 1·2번 보통 구멍(1번 = T축이 지나는 끝) · 3·4번 돌기 · 5번 육각(옛 배치에서 3·4번 작은 구멍만 돌기로)
  buildPlate(kit, outline(hx, hz), outline(hx - E, hz - E), types.map((type, i) => ({ cx: -hx + S.margin + i * S.pitch, cz: 0, type })))
  return mend(kit.result())
}

// 둥근서보혼: 지름 30 원판(구멍 중심에서 가장자리까지 5), 가운데 육각 구멍 + 둘레 보통 구멍 4개(가운데에서 10mm, 육각큰기어와 같은 배치).
export function roundHornTriangles(seg = 20, n = 96) {
  const kit = makeKit(seg)
  const R = 15
  const O = circlePts(0, 0, R, n), I = circlePts(0, 0, R - E, n)
  const holes = [{ cx: 0, cz: 0, type: 'hex' }, ...[[10, 0], [0, 10], [-10, 0], [0, -10]].map(([cx, cz]) => ({ cx, cz, type: 'through' }))]
  buildPlate(kit, O, I, holes)
  return kit.result()
}
