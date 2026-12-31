// 6방향 그림 1장(위·아래·앞·뒤·왼·오른) — 감독 직접 확인용. approve 는 refs/<이름>/six/NNa.jpg 가 없거나 검거나 재생 기록보다 오래되면 막는다.
// 1) python shot_recv.py refs/<이름>/six   (백그라운드)
// 2) 조립 화면에서 차시를 연 뒤 이 파일 내용을 javascript_tool 로 실행하고 `__ivsSix(14).then(r=>window.__six=r); 1` → 1분쯤 뒤 `window.__six` 확인
window.__ivsSix = async function (N) {
  const w = (ms) => new Promise((r) => setTimeout(r, ms)), br = window.__ivsAssemblyBridge;
  [...document.querySelectorAll('button')].find((x) => new RegExp('^' + N + '(?!\\d)').test(x.textContent.trim()) && x.textContent.trim().length < 14).click();
  await w(2500);
  const sp = document.getElementById('asmSpeed'); sp.value = sp.max; sp.dispatchEvent(new Event('input', { bubbles: true }));
  document.getElementById('asmPlayOne').click(); await w(1000);
  for (let i = 0; document.body.classList.contains('asm-playing') && i < 90; i++) await w(500);
  await w(800);
  const s = br.camState(), c = document.createElement('canvas'), g = c.getContext('2d');
  const V = [['위', 0, 0.01], ['아래', 0, 3.13], ['앞', 0, Math.PI / 2], ['뒤', Math.PI, Math.PI / 2], ['왼', -Math.PI / 2, Math.PI / 2], ['오른', Math.PI / 2, Math.PI / 2]];
  let W, H;
  for (let k = 0; k < 6; k++) {
    br.camera({ target: s.target, radius: s.radius, theta: V[k][1], phi: V[k][2] }); await w(500);
    const im = new Image(); im.src = br.snapshot(560); await im.decode();
    if (!k) { W = im.width; H = im.height; c.width = W * 3; c.height = H * 2; }
    const x = (k % 3) * W, y = Math.floor(k / 3) * H; g.drawImage(im, x, y); g.fillStyle = '#c00'; g.font = '22px sans-serif'; g.fillText(N + ' ' + V[k][0], x + 8, y + 24);
  }
  const res = await fetch('http://127.0.0.1:3999/' + String(N).padStart(2, '0') + 'a', { method: 'POST', body: c.toDataURL('image/jpeg', 0.85) });
  return res.status;
};
