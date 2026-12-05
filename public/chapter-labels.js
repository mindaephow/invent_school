// 차시 번호표 — index.html(부품 관리)과 design.html(설계·조립 화면)이 같이 쓴다.
// 0차시=준비, 추가모델(sub) 차시는 바로 앞 차시 번호에 "-1, -2…"를 붙인다(예: 1-1). 배열 길이보다 뒤(빈 차시)는 번호를 이어 센다.
window.ivsChapterLabels = function (chs, count) {
  let n = -1, s = 0;
  const out = (chs || []).map((c) => {
    if (c && c.sub && n >= 0) { s++; return n + '-' + s; }
    n++; s = 0; return String(n);
  });
  while (count && out.length < count) { n++; out.push(String(n)); }
  return out;
};
