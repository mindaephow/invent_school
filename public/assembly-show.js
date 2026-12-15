// "조립도 띄워줘" 순수 함수(브라우저·서버·node 시험 공용). 네트워크·DOM·시계 없음(시각은 인자로 받는다) → scripts/test-assembly-show.mjs 로 시험.
// 브라우저: <script src="/assembly-show.js"> → window.AssemblyShow / 서버·node: require 또는 default import.
// AI 를 쓰지 않는다. 대화 상태(draft·asking)는 브라우저가 들고 매번 보낸다(수업개설 대화와 같은 방식).
(function (root) {
  const DEVICES = { pc: 'PC', phone: '스마트폰' }
  const ID_RE = /^[a-z0-9]+-\d+-[a-z0-9]+$/        // 조립도 id 모양: cubo-3-bighand
  const MAX_STEP = 200
  const REQUEST_TTL_MS = 2 * 60 * 1000              // 요청 만료
  const RECEIVER_FRESH_MS = 25 * 1000               // 받는 PC 가 이 안에 확인했으면 "받을 PC 있음"
  const HEARTBEAT_EVERY_MS = 12 * 1000              // 확인 시각을 이보다 자주 쓰지 않는다

  const norm = (s) => String(s || '').toLowerCase().replace(/\([^)]*\)/g, '').replace(/[\s\-_.,!?·/]+/g, '')
  const isCancel = (t) => /^\s*(취소|그만|그만해|그만할래|중단|아니야?|됐어|됐어요)\s*[.!]?\s*$/.test(String(t || ''))
  const isShowIntent = (t) => /조립도[^]{0,6}(띄|열어|열기|보여|켜|틀어|띄워)/.test(String(t || '')) || /(띄워|띄우|열어|보여).{0,4}조립도/.test(String(t || ''))

  // ---- 목록 만들기: 교재(차시)·분류 이름·조립도 데이터를 합친다. 조립도가 없거나 단계가 0 이면 ready=false("아직 준비 안 됐어요") ----
  // catRows: [{id, data:{name, subject?}}], tbRows: [{id, data:{subject, category, volume, chapters:[{title, sub}]}}], assemblies: window.IVS_ASSEMBLIES, labelsFn: window.ivsChapterLabels
  function buildCatalog(catRows, tbRows, assemblies, labelsFn) {
    const names = {}; (catRows || []).forEach((r) => { if (r.data && r.data.name) names[r.id] = r.data.name })
    const out = []
    for (const r of tbRows || []) {
      const d = r.data || {}
      const brand = names[d.category]
      if ((d.subject || 'robot') !== 'robot' || !brand || !Array.isArray(d.chapters)) continue
      const labels = labelsFn ? labelsFn(d.chapters) : d.chapters.map((_, i) => String(i))
      d.chapters.forEach((ch, i) => {
        const title = String((ch && ch.title) || '').trim()
        if (!title) return
        const a = (assemblies || []).find((x) => x.category === brand && Number(x.volume) === Number(d.volume) && x.chapter === title)
        out.push({ id: a ? a.id : null, brand, volume: Number(d.volume), session: i, label: labels[i], title, steps: a && a.steps ? a.steps.length : 0, ready: !!(a && a.steps && a.steps.length) })
      })
    }
    out.allBrands = Object.values(names)   // 교재가 없는 분류도 "아직 준비 안 됐어요"로 답하려고
    return out
  }

  const rtitle = (e) => `${e.brand} ${e.volume}권 ${e.title}`
  const spoken = (e) => `${e.brand} ${e.volume}권 ${e.label}차시 ${e.title}`

  // 이름 찾기: 공백·조사·괄호 무시, 부분 일치, 글자 하나 차이(3자 이상 이름만) 허용
  function editDist1(a, b) {
    if (a === b) return true
    if (Math.abs(a.length - b.length) > 1) return false
    let i = 0, j = 0, miss = 0
    while (i < a.length && j < b.length) {
      if (a[i] === b[j]) { i++; j++; continue }
      if (++miss > 1) return false
      if (a.length > b.length) i++; else if (a.length < b.length) j++; else { i++; j++ }
    }
    return miss + (a.length - i) + (b.length - j) <= 1
  }
  function nameHit(textN, title) {
    const t = norm(title)
    if (t.length < 2) return 0
    if (textN.includes(t)) return textN === t ? 3 : 2     // 3: 말 전체가 이름, 2: 말 속에 이름
    if (t.length >= 3) for (let n = t.length - 1; n <= t.length + 1; n++) for (let k = 0; k + n <= textN.length; k++) if (editDist1(textN.slice(k, k + n), t)) return 1
    return 0
  }

  const brandsOf = (cat) => [...new Set(cat.filter((e) => e.ready).map((e) => e.brand))]
  const QUESTION_HEAD = '어떤 조립도를 띄울까요?'

  function sanitizeDraft(d) {
    const o = d && typeof d === 'object' ? d : {}
    const n = (v, max) => (Number.isInteger(v) && v >= 0 && v <= max ? v : null)
    return {
      brand: typeof o.brand === 'string' ? o.brand : null, volume: n(o.volume, 99), label: typeof o.label === 'string' ? o.label : null,
      entryId: typeof o.entryId === 'string' ? o.entryId : null, name: typeof o.name === 'string' ? o.name.slice(0, 40) : null,
      device: o.device === 'pc' || o.device === 'phone' ? o.device : null, step: Number.isInteger(o.step) && o.step >= 1 && o.step <= MAX_STEP ? o.step : 1,
    }
  }

  // 한 턴. 반환: {cancelled,message} | {unavailable,message} | {done, entry, device, step, message} | {draft, asking, message}
  function showTurn({ text, draft, asking }, cat) {
    if (isCancel(text)) return { cancelled: true, message: '조립도 띄우기를 취소했어요.' }
    const d = sanitizeDraft(draft)
    const raw = String(text || '')
    const s = norm(raw.replace(/조립도|띄워\s*줘|띄워\s*주세요|띄워|열어\s*줘|보여\s*줘|켜\s*줘|해\s*줘|줘/g, ' '))
    const before = JSON.stringify(d)
    const notes = []
    const brands = brandsOf(cat)
    const all = [...new Set([...(cat.allBrands || []), ...cat.map((e) => e.brand)])]

    // 1) 분류(큐보 …): 말 속에 분류 이름이 있으면. 긴 이름 먼저
    const bh = all.filter((b) => s.includes(norm(b))).sort((a, b) => norm(b).length - norm(a).length)
    if (bh.length) d.brand = bh[0]
    else if (asking === 'brand' && s.length >= 2) { const part = all.filter((b) => norm(b).includes(s)); if (part.length === 1) d.brand = part[0]; else if (part.length > 1) return { draft: d, asking: 'brand', message: `어느 쪽인가요? ${part.join(' / ')}` } }
    // 2) 권
    const vm = raw.match(/(\d{1,2})\s*권/) || (asking === 'volume' ? raw.match(/^\s*(\d{1,2})\s*(?:번)?\s*[.!]?\s*$/) : null)
    if (vm) d.volume = Number(vm[1])
    // 3) 차시 번호
    const sm = raw.match(/(\d{1,2}(?:-\d{1,2})?)\s*차시/) || (asking === 'pick' ? raw.match(/^\s*(\d{1,2}(?:-\d{1,2})?)\s*(?:번)?\s*[.!]?\s*$/) : null)
    if (sm) d.label = sm[1]
    // 4) 번호(조립 단계): "5번부터"
    const stm = raw.match(/(\d{1,3})\s*(?:번|단계)/); if (stm && !(asking === 'pick' && sm && !/차시/.test(raw)) && !(asking === 'volume' && vm && !/권/.test(raw))) d.step = Math.min(MAX_STEP, Math.max(1, Number(stm[1])))
    // 5) 기기
    if (/(\bpc\b|피씨|컴퓨터|티비|\btv\b|텔레비전|교실)/i.test(raw)) d.device = 'pc'
    else if (/(스마트\s*폰|핸드폰|휴대폰|모바일|폰|태블릿)/.test(raw)) d.device = 'phone'
    // 6) 이름
    let byName = null
    if (s) {
      const scored = cat.map((e) => ({ e, h: nameHit(s, e.title) })).filter((x) => x.h && (!d.brand || x.e.brand === d.brand) && (!d.volume || x.e.volume === d.volume))
      const top = Math.max(0, ...scored.map((x) => x.h))
      byName = scored.filter((x) => x.h === top).map((x) => x.e)
      // 이미 정한 권·차시가 없는 상태에서 말 전체가 이름이면 다른 항목보다 정확한 일치를 우선
      if (byName.length > 1) { const plain = byName.filter((e) => !/\(/.test(e.title)); if (plain.length === 1) byName = plain }   // "의자" vs "의자 (18년8월~)"
      if (byName.length && new Set(byName.map((e) => e.title)).size === 1) d.name = byName[0].title   // 권을 되물을 때 이름을 기억
    }

    // 후보 좁히기
    let cands = cat.filter((e) => (!d.brand || e.brand === d.brand) && (!d.volume || e.volume === d.volume) && (!d.label || e.label === d.label))
    const hasName = !!(byName && byName.length)
    if (hasName) cands = cands.filter((e) => byName.includes(e))
    else if (d.name) cands = cands.filter((e) => e.title === d.name)
    const nameGiven = s && !sm && !vm && !bh.length && !/^(pc|피씨|컴퓨터|티비|tv|폰|스마트폰|핸드폰)$/i.test(s) && !hasName && asking === 'pick'
    if (nameGiven) {
      return { draft: d, asking: 'pick', message: `"${raw.trim().slice(0, 20)}"에 맞는 조립도를 찾지 못했어요. 차시 번호나 이름을 다시 말씀해 주세요.${d.brand && d.volume ? ' ' + listPick(cat, d) : ''}` }
    }
    const picked = !!(hasName || d.name || d.label)
    // 하나로 정해졌나?
    let entry = null
    if (picked && cands.length === 1) entry = cands[0]
    else if (picked && cands.length === 0) {
      return { draft: { ...d, label: null }, asking: d.volume ? 'pick' : 'volume', message: `그 조건에 맞는 조립도가 없어요.${d.brand && d.volume ? ' ' + listPick(cat, d) : ' ' + QUESTION.volume}` }
    } else if (picked && cands.length > 1) {
      // 이름은 맞는데 여럿(예: 큐보 1권·2권 배틀로봇)
      if (!d.brand && new Set(cands.map((e) => e.brand)).size > 1) return { draft: d, asking: 'brand', message: `${[...new Set(cands.map((e) => e.brand))].join(' / ')} 중 어느 조립도인가요?` }
      if (!d.volume && new Set(cands.map((e) => e.volume)).size > 1) return { draft: d, asking: 'volume', message: `${cands.map(rtitle).join(' / ')} 중 몇 권인가요?` }
      return { draft: d, asking: 'pick', message: `여럿이에요: ${cands.map(spoken).join(' / ')} — 정확한 이름을 말씀해 주세요.` }
    }

    if (entry) {
      if (!entry.ready) return { unavailable: true, message: `${rtitle(entry)} 조립도는 아직 준비 안 됐어요.` }
      d.brand = entry.brand; d.volume = entry.volume; d.label = entry.label; d.entryId = entry.id
      d.step = Math.min(d.step, entry.steps)
      if (!d.device) return { draft: d, asking: 'device', message: `${spoken(entry)} 조립도를 어느 기기에 띄울까요? PC / 스마트폰` }
      return { done: true, entry, device: d.device, step: d.step, message: `${spoken(entry)} 조립도를 ${DEVICES[d.device]}에 띄울게요.` }
    }

    // 아직 고르는 중: 분류 → 권 → 차시/이름
    if (asking && s && JSON.stringify(d) === before) notes.push('말씀을 이해하지 못했어요.')
    if (!d.brand) {
      if (!brands.length) return { unavailable: true, message: '띄울 수 있는 조립도가 아직 없어요.' }
      if (brands.length === 1) d.brand = brands[0]
      else return { draft: d, asking: 'brand', message: `${notes.join(' ')} ${QUESTION_HEAD} 로봇 조립도예요. ${brands.join(' / ')} 중에서 골라 주세요.` }
    }
    if (!brands.includes(d.brand)) return { unavailable: true, message: `${d.brand} 조립도는 아직 준비 안 됐어요.` }
    if (!d.volume) {
      const vols = [...new Set(cat.filter((e) => e.ready && e.brand === d.brand).map((e) => e.volume))].sort((a, b) => a - b)
      return { draft: d, asking: 'volume', message: `${notes.join(' ')} ${d.brand} 몇 권인가요? (${vols.map((v) => v + '권').join(' / ')})` }
    }
    return { draft: d, asking: 'pick', message: `${notes.join(' ')} ${listPick(cat, d, true)}`.trim() }
  }
  const QUESTION = { volume: '몇 권인가요?' }
  function listPick(cat, d, first) {
    const rows = cat.filter((e) => e.brand === d.brand && e.volume === d.volume && e.ready)
    if (!rows.length) return `${d.brand} ${d.volume}권 조립도는 아직 준비 안 됐어요.`
    return `${first ? d.brand + ' ' + d.volume + '권 ' : ''}몇 차시, 또는 어떤 조립도인가요? ${rows.map((e) => `${e.label}차시 ${e.title}`).join(' / ')}`
  }

  // ---- 요청 저장·읽기(서버 ivs_teachers.data.displayRequest) 규칙 ----
  const validId = (id) => typeof id === 'string' && id.length <= 60 && ID_RE.test(id)
  // 저장할 요청 하나. 잘못된 id·단계는 null. reqId 는 호출한 쪽이 만든 고유 값
  function makeRequest({ assemblyId, step, teacherId, now, reqId }) {
    const st = Number(step)
    if (!validId(assemblyId) || !Number.isInteger(st) || st < 1 || st > MAX_STEP || !teacherId || !reqId) return null
    return { id: String(reqId).slice(0, 40), assemblyId, step: st, teacherId, issuedAt: now }
  }
  // 이 선생님 행(data)에서 지금 실행할 요청. 다른 선생님 것·만료·이미 한 것·모양이 이상한 것은 null
  function pickRequest(data, { teacherId, now, seenId }) {
    const r = data && data.displayRequest
    if (!r || typeof r !== 'object' || r.teacherId !== teacherId || !validId(r.assemblyId)) return null
    if (!Number.isInteger(r.step) || r.step < 1 || r.step > MAX_STEP || !Number.isFinite(r.issuedAt)) return null
    if (now - r.issuedAt > REQUEST_TTL_MS || r.issuedAt > now + 60000) return null
    if (!r.id || r.id === seenId) return null
    return { id: r.id, assemblyId: r.assemblyId, step: r.step, issuedAt: r.issuedAt }
  }
  const receiverActive = (data, now) => !!(data && Number.isFinite(data.displayReceiverAt) && now - data.displayReceiverAt <= RECEIVER_FRESH_MS)
  const shouldTouchReceiver = (data, now) => !(data && Number.isFinite(data.displayReceiverAt) && now - data.displayReceiverAt < HEARTBEAT_EVERY_MS)
  const deepLink = (assemblyId, step) => `design.html?subject=robot&asm=${encodeURIComponent(assemblyId)}&step=${Math.max(1, Number(step) || 1)}`

  const api = { isShowIntent, isCancel, buildCatalog, showTurn, sanitizeDraft, makeRequest, pickRequest, receiverActive, shouldTouchReceiver, deepLink, validId, nameHit, REQUEST_TTL_MS, RECEIVER_FRESH_MS }
  if (typeof module === 'object' && module.exports) module.exports = api
  else root.AssemblyShow = api
})(typeof self !== 'undefined' ? self : globalThis)
