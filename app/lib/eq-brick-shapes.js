// EQ로봇 브릭 1~5단. 구조는 교재 부품소개 PPT 실물 사진(image5·image6)과 키즈 처음사용자안내서 5쪽을 읽은 것, 치수는 프레임 간격 13 에 맞춘 추정.
// 몸통 (13n-0.2) × 12.8 × 12.8. 위아래(±y) 면에 칸마다 돌기, 앞뒤(±z) 면은 오목하게 파이고 반 칸(6.5)마다 둥근 관(2n-1개)이 관통, 양 끝(±x)에 나사 구멍.
import { EQ_FRAME_STD as S } from './eq-frame-mesh.js'

const P = S.pitch, W = S.width, R = S.holeR
export const EQ_BRICK = { rim: 1.2, deep: 3, tubeR: 3.1, pegR: 2, pegH: S.thickness, screwR: 2, screwDeep: 4.2 }   // 나사 구멍 지름 = 볼트·M4너트 지름 4(사용자 2026-12-05 "볼트 지름으로 맞춰야지")

function brick(wasm, n) {
  const M = wasm.Manifold, B = EQ_BRICK, L = n * P - S.endGap
  const tubes = Array.from({ length: 2 * n - 1 }, (_, i) => (i - (n - 1)) * (P / 2))
  const cyl = (r, h) => M.cylinder(h, r, r, S.seg, true)
  let body = M.cube([L, W, W], true)
  for (const d of [1, -1]) body = body.subtract(M.cube([L - 2 * B.rim, W - 2 * B.rim, 2 * B.deep], true).translate([0, 0, d * (W / 2)]))
  body = M.union([body, ...tubes.map((x) => cyl(B.tubeR, W).translate([x, 0, 0]))])
  body = body.subtract(M.union(tubes.map((x) => cyl(R, W + 2).translate([x, 0, 0]))))
  for (const d of [1, -1]) body = body.subtract(cyl(B.screwR, 2 * B.screwDeep).rotate([0, 90, 0]).translate([(d * L) / 2, 0, 0]))
  const cells = Array.from({ length: n }, (_, i) => (i - (n - 1) / 2) * P)
  const pegs = [1, -1].flatMap((d) => cells.map((x) => ({ pos: [x, d * (W + B.pegH) / 2, 0], dir: [0, d, 0], len: B.pegH, r: B.pegR })))
  body = M.union([body, ...pegs.map((q) => cyl(B.pegR, B.pegH + 0.4).rotate([90, 0, 0]).translate([q.pos[0], q.pos[1] - q.dir[1] * 0.2, 0]))])
  const holes = [
    ...tubes.map((x) => ({ pos: [x, 0, 0], dir: [0, 0, 1], len: W, r: R })),
    ...[1, -1].map((d) => ({ pos: [(d * (L - B.screwDeep)) / 2, 0, 0], dir: [-d, 0, 0], len: B.screwDeep, r: B.screwR, through: false })),
  ]
  return { solid: body, holes, pegs }
}

export const EQ_BRICKS = [1, 2, 3, 4, 5].map((n) => [`${n}단브릭`, `${n}단 브릭`, (w) => brick(w, n)])
