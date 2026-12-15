/* =============================================================================
 * spec-export.js — Xuất tài liệu đặc tả ra Markdown (.md) và Excel (.xlsx)
 * -----------------------------------------------------------------------------
 * Module dùng chung cho MỌI app trong repo. Cách nhúng — đúng một dòng,
 * đặt NGAY TRƯỚC </body> của apps/<app>/index.html:
 *
 *     <script src="../../assets/spec-export.js"></script>
 *
 * Vì sao phải đặt trước </body> và KHÔNG dùng defer/async:
 *   Script chạy đồng bộ sau khi DOM đã parse xong nhưng TRƯỚC DOMContentLoaded,
 *   nên kịp chụp lại mã nguồn Mermaid trước khi thư viện thay textContent bằng SVG.
 *
 * Không cần sửa gì thêm trong app. Module tự dò cấu trúc chuẩn của repo:
 *   .mode-switch-container · .mode-view-container[id^="view-"] · .spec-section
 *   .summary-dashboard · .section-header · .sub-head · .callout · .code-box
 *   .gherkin-block · .mermaid · .wf-flow / .wireframe-container · table
 *
 * ExcelJS chỉ được tải khi người dùng bấm xuất Excel (lazy-load); không tải
 * được thì tự lùi về CSV để không mất việc.
 *
 * Bố cục Excel: MỖI SHEET LÀ MỘT BẢNG DỮ LIỆU PHẲNG, có AutoFilter và freeze
 * panes. Bảng cùng chữ ký cột trên khắp tài liệu được gom làm một, thêm cột
 * "Mục" để biết dòng đến từ đâu. Ghi chú và code block tách sang sheet riêng.
 * ========================================================================== */
