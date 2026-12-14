// node scripts/test-popups.mjs — 팝업 입력 검사·게시 기간 자가 점검
import assert from 'node:assert'
import { activePopups, parsePopup, kstToday } from '../app/lib/popups.js'

const list = [{ id: 1, on: true }, { id: 2, on: false }, { id: 3, on: true, start: '2026-12-20' }, { id: 4, on: true, end: '2026-12-01' }, { id: 5, on: true, start: '2026-12-14', end: '2026-12-14' }]
assert.deepStrictEqual(activePopups(list, '2026-12-14').map((p) => p.id), [1, 5])
assert.ok(parsePopup({ title: '' }).error)
assert.ok(parsePopup({ title: 'a', link: 'javascript:alert(1)' }).error)
assert.ok(parsePopup({ title: 'a', link: '//evil.example' }).error)
assert.ok(parsePopup({ title: 'a', start: '2026-12-02', end: '2026-12-01' }).error)
assert.ok(parsePopup({ title: 'a', image: 'data:image/svg+xml;base64,AAAA' }).error)
assert.strictEqual(parsePopup({ title: ' a ', link: '/teachers' }).popup.title, 'a')
assert.strictEqual(kstToday(Date.parse('2026-12-13T15:00:00Z')), '2026-12-14')
console.log('OK popups')
