// EQ로봇(교실·키즈·베이직) 부품 갈래 — 설계 화면 부품 목록(design.html)과 부품 관리 정렬(index.html)이 같이 쓴다.
// DC모터·큰기어처럼 다른 로봇과 이름이 겹쳐서 카테고리 id 로 EQ 부품만 가려낸다. 위에서부터 먼저 맞는 갈래.
(function () {
  const EQ = ['3fadbf9d-61d4-4096-8505-959770364929', '119a2f68-0948-40ba-a14d-92fe30bd858d', '47f37e80-cb5b-4443-b4e0-c88a7b4ec783'];
  const GROUPS = [
    ['프레임', /프레임(\(|$)/],
    ['판·막대', /^(빨강|파랑) .*(판|막대)/],
    ['브릭', /브릭$/],
    ['기둥·연결 부품', /기둥|돌기|연결핀|연결부품|힌지/],
    ['캐터필러', /캐터필러/],
    ['축·부싱', /축|부싱|고무링/],
    ['바퀴·기어', /바퀴|기어|풀리|^캠$/],
    ['모터·전원·제어', /모터|메인보드|리모컨$|건전지|USB/],
    ['센서·모듈', /센서|모듈/],
    ['볼트·너트·공구', /볼트|너트|스페이서|드라이버|스패너|공구|부품통/],
    ['기타', /./],
  ];
  const key = (n) => String(n || '').replace(/^축\(소\)/, '30mm축'); // 축(소)는 30mm — 50·75 앞에
  window.IVS_EQ_GROUP_TITLES = GROUPS.map((g) => g[0]);
  window.ivsEqGroup = (p) => {
    if (!p || !EQ.includes(p.category)) return null;
    const i = GROUPS.findIndex((g) => g[1].test(p.name || ''));
    return { i, title: GROUPS[i][0] };
  };
  window.ivsEqCompare = (a, b) => window.ivsEqGroup(a).i - window.ivsEqGroup(b).i || key(a.name).localeCompare(key(b.name), 'ko', { numeric: true });
})();
