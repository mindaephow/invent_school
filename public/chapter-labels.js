// 차시 번호표 — index.html(부품 관리)과 design.html(설계·조립 화면)이 같이 쓴다.
// 0차시=준비, 추가모델(sub) 차시는 바로 앞 차시 번호에 "-1, -2…"를 붙인다(예: 1-1). 배열 길이보다 뒤(빈 차시)는 번호를 이어 센다.
// 로봇 종류의 조립방식별 묶음 — index.html(교재관리·부품 관리)과 design.html(로봇 종류 드롭다운)이 같이 쓴다.
window.IVS_ASM_GROUPS = [['블록', ['EQ로봇 키즈', 'EQ로봇 베이직', 'EQ로봇교실', '스카이 로보', '휴나', 'MRT', '천우로봇']],
  ['리벳', ['큐보', '큐보플러스', '로보타미주니어', '에이스랩', '프로보 커넥트', '프로보 익사이팅', 'RQ', 'OLLO AI']],
  ['볼트너트', ['메타', '프로보 테크닉', 'X로보', '로보로보']]];
window.ivsChapterLabels = function (chs, count) {
  let n = -1, s = 0;
  const out = (chs || []).map((c) => {
    if (c && c.sub && n >= 0) { s++; return n + '-' + s; }
    n++; s = 0; return String(n);
  });
  while (count && out.length < count) { n++; out.push(String(n)); }
  return out;
};
