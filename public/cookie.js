/* フッ軽のクッキーのお知らせ（2026-11-30。CookieYes の代わりに自前で）
   ・初めて来た方に、下に小さな帯を1回だけ出す
   ・「OK」→ そのまま。「計測しない」→ Google アナリティクスを止める（以後もずっと）
   ・選んだ結果はこの端末の localStorage にだけ残す */
(function () {
  var KEY = 'fukkaru_cookie';
  var v = null;
  try { v = localStorage.getItem(KEY); } catch (e) {}
  function tomeru() {
    window['ga-disable-G-Z092NPG2MW'] = true;
  }
  if (v === 'no') { tomeru(); return; }
  if (v === 'ok') return;
  function dasu() {
    var d = document.createElement('div');
    d.setAttribute('role', 'region');
    d.setAttribute('aria-label', 'クッキーのお知らせ');
    d.style.cssText = 'position:fixed;left:12px;right:12px;bottom:12px;z-index:9999;max-width:560px;margin:0 auto;' +
      'background:#fff;color:#222;border:1px solid #d6d3cc;border-radius:8px;padding:14px 16px;' +
      'font:14px/1.7 system-ui,-apple-system,"Hiragino Sans",sans-serif';
    d.innerHTML = '<p style="margin:0 0 10px">このサイトは、読まれ方を知って内容を良くするために、クッキー（Google アナリティクス）を使います。' +
      'お名前やご住所は集めません。<a href="/privacy/" style="color:#8a5a00">くわしく</a></p>' +
      '<div style="display:flex;gap:8px;justify-content:flex-end">' +
      '<button type="button" data-k="no" style="min-height:44px;padding:0 16px;border:1px solid #bbb;border-radius:8px;background:#fff;color:#222;font:inherit">計測しない</button>' +
      '<button type="button" data-k="ok" style="min-height:44px;padding:0 20px;border:0;border-radius:8px;background:#d08a00;color:#fff;font:inherit;font-weight:700">OK</button></div>';
    d.addEventListener('click', function (ev) {
      var k = ev.target && ev.target.getAttribute && ev.target.getAttribute('data-k');
      if (!k) return;
      try { localStorage.setItem(KEY, k); } catch (e) {}
      if (k === 'no') tomeru();
      d.remove();
    });
    document.body.appendChild(d);
  }
  if (document.body) dasu(); else document.addEventListener('DOMContentLoaded', dasu);
})();
