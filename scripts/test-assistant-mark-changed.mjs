// markChanged 가 data 의 다른 키를 지우지 않고 aiChange 만 바꾸는지, 실패해도 던지지 않는지 확인
import assert from 'node:assert/strict'
import { markChanged } from '../app/lib/assistant-server.mjs'

const row = { id: 't1', data: { name: '김선생', displayRequest: { id: 'x' }, aiChange: { at: 1 } } }
let updated = null, eqId = null
const sb = { from: (t) => { assert.equal(t, 'ivs_teachers'); return {
  select: () => ({ eq: () => ({ maybeSingle: async () => ({ data: { data: row.data }, error: null }) }) }),
  update: (v) => ({ eq: async (_c, id) => { updated = v; eqId = id; return { error: null } } }),
} } }
await markChanged(sb, 't1', { kind: 'attendance', studentIds: Array.from({ length: 150 }, (_, i) => 's' + i) })
assert.equal(eqId, 't1')
assert.equal(updated.data.name, '김선생')
assert.deepEqual(updated.data.displayRequest, { id: 'x' })
assert.equal(updated.data.aiChange.kind, 'attendance')
assert.equal(updated.data.aiChange.studentIds.length, 100)
assert.ok(updated.data.aiChange.at > 1)
await markChanged({ from: () => { throw new Error('boom') } }, 't1', { kind: 'x' })   // 예외 안 던짐
console.log('markChanged OK')
