// Ô clip: đoạn lặp không tiếng chỉ chạy khi đang nằm trong màn hình; bấm vào thì mở trọn clip YouTube ngay trên trang.
(function () {
  var o = [].slice.call(document.querySelectorAll('.o-clip'));
  var tiet = matchMedia('(prefers-reduced-motion:reduce)').matches || (navigator.connection && navigator.connection.saveData);
  if (!tiet && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (x) {
        if (!x.isIntersecting) { x.target.pause(); return; }
        var p = x.target.play(); if (p) p.catch(function () {});
      });
    }, { threshold: 0.4 });
    o.forEach(function (a) { io.observe(a.querySelector('video')); });
  }
  if (!window.HTMLDialogElement) return;  // máy cũ: link mở thẳng YouTube
  var d = document.createElement('dialog');
  d.className = 'xem-clip';
  d.innerHTML = '<button type="button" aria-label="Đóng">×</button><div style="height:100%"></div>';
  document.body.appendChild(d);
  var cho = d.lastChild;
  d.addEventListener('close', function () { cho.textContent = ''; });
  d.addEventListener('click', function (ev) { if (ev.target === d || ev.target.tagName === 'BUTTON') d.close(); });
  o.forEach(function (a) {
    a.addEventListener('click', function (ev) {
      if (ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
      ev.preventDefault();
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + a.dataset.yt + '?autoplay=1&playsinline=1&rel=0';
      f.allow = 'autoplay; encrypted-media; fullscreen; picture-in-picture';
      f.allowFullscreen = true;
      f.title = a.querySelector('b').textContent;
      cho.appendChild(f);
      d.showModal();
    });
  });
})();
