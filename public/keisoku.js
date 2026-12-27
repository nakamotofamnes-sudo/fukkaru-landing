/* 相談のボタンが押された回数を数える（2026-12-27）
   LINE・電話・見積もりの予約の3つ。何が・どの場所で押されたかを、イベントの名前に入れて Google アナリティクスへ送る。
     soudan_line_waku   … 記事の終わりの相談の欄から LINE
     soudan_tel_obi     … 画面の下の帯から電話
     soudan_yoyaku_waku … 相談の欄から見積もりの予約
   場所：ue＝上の帯／hero＝トップの大きな見出し／waku＝相談の欄／obi＝下の帯／shita＝フッター／honbun＝文の中 ほか
   名前に入れるのは、アナリティクスの画面で項目を登録しなくても、そのまま数えられるから。
   ・送るのは「押された」ことだけ。お名前・電話番号・LINE の中身は送らない
   ・試しのページと手元のパソコンでは数えない（各ページの頭の1行が、本番の住所でないときに計測を止める）
   ・「計測しない」を選んだ端末でも数えない（同じ1行と cookie.js が止める） */
(function () {
  if (window.__keisoku) return;
  window.__keisoku = true;

  function nani(a) {
    var h = a.getAttribute('href') || '';
    if (/^tel:/i.test(h)) return 'tel';
    if (/^https:\/\/(lin\.ee|line\.me)\//i.test(h)) return 'line';
    if (/^(https:\/\/fukkaru\.creo-sumai\.jp)?\/yoyaku\/?([?#]|$)/i.test(h)) return 'yoyaku';
    return '';
  }

  function doko(a) {
    var e = a.closest('[data-basho]');
    if (e) return e.getAttribute('data-basho');
    if (a.closest('footer')) return 'shita';
    if (a.closest('header')) return 'ue';
    return 'honbun';
  }

  document.addEventListener('click', function (ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest('a[href]') : null;
    if (!a) return;
    var n = nani(a);
    if (!n || typeof window.gtag !== 'function') return;
    window.gtag('event', 'soudan_' + n + '_' + doko(a), {
      shigoto: document.body.getAttribute('data-shigoto') || '',
      transport_type: 'beacon'
    });
  }, true);
})();
