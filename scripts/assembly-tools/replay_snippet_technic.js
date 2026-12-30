// 프로보 테크닉 전용 사본 — replay_snippet.js 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
// "이 번호만 재생"을 한 번에 돌려 부품 위치를 시간순으로 읽는다 — 승인하는 번호에서 감독이 직접 본 증거(감독.md 2-재생·결합 전).
// 쓰는 법: 로그인된 설계 화면(http://localhost:<포트>/design.html?subject=robot&view=assembly)에서 조립도 차시를 연 상태로,
//   이 파일 내용 + 마지막 줄 `JSON.stringify(await window.__ivsReplayCheck(4, 0.5))` 를 Claude Browser javascript_tool 에 한 번에 붙인다.
//   결과 JSON 을 파일로 저장하고 `python replay_log_technic.py save <이름> <번호> <json 파일>` (저장·검사 방법은 replay_log_technic.py 맨 위).
// 위치 읽기: window.__ivsAssemblyBridge.serialize() = 화면 부품 전부의 {type,pos[x,y,z],quat} (design.html). 재생 시작 직후(결합 전)와 약 300ms 마다 읽는다.
// 한계: 받는 부품과의 떨어짐은 읽지 못한다 — "새 부품 = 재생 중 움직인 부품", "떠 있음 = 끝자리에서 2mm 넘게 떨어져 시작"으로 본다.
window.__ivsReplayCheck = async function (N, speed = 0.5) {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const br = window.__ivsAssemblyBridge, $ = (id) => document.getElementById(id);
  if (!br || !br.serialize) return { error: '조립 화면이 아님(__ivsAssemblyBridge 없음)' };
  if ($('asmStop') && !$('asmStop').disabled) { $('asmStop').click(); await sleep(200); }
  const b = [...document.querySelectorAll('button')].find((x) => new RegExp('^' + N + '(?!\\d)').test(x.textContent.trim()) && x.textContent.trim().length < 14);
  if (!b) return { error: '번호 ' + N + ' 버튼 없음(차시를 먼저 연다)' };
  b.click(); await sleep(2500);
  const sp = $('asmSpeed'), oldSpeed = sp && sp.value;
  sp.value = String(speed); sp.dispatchEvent(new Event('input', { bubbles: true }));
  const snap = () => br.serialize().map((p) => p.pos);
  $('asmPlayOne').click();
  const t0 = performance.now(), first = snap(), frames = [{ t: 0, pos: first }];
  while (document.body.classList.contains('asm-playing') && performance.now() - t0 < 90000) {
    await sleep(300); frames.push({ t: Math.round(performance.now() - t0), pos: snap() });
  }
  for (let k = 0; k < 2; k++) { await sleep(300); frames.push({ t: Math.round(performance.now() - t0), pos: snap() }); }   // 끝난 뒤 두 번 읽는다(마지막 부품이 재생 종료 순간에 마저 들어감)
  const durationMs = Math.round(performance.now() - t0), fin = frames[frames.length - 1].pos;
  const d = (a, c) => Math.hypot(a[0] - c[0], a[1] - c[1], a[2] - c[2]);
  const types = br.serialize().map((p) => p.type);
  const movers = [];
  first.forEach((p0, i) => {
    if (!fin[i] || d(p0, fin[i]) < 0.5) return;
    const k = frames.findIndex((f) => d(f.pos[i], p0) > 0.5), e = frames.findIndex((f) => d(f.pos[i], fin[i]) < 0.5);
    movers.push({ idx: i, type: types[i], start: p0, final: fin[i], travel: +d(p0, fin[i]).toFixed(1), startMs: k < 0 ? null : frames[k].t, endMs: e < 0 ? null : frames[e].t });
  });
  movers.sort((a, c) => (a.startMs ?? 1e9) - (c.startMs ?? 1e9));
  const last2 = frames.slice(-2);
  if (sp && oldSpeed != null) { sp.value = oldSpeed; sp.dispatchEvent(new Event('input', { bubbles: true })); }
  setTimeout(() => location.assign("/index.html"), 1500);   // 재생을 읽으면 3D 화면을 닫는다(켜 두면 CPU 를 계속 쓴다, 2026-12-28)
  return {
    step: N, speed, durationMs, moverCount: movers.length,
    startFloating: movers.length > 0 && movers.every((m) => m.travel >= 2),
    order: movers.map((m) => m.idx + ':' + m.type.replace('robot:', '').slice(0, 8) + '@' + m.startMs),
    finalSeated: movers.length > 0 && movers.every((m) => m.endMs !== null && d(last2[0].pos[m.idx], last2[1].pos[m.idx]) < 0.2),
    movers, frames: frames.map((f) => ({ t: f.t, left: movers.map((m) => +d(f.pos[m.idx], m.final).toFixed(1)) })),   // left = 부품마다(movers 순서) 끝자리까지 남은 거리 mm
  };
};
