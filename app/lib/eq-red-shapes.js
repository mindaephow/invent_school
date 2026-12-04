// EQ로봇 빨강 꾸미기 판·막대. 모양·구멍 위치는 키즈 처음사용자안내서 9쪽의 정면 부품 그림(구멍 간격 13 으로 놓고 읽음), 두께 1.5 는 추정.
// 평면 (u,v) → 3D (x=u, z=-v), 두께 y. eq-frame-shapes.js 의 buildEqFrame 으로 만든다.
import { EQ_FRAME_STD as S } from './eq-frame-mesh.js'

const P = S.pitch, R = S.holeR, SLOT = 1.8, CORNER = 3
export const EQ_RED = { color: '#e8181f', thickness: 1.5 }

// pts: 모서리를 둥글리기 전의 뾰족한 윤곽, holes: [u, v, 긴구멍 각도(도)]
function sheet(wasm, shape, holes) {
  const C = wasm.CrossSection, circle = (u, v) => C.circle(R, S.seg).translate([u, v])
  const cuts = holes.map(([u, v, a]) => {
    if (a === undefined) return circle(u, v)
    const du = (Math.cos((a * Math.PI) / 180) * SLOT) / 2, dv = (Math.sin((a * Math.PI) / 180) * SLOT) / 2
    return C.hull([circle(u - du, v - dv), circle(u + du, v + dv)])
  })
  const T = EQ_RED.thickness
  const solid = shape.subtract(C.union(cuts)).extrude(T).translate([0, 0, -T / 2]).rotate([-90, 0, 0])
  return { solid, holes: holes.map(([u, v]) => ({ p: [u, v], pos: [u, 0, -v], dir: [0, -1, 0], r: R, len: T })) }
}
const rounded = (C, pts, r = CORNER) => C.ofPolygons([pts]).offset(-r, 'Miter').offset(r, 'Round', 2, S.seg)

// 직사각: cols×rows 칸. skip = 구멍 없는 칸, slots = 양 끝 열이 가로 긴 구멍, h = 폭(없으면 rows*13), r = 모서리
function rect(wasm, cols, rows, { slots = true, only = () => true, h = rows * P - S.endGap, r = CORNER } = {}) {
  const C = wasm.CrossSection, w = cols * P - S.endGap, holes = []
  for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++)
    if (only(i, j)) holes.push([(i - (cols - 1) / 2) * P, (j - (rows - 1) / 2) * P, slots && (i === 0 || i === cols - 1) ? 0 : undefined])
  const box = r ? rounded(C, [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]], r) : C.square([w, h], true)
  return sheet(wasm, box, holes)
}

// 직각삼각판: 두 변 길이 a·b(뾰족한 값), 모서리에서 첫 구멍까지 7.5
function right(wasm, a, b, rows, r) {
  const M = 7.5, holes = rows.flatMap((n, j) => Array.from({ length: n }, (_, i) => [i * P, j * P]))
  return sheet(wasm, rounded(wasm.CrossSection, [[-M, -M], [a - M, -M], [-M, b - M]], r), holes)
}

// 정삼각판: 구멍 3·2·1, 바깥 구멍에서 변까지 6.5
function equilateral(wasm) {
  const M = 6.5, h = (P * Math.sqrt(3)) / 2, holes = []
  for (let j = 0; j < 3; j++) for (let i = 0; i < 3 - j; i++) holes.push([(i - (2 - j) / 2) * P, j * h])
  const half = P + M * Math.sqrt(3)
  return sheet(wasm, rounded(wasm.CrossSection, [[-half, -M], [half, -M], [0, 2 * h + 2 * M]]), holes)
}

// 반원판: 아래 직선 구간 13, 그 위 반지름 19.4 반원
function half(wasm) {
  const C = wasm.CrossSection, r = 19.4, cy = 6.5, bottom = -6.5
  const body = rounded(C, [[-r, bottom], [r, bottom], [r, cy], [-r, cy]]).add(C.circle(r, 40).translate([0, cy]).intersect(C.square([2 * r, r]).translate([-r, cy])))
    .add(C.square([2 * r, 4], true).translate([0, cy - 1]))
  return sheet(wasm, body, [[-P, 0, 90], [0, 0, 90], [P, 0, 90], [0, 9.7], [0, 19.4 - 0.6, 0], [-11, 13, 60], [11, 13, -60]])
}

const middle3 = (cols) => ({ only: (i, j) => j !== 1 || i === 0 || i === cols - 1 || i === (cols - 1) / 2 })
export const EQ_RED_PLATES = [
  ['빨강 판 3×11', '3×11', (w) => rect(w, 11, 3, middle3(11))],
  ['빨강 판 3×5', '3×5', (w) => rect(w, 5, 3, middle3(5))],
  ['빨강 판 3×3', '3×3', (w) => rect(w, 3, 3)],
  ['빨강 판 2×9', '2×9', (w) => rect(w, 9, 2)],
  ['빨강 판 2×5', '2×5(좁은 판)', (w) => rect(w, 5, 2, { slots: false, h: 19.8, r: 1.5 })],
  ['빨강 판 2×3', '2×3', (w) => rect(w, 3, 2)],
  ['빨강 막대 1×13', '1×13', (w) => rect(w, 13, 1)],
  ['빨강 막대 1×6', '1×6(가는 막대)', (w) => rect(w, 6, 1, { slots: false, h: 7.4, r: 0 })],
  ['빨강 정삼각판', '정삼각 구멍 6', equilateral],
  ['빨강 직각삼각판(소)', '직각삼각 변 52·52', (w) => right(w, 52, 52, [3, 2, 1])],
  ['빨강 직각삼각판(대)', '직각삼각 변 65·52', (w) => right(w, 65, 52, [4, 3, 1], 5)],
  ['빨강 반원판', '반원', half],
]
