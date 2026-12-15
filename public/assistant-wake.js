// AI 비서 음성 보조 순수 함수(브라우저·node 시험 공용). 네트워크·DOM 없음 → scripts/test-assistant-voice.mjs 로 시험.
// 브라우저: <script src="/assistant-wake.js"> → window.AssistantWake / node: require.
(function (root) {
  const TAP_MS = 400          // 눌러서 이 시간 안에 떼면 "탭"(시작·자동 종료), 넘기면 "길게 누르기"(누르는 동안만)
  const MAX_MS = 30000        // 어느 방식이든 최대 듣는 시간
  const SILENCE_MS = 1800     // 탭 모드: 말을 한 뒤 이만큼 조용하면 자동 종료
  const NO_SPEECH_MS = 8000   // 탭 모드: 아무 말도 없으면 이 시간 뒤 종료
  const DEFAULT_CALL = '비서' // 이름을 안 정했을 때 부르는 말(화면 표시는 "AI 비서")

  const classifyPress = (downMs, upMs) => (upMs - downMs <= TAP_MS ? 'tap' : 'hold')

  // 탭 모드 자동 종료 판정. sinceStart: 시작 후 ms, sinceResult: 마지막 인식 결과 후 ms(없으면 null)
  function shouldAutoStop({ sinceStart, sinceResult }) {
    if (sinceStart >= MAX_MS) return true
    if (sinceResult == null) return sinceStart >= NO_SPEECH_MS
    return sinceResult >= SILENCE_MS
  }

  // 이름: 1~8자, 한글·영문·숫자만(공백·기호·이모지·따옴표·꺾쇠 거부)
  function validName(n) {
    const s = typeof n === 'string' ? n.trim() : ''
    return /^[가-힣A-Za-z0-9]{1,8}$/.test(s) ? s : null
  }

  function editDistance(a, b) {
    const m = a.length, n = b.length
    let prev = Array.from({ length: n + 1 }, (_, j) => j)
    for (let i = 1; i <= m; i++) {
      const cur = [i]
      for (let j = 1; j <= n; j++) cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1))
      prev = cur
    }
    return prev[n]
  }

  const FILLER = /^(저기|여기|저|자|야|어|음|아)[\s,.]+/   // 앞 군더더기는 한 번만, 뒤에 구분이 있을 때만
  const VOCATIVE = /^(아야|이야|야|아|이|님|씨)/
  // 이름 뒤에는 호격(야·아·님·씨)이 있거나, 없더라도 공백·쉼표·끝이 와야 한다("민수가"처럼 붙은 글자는 호출이 아님)
  function afterName(rest) {
    let r = rest
    const v = r.match(VOCATIVE)
    if (v) r = r.slice(v[0].length)
    if (r === '' || /^[\s,.!?]/.test(r)) return r.replace(/^[\s,.!?]+/, '')
    return null
  }

  // 반환: {status:'ignored'|'call'|'command', rest, heard}
  // 이름이 비어 있으면 DEFAULT_CALL("비서")을 쓴다. 글자 수 3 이상일 때만 편집거리 1(한 글자 오인식) 허용.
  function matchWake(text, name) {
    const heard = String(text || '').trim()
    const call = (validName(name) || DEFAULT_CALL).toLowerCase()
    let s = heard.toLowerCase().normalize('NFC')
    s = s.replace(FILLER, '').replace(/^[\s,.]+/, '')
    const L = call.length
    const tol = L >= 3 ? 1 : 0
    const lens = [L, L + 1, L - 1].filter((k) => k >= 1)
    for (const k of lens) {
      const pre = s.slice(0, k)
      if (pre.length < k) continue
      if (editDistance(pre, call) > tol) continue
      const rest = afterName(s.slice(k))
      if (rest == null) continue
      return rest ? { status: 'command', rest: heard.slice(heard.length - rest.length), heard } : { status: 'call', rest: '', heard }
    }
    return { status: 'ignored', rest: '', heard }
  }

  // "방금 거 취소 / 되돌려 / 없던 걸로 …" (호출어를 뗀 문장 전체가 이것일 때만)
  const UNDO_RE = /^(방금\s*(전에?\s*)?(것|거|작업|입력)?\s*)?(취소|되돌려|되돌리기|되돌려\s*줘|되돌려줘|되돌려\s*주세요|없던\s*걸로|없던\s*일로|없던\s*걸로\s*해\s*줘|없던\s*걸로\s*해줘)(\s*(해\s*줘|해줘|해\s*주세요|해요|요))?\s*[.!]?$/
  const isUndo = (t) => UNDO_RE.test(String(t || '').trim())

  // 음성 지원 판정: 우선 안드로이드 크롬만. iPhone·iPad(모든 iOS 브라우저)는 글자 입력만. 데스크톱은 SpeechRecognition 이 있으면 기존대로.
  // 반환 {supported, reason:null|'ios'|'android-browser'|'no-sr', message}
  const VOICE_ONLY_ANDROID_CHROME = '음성은 안드로이드 크롬에서만 지원해요. 글자로 입력해 주세요.'
  function voiceSupport({ ua, maxTouchPoints, hasSR }) {
    const u = String(ua || '')
    const ios = /iPhone|iPad|iPod/.test(u) || (/Macintosh/.test(u) && (maxTouchPoints || 0) > 1)   // 최신 iPadOS 는 맥으로 위장한다
    if (ios) return { supported: false, reason: 'ios', message: VOICE_ONLY_ANDROID_CHROME }
    if (/Android/.test(u) && !(/Chrome\//.test(u) && !/SamsungBrowser|OPR\/|EdgA|Firefox|Whale/.test(u))) return { supported: false, reason: 'android-browser', message: VOICE_ONLY_ANDROID_CHROME }
    if (!hasSR) return { supported: false, reason: 'no-sr', message: '이 브라우저는 음성을 지원하지 않아요(크롬 권장). 글자로 입력해 주세요.' }
    return { supported: true, reason: null, message: '' }
  }

  const api = { voiceSupport, TAP_MS, MAX_MS, SILENCE_MS, NO_SPEECH_MS, DEFAULT_CALL, classifyPress, shouldAutoStop, validName, editDistance, matchWake, isUndo }
  if (typeof module === 'object' && module.exports) module.exports = api
  else root.AssistantWake = api
})(typeof self !== 'undefined' ? self : globalThis)
