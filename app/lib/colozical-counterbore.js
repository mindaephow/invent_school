// 콜로지칼 부품의 구멍 양쪽 끝에 지름 12mm·깊이 2mm 홈(카운터보어)을 판다 (사용자 2026-12-02 '홀의 양쪽에 지름 12mm, 2mm정도 깊이의 홈').
// 입력 tris = Float32Array(삼각형 수 × 9, 바깥 면 방향, T자 이음은 이미 메운 것), holes = 부품 연결점의 구멍 목록({pos, dir, len, through}).
// 구멍의 반대쪽 끝은 부품 상자 안쪽으로 가는 쪽(pos ± dir*len 중 상자 안)으로 잡는다. 막힌 구멍(through:false)은 입구 쪽만 판다.
import Module from 'manifold-3d'

export const CB_R = 6, CB_DEPTH = 2

export async function addCounterbores(tris, holes, { R = CB_R, depth = CB_DEPTH, seg = 20 } = {}) {
  const wasm = await Module(); wasm.setup()
  const { Manifold, Mesh } = wasm
  const key = (x, y, z) => [x, y, z].map((v) => Math.round(v * 1e4)).join(',')
  const idx = new Map(), verts = [], tv = []
  for (let i = 0; i < tris.length; i += 3) {
    const k = key(tris[i], tris[i + 1], tris[i + 2])
    if (!idx.has(k)) { idx.set(k, verts.length / 3); verts.push(tris[i], tris[i + 1], tris[i + 2]) }
    tv.push(idx.get(k))
  }
  const mesh = new Mesh({ numProp: 3, vertProperties: new Float32Array(verts), triVerts: new Uint32Array(tv) })
  mesh.merge()
  const body = new Manifold(mesh)
  if (body.status() !== 'NoError') throw new Error('구멍 홈: 모델이 닫힌 덩어리가 아니에요 (' + body.status() + ')')
  const bb = body.boundingBox(), eps = 0.01
  const inside = (p) => [0, 1, 2].every((a) => p[a] >= bb.min[a] - eps && p[a] <= bb.max[a] + eps)
  const rot = (d) => d[0] > 0.5 ? [0, 90, 0] : d[0] < -0.5 ? [0, -90, 0] : d[1] > 0.5 ? [-90, 0, 0] : d[1] < -0.5 ? [90, 0, 0] : d[2] > 0.5 ? [0, 0, 0] : [180, 0, 0]   // 원기둥 축 z → 안쪽 방향
  const seen = new Set(), cutters = []
  for (const h of holes) {
    if (h.noCb) continue                                   // 핀 구멍처럼 홈이 필요 없는 구멍
    const d0 = h.dir, a = [0, 1, 2].map((i) => h.pos[i] + d0[i] * h.len), b = [0, 1, 2].map((i) => h.pos[i] - d0[i] * h.len)
    const far = inside(a) && !inside(b) ? a : b            // 구멍이 부품 안으로 들어가는 쪽의 끝
    if (!inside(far)) throw new Error('구멍 ' + h.id + ': 끝이 부품 밖이에요')
    const inward = [0, 1, 2].map((i) => Math.sign(far[i] - h.pos[i]))
    const ends = h.through === false ? [[h.pos, inward]] : [[h.pos, inward], [far, inward.map((v) => -v)]]
    for (const [p, d] of ends) {
      const k = key(...p) + '|' + d.join(',')
      if (seen.has(k)) continue
      seen.add(k)
      const c = [0, 1, 2].map((i) => p[i] + d[i] * (depth - 1) / 2)   // 바깥으로 1mm 더 길게 잘라 면이 깨끗이 뚫리게
      cutters.push(Manifold.cylinder(depth + 1, R, R, seg, true).rotate(rot(d)).translate(c))
    }
  }
  const out = body.subtract(Manifold.union(cutters)).getMesh()
  const t = new Float32Array(out.triVerts.length * 3)
  for (let i = 0; i < out.triVerts.length; i++) for (let k = 0; k < 3; k++) t[i * 3 + k] = out.vertProperties[out.triVerts[i] * out.numProp + k]
  return t
}
