// 공고 유형과 학교급. 규칙은 규칙.md 에 있다.
export const KINDS = [
  ['방과후', /방과\s?후|특성화|특기\s?적성/],
  ['돌봄', /돌봄/],
  ['늘봄', /늘봄|맞춤형|맞춤\s?교육/],
  ['동아리', /동아리/],
]
export const kindsOf = (title) => {
  const found = KINDS.filter(([, re]) => re.test(title)).map(([name]) => name)
  return found.length ? found : ['기타']
}

export const LEVELS = ['유치원', '초등', '중등', '고등', '특수·기타']
export function levelOf(school, title) {
  for (const text of [school || '', title]) {
    if (/유치원/.test(text)) return '유치원' // '○○초등학교병설유치원'은 유치원이다.
    if (/초등|초\s*$|[가-힣]초(?![가-힣])/.test(text)) return '초등'
    if (/중학|중\s*$/.test(text)) return '중등'
    if (/고등학교|고교|고\s*$/.test(text)) return '고등'
  }
  return '특수·기타'
}
