// Đếm lượt xem trang: gửi đường dẫn và nguồn khách về bảng tính của Site Note CC.
// Không lưu tên, email, IP, không dùng cookie. Mở trang với ?kiem=1 để máy này không bị đếm (?kiem=0 để đếm lại).
(function () {
  try {
    var SHOP = 'https://script.google.com/macros/s/AKfycbyliWlcDRLfeXxYPNK1Sm4p81Dbu2sky34iD8-AdiM23XrvZHSrToqMuSLrhrxR1O3jvA/exec';
    var q = new URLSearchParams(location.search), u = navigator.userAgent, L, S;
    try { L = localStorage; S = sessionStorage; } catch (e) {}
    if (L && q.get('kiem') === '1') L.setItem('kiem', '1');
    if (L && q.get('kiem') === '0') L.removeItem('kiem');
    var kiem = q.get('kiem') === '1' || (L && L.getItem('kiem') === '1');

    var LOAI = [[/facebook|fb\.|^fb|messenger/i, 'Facebook'], [/tiktok|^tt$/i, 'TikTok'], [/youtu|^yt$/i, 'YouTube'],
      [/zalo/i, 'Zalo'], [/instagram/i, 'Instagram'], [/google\./i, 'Google'], [/bing\.|coccoc|yahoo|duckduckgo/i, 'Tìm kiếm khác']];
    function doan(s) { for (var i = 0; i < LOAI.length; i++) if (LOAI[i][0].test(s)) return LOAI[i][1]; return ''; }
    var ref = '';
    try { ref = document.referrer ? new URL(document.referrer).hostname : ''; } catch (e) {}
    if (ref === location.hostname) ref = '';
    var src = q.get('src') || q.get('utm_source') || (q.get('fbclid') ? 'facebook' : '') || (q.get('ttclid') ? 'tiktok' : '');
    var ung = /FBAN|FBAV|FB_IAB/.test(u) ? 'Facebook' : /musical_ly|Bytedance|TikTok|trill/i.test(u) ? 'TikTok' : /Zalo/i.test(u) ? 'Zalo' : /Instagram/.test(u) ? 'Instagram' : '';
    var cu = S && S.getItem('ng'), moi = !cu;
    var ng = cu || (src && (doan(src) || src)) || doan(ref) || ung || (ref ? 'Trang khác' : 'Gõ thẳng');
    if (S) S.setItem('ng', ng);

    if (kiem || navigator.webdriver || /bot|crawl|spider|headless|lighthouse/i.test(u) || location.hostname !== 'sitenotecc.com') return;
    var url = SHOP + '?dem=1&t=' + encodeURIComponent(location.pathname) + '&n=' + encodeURIComponent(ng) +
      '&ct=' + encodeURIComponent(src || ref) + '&m=' + (moi ? 1 : 0) + '&d=' + (/Mobi|Android/i.test(u) ? 1 : 0);
    // Máy quét link (Facebook, công cụ xem trước) mở trang rồi đi ngay và không chạm gì.
    // Chỉ đếm khi có người chạm, cuộn, gõ, hoặc trang được nhìn đủ 6 giây.
    var xong = false, EV = ['pointerdown', 'touchstart', 'scroll', 'keydown'], hen;
    function gui() {
      if (xong) return; xong = true; clearTimeout(hen);
      EV.forEach(function (k) { removeEventListener(k, gui, true); });
      fetch(url, { mode: 'no-cors', credentials: 'omit', keepalive: true }).catch(function () {});
    }
    function cho() { clearTimeout(hen); if (document.visibilityState === 'visible') hen = setTimeout(gui, 6000); }
    EV.forEach(function (k) { addEventListener(k, gui, { capture: true, passive: true }); });
    document.addEventListener('visibilitychange', cho); cho();
  } catch (e) {}
})();
