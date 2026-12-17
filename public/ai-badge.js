// AI 비서로 되는 기능 버튼에 붙는 공용 ✨AI 배지 — 버튼에 data-ai 속성만 붙이면 된다. data-ai 값 = 말풍선 문구(비우면 기본 문구).
(function () {
  var TIP = 'AI 비서에게 말로 시킬 수 있어요';
  var st = document.createElement('style');
  st.textContent =
    '[data-ai]{position:relative}' +
    '.ai-badge,.ai-badge-inline{border-radius:999px;color:#fff;font-weight:700;font-size:11px;line-height:1.2;' +
    'background:linear-gradient(90deg,#7C3AED,#2563EB);padding:2px 6px;box-shadow:0 1px 3px rgba(0,0,0,.18);white-space:nowrap}' +
    '.ai-badge{position:absolute;top:-6px;right:-6px;cursor:help;pointer-events:auto}' +
    '.ai-badge-inline{position:static;display:inline-block;vertical-align:middle}' +
    'th[data-ai]>.ai-badge{position:static;display:inline-block;vertical-align:middle;margin-left:4px}' +   // 표 제목 칸에서는 모서리에 얹으면 표 경계에 잘려서 글자 옆에 둔다

    '.ai-tip{position:fixed;display:none;z-index:99999;background:#1F2937;color:#fff;font-size:12px;padding:6px 10px;border-radius:8px;white-space:nowrap}';
  document.head.appendChild(st);

  var tip = document.createElement('div');
  tip.className = 'ai-tip';
  tip.textContent = TIP;
  document.body ? document.body.appendChild(tip) : document.addEventListener('DOMContentLoaded', function () { document.body.appendChild(tip); });

  function show(b) {
    var r = b.getBoundingClientRect();
    tip.textContent = b.getAttribute('aria-label');
    tip.style.display = 'block';
    var w = tip.offsetWidth;
    tip.style.left = Math.max(4, Math.min(r.left + r.width / 2 - w / 2, window.innerWidth - w - 4)) + 'px';
    tip.style.top = (r.bottom + 6) + 'px';
  }
  function hide() { tip.style.display = 'none'; }

  // 버튼 글자를 textContent 로 바꾸면 안의 배지가 지워지므로, DOM 변경 시 배지를 다시 붙인다.
  var mo = new MutationObserver(function (recs) {
    recs.forEach(function (r) { if (!r.target.querySelector(':scope > .ai-badge')) apply(r.target.parentNode); });
  });

  function apply(root) {
    (root || document).querySelectorAll('[data-ai]').forEach(function (el) {
      if (el.querySelector(':scope > .ai-badge')) return;
      var b = document.createElement('span');
      b.className = 'ai-badge';
      b.tabIndex = 0;
      b.setAttribute('role', 'button');
      b.setAttribute('aria-label', el.getAttribute('data-ai') || TIP);
      b.textContent = '✨AI';
      b.addEventListener('mouseenter', function () { show(b); });
      b.addEventListener('focus', function () { show(b); });
      b.addEventListener('mouseleave', hide);
      b.addEventListener('blur', hide);
      b.addEventListener('click', function (e) {
        e.stopPropagation(); e.preventDefault();
        if (tip.style.display === 'block') hide(); else show(b);
      });
      el.appendChild(b);
      if (!el.__aiObs) { el.__aiObs = 1; mo.observe(el, { childList: true }); }
    });
  }

  document.addEventListener('click', hide);
  window.addEventListener('scroll', hide, true);
  window.AiBadge = { apply: apply };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { apply(); });
  else apply();
})();
