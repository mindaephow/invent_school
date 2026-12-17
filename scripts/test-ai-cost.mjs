// index.html 의 aiCost 와 같은 식(입력 $1.5·출력 $7.5 / 100만 토큰, 1달러=1,400원)
import assert from 'node:assert'
const aiCost = (t) => ({ min: t * 1.5 / 1e6 * 1400, max: t * 7.5 / 1e6 * 1400 })
const c = aiCost(806)
assert.equal(c.min.toFixed(1), '1.7')
assert.equal(c.max.toFixed(1), '8.5')
let max = 0
for (const [t, n] of [[806, 40], [517, 4], [2127, 4], [986, 2], [1522, 4]]) max += aiCost(t).max * n
console.log('한 달 합계 최대', max.toFixed(1), '원 / 10명', Math.round(max * 10), '50명', Math.round(max * 50), '100명', Math.round(max * 100))
console.log('ok')
