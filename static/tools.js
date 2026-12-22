/* Công cụ tính Site Note CC – chạy hoàn toàn trên máy người dùng, không gửi số liệu đi đâu. */
(function () {
  var nf = function (x, d) { return Number(x).toLocaleString('vi-VN', { maximumFractionDigits: d == null ? 2 : d, minimumFractionDigits: 0 }); };
  var num = function (el) { var v = parseFloat(String(el && el.value || '').replace(',', '.')); return isFinite(v) ? v : 0; };
  var q = function (root, n) { return root.querySelector('[name="' + n + '"]'); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };

  function rowsTool(root, cols, defaults, calcRow, summary) {
    var tb = root.querySelector('tbody');
    function addRow(vals) {
      var tr = document.createElement('tr');
      tr.innerHTML = cols.map(function (c, i) {
        if (c.opts) return '<td><select>' + c.opts.map(function (o) { return '<option' + (String(o) === String(vals[i]) ? ' selected' : '') + '>' + o + '</option>'; }).join('') + '</select></td>';
        return '<td><input ' + (c.text ? 'type="text"' : 'type="number" step="any" min="0" inputmode="decimal"') + ' value="' + esc(vals[i]) + '"></td>';
      }).join('') + '<td class="out"></td><td><button type="button" class="x" aria-label="Xóa dòng">×</button></td>';
      tb.appendChild(tr);
    }
    defaults.forEach(addRow);
    root.querySelector('.add').addEventListener('click', function () { addRow(defaults[defaults.length - 1]); run(); });
    tb.addEventListener('click', function (ev) { if (ev.target.classList.contains('x') && tb.rows.length > 1) { ev.target.closest('tr').remove(); run(); } });
    function run() {
      var data = [].map.call(tb.rows, function (tr) {
        var v = [].map.call(tr.querySelectorAll('input,select'), function (el) { return cols[[].indexOf.call(tr.querySelectorAll('input,select'), el)].text ? el.value : num(el); });
        var r = calcRow(v); tr.querySelector('.out').textContent = nf(r, 3); return { v: v, r: r };
      });
      root.querySelector('.result').innerHTML = summary(data);
    }
    root.addEventListener('input', run); root.addEventListener('change', run); run();
  }

  var tools = {
    thep: function (root) {
      rowsTool(root, [{ opts: [6, 8, 10, 12, 14, 16, 18, 20, 22, 25, 28, 32, 36, 40] }, {}, {}],
        [[10, 3.2, 40], [16, 11.7, 20]],
        function (v) { return v[0] * v[0] / 162 * v[1] * v[2]; },
        function (data) {
          var tot = 0, byD = {};
          data.forEach(function (x) { tot += x.r; var d = x.v[0]; byD[d] = byD[d] || { kg: 0, m: 0 }; byD[d].kg += x.r; byD[d].m += x.v[1] * x.v[2]; });
          var rows = Object.keys(byD).sort(function (a, b) { return a - b; }).map(function (d) {
            return '<tr><td>Ø' + d + '</td><td>' + nf(d * d / 162, 3) + ' kg/m</td><td>' + nf(byD[d].m, 1) + ' m</td><td>' + nf(byD[d].kg, 1) + ' kg</td><td>' + Math.ceil(byD[d].m / 11.7) + ' cây</td></tr>';
          }).join('');
          return '<p class="big">Tổng: <b>' + nf(tot, 1) + ' kg</b> (' + nf(tot / 1000, 3) + ' tấn)</p>' +
            '<table><thead><tr><th>Loại</th><th>1 m nặng</th><th>Tổng dài</th><th>Tổng kg</th><th>Cây 11,7 m</th></tr></thead><tbody>' + rows + '</tbody></table>';
        });
    },
    betong: function (root) {
      rowsTool(root, [{ text: 1 }, {}, {}, {}, {}],
        [['Sàn', 8.4, 7.2, 0.15, 1], ['Dầm 220×500', 7.2, 0.22, 0.35, 4], ['Cột 400×400', 0.4, 0.4, 3.3, 6]],
        function (v) { return v[1] * v[2] * v[3] * v[4]; },
        function (data) {
          var tot = data.reduce(function (s, x) { return s + x.r; }, 0);
          var hh = num(q(root, 'hh')), xe = num(q(root, 'xe')) || 1;
          var dat = Math.ceil(tot * (1 + hh / 100) * 2) / 2;
          return '<p class="big">Khối lượng hình học: <b>' + nf(tot, 2) + ' m³</b></p>' +
            '<p class="big">Khối lượng đặt (cộng ' + nf(hh, 1) + '% hao hụt): <b>' + nf(dat, 1) + ' m³</b></p>' +
            '<p class="big">Số chuyến xe ' + nf(xe, 1) + ' m³: <b>' + Math.ceil(dat / xe) + ' chuyến</b></p>';
        });
    },
    gach: function (root) {
      function run() {
        var dai = num(q(root, 'dai')), cao = num(q(root, 'cao')), cua = num(q(root, 'cua')), lop = num(q(root, 'lop')) || 1;
        var L = num(q(root, 'L')) / 1000, W = num(q(root, 'W')) / 1000, H = num(q(root, 'H')) / 1000, m = num(q(root, 'm')) / 1000;
        var hh = num(q(root, 'hh')), hhv = num(q(root, 'hhv'));
        var S = Math.max(0, dai * cao - cua);
        var day = lop * W + (lop - 1) * m;
        var perM2 = lop / ((L + m) * (H + m));
        var vien = S * perM2;
        var vua = Math.max(0, S * day - vien * L * W * H);
        root.querySelector('.result').innerHTML =
          '<p class="big">Diện tích xây: <b>' + nf(S, 2) + ' m²</b>, tường dày khoảng ' + nf(day * 1000, 0) + ' mm, thể tích ' + nf(S * day, 2) + ' m³</p>' +
          '<p class="big">Gạch: <b>' + nf(perM2, 1) + ' viên/m²</b> → cần <b>' + nf(Math.ceil(vien * (1 + hh / 100)), 0) + ' viên</b> (đã cộng ' + nf(hh, 1) + '% hao hụt)</p>' +
          '<p class="big">Vữa xây: <b>' + nf(vua * (1 + hhv / 100), 3) + ' m³</b> (đã cộng ' + nf(hhv, 1) + '% hao hụt)</p>';
      }
      root.addEventListener('input', run); root.addEventListener('change', run); run();
    },
    latson: function (root) {
      function run() {
        var dt = num(q(root, 'dt')), co = q(root, 'co').value.split('x'), hop = num(q(root, 'hop')) || 1, hh = num(q(root, 'hh'));
        var a = co[0] / 100 * co[1] / 100;
        var vien = Math.ceil(dt * (1 + hh / 100) / a);
        root.querySelector('.r1').innerHTML = '<p class="big">Cần <b>' + nf(vien, 0) + ' viên</b> = <b>' + nf(Math.ceil(vien / hop), 0) + ' hộp</b> (' + nf(Math.ceil(vien / hop) * hop * a, 2) + ' m² gạch)</p>';
        var ds = num(q(root, 'ds')), lop = num(q(root, 'lop')) || 1, phu = num(q(root, 'phu')) || 1, lot = num(q(root, 'lot'));
        var lit = ds * lop / phu, litLot = lot ? ds / lot : 0;
        var thung = function (l) { var t18 = Math.floor(l / 18), du = l - t18 * 18; var t5 = Math.ceil(du / 5); if (t5 >= 4) { t18++; t5 = 0; } return t18 + ' thùng 18 lít' + (t5 ? ' + ' + t5 + ' lon 5 lít' : ''); };
        root.querySelector('.r2').innerHTML = '<p class="big">Sơn phủ: <b>' + nf(lit, 1) + ' lít</b> (khoảng ' + thung(lit) + ')</p>' +
          (lot ? '<p class="big">Sơn lót: <b>' + nf(litLot, 1) + ' lít</b> (khoảng ' + thung(litLot) + ')</p>' : '');
      }
      root.addEventListener('input', run); root.addEventListener('change', run); run();
    },
    ngay: function (root) {
      var bd = q(root, 'bd');
      if (!bd.value) { var t = new Date(); bd.value = t.getFullYear() + '-' + String(t.getMonth() + 1).padStart(2, '0') + '-' + String(t.getDate()).padStart(2, '0'); }
      var thu = ['Chủ nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'];
      var fmt = function (d) { return thu[d.getDay()] + ' ' + String(d.getDate()).padStart(2, '0') + '/' + String(d.getMonth() + 1).padStart(2, '0') + '/' + d.getFullYear(); };
      function run() {
        var n = Math.min(3650, Math.floor(num(q(root, 'n'))));
        var off6 = q(root, 'w6').checked, off0 = q(root, 'w0').checked;
        var le = {};
        q(root, 'le').value.split(/\n|,|;/).forEach(function (s) { var m = s.trim().match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/); if (m) le[+m[3] + '-' + +m[2] + '-' + +m[1]] = 1; });
        var p = bd.value.split('-'); if (p.length < 3 || n < 1) { root.querySelector('.result').innerHTML = ''; return; }
        var d = new Date(+p[0], +p[1] - 1, +p[2]), start = new Date(d), dem = 0, nghi = 0, guard = 0, first = null;
        while (guard++ < 20000) {
          var w = d.getDay(), key = d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate();
          var off = (w === 6 && off6) || (w === 0 && off0) || le[key];
          if (off) nghi++; else { dem++; if (!first) first = new Date(d); }
          if (dem >= n) break;
          d.setDate(d.getDate() + 1);
        }
        var lich = Math.round((d - start) / 864e5) + 1;
        root.querySelector('.result').innerHTML =
          '<p class="big">Ngày làm việc đầu tiên: <b>' + fmt(first) + '</b></p>' +
          '<p class="big">Ngày hoàn thành: <b>' + fmt(d) + '</b></p>' +
          '<p>' + n + ' ngày làm việc kéo dài ' + lich + ' ngày lịch, trong đó ' + nghi + ' ngày nghỉ.</p>';
      }
      root.addEventListener('input', run); root.addEventListener('change', run); run();
    }
  };
  document.querySelectorAll('.calc[data-tool]').forEach(function (el) { tools[el.dataset.tool](el); });
})();
