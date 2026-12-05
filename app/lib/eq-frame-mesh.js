// EQ로봇 직선 프레임(1×N). 치수는 교재 "00-부품소개" PPT 사진에서 잰 추정값 — 자(尺)는 같은 사진의 75mm·50mm 축(3구 부싱 구멍 간격 ≈ 13), 두께는 사진에서 가장 불확실하다.
// 모양: 양 끝 칸은 끝으로 열린 홈(끼움 슬롯), 가운데 칸은 둥근 구멍, 긴 변의 칸 사이마다 반원 홈, 네 모서리는 1/4 원 홈.
import { ShapeUtils, Vector2 } from 'three'

export const EQ_FRAME_STD = { pitch: 13, width: 12.8, endGap: 0.2, thickness: 3.5, holeR: 2.1, slotW: 3.6, notchR: 2.1, cornerR: 2, seg: 20 }

export function eqStraightFrame(n, S = EQ_FRAME_STD) {
  const { pitch: P, width: W, thickness: T, holeR: R, notchR: N, cornerR: C, seg } = S
  const L = n * P - S.endGap, hx = L / 2, hz = W / 2, s = S.slotW / 2
  const arc = (cx, cz, r, a0, a1, k) => Array.from({ length: k + 1 }, (_, i) => { const a = a0 + ((a1 - a0) * i) / k; return [cx + r * Math.cos(a), cz + r * Math.sin(a)] })
  // 윤곽의 절반(아래 긴 변 → 오른쪽 끝 홈). 나머지 절반은 180° 돌린 것.
  const half = [...arc(-hx, -hz, C, Math.PI / 2, 0, 5)]
  for (let k = 1; k < n; k++) half.push(...arc((k - n / 2) * P, -hz, N, Math.PI, 0, seg / 2))
  half.push(...arc(hx, -hz, C, Math.PI, Math.PI / 2, 5))
  const xs = ((n - 1) / 2) * P, a = Math.asin(s / R)
  half.push([hx, -s], ...arc(xs, 0, R, -a, -(2 * Math.PI - a), seg), [hx, s])
  const outline = [...half, ...half.map(([x, z]) => [-x, -z])] // 반시계(x,z)
  const rounds = []
  for (let i = 1; i < n - 1; i++) rounds.push(arc((i - (n - 1) / 2) * P, 0, R, 0, -2 * Math.PI, seg).slice(0, -1)) // 시계
  const v = (l) => l.map(([x, z]) => new Vector2(x, z))
  const all = [outline, ...rounds].flat(), tris = []
  for (const [i, j, k] of ShapeUtils.triangulateShape(v(outline), rounds.map(v))) {
    let [p, q, r] = [all[i], all[j], all[k]]
    if ((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]) < 0) [q, r] = [r, q]
    for (const [y, tri] of [[T / 2, [p, r, q]], [-T / 2, [p, q, r]]]) for (const [x, z] of tri) tris.push(x, y, z)
  }
  for (const loop of [outline, ...rounds]) loop.forEach(([px, pz], i) => {
    const [qx, qz] = loop[(i + 1) % loop.length], h = T / 2
    tris.push(px, -h, pz, px, h, pz, qx, h, qz, px, -h, pz, qx, h, qz, qx, -h, qz)
  })
  const holes = Array.from({ length: n }, (_, i) => ({ x: (i - (n - 1) / 2) * P, z: 0, slot: i === 0 || i === n - 1 }))
  const rim = Array.from({ length: n - 1 }, (_, i) => (i + 1 - n / 2) * P).flatMap((x) => [-1, 1].map((k) => ({ x, z: (k * P) / 2, notch: true })))   // 긴 변의 칸 사이 홈(사용자 2026-12-05)
  return { tris: Float32Array.from(tris), holes: [...holes, ...rim], size: [+L.toFixed(1), T, W] }
}
