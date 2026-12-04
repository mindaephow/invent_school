// EQ 센서 전선 + 끝의 듀폰 3핀 암커넥터(색칠 조각). make-eq-sensors.mjs·make-eq-touch-sensor.mjs 가 같이 쓴다.
// 원점 = 전선이 나오는 면의 가운데, +x 로 뻗는다. place(manifold) 로 센서에 옮겨 붙인다.
// 전선 색은 전선 끝에서 보아 왼쪽부터 블랙·레드·화이트, 커넥터는 핀 간격 2.54 의 표준 하우징 7.8×2.8×14 에 네모 구멍 3개 관통(사용자 2026-12-04). 전선은 10mm 만 그린다.
import { makeKit } from './cubo-mesh-kit.js'
import { addBendLines } from './bend-lines.js'
import { lineColorFor } from './robotron-line-color.js'
import { EQ_FRAME_STD as F } from './eq-frame-mesh.js'

const PLUG_COLOR = '#232327', SQ = 1.6
const toArr = (mf) => { const m = mf.getMesh(), t = new Float32Array(m.triVerts.length * 3); for (let i = 0; i < m.triVerts.length; i++) for (let k = 0; k < 3; k++) t[i * 3 + k] = m.vertProperties[m.triVerts[i] * m.numProp + k]; return t }

export function eqLead(wasm, place) {
  const M = wasm.Manifold
  const box = (x0, x1, y0, y1, z0, z1) => M.cube([x1 - x0, y1 - y0, z1 - z0], false).translate([x0, y0, z0])
  // 선은 센서 쪽 간격 1.4 에서 커넥터 구멍 간격 2.54 로 벌어진다.
  const wire = (z) => place(M.cylinder(10.1, 0.6, 0.6, F.seg).rotate([0, 90, 0]).translate([-0.1, 0, z]).warp((v) => { v[2] += ((v[0] + 0.1) / 10.1) * z * (2.54 / 1.4 - 1) }))
  let plug = box(10, 24, -1.4, 1.4, -3.9, 3.9)
  for (const z of [-2.54, 0, 2.54]) plug = plug.subtract(box(9, 25, -SQ / 2, SQ / 2, z - SQ / 2, z + SQ / 2))
  plug = place(plug)
  const kit = makeKit(F.seg)
  addBendLines(kit, toArr(plug))
  return [['전선_흰', wire(-1.4), '#eeeeee'], ['전선_빨강', wire(0), '#d62828'], ['전선_검정', wire(1.4), '#151515'], ['전선_듀폰3핀암커넥터', plug, PLUG_COLOR], ['전선_커넥터모서리선', kit.result(), lineColorFor(PLUG_COLOR)]]
}
