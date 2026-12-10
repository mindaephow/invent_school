// 모든 비밀번호 칸(input[type=password])에 눈 버튼(보이기/숨기기)과 자판 버튼(화면 자판 펼치기)을 붙인다.
(function () {
  const svg = function (p) { return '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + p + '</svg>'; };
  const EYE = svg('<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>');
  const EYE_OFF = svg('<path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/>');
  const KB = svg('<rect x="2" y="6" width="20" height="12" rx="2"/><path d="M6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10"/>');

  const ROWS = [
    '1234567890'.split(''),
    'qwertyuiop'.split(''),
    'asdfghjkl'.split(''),
    'zxcvbnm'.split('')
  ];
  const SYMS = [
    '!@#$%^&*()'.split(''),
    '-_=+[]{};:'.split(''),
    "'\",.<>/?\\|".split(''),
    '`~'.split('')
  ];

  function btnStyle(extra) {
    return 'min-width:0;height:36px;margin:0;padding:0;border:1px solid #cbd5e1;border-radius:6px;background:#fff;color:#0f172a;font:600 15px/1 system-ui,sans-serif;cursor:pointer;box-shadow:none;' + (extra || '');
  }

  function buildKeyboard(input) {
    const panel = document.createElement('div');
    panel.style.cssText = 'display:none;margin-top:6px;padding:8px;border:1px solid #cbd5e1;border-radius:10px;background:#f1f5f9;user-select:none';
    let shift = false, sym = false;

    function put(ch) {
      const max = input.maxLength > 0 ? input.maxLength : Infinity;
      const s = input.selectionStart == null ? input.value.length : input.selectionStart;
      const e = input.selectionEnd == null ? s : input.selectionEnd;
      if (input.value.length - (e - s) >= max) return;
      input.value = input.value.slice(0, s) + ch + input.value.slice(e);
      input.setSelectionRange && input.setSelectionRange(s + 1, s + 1);
      input.dispatchEvent(new Event('input', { bubbles: true }));
    }
    function back() {
      const s = input.selectionStart == null ? input.value.length : input.selectionStart;
      const e = input.selectionEnd == null ? s : input.selectionEnd;
      if (s === e && s === 0) return;
      const from = s === e ? s - 1 : s;
      input.value = input.value.slice(0, from) + input.value.slice(e);
      input.setSelectionRange && input.setSelectionRange(from, from);
      input.dispatchEvent(new Event('input', { bubbles: true }));
    }

    function render() {
      panel.innerHTML = '';
      const numericOnly = input.getAttribute('inputmode') === 'numeric';
      const rows = numericOnly ? [['1', '2', '3'], ['4', '5', '6'], ['7', '8', '9']] : (sym ? SYMS : ROWS);
      rows.forEach(function (r) {
        const row = document.createElement('div');
        row.style.cssText = 'display:flex;gap:4px;justify-content:center;margin-bottom:4px';
        r.forEach(function (k) {
          const label = (!numericOnly && !sym && shift && /[a-z]/.test(k)) ? k.toUpperCase() : k;
          row.appendChild(key(label, function () { put(label); if (shift && !sym) { shift = false; render(); } }, 'flex:1;max-width:44px;'));
        });
        panel.appendChild(row);
      });
      const last = document.createElement('div');
      last.style.cssText = 'display:flex;gap:4px;justify-content:center';
      if (!numericOnly) {
        const sh = key('⇧ 대문자', function () { shift = !shift; render(); }, 'flex:1.4;' + (shift ? 'background:#3b5bdb;color:#fff;border-color:#3b5bdb;' : ''));
        sh.style.display = sym ? 'none' : '';
        last.appendChild(sh);
        last.appendChild(key(sym ? 'abc' : '#+=', function () { sym = !sym; shift = false; render(); }, 'flex:1;'));
      } else {
        last.appendChild(key('0', function () { put('0'); }, 'flex:1;max-width:44px;'));
      }
      last.appendChild(key('⌫', back, 'flex:1;'));
      panel.appendChild(last);
    }
    function key(label, fn, extra) {
      const b = document.createElement('button');
      b.type = 'button';
      b.tabIndex = -1;
      b.textContent = label;
      b.style.cssText = btnStyle(extra);
      b.addEventListener('mousedown', function (ev) { ev.preventDefault(); });
      b.addEventListener('click', function () { fn(); input.focus(); });
      return b;
    }
    render();
    return panel;
  }

  function iconBtn(html, label, right) {
    const b = document.createElement('button');
    b.type = 'button';
    b.tabIndex = -1;
    b.setAttribute('aria-label', label);
    b.innerHTML = html;
    b.style.cssText = 'position:absolute;right:' + right + 'px;top:0;height:100%;max-height:44px;width:36px;padding:0;margin:0;border:0;background:transparent;color:#64748b;cursor:pointer;display:flex;align-items:center;justify-content:center;box-shadow:none;min-height:0';
    return b;
  }

  function attach(input) {
    if (input.dataset.pwEye) return;
    input.dataset.pwEye = '1';
    const wrap = document.createElement('span');
    wrap.style.cssText = 'display:block;width:100%';
    input.parentNode.insertBefore(wrap, input);
    const box = document.createElement('span');
    box.style.cssText = 'position:relative;display:block;flex:1;min-width:0';
    const row = document.createElement('span');
    row.style.cssText = 'display:flex;gap:6px;align-items:stretch;width:100%';
    wrap.appendChild(row);
    row.appendChild(box);
    box.appendChild(input);
    input.style.paddingRight = '44px';

    const eye = iconBtn(EYE, '비밀번호 보기', 6);
    eye.addEventListener('click', function () {
      const show = input.type === 'password';
      input.type = show ? 'text' : 'password';
      eye.innerHTML = show ? EYE_OFF : EYE;
      eye.setAttribute('aria-label', show ? '비밀번호 숨기기' : '비밀번호 보기');
    });
    const kb = document.createElement('button');
    kb.type = 'button';
    kb.tabIndex = -1;
    kb.setAttribute('aria-label', '화면 자판 열기');
    kb.innerHTML = KB;
    kb.style.cssText = 'flex:none;width:48px;padding:0;margin:0;border:1px solid #cbd5e1;border-radius:8px;background:#fff;color:#64748b;cursor:pointer;display:flex;align-items:center;justify-content:center;box-shadow:none;min-height:0';
    const panel = buildKeyboard(input);
    kb.addEventListener('click', function () {
      const open = panel.style.display === 'none';
      panel.style.display = open ? 'block' : 'none';
      kb.style.color = open ? '#3b5bdb' : '#64748b';
      kb.style.borderColor = open ? '#3b5bdb' : '#cbd5e1';
    });
    row.appendChild(kb);
    box.appendChild(eye);
    wrap.appendChild(panel);
  }

  function scan() { document.querySelectorAll('input[type=password]').forEach(attach); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', scan); else scan();
  new MutationObserver(scan).observe(document.documentElement, { childList: true, subtree: true });
})();
