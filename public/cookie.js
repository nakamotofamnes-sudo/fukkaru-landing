/* フッ軽のクッキーのお知らせ（2026-11-30。CookieYes の代わりに自前で）
   ・初めて来た方に、下に細い帯を1回だけ出す
   ・「OK」→ そのまま。「計測しない」→ Google アナリティクスを止める（以後もずっと）
   ・選んだ結果はこの端末の localStorage にだけ残す */
(function () {
  var KEY = 'fukkaru_cookie', GA = 'ga-disable-G-Z092NPG2MW';
  var v = null;
  try { v = localStorage.getItem(KEY); } catch (e) {}
  if (v === 'no') { window[GA] = true; return; }
  if (v === 'ok') return;

  var css =
    '.fk-ck{position:fixed;left:50%;bottom:16px;z-index:9999;width:calc(100% - 24px);max-width:520px;' +
    'transform:translate(-50%,12px);opacity:0;display:flex;align-items:center;gap:12px;' +
    'padding:10px 10px 10px 16px;background:#1d211b;color:#f3f1ea;border-radius:8px;' +
    'font:13px/1.6 system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;' +
    'transition:transform .32s cubic-bezier(.23,1,.32,1),opacity .32s cubic-bezier(.23,1,.32,1)}' +
    '.fk-ck.on{transform:translate(-50%,0);opacity:1}' +
    '.fk-ck.off{transform:translate(-50%,8px);opacity:0;transition-duration:.16s}' +
    '.fk-ck p{margin:0;flex:1;min-width:0}' +
    '.fk-ck a{color:#f5b942;text-underline-offset:3px;white-space:nowrap}' +
    '.fk-ck .b{display:flex;gap:6px;flex-shrink:0}' +
    '.fk-ck button{min-height:40px;padding:0 14px;border-radius:8px;font:inherit;font-weight:600;cursor:pointer;' +
    'transition:background-color .15s ease,transform .1s ease}' +
    '.fk-ck button:active{transform:scale(.97)}' +
    '.fk-ck .n{background:transparent;color:#c9c6bd;border:0}' +
    '.fk-ck .y{background:#f5b942;color:#1d211b;border:0;padding:0 18px}' +
    '@media (hover:hover) and (pointer:fine){.fk-ck .n:hover{color:#fff}.fk-ck .y:hover{background:#ffc95c}}' +
    '.fk-ck button:focus-visible{outline:2px solid #f5b942;outline-offset:2px}' +
    '@media (max-width:420px){.fk-ck{flex-wrap:wrap;gap:6px}.fk-ck .b{width:100%;justify-content:flex-end}}' +
    '@media (prefers-reduced-motion:reduce){.fk-ck,.fk-ck.on,.fk-ck.off{transform:translate(-50%,0);transition:opacity .2s ease}}';

  function dasu() {
    var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    var d = document.createElement('div');
    d.className = 'fk-ck';
    d.setAttribute('role', 'region');
    d.setAttribute('aria-label', 'クッキーのお知らせ');
    d.innerHTML = '<p>読まれ方を知るために、クッキーを使っています。<a href="/privacy/">くわしく</a></p>' +
      '<div class="b"><button type="button" class="n" data-k="no">計測しない</button>' +
      '<button type="button" class="y" data-k="ok">OK</button></div>';
    d.addEventListener('click', function (ev) {
      var k = ev.target && ev.target.getAttribute && ev.target.getAttribute('data-k');
      if (!k) return;
      try { localStorage.setItem(KEY, k); } catch (e) {}
      if (k === 'no') window[GA] = true;
      d.classList.remove('on'); d.classList.add('off');
      setTimeout(function () { d.remove(); }, 200);
    });
    document.body.appendChild(d);
    setTimeout(function () { d.classList.add('on'); }, 900);
  }
  if (document.body) dasu(); else document.addEventListener('DOMContentLoaded', dasu);
})();
