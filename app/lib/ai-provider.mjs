// ---- AI 공급자: Gemini 키 순서대로 → 전부 429·오류면 Claude Haiku ----
// fetchFn 을 주입해 시험한다. 반환: {text, provider, model, keyIndex, fallbackUsed, attempts:[{provider,keyIndex,status}], tokens}
// 키 값은 반환·로그에 남기지 않는다(keyIndex 만).
// images: [{mime:'image/jpeg' 또는 'application/pdf', data:'<base64>'}] (선택). maxTokens: Claude 출력 한도(기본 2000).
export async function callAi({ system, user, images = [], maxTokens = 2000 }, env, fetchFn = fetch) {
  const geminiKeys = String(env.GEMINI_API_KEYS || '').split(',').map((k) => k.trim()).filter(Boolean)
  // 모델 이름은 코드에 박지 않는다(Google 이 모델을 종료하므로). 사진 요청은 GEMINI_IMAGE_MODEL, 없으면 GEMINI_MODEL.
  const geminiModel = String((images.length && env.GEMINI_IMAGE_MODEL) || env.GEMINI_MODEL || '').trim()
  let geminiIssue = null // 폴백 성공 때도 사용 기록에 남기려고 결과에 싣는다
  const claudeModel = env.ANTHROPIC_MODEL || 'claude-haiku-5-5'
  const attempts = []
  if (geminiKeys.length && !geminiModel) {
    geminiIssue = 'gemini_model_not_set'
    console.error('Gemini 모델 설정 안 됨 (GEMINI_MODEL) → Claude 로 넘어감')
    attempts.push({ provider: 'gemini', keyIndex: 0, status: 'model_not_set' })
  }
  for (let i = 0; i < (geminiModel ? geminiKeys.length : 0); i++) {
    try {
      const r = await fetchFn(`https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(geminiModel)}:generateContent`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'x-goog-api-key': geminiKeys[i] },
        body: JSON.stringify({
          systemInstruction: { parts: [{ text: system }] },
          contents: [{ role: 'user', parts: [{ text: user }, ...images.map((m) => ({ inlineData: { mimeType: m.mime, data: m.data } }))] }],
          generationConfig: { responseMimeType: 'application/json', temperature: 0 },
        }),
      })
      if (r.status === 404) { // 키가 아니라 모델 문제(종료·없는 이름) → 남은 키를 헛되이 시도하지 않고 바로 다음 공급자로
        geminiIssue = 'gemini_model_invalid'
        console.error('Gemini 모델이 없거나 종료됨:', geminiModel)
        attempts.push({ provider: 'gemini', keyIndex: i + 1, status: 'model_invalid' })
        break
      }
      if (r.status === 429) { attempts.push({ provider: 'gemini', keyIndex: i + 1, status: 'rate_limited' }); continue }
      if (!r.ok) { attempts.push({ provider: 'gemini', keyIndex: i + 1, status: 'error' }); continue }
      const j = await r.json()
      const text = j?.candidates?.[0]?.content?.parts?.map((p) => p.text || '').join('') || ''
      if (!text) { attempts.push({ provider: 'gemini', keyIndex: i + 1, status: 'error' }); continue }
      attempts.push({ provider: 'gemini', keyIndex: i + 1, status: 'ok' })
      return { text, provider: 'gemini', model: geminiModel, keyIndex: i + 1, fallbackUsed: i > 0, attempts, geminiIssue, tokens: j?.usageMetadata?.totalTokenCount ?? null }
    } catch {
      attempts.push({ provider: 'gemini', keyIndex: i + 1, status: 'error' })
    }
  }
  if (env.ANTHROPIC_API_KEY) {
    try {
      const r = await fetchFn('https://api.anthropic.com/v1/messages', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'x-api-key': env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01' },
        body: JSON.stringify({ model: claudeModel, max_tokens: maxTokens, temperature: 0, system, messages: [{ role: 'user', content: images.length ? [...images.map((m) => ({ type: m.mime === 'application/pdf' ? 'document' : 'image', source: { type: 'base64', media_type: m.mime, data: m.data } })), { type: 'text', text: user }] : user }] }),
      })
      if (r.ok) {
        const j = await r.json()
        const text = (j?.content || []).map((c) => c.text || '').join('')
        if (text) {
          attempts.push({ provider: 'claude', keyIndex: 1, status: 'ok' })
          return { text, provider: 'claude', model: claudeModel, keyIndex: 1, fallbackUsed: geminiKeys.length > 0, attempts, geminiIssue, tokens: (j?.usage?.input_tokens ?? 0) + (j?.usage?.output_tokens ?? 0) || null }
        }
      }
      attempts.push({ provider: 'claude', keyIndex: 1, status: r.status === 429 ? 'rate_limited' : 'error' })
    } catch {
      attempts.push({ provider: 'claude', keyIndex: 1, status: 'error' })
    }
  }
  const e = new Error(attempts.length ? 'AI 가 지금 응답하지 않아요. 잠시 뒤 다시 해 주세요.' : 'AI 설정 안 됨')
  e.code = attempts.length ? 'ai_failed' : 'ai_not_configured'
  e.attempts = attempts
  e.geminiIssue = geminiIssue
  throw e
}
