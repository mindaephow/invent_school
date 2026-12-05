// EQ로봇(교실·키즈·베이직) 부품 갈래 — 설계 화면 부품 목록(design.html)과 부품 관리 정렬(index.html)이 같이 쓴다.
// DC모터·큰기어처럼 다른 로봇과 이름이 겹쳐서 카테고리 id 로 EQ 부품만 가려낸다. 위에서부터 먼저 맞는 갈래.
(function () {
  const EQ = ['3fadbf9d-61d4-4096-8505-959770364929', '119a2f68-0948-40ba-a14d-92fe30bd858d', '47f37e80-cb5b-4443-b4e0-c88a7b4ec783'];
  const GROUPS = [
    ['프레임', /프레임(\(|$)/],
    ['판·막대', /판$/],
    ['브릭', /브릭$/],
    ['기둥·연결 부품', /기둥|돌기|연결핀|연결부품|힌지/],
    ['캐터필러', /캐터필러/],
    ['축·부싱', /축|부싱|고무링/],
    ['바퀴·기어', /바퀴|기어|고무신발/],
    ['모터·전원·제어', /모터|메인보드|리모컨$|건전지|USB/],
    ['센서·모듈', /센서|모듈/],
    ['볼트·너트·공구', /볼트|너트|스페이서|드라이버|스패너|공구|부품통/],
    ['기타', /./],
  ];
  const key = (n) => String(n || '').replace(/^25mm 축\(소\)/, '25mm축'); // 25mm 축(소) — 50·75 앞에
  window.IVS_EQ_GROUP_TITLES = GROUPS.map((g) => g[0]);
  window.ivsEqGroup = (p) => {
    if (!p || !EQ.includes(p.category)) return null;
    const i = GROUPS.findIndex((g) => g[1].test(p.name || ''));
    return { i, title: GROUPS[i][0] };
  };
  // 프레임은 색깔별로 묶는다(교재 부품 소개 순서: 주황 → 파랑 → 초록 → 노랑). 이름이 교재 이름(1×5 프레임 …)이라 이름순으로는 색이 섞인다(사용자 2026-12-06).
  const COLOR_ORDER = ['주황', '파랑', '초록', '노랑'];
  const colorRank = (p) => { const i = COLOR_ORDER.indexOf(p.color); return i < 0 ? COLOR_ORDER.length : i };
  window.ivsEqCompare = (a, b) => {
    const ga = window.ivsEqGroup(a), gb = window.ivsEqGroup(b);
    return ga.i - gb.i || (ga.i === 0 ? colorRank(a) - colorRank(b) : 0) || key(a.name).localeCompare(key(b.name), 'ko', { numeric: true });
  };
})();
