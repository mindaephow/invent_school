// 방향 정육면체(design.html 의 것과 같은 모양·동작) — 결합 원리 화면들과 부품 관리 3D 창이 같이 쓴다(사용자 2026-12-04).
// attachViewCube(host, camera, controls): host 오른쪽 위에 붙인다. 면을 누르면 그쪽에서 보고, 끌면 시점이 돌아간다.
window.attachViewCube = function (host, camera, controls) {
  if (!document.getElementById('viewCubeCss')) {
    const st = document.createElement('style'); st.id = 'viewCubeCss';
    st.textContent = '.vc-wrap{position:absolute;top:12px;right:12px;width:56px;height:56px;perspective:260px;z-index:20;touch-action:none}.vc{position:relative;width:100%;height:100%;transform-style:preserve-3d}' +
      '.vc .face{position:absolute;width:56px;height:56px;box-sizing:border-box;background:#fff;border:1px solid #DCE4F0;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;color:#57647A;opacity:.95;cursor:pointer;user-select:none}.vc .face:hover{background:#DCE7FF;color:#202A3C}' +
      '.vc .front{transform:translateZ(28px)}.vc .back{transform:rotateY(180deg) translateZ(28px)}.vc .right{transform:rotateY(90deg) translateZ(28px)}.vc .left{transform:rotateY(-90deg) translateZ(28px)}.vc .top{transform:rotateX(90deg) translateZ(28px)}.vc .bottom{transform:rotateX(-90deg) translateZ(28px)}';
    document.head.appendChild(st);
  }
  host.querySelectorAll(':scope > .vc-wrap').forEach((e) => e.remove());
  if (getComputedStyle(host).position === 'static') host.style.position = 'relative';
  const wrap = document.createElement('div'), cube = document.createElement('div');
  wrap.className = 'vc-wrap'; cube.className = 'vc';
  cube.innerHTML = [['front', '앞'], ['back', '뒤'], ['left', '좌'], ['right', '우'], ['top', '위'], ['bottom', '아래']].map(([k, t]) => '<div class="face ' + k + '" data-face="' + k + '">' + t + '</div>').join('');
  wrap.appendChild(cube); host.appendChild(wrap);
  const setView = (theta, phi) => { const r = camera.position.distanceTo(controls.target); camera.position.setFromSphericalCoords(r, phi, theta).add(controls.target); controls.update(); };
  let drag = null, dragged = false;
  cube.querySelectorAll('.face').forEach((f) => { f.onclick = () => {
    if (dragged) return;
    const k = f.dataset.face;
    if (k === 'top') return setView(controls.getAzimuthalAngle(), 0.25);
    if (k === 'bottom') return setView(controls.getAzimuthalAngle(), Math.PI - 0.25);
    setView({ front: 0, back: Math.PI, left: -Math.PI / 2, right: Math.PI / 2 }[k], 1.4);
  }; });
  wrap.onpointerdown = (e) => { drag = { x: e.clientX, y: e.clientY, moved: false }; };
  wrap.onpointermove = (e) => {
    if (!drag) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (!drag.moved) { if (Math.abs(dx) + Math.abs(dy) < 4) return; drag.moved = dragged = true; wrap.setPointerCapture(e.pointerId); }
    setView(controls.getAzimuthalAngle() - dx * 0.008, Math.min(Math.max(controls.getPolarAngle() - dy * 0.008, 0.05), Math.PI - 0.05));
    drag.x = e.clientX; drag.y = e.clientY;
  };
  wrap.onpointerup = wrap.onpointercancel = () => { drag = null; setTimeout(() => { dragged = false; }, 0); };
  (function follow() {
    if (!wrap.isConnected) return;
    cube.style.transform = 'rotateX(' + (controls.getPolarAngle() * 180 / Math.PI - 90) + 'deg) rotateY(' + (-controls.getAzimuthalAngle() * 180 / Math.PI) + 'deg)';
    requestAnimationFrame(follow);
  })();
};
