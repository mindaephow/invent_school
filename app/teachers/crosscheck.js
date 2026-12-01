// 크로스 체크: 등록된 선생님 소개·증명서를 서로 대조한다(본사 화면에만 보임). 판정은 하지 않고 본사가 볼 것만 알려 준다.
// 입력: [{ id, name, profile(toPublicProfile 결과), docs: [{ hash }] }] → { id: [{ warn, text }] }

// "청계 초등학교"와 "청계초", "로봇반"과 "로봇"은 같은 것으로 본다
const school = (s) => s.replace(/\s/g, '').replace(/(초|중|고)등?학교$/, '$1')
const subject = (s) => s.replace(/\s/g, '').replace(/(과목|교실|반|부)$/, '')

// 출강 이력 한 줄 "년도, 학교명, 과목" → { key, label }. 형식이 아니면 null (public/index.html 저장 검사와 같아야 한다)
function history(line) {
  const m = line.match(/^\s*((?:19|20)\d\d)\s*년?\s*,\s*([^,]+?)\s*,\s*([^,]+?)\s*$/)
  return m && { key: [m[1], school(m[2]), subject(m[3])].join('|'), label: `${m[1]}년 ${m[2]} "${m[3]}"` }
}

export function crossCheck(teachers) {
  const same = (mine, keys) => teachers.filter((o) => o.id !== mine.id && keys(o).some((k) => keys(mine).includes(k)))
  const names = (list) => list.map((t) => `${t.name || '(이름 없음)'} 선생님`).join(', ')
  const out = {}
  for (const t of teachers) {
    const found = []
    const flag = (keys, text) => {
      const others = same(t, keys)
      if (others.length) found.push({ warn: true, text: `${text}: ${names(others)}` })
    }
    flag((o) => o.docs.map((d) => d.hash).filter(Boolean), '똑같은 증명서 파일을 올린 선생님이 있어요')
    flag((o) => [o.profile.photo].filter(Boolean), '똑같은 사진을 쓰는 선생님이 있어요')
    flag((o) => [o.profile.intro.replace(/\s/g, '')].filter((v) => v.length >= 20), '소개글이 똑같은 선생님이 있어요')
    for (const line of t.profile.schools) {
      const mine = history(line)
      if (!mine) {
        found.push({ warn: false, text: `출강 이력 "${line}": 년도, 학교명, 과목 형식이 아니라 대조하지 못했어요` })
        continue
      }
      const others = teachers.filter((o) => o.id !== t.id && o.profile.schools.some((s) => history(s)?.key === mine.key))
      if (others.length) found.push({ warn: true, text: `${mine.label} 출강을 ${names(others)}도 적었어요. 여러 반을 운영했다면 본인의 증빙이 필요해요` })
    }
    out[t.id] = found
  }
  return out
}
