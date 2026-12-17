// 모든 화면 공용 ✨AI 비서 떠 있는 버튼 — 누르면 index.html?aiOnly=1 을 iframe 으로 처음 한 번만 띄운다(선생님 로그인 때만).
(function () {
  var p = location.pathname;
  if (!sessionStorage.getItem('ivs-teacher-auth') || sessionStorage.getItem('ivs-student-auth')) return;
  if (p === '/' || /\/index\.html$/.test(p) || window.top !== window) return;
  var Z = 'z-index:2147483000;';
  function mount() {
    var btn = document.createElement('button');
    btn.type = 'button'; btn.textContent = '✨AI 비서'; btn.setAttribute('aria-expanded', 'false');
    btn.style.cssText = 'position:fixed;right:16px;bottom:16px;' + Z + 'border:0;border-radius:999px;padding:12px 18px;font-size:15px;font-weight:700;color:#fff;background:linear-gradient(90deg,#7C3AED,#2563EB);box-shadow:0 6px 18px rgba(37,99,235,.35);cursor:pointer;font-family:inherit;';
    var box = document.createElement('div');
    box.style.cssText = 'position:fixed;right:16px;bottom:72px;' + Z + 'width:min(460px,calc(100vw - 32px));height:min(560px,calc(100vh - 100px));background:#fff;border:1px solid #E2E8F0;border-radius:14px;box-shadow:0 12px 32px rgba(32,42,60,.22);overflow:hidden;display:none;';
    function set(open) {
      if (open && !box.firstChild) {
        var f = document.createElement('iframe');
        f.src = '/index.html?aiOnly=1'; f.title = 'AI 비서'; f.style.cssText = 'border:0;width:100%;height:100%';
        box.appendChild(f);
      }
      box.style.display = open ? 'block' : 'none';
      btn.setAttribute('aria-expanded', String(open));
    }
    btn.addEventListener('click', function () { set(box.style.display === 'none'); });
    window.addEventListener('message', function (e) { if (e.origin === location.origin && e.data && e.data.ivsAi === 'close') set(false); });
    document.body.append(box, btn);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
})();