(function () {
  'use strict';

  /* ---------------------------------------------------------------- *
   * 1. Chụp mã nguồn Mermaid TRƯỚC khi thư viện render đè lên
   * ---------------------------------------------------------------- */
  var mermaidSource = {};
  (function snapshotMermaid() {
    var nodes = document.querySelectorAll('.mermaid');
    for (var i = 0; i < nodes.length; i++) {
      var id = 'mm' + i;
      nodes[i].setAttribute('data-mmid', id);
      mermaidSource[id] = (nodes[i].textContent || '').trim();
    }
  })();

  /* ---------------------------------------------------------------- *
   * 2. Tiện ích chung
   * ---------------------------------------------------------------- */
  function clean(s) { return (s || '').replace(/\s+/g, ' ').trim(); }

  function activeMode() {
    var v = document.querySelector('.mode-view-container.active');
    if (v && v.id) return v.id.replace(/^view-/, '');
    return (document.body.getAttribute('data-active-mode') || 'all');
  }

  function viewLabel(mode) {
    var btn = document.querySelector('.mode-btn[data-mode="' + mode + '"]');
    if (btn) return clean(btn.textContent);
    return mode.toUpperCase();
  }

  function allModes() {
    var out = [];
    document.querySelectorAll('.mode-view-container[id^="view-"]').forEach(function (v) {
      out.push(v.id.replace(/^view-/, ''));
    });
    return out.length ? out : [activeMode()];
  }

  function appSlug() {
    var t = (document.title || 'spec').split('—')[0].split('|')[0].trim();
    return t.replace(/[^\wÀ-ỹ]+/g, '-').replace(/^-+|-+$/g, '') || 'spec';
  }

  function stamp() {
    var d = new Date(), p = function (n) { return String(n).padStart(2, '0'); };
    return d.getFullYear() + p(d.getMonth() + 1) + p(d.getDate()) + '-' + p(d.getHours()) + p(d.getMinutes());
  }

  function download(blob, filename) {
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url; a.download = filename;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
  }

  var toastTimer = null;
  function toast(msg, warn) {
    var t = document.getElementById('specExportToast');
    if (!t) {
      t = document.createElement('div');
      t.id = 'specExportToast';
      t.className = 'spec-export-toast';
      document.body.appendChild(t);
    }
    t.textContent = msg;
    t.classList.toggle('warn', !!warn);
    t.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.classList.remove('show'); }, 3600);
  }

  /* ---------------------------------------------------------------- *
   * 3. Đọc bảng — bung rowspan / colspan thành lưới 2 chiều
   * ---------------------------------------------------------------- */
  function cellMd(el) {
    var out = '';
    el.childNodes.forEach(function (n) {
      if (n.nodeType === 3) { out += n.nodeValue; return; }
      if (n.nodeType !== 1) return;
      var tag = n.tagName.toLowerCase();
      if (tag === 'br') { out += ' '; return; }
      if (tag === 'code') { out += '`' + clean(n.textContent) + '`'; return; }
      if (tag === 'b' || tag === 'strong') { out += '**' + clean(cellMd(n)) + '**'; return; }
      if (tag === 'i' || tag === 'em') { out += '*' + clean(cellMd(n)) + '*'; return; }
      if (tag === 's' || tag === 'del') { out += '~~' + clean(cellMd(n)) + '~~'; return; }
      if (n.classList && n.classList.contains('badge-pill')) { out += '`' + clean(n.textContent) + '`'; return; }
      out += cellMd(n);
    });
    return out.replace(/\|/g, '\\|');
  }

  // textContent nối liền chữ ở hai bên <br> → phải tự chèn dấu cách,
  // nếu không sẽ ra "FEAT-01First Open Flow" trong Excel.
  function cellPlain(el) {
    var out = '';
    el.childNodes.forEach(function (n) {
      if (n.nodeType === 3) { out += n.nodeValue; return; }
      if (n.nodeType !== 1) return;
      if (n.tagName.toLowerCase() === 'br') { out += ' · '; return; }
      out += cellPlain(n);
    });
    return clean(out).replace(/\s*·\s*$/, '');
  }

  function tableToMatrix(table, reader) {
    var grid = [];
    Array.prototype.forEach.call(table.rows, function (tr, r) {
      if (!grid[r]) grid[r] = [];
      var c = 0;
      Array.prototype.forEach.call(tr.cells, function (cell) {
        while (grid[r][c] !== undefined) c++;
        var txt = reader(cell), rs = cell.rowSpan || 1, cs = cell.colSpan || 1;
        for (var i = 0; i < rs; i++) {
          for (var j = 0; j < cs; j++) {
            if (!grid[r + i]) grid[r + i] = [];
            grid[r + i][c + j] = { v: txt, rep: !(i === 0 && j === 0) };
          }
        }
        c += cs;
      });
    });
    var w = 0;
    grid.forEach(function (r) { if (r.length > w) w = r.length; });
    grid.forEach(function (r) { for (var i = 0; i < w; i++) if (r[i] === undefined) r[i] = { v: '' }; });
    return grid;
  }

  function tableToMd(table) {
    var g = tableToMatrix(table, cellMd);
    if (!g.length) return '';
    var headRows = table.tHead ? table.tHead.rows.length : 1;
    var line = function (a) { return '| ' + a.join(' | ') + ' |'; };
    var out = [line(g[0].map(function (x) { return x.v || ' '; })),
               line(g[0].map(function () { return ':---'; }))];
    for (var r = headRows; r < g.length; r++) {
      out.push(line(g[r].map(function (x) { return x.rep ? '^' : (x.v || ' '); })));
    }
    return out.join('\n');
  }

  /* ---------------------------------------------------------------- *
   * 4. DOM → Markdown
   * ---------------------------------------------------------------- */
  function nodeToMd(el, out) {
    if (el.nodeType !== 1) return;
    var cl = el.classList;

    if (cl.contains('mode-banner')) {
      var bt = el.querySelector('.banner-title'), bd = el.querySelector('.banner-desc');
      if (bt) out.push('# ' + clean(bt.textContent));
      if (bd) out.push(clean(bd.textContent));
      return;
    }
    if (cl.contains('section-header')) {
      var h = el.querySelector('h2, h3');
      if (h) out.push('## ' + clean(h.textContent));
      var bg = el.querySelector('.badge-pill');
      if (bg) out.push('`' + clean(bg.textContent) + '`');
      return;
    }
    if (cl.contains('sub-head')) { out.push('### ' + clean(el.textContent)); return; }
    if (cl.contains('callout')) {
      var kind = cl.contains('danger') ? 'WARNING' : cl.contains('ok') ? 'TIP'
               : cl.contains('info') ? 'IMPORTANT' : 'NOTE';
      out.push('> [!' + kind + ']\n> ' + clean(el.textContent));
      return;
    }
    if (cl.contains('code-box')) {
      out.push('```\n' + el.textContent.replace(/\s+$/, '') + '\n```');
      return;
    }
    if (cl.contains('gherkin-block')) {
      out.push('```gherkin\n' + el.textContent.trim() + '\n```');
      return;
    }
    if (cl.contains('mermaid')) {
      var src = mermaidSource[el.getAttribute('data-mmid')];
      if (src) out.push('```mermaid\n' + src + '\n```');
      return;
    }
    if (el.tagName === 'TABLE') { out.push(tableToMd(el)); return; }

    if (cl.contains('summary-metrics-grid')) {
      var rows = [];
      el.querySelectorAll('.metric-box').forEach(function (b) {
        var lb = b.querySelector('.metric-label'), vl = b.querySelector('.metric-value');
        rows.push('| ' + clean(lb ? lb.textContent : '') + ' | **' + clean(vl ? vl.textContent : '') + '** |');
      });
      if (rows.length) out.push('| Chỉ số | Giá trị |\n| :--- | :--- |\n' + rows.join('\n'));
      return;
    }

    if (cl.contains('spec-card')) {
      // Card có thể chứa bảng, code, gherkin, mermaid — phải đệ quy đầy đủ,
      // không được chỉ lấy .code-box rồi thoát (sẽ nuốt mất phần còn lại).
      var ct = el.querySelector('.card-title');
      if (ct) out.push('**' + clean(ct.textContent) + '**');
      Array.prototype.forEach.call(el.children, function (c) {
        if (c.classList && (c.classList.contains('card-title') || c.classList.contains('card-header'))) {
          if (c.classList.contains('card-header') && !ct) {
            var t = clean(c.textContent);
            if (t) out.push('**' + t + '**');
          }
          return;
        }
        nodeToMd(c, out);
      });
      return;
    }

    if (cl.contains('wf-flow') || cl.contains('wireframe-container')) {
      var frames = el.querySelectorAll('.phone-mockup').length;
      var steps = el.querySelectorAll('.wf-step');
      out.push('> **Wireframe** — ' + frames + ' khung thiết kế' + (steps.length ? ':' : '.'));
      steps.forEach(function (st, i) {
        var lb = st.querySelector('.wf-step-label'), cap = st.querySelector('.wf-step-caption');
        out.push('> ' + (i + 1) + '. **' + clean(lb ? lb.textContent : '—') + '**'
                 + (cap ? ' — ' + clean(cap.textContent) : ''));
      });
      return;
    }

    if (el.tagName === 'P') { var t = clean(el.textContent); if (t) out.push(t); return; }
    if (/^H[1-6]$/.test(el.tagName)) { out.push('### ' + clean(el.textContent)); return; }

    Array.prototype.forEach.call(el.children, function (c) { nodeToMd(c, out); });
  }

  function viewToMd(view) {
    var out = [];
    Array.prototype.forEach.call(view.children, function (c) { nodeToMd(c, out); });
    return out.filter(Boolean).join('\n\n');
  }

  function buildMarkdown(scope) {
    var modes = scope === 'full' ? allModes() : [activeMode()];
    var head = '# ' + (document.title || 'Specification') + '\n\n'
             + '> Xuất từ Spec Hub lúc ' + new Date().toLocaleString('vi-VN')
             + ' · Phạm vi: ' + (scope === 'full' ? 'toàn bộ ' + modes.length + ' view'
                                                  : viewLabel(modes[0])) + '\n';
    var body = modes.map(function (m) {
      var v = document.getElementById('view-' + m);
      if (!v) return '';
      return '\n---\n\n# ▸ ' + viewLabel(m) + '\n\n' + viewToMd(v);
    }).join('\n');
    return head + body + '\n';
  }

  /* ---------------------------------------------------------------- *
   * 5. DOM → Excel
   *
   * NGUYÊN TẮC: mỗi sheet là MỘT bảng dữ liệu phẳng, không phải bản dán
   * lại nhiều bảng HTML. Bảng cùng "chữ ký cột" trên khắp tài liệu được
   * GOM làm một, thêm cột "Mục" để biết dòng đến từ đâu → lọc / sort /
   * pivot được ngay. Ô gộp rowspan được LẶP giá trị thay vì merge, vì
   * merge làm hỏng AutoFilter và PivotTable.
   *
   * Ghi chú, callout và code block tách sang sheet riêng để không cắt
   * ngang bảng dữ liệu.
   * ---------------------------------------------------------------- */
  var EXCELJS_CDN = 'https://cdnjs.cloudflare.com/ajax/libs/exceljs/4.4.0/exceljs.min.js';

  var C = {
    header: 'FF0B5394',   // xanh đậm — header cột
    title:  'FFD9EAD3',   // xanh lá  — dòng tiêu đề sheet
    src:    'FFEFEFEF',   // xám      — cột No. và cột Mục
    zebra:  'FFF7FAFD',   // sọc nhẹ  — dòng chẵn
    border: 'FFD0D7E2',
    note:   'FFFFF2CC'
  };

  function sectionTitle(sec) {
    var h = sec.querySelector('.section-header h2, .section-header h3');
    return clean(h ? h.textContent : (sec.id || 'Sheet'));
  }

  /** Bỏ emoji đầu chuỗi và phần đếm ở đuôi ("… 15 event", "… 6 dialog"). */
  function labelOf(s) {
    return clean(String(s || '')
      .replace(/^[^\wÀ-ỹ(]+/, '')
      .replace(/\s+\d+\s*(event|dialog|bảng|khoá|khoa|màn|man|TC|test case)[^)]*$/i, '')
      .replace(/\s*\(\d+[^)]*\)\s*$/, ''));
  }

  /** Không có caption thì đặt tên nhóm theo nội dung cột. */
  function nameFromHeader(header) {
    var h = header.join(' | ').toLowerCase();
    // 'dialog' phải xét TRƯỚC 'nút': bảng Dialogs có cột "Nút" nên nếu để
    // luật nút chạy trước, sheet Dialogs sẽ bị đặt tên là Buttons & Actions.
    if (/dialog|hộp thoại/.test(h)) return 'Dialogs';
    if (/phân hệ|phan he|sub-feature/.test(h)) return 'Sub-features';
    if (/thao tác trên khung|analytics event|cụm nút/.test(h)) return 'Buttons & Actions';
    if (/endpoint/.test(h)) return 'Backend API';
    if (/khoá|khoa|key/.test(h)) return 'Remote config';
    if (/thư viện|thu vien|phiên bản|library/.test(h)) return 'Tech Stack';
    if (/quyền|quyen|permission/.test(h)) return 'Permissions';
    if (/class|activity|service/.test(h)) return 'Manifest components';
    if (/giá|gia|credit/.test(h)) return 'Credit Pricing';
    if (/test|kiểm thử|kiem thu/.test(h)) return 'Test Cases';
    return '';
  }

  /** Gom section vào "sheet nghiệp vụ" như template mẫu. */
  function sheetBucket(mode, sec) {
    var id = (sec.id || '').toLowerCase();
    var t = sectionTitle(sec).toLowerCase();
    // View PO LUÔN về DEV Specs. Nếu để luật tiêu đề chạy trước, FEAT-11
    // ("Quảng Cáo, Đánh Giá…") sẽ rơi sang Logic Ads và bảng sub-feature
    // của 11 feature bị xé thành 11 nhóm rời — đúng thứ ta đang muốn tránh.
    if (mode === 'po') return 'DEV Specs';
    // Thứ tự CÓ Ý NGHĨA: luật hẹp trước luật rộng.
    if (/test case|kiểm thử|kiem thu|gherkin|bdd|resilien|edge case/.test(t)) return 'QA Test Cases';
    if (/dialog/.test(t)) return 'Dialog Catalog';
    if (/remote config|cấu hình|cau hinh/.test(t)) return 'Remote config';
    if (/quảng cáo|quang cao|\bads\b|ad-unit|ad unit/.test(t)) return 'Logic Ads';
    if (/đánh giá|danh gia|rating/.test(t)) return 'Flow Rating';
    if (id === 'all-matrix' || /phân rã|phan ra|feature breakdown|list feature/.test(t)) return 'List Feature';
    if (/api|endpoint/.test(t)) return 'Backend API';
    if (/manifest|package|kiến trúc|kien truc|dependency|thư viện|thu vien/.test(t)) return 'Tech Stack';
    if (/tài nguyên|tai nguyen|asset/.test(t)) return 'Assets';
    if (/analytics|taxonomy/.test(t)) return 'Analytics';
    if (/erd|sqlite|ddl|room|database/.test(t)) return 'Database';
    if (/flow|sitemap|luồng màn|luong man/.test(t)) return 'Screen Flow';
    if (mode === 'all') return 'Overview';
    return 'DEV Specs';
  }

  function tableCaption(tb) {
    var box = tb.closest('.spec-table-container, .qa-table-container') || tb;
    var prev = box.previousElementSibling;
    while (prev) {
      if (prev.classList && prev.classList.contains('sub-head')) return clean(prev.textContent);
      prev = prev.previousElementSibling;
    }
    return '';
  }

  /**
   * Gom toàn bộ nội dung thành các nhóm bảng phẳng.
   * Khoá nhóm = bucket + chữ ký cột → bảng giống nhau ở 11 feature
   * chỉ còn MỘT bảng duy nhất, phân biệt bằng cột "Mục".
   */
  function buildPlan(scope) {
    var modes = scope === 'full' ? allModes() : [activeMode()];
    var groups = {}, gOrder = [], notes = [], codes = [];

    modes.forEach(function (m) {
      var view = document.getElementById('view-' + m);
      if (!view) return;
      var vLabel = viewLabel(m);

      view.querySelectorAll('.spec-section, .summary-dashboard').forEach(function (sec) {
        var secTitle = sectionTitle(sec);
        var bucket = sheetBucket(m, sec);

        sec.querySelectorAll('.callout').forEach(function (co) {
          notes.push([vLabel, secTitle, 'Lưu ý', clean(co.textContent)]);
        });
        var d = sec.querySelector('.section-desc');
        if (d) notes.push([vLabel, secTitle, 'Mô tả', clean(d.textContent)]);

        sec.querySelectorAll('.code-box').forEach(function (cb) {
          codes.push([vLabel, secTitle, cb.textContent.replace(/\s+$/, '')]);
        });

        Array.prototype.forEach.call(sec.querySelectorAll('table'), function (tb) {
          var g = tableToMatrix(tb, cellPlain);
          if (g.length < 2) return;
          var headRows = tb.tHead ? tb.tHead.rows.length : 1;
          var header = g[0].map(function (c) { return c.v || ''; });
          // Chuẩn hoá chữ ký: bỏ phần trong ngoặc và dấu câu, nếu không
          // "Quy tắc nghiệp vụ" và "Quy tắc nghiệp vụ (trích từ build)"
          // sẽ thành hai nhóm rời và bảng sub-feature bị xé nhỏ.
          var sig = bucket + '||' + header.map(function (x) {
            return String(x).toLowerCase().replace(/\([^)]*\)/g, '').replace(/[^a-zà-ỹ0-9]+/gi, '');
          }).join('|');

          if (!groups[sig]) {
            groups[sig] = { bucket: bucket, header: header, rows: [], caps: {} };
            gOrder.push(sig);
          }
          var G = groups[sig];
          var cap = tableCaption(tb);
          if (cap) G.caps[cap] = (G.caps[cap] || 0) + 1;

          for (var r = headRows; r < g.length; r++) {
            // Ô gộp: LẶP giá trị (không merge) để AutoFilter/Pivot dùng được
            G.rows.push([secTitle].concat(g[r].map(function (c) { return c.v; })));
          }
        });
      });
    });

    // Đặt tên sheet gọn gàng, cắt theo ranh giới từ
    var used = {}, sheets = [];
    function trimWord(str, n) {
      if (str.length <= n) return str;
      var cut = str.slice(0, n);
      var sp = cut.lastIndexOf(' ');
      return (sp > n * 0.5 ? cut.slice(0, sp) : cut).replace(/[\s\-–—·,(]+$/, '');
    }
    function nameFor(base) {
      var n = trimWord(clean(base).replace(/[\\\/\?\*\[\]:]/g, ' '), 28) || 'Sheet';
      var b = n, i = 2;
      while (used[n]) { n = trimWord(b, 25) + ' ' + i; i++; }
      used[n] = true;
      return n;
    }

    var byBucket = {};
    gOrder.forEach(function (sig) { (byBucket[groups[sig].bucket] = byBucket[groups[sig].bucket] || []).push(sig); });

    // Nhóm nhỏ không được cấp sheet riêng — nếu không sẽ ra 30+ sheet vụn.
    // Ngưỡng: >= MIN_ROWS dòng VÀ nằm trong TOP_N nhóm lớn nhất của bucket.
    var MIN_ROWS = 8, TOP_N = 3;

    Object.keys(byBucket).forEach(function (bucket) {
      var sigs = byBucket[bucket].slice().sort(function (a, b) { return groups[b].rows.length - groups[a].rows.length; });
      var rest = [];
      sigs.forEach(function (sig, idx) {
        var G = groups[sig];
        var capName = '', best = 0;
        Object.keys(G.caps).forEach(function (k) { if (G.caps[k] > best) { best = G.caps[k]; capName = k; } });

        if (idx < TOP_N && G.rows.length >= MIN_ROWS) {
          var base = idx === 0 ? bucket : (nameFromHeader(G.header) || labelOf(capName) || (bucket + ' ' + (idx + 1)));
          sheets.push({
            name: nameFor(base),
            title: bucket + (idx > 0 && capName ? ' — ' + labelOf(capName) : ''),
            columns: ['Mục'].concat(G.header),
            rows: G.rows
          });
        } else {
          rest.push({ title: nameFromHeader(G.header) || labelOf(capName) || (bucket + ' — bảng phụ'), columns: ['Mục'].concat(G.header), rows: G.rows });
        }
      });
      if (rest.length) {
        sheets.push({ name: nameFor(trimWord(bucket, 20) + ' — khác'), title: bucket + ' — các bảng phụ',
                      blocks: rest });
      }
    });

    if (notes.length) sheets.push({ name: nameFor('Ghi chú'), title: 'Ghi chú, mô tả & cảnh báo',
      columns: ['View', 'Mục', 'Loại', 'Nội dung'], rows: notes, wideLast: true });
    if (codes.length) sheets.push({ name: nameFor('Mã & Cấu hình'), title: 'Code block, DDL, cấu hình',
      columns: ['View', 'Mục', 'Nội dung'], rows: codes, mono: true, wideLast: true });

    var toc = {
      name: 'Mục lục', title: 'Mục lục', isToc: true,
      columns: ['Sheet', 'Nhóm nội dung', 'Số dòng', 'Số cột'],
      rows: sheets.map(function (s) {
        if (s.blocks) {
          var n = 0; s.blocks.forEach(function (b) { n += b.rows.length; });
          return [s.name, s.title, n, s.blocks.length + ' bảng'];
        }
        return [s.name, s.title, s.rows.length, s.columns.length];
      })
    };
    return [toc].concat(sheets);
  }

  function loadExcelJs() {
    return new Promise(function (resolve, reject) {
      if (typeof ExcelJS !== 'undefined') { resolve(); return; }
      var s = document.createElement('script');
      s.src = EXCELJS_CDN;
      s.onload = function () { resolve(); };
      s.onerror = function () { reject(new Error('cdn')); };
      document.head.appendChild(s);
    });
  }

  function styleCell(c, o) {
    o = o || {};
    c.font = {
      name: o.mono ? 'Consolas' : 'Calibri',
      size: o.size || 10, bold: !!o.bold,
      color: { argb: o.color || 'FF212121' }
    };
    if (o.bg) c.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: o.bg } };
    c.alignment = { wrapText: o.wrap !== false, vertical: o.vertical || 'top', horizontal: o.horizontal || 'left' };
    c.border = {
      top: { style: 'thin', color: { argb: C.border } },
      left: { style: 'thin', color: { argb: C.border } },
      bottom: { style: 'thin', color: { argb: C.border } },
      right: { style: 'thin', color: { argb: C.border } }
    };
  }

  /** Phân vị — dùng để chọn độ rộng cột thay vì lấy max (một ô dài kéo cả cột). */
  function pct(arr, q) {
    if (!arr || !arr.length) return 14;
    var a = arr.slice().sort(function (x, y) { return x - y; });
    return a[Math.min(a.length - 1, Math.floor(a.length * q))];
  }

  /** Sheet chứa nhiều bảng phụ khác schema — xếp chồng, mỗi bảng một header. */
  function renderBlocksSheet(wb, S) {
    var nCols = 1;
    S.blocks.forEach(function (b) { if (b.columns.length > nCols) nCols = b.columns.length; });
    var ws = wb.addWorksheet(S.name, { properties: { defaultRowHeight: 15 } });

    var t = ws.addRow([S.title]);
    ws.mergeCells(1, 1, 1, nCols);
    for (var i = 1; i <= nCols; i++) styleCell(t.getCell(i), { bold: true, size: 12, bg: C.title });
    t.height = 22;

    var lens = [];
    S.blocks.forEach(function (b) {
      b.rows.forEach(function (r) {
        r.forEach(function (v, i) { (lens[i] = lens[i] || []).push(String(v == null ? '' : v).length); });
      });
    });
    var CAPS = [26, 30, 40, 52, 62, 70];
    var widths = [];
    for (var ci = 0; ci < nCols; ci++) {
      widths[ci] = Math.max(14, Math.min(CAPS[Math.min(ci, CAPS.length - 1)],
                   Math.round(pct(lens[ci], 0.85) * 0.95) + 2));
    }
    ws.columns.forEach(function (col, i) { col.width = widths[i] || 16; });

    S.blocks.forEach(function (b) {
      ws.addRow([]);
      var cap = ws.addRow([b.title]);
      ws.mergeCells(cap.number, 1, cap.number, nCols);
      for (var k = 1; k <= nCols; k++) styleCell(cap.getCell(k), { bold: true, bg: C.note });

      var h = ws.addRow(b.columns);
      h.eachCell({ includeEmpty: true }, function (c) {
        styleCell(c, { bold: true, color: 'FFFFFFFF', bg: C.header, horizontal: 'center' });
      });
      h.height = 28;

      b.rows.forEach(function (r, ri) {
        var row = ws.addRow(r);
        var lines = 1;
        for (var ci2 = 1; ci2 <= b.columns.length; ci2++) {
          styleCell(row.getCell(ci2), { bg: ci2 === 1 ? C.src : (ri % 2 ? C.zebra : null), bold: ci2 === 1 });
          var txt = String(r[ci2 - 1] == null ? '' : r[ci2 - 1]);
          var n = Math.ceil(txt.length / Math.max(8, widths[ci2 - 1] || 20));
          if (n > lines) lines = n;
        }
        row.height = Math.min(160, Math.max(16, lines * 12.6));
      });
    });

    ws.views = [{ state: 'frozen', ySplit: 1 }];
    return ws;
  }

  function renderSheet(wb, S) {
    if (S.blocks) return renderBlocksSheet(wb, S);
    var nCols = S.columns.length;
    var ws = wb.addWorksheet(S.name, { properties: { defaultRowHeight: 15 } });

    // Dòng 1: tiêu đề sheet
    var t = ws.addRow([S.title]);
    ws.mergeCells(1, 1, 1, nCols);
    for (var i = 1; i <= nCols; i++) styleCell(t.getCell(i), { bold: true, size: 12, bg: C.title });
    t.height = 22;

    // Dòng 2: header
    var h = ws.addRow(S.columns);
    h.eachCell({ includeEmpty: true }, function (c) {
      styleCell(c, { bold: true, color: 'FFFFFFFF', bg: C.header, horizontal: 'center' });
    });
    h.height = 30;

    // Độ rộng cột
    var lens = [];
    S.rows.forEach(function (r) {
      r.forEach(function (v, i) { (lens[i] = lens[i] || []).push(String(v == null ? '' : v).length); });
    });
    var CAPS = S.isToc ? [30, 46, 12, 10] : [26, 30, 40, 52, 62, 70];
    var widths = S.columns.map(function (name, i) {
      var cap = S.isToc ? (CAPS[i] || 20) : (S.wideLast && i === nCols - 1 ? 95 : CAPS[Math.min(i, CAPS.length - 1)]);
      var w = Math.round(pct(lens[i], 0.85) * 0.95) + 2;
      return Math.max(Math.min(String(name).length + 4, 24), Math.min(cap, w));
    });
    ws.columns.forEach(function (col, i) { col.width = widths[i] || 16; });

    // Dữ liệu
    S.rows.forEach(function (r, ri) {
      var row = ws.addRow(r);
      var lines = 1;
      for (var ci = 1; ci <= nCols; ci++) {
        var isSrc = !S.isToc && ci === 1;
        styleCell(row.getCell(ci), {
          bg: isSrc ? C.src : (ri % 2 ? C.zebra : null),
          bold: isSrc,
          mono: S.mono && ci === nCols,
          horizontal: (S.isToc && ci >= 3) ? 'center' : 'left'
        });
        var txt = String(r[ci - 1] == null ? '' : r[ci - 1]);
        var n = Math.ceil(txt.length / Math.max(8, widths[ci - 1])) + (txt.match(/\n/g) || []).length;
        if (n > lines) lines = n;
      }
      // Ước lượng chiều cao để chữ không bị cụt — ExcelJS không tự co giãn
      row.height = Math.min(160, Math.max(16, lines * 12.6));
    });

    ws.views = [{ state: 'frozen', xSplit: S.isToc ? 0 : 1, ySplit: 2 }];
    if (S.rows.length) {
      ws.autoFilter = { from: { row: 2, column: 1 }, to: { row: 2 + S.rows.length, column: nCols } };
    }
    return ws;
  }

  function exportXlsx(scope) {
    var plan = buildPlan(scope);
    if (plan.length <= 1) { toast('Không tìm thấy nội dung để xuất', true); return; }

    toast('Đang dựng ' + (plan.length - 1) + ' sheet Excel…');
    loadExcelJs().then(function () {
      var wb = new ExcelJS.Workbook();
      wb.creator = 'Spec Hub';
      wb.created = new Date();
      plan.forEach(function (S) { renderSheet(wb, S); });
      return wb.xlsx.writeBuffer();
    }).then(function (buf) {
      download(new Blob([buf], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }),
        appSlug() + '-spec-' + (scope === 'full' ? 'full' : activeMode()) + '-' + stamp() + '.xlsx');
      toast('Đã xuất Excel — ' + (plan.length - 1) + ' sheet, mỗi sheet là một bảng lọc được');
    }).catch(function (err) {
      console.error('[spec-export]', err);
      writeCsvFallback(plan);
      toast('Không dựng được Excel — đã xuất CSV thay thế', true);
    });
  }

  function writeCsvFallback(plan) {
    var csv = ['﻿'];
    plan.forEach(function (S) {
      csv.push('### ' + S.name + ' — ' + S.title);
      csv.push(S.columns.map(function (c) { return '"' + String(c).replace(/"/g, '""') + '"'; }).join(','));
      S.rows.forEach(function (r) {
        csv.push(r.map(function (c) { return '"' + String(c == null ? '' : c).replace(/"/g, '""') + '"'; }).join(','));
      });
      csv.push('');
    });
    download(new Blob([csv.join('\n')], { type: 'text/csv;charset=utf-8' }),
      appSlug() + '-spec-' + stamp() + '.csv');
  }

  function exportMd(scope) {
    var md = buildMarkdown(scope);
    download(new Blob([md], { type: 'text/markdown;charset=utf-8' }),
             appSlug() + '-spec-' + (scope === 'full' ? 'full' : activeMode()) + '-' + stamp() + '.md');
    toast('Đã xuất Markdown — ' + Math.round(md.length / 1024) + ' KB');
  }

  /* ---------------------------------------------------------------- *
   * 6. Giao diện — nút Xuất + menu
   * ---------------------------------------------------------------- */
  var CSS = [
    '.spec-toolbar{display:flex;align-items:center;gap:.7rem;flex-wrap:wrap;justify-content:flex-end}',
    '.spec-export-wrap{position:relative;display:flex;align-items:center}',
    '.spec-export-btn{display:flex;align-items:center;gap:.4rem;padding:.5rem 1rem;border-radius:9999px;',
    'border:1px solid var(--border-color,#24304c);background:var(--bg-secondary,#0f172a);',
    'color:var(--text-muted,#94a3b8);font:inherit;font-size:.85rem;font-weight:700;cursor:pointer;transition:all .2s}',
    '.spec-export-btn:hover{color:#fff;border-color:var(--accent-emerald,#10b981);background:rgba(16,185,129,.12)}',
    '.spec-export-btn.open{color:#fff;border-color:var(--accent-emerald,#10b981);background:rgba(16,185,129,.18)}',
    '.spec-export-menu{position:absolute;right:0;top:calc(100% + 10px);min-width:290px;z-index:2000;',
    'background:var(--bg-secondary,#0f172a);border:1px solid var(--border-color,#24304c);border-radius:14px;',
    'padding:8px;box-shadow:0 20px 50px rgba(0,0,0,.6);display:none}',
    '.spec-export-menu.open{display:block}',
    '.spec-export-menu .grp{font-size:.62rem;font-weight:800;letter-spacing:.9px;text-transform:uppercase;',
    'color:var(--text-subtle,#64748b);padding:8px 10px 4px}',
    '.spec-export-menu button{width:100%;display:flex;align-items:center;gap:.6rem;text-align:left;',
    'background:transparent;border:none;color:var(--text-muted,#94a3b8);padding:9px 10px;border-radius:9px;',
    'cursor:pointer;font:inherit;font-size:.82rem}',
    '.spec-export-menu button:hover{background:var(--bg-card,#172033);color:#fff}',
    '.spec-export-menu button b{color:#e2e8f0;font-weight:700}',
    '.spec-export-menu button small{display:block;font-size:.68rem;color:var(--text-subtle,#64748b);font-weight:400}',
    '.spec-export-menu .sep{height:1px;background:var(--border-color,#24304c);margin:6px 4px}',
    '.spec-export-toast{position:fixed;left:50%;bottom:28px;transform:translate(-50%,20px);z-index:3000;',
    'background:#0b1120;border:1px solid var(--accent-emerald,#10b981);color:#d1fae5;padding:.7rem 1.15rem;',
    'border-radius:9999px;font-size:.85rem;font-weight:600;box-shadow:0 14px 40px rgba(0,0,0,.6);',
    'opacity:0;pointer-events:none;transition:opacity .25s,transform .25s}',
    '.spec-export-toast.show{opacity:1;transform:translate(-50%,0)}',
    '.spec-export-toast.warn{border-color:var(--accent-amber,#f59e0b);color:#fde68a}',
    '@media(max-width:1024px){.spec-export-btn span.lbl{display:none}}'
  ].join('');


  /**
   * Gom mode switcher + các nút công cụ vào MỘT vùng flex duy nhất.
   * Không làm vậy thì header có 4 con trực tiếp và bị xuống dòng,
   * đẩy chiều cao header lên và làm lệch sidebar sticky.
   */
  function ensureToolbar() {
    var tb = document.querySelector('.spec-toolbar');
    if (tb) return tb;
    var ms = document.querySelector('.mode-switch-container');
    if (!ms || !ms.parentNode) return null;
    tb = document.createElement('div');
    tb.className = 'spec-toolbar';
    ms.parentNode.insertBefore(tb, ms);
    tb.appendChild(ms);
    return tb;
  }

  function mountUI() {
    if (document.getElementById('specExportBtn')) return;

    var style = document.createElement('style');
    style.textContent = CSS;
    document.head.appendChild(style);

    var wrap = document.createElement('div');
    wrap.className = 'spec-export-wrap';
    wrap.innerHTML =
      '<button id="specExportBtn" class="spec-export-btn" title="Xuất tài liệu">' +
        '<span>⬇</span><span class="lbl">Xuất</span>' +
      '</button>' +
      '<div id="specExportMenu" class="spec-export-menu">' +
        '<div class="grp">Markdown (.md)</div>' +
        '<button data-kind="md" data-scope="current"><span>📄</span><span><b>View hiện tại</b>' +
          '<small>Chỉ nội dung đang xem</small></span></button>' +
        '<button data-kind="md" data-scope="full"><span>📚</span><span><b>Toàn bộ tài liệu</b>' +
          '<small>Cả 4 view · kèm bảng, code, sơ đồ Mermaid</small></span></button>' +
        '<div class="sep"></div>' +
        '<div class="grp">Excel (.xlsx)</div>' +
        '<button data-kind="xlsx" data-scope="current"><span>📊</span><span><b>View hiện tại</b>' +
          '<small>Mỗi mục một sheet</small></span></button>' +
        '<button data-kind="xlsx" data-scope="full"><span>🗂️</span><span><b>Toàn bộ tài liệu</b>' +
          '<small>Tất cả bảng + sheet mục lục</small></span></button>' +
      '</div>';

    var toolbar = ensureToolbar();
    if (toolbar) {
      toolbar.appendChild(wrap);
    } else {
      wrap.style.cssText = 'position:fixed;right:20px;top:14px;z-index:2500';
      document.body.appendChild(wrap);
    }

    var btn = document.getElementById('specExportBtn');
    var menu = document.getElementById('specExportMenu');

    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = menu.classList.toggle('open');
      btn.classList.toggle('open', open);
    });
    menu.addEventListener('click', function (e) { e.stopPropagation(); });
    document.addEventListener('click', function () {
      menu.classList.remove('open');
      btn.classList.remove('open');
    });

    menu.querySelectorAll('button').forEach(function (b) {
      b.addEventListener('click', function () {
        menu.classList.remove('open');
        btn.classList.remove('open');
        var kind = b.getAttribute('data-kind'), scope = b.getAttribute('data-scope');
        try {
          if (kind === 'md') exportMd(scope); else exportXlsx(scope);
        } catch (err) {
          console.error('[spec-export]', err);
          toast('Xuất thất bại: ' + err.message, true);
        }
      });
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', mountUI);
  } else {
    mountUI();
  }

  // Cho phép gọi từ console khi cần: SpecExport.md('full') / SpecExport.xlsx('current')
  window.SpecExport = { md: exportMd, xlsx: exportXlsx, markdown: buildMarkdown, plan: buildPlan };
})();
