/* =============================================================================
 * spec-prototype.js — Chạy wireframe như prototype Figma
 * -----------------------------------------------------------------------------
 * Biến các khung điện thoại tĩnh trong spec thành bản demo bấm được:
 * mở overlay, phóng to khung, bấm vào nút trong khung để nhảy sang khung kế,
 * có thanh bước, phím mũi tên, và chọn luồng theo từng feature.
 *
 * Cách nhúng — một dòng, NGAY TRƯỚC </body>:
 *     <script src="../../assets/spec-prototype.js"></script>
 *
 * KHÔNG cần sửa wireframe. Module tự dò cấu trúc chuẩn của repo:
 *   .wf-flow / .wireframe-container  → một luồng (flow)
 *   .phone-mockup                    → một khung (frame)
 *   .wf-step-label / .wf-step-caption→ nhãn và chú thích của khung
 *
 * LIÊN KẾT GIỮA CÁC LUỒNG (tuỳ chọn, chỉ thêm khi CÓ BẰNG CHỨNG trong build):
 *   Gắn data-goto lên phần tử bất kỳ bên trong khung để nhảy tới khung khác:
 *       <div class="wf-box" data-goto="po-feat-03#1"
 *            data-goto-label="home_scr_tool_click">🎬 Text→Video</div>
 *   Cú pháp: "<id-của-spec-section>#<số-thứ-tự-khung-bắt-đầu-từ-1>"
 *   Không có data-goto thì hotspot mặc định là "sang khung kế tiếp trong luồng".
 * ========================================================================== */
(function () {
  'use strict';

  var HOTSPOT_SELECTOR = [
    '[data-goto]',
    '.wf-btn-primary', '.wf-btn-gold', '.wf-btn-outline',
    '.wf-list-item.sel', '.wf-chip.active', '.wf-nav-item'
  ].join(',');

  var flows = [];       // [{id, title, frames:[{el,label,caption}]}]
  var headerRO = null;  // giữ tham chiếu ResizeObserver để không bị thu hồi
  var cur = { flow: 0, frame: 0 };

  function clean(s) { return (s || '').replace(/\s+/g, ' ').trim(); }

  /* ---------------------------------------------------------------- *
   * 1. Dò luồng và khung từ DOM
   * ---------------------------------------------------------------- */
  function collect() {
    flows = [];
    document.querySelectorAll('.wf-flow, .wireframe-container').forEach(function (box) {
      var phones = box.querySelectorAll('.phone-mockup');
      if (!phones.length) return;

      var sec = box.closest('.spec-section, .summary-dashboard');
      var h = sec ? sec.querySelector('.section-header h2, .section-header h3') : null;
      var view = box.closest('.mode-view-container');

      var frames = [];
      phones.forEach(function (ph) {
        var step = ph.closest('.wf-step');
        var lb = step ? step.querySelector('.wf-step-label') : null;
        var cap = step ? step.querySelector('.wf-step-caption') : null;
        frames.push({
          el: ph,
          label: clean(lb ? lb.textContent : ''),
          caption: clean(cap ? cap.textContent : '')
        });
      });

      flows.push({
        id: sec ? sec.id : '',
        view: view ? view.id.replace(/^view-/, '') : '',
        title: clean(h ? h.textContent : (sec && sec.id) || 'Wireframe'),
        frames: frames
      });
    });
    return flows.length;
  }

  function findFlowById(id) {
    for (var i = 0; i < flows.length; i++) if (flows[i].id === id) return i;
    return -1;
  }

  /* ---------------------------------------------------------------- *
   * 2. Overlay
   * ---------------------------------------------------------------- */
  var ov, stage, titleEl, stepEl, capEl, railEl, selEl, counterEl, hintChk;

  function buildOverlay() {
    ov = document.createElement('div');
    ov.className = 'proto-overlay';
    ov.innerHTML =
      '<div class="proto-bar">' +
        '<div class="proto-bar-left">' +
          '<span class="proto-tag">▶ PROTOTYPE</span>' +
          '<select class="proto-select" id="protoFlowSel"></select>' +
        '</div>' +
        '<div class="proto-bar-right">' +
          '<label class="proto-toggle"><input type="checkbox" id="protoHint" checked> Hiện vùng bấm</label>' +
          '<button class="proto-close" id="protoClose" title="Đóng (Esc)">✕</button>' +
        '</div>' +
      '</div>' +
      '<div class="proto-body">' +
        '<button class="proto-nav prev" id="protoPrev" title="Khung trước (←)">‹</button>' +
        '<div class="proto-stage" id="protoStage"></div>' +
        '<button class="proto-nav next" id="protoNext" title="Khung kế (→)">›</button>' +
      '</div>' +
      '<div class="proto-info">' +
        '<div class="proto-title" id="protoTitle"></div>' +
        '<div class="proto-step" id="protoStep"></div>' +
        '<div class="proto-cap" id="protoCap"></div>' +
      '</div>' +
      '<div class="proto-rail" id="protoRail"></div>' +
      '<div class="proto-counter" id="protoCounter"></div>';
    document.body.appendChild(ov);

    stage = ov.querySelector('#protoStage');
    titleEl = ov.querySelector('#protoTitle');
    stepEl = ov.querySelector('#protoStep');
    capEl = ov.querySelector('#protoCap');
    railEl = ov.querySelector('#protoRail');
    selEl = ov.querySelector('#protoFlowSel');
    counterEl = ov.querySelector('#protoCounter');
    hintChk = ov.querySelector('#protoHint');

    ov.querySelector('#protoClose').addEventListener('click', close);
    ov.querySelector('#protoPrev').addEventListener('click', function () { go(cur.frame - 1); });
    ov.querySelector('#protoNext').addEventListener('click', function () { go(cur.frame + 1); });
    hintChk.addEventListener('change', function () {
      stage.classList.toggle('show-hotspot', hintChk.checked);
    });
    selEl.addEventListener('change', function () { open(parseInt(selEl.value, 10), 0); });
    ov.addEventListener('click', function (e) { if (e.target === ov) close(); });

    document.addEventListener('keydown', function (e) {
      if (!ov.classList.contains('open')) return;
      if (e.key === 'Escape') close();
      else if (e.key === 'ArrowRight') go(cur.frame + 1);
      else if (e.key === 'ArrowLeft') go(cur.frame - 1);
    });
  }

  function fillSelect() {
    selEl.innerHTML = '';
    flows.forEach(function (f, i) {
      var o = document.createElement('option');
      o.value = i;
      o.textContent = (f.view ? f.view.toUpperCase() + ' · ' : '') + f.title +
                      '  (' + f.frames.length + ' khung)';
      selEl.appendChild(o);
    });
  }

  /* ---------------------------------------------------------------- *
   * 3. Render một khung
   * ---------------------------------------------------------------- */
  function render() {
    var f = flows[cur.flow], fr = f.frames[cur.frame];
    stage.innerHTML = '';

    var clone = fr.el.cloneNode(true);
    clone.classList.add('proto-device');
    // Bấm vào chỗ trống trên khung cũng đi tiếp — không phải khung nào cũng có
    // nút CTA rõ ràng, nếu bắt buộc trúng hotspot thì demo dễ bị kẹt.
    clone.addEventListener('click', function () { go(cur.frame + 1); });
    stage.appendChild(clone);
    stage.classList.toggle('show-hotspot', hintChk.checked);

    // Gắn hotspot
    clone.querySelectorAll(HOTSPOT_SELECTOR).forEach(function (hs) {
      hs.classList.add('proto-hotspot');
      var goto = hs.getAttribute('data-goto');
      var lbl = hs.getAttribute('data-goto-label');
      if (lbl) hs.setAttribute('data-hotspot-label', lbl);
      hs.addEventListener('click', function (e) {
        e.stopPropagation();
        if (goto) jump(goto);
        else go(cur.frame + 1);
      });
    });

    titleEl.textContent = f.title;
    stepEl.textContent = fr.label || ('Khung ' + (cur.frame + 1));
    capEl.textContent = fr.caption || '';
    counterEl.textContent = (cur.frame + 1) + ' / ' + f.frames.length;

    railEl.innerHTML = '';
    f.frames.forEach(function (x, i) {
      var d = document.createElement('button');
      d.className = 'proto-dot' + (i === cur.frame ? ' active' : '');
      d.textContent = (i + 1);
      d.title = x.label || ('Khung ' + (i + 1));
      d.addEventListener('click', function () { go(i); });
      railEl.appendChild(d);
    });

    ov.querySelector('#protoPrev').disabled = cur.frame === 0;
    ov.querySelector('#protoNext').disabled = cur.frame === f.frames.length - 1;
    selEl.value = String(cur.flow);
  }

  function go(i) {
    var f = flows[cur.flow];
    if (i < 0 || i >= f.frames.length) return;
    cur.frame = i;
    render();
  }

  /** data-goto = "<section-id>#<số khung bắt đầu từ 1>" hoặc chỉ "<section-id>" */
  function jump(spec) {
    var parts = String(spec).split('#');
    var fi = findFlowById(parts[0].replace(/^#/, ''));
    if (fi < 0) { go(cur.frame + 1); return; }
    var idx = parts[1] ? Math.max(0, parseInt(parts[1], 10) - 1) : 0;
    cur.flow = fi;
    cur.frame = Math.min(idx, flows[fi].frames.length - 1);
    render();
  }

  function open(flowIdx, frameIdx) {
    if (!flows.length && !collect()) return;
    cur.flow = Math.max(0, Math.min(flowIdx || 0, flows.length - 1));
    cur.frame = frameIdx || 0;
    fillSelect();
    render();
    ov.classList.add('open');
    document.body.style.overflow = 'hidden';
  }

  function close() {
    ov.classList.remove('open');
    document.body.style.overflow = '';
  }

  /* ---------------------------------------------------------------- *
   * 4. Nút mở trên từng wireframe + nút trên header
   * ---------------------------------------------------------------- */
  function mountLaunchers() {
    document.querySelectorAll('.wf-flow, .wireframe-container').forEach(function (box) {
      if (box.querySelector('.proto-launch') || !box.querySelector('.phone-mockup')) return;
      var sec = box.closest('.spec-section, .summary-dashboard');
      var idx = findFlowById(sec ? sec.id : '');
      if (idx < 0) return;
      var b = document.createElement('button');
      b.className = 'proto-launch';
      b.innerHTML = '▶ Chạy demo luồng này';
      b.addEventListener('click', function () { open(idx, 0); });
      box.parentNode.insertBefore(b, box);
    });
  }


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

  function mountHeaderButton() {
    if (document.getElementById('protoBtn')) return;
    var b = document.createElement('button');
    b.id = 'protoBtn';
    b.className = 'proto-header-btn';
    b.innerHTML = '<span>▶</span><span class="lbl">Demo</span>';
    b.title = 'Chạy wireframe như prototype';
    b.addEventListener('click', function () { open(0, 0); });

    var toolbar = ensureToolbar();
    var exportWrap = document.querySelector('.spec-export-wrap');
    if (toolbar && exportWrap && exportWrap.parentNode === toolbar) toolbar.insertBefore(b, exportWrap);
    else if (toolbar) toolbar.appendChild(b);
    else { b.style.cssText = 'position:fixed;right:120px;top:14px;z-index:2500'; document.body.appendChild(b); }
  }

  /* ---------------------------------------------------------------- *
   * 5. CSS
   * ---------------------------------------------------------------- */
  var CSS = [
    '.spec-toolbar{display:flex;align-items:center;gap:.7rem;flex-wrap:wrap;justify-content:flex-end}',
    /* nút header */
    '.proto-header-btn{display:flex;align-items:center;gap:.4rem;padding:.5rem 1rem;border-radius:9999px;',
    'border:1px solid var(--border-color,#24304c);background:var(--bg-secondary,#0f172a);color:var(--text-muted,#94a3b8);',
    'font:inherit;font-size:.85rem;font-weight:700;cursor:pointer;transition:all .2s}',
    '.proto-header-btn:hover{color:#fff;border-color:var(--accent-pink,#ec4899);background:rgba(236,72,153,.14)}',
    /* nút trên từng wireframe */
    '.proto-launch{display:inline-flex;align-items:center;gap:.4rem;margin:0 0 -.5rem;padding:.4rem .9rem;',
    'border-radius:9999px;border:1px dashed var(--accent-pink,#ec4899);background:rgba(236,72,153,.08);',
    'color:#f472b6;font:inherit;font-size:.75rem;font-weight:700;cursor:pointer;transition:all .2s}',
    '.proto-launch:hover{background:var(--accent-pink,#ec4899);color:#fff;border-style:solid}',
    /* overlay */
    '.proto-overlay{position:fixed;inset:0;z-index:4000;background:rgba(3,7,18,.93);backdrop-filter:blur(6px);',
    'display:none;flex-direction:column;align-items:center;padding:0 0 12px}',
    '.proto-overlay.open{display:flex}',
    '.proto-bar{width:100%;display:flex;align-items:center;justify-content:space-between;gap:1rem;',
    'padding:.7rem 1.2rem;border-bottom:1px solid var(--border-color,#24304c);background:rgba(9,13,22,.9)}',
    '.proto-bar-left,.proto-bar-right{display:flex;align-items:center;gap:.8rem}',
    '.proto-tag{font-size:.7rem;font-weight:800;letter-spacing:1px;color:#f472b6;background:rgba(236,72,153,.15);',
    'border:1px solid rgba(236,72,153,.4);padding:3px 10px;border-radius:9999px}',
    '.proto-select{background:var(--bg-secondary,#0f172a);color:#e2e8f0;border:1px solid var(--border-color,#24304c);',
    'border-radius:8px;padding:6px 10px;font:inherit;font-size:.8rem;max-width:52vw}',
    '.proto-toggle{display:flex;align-items:center;gap:.4rem;color:var(--text-muted,#94a3b8);font-size:.78rem;cursor:pointer}',
    '.proto-close{background:transparent;border:1px solid var(--border-color,#24304c);color:var(--text-muted,#94a3b8);',
    'width:32px;height:32px;border-radius:9999px;cursor:pointer;font-size:.9rem}',
    '.proto-close:hover{color:#fff;border-color:var(--accent-rose,#f43f5e)}',
    /* sân khấu */
    '.proto-body{flex:1;display:flex;align-items:center;justify-content:center;gap:1.5rem;width:100%;min-height:0;padding:10px 0}',
    '.proto-stage{display:flex;align-items:center;justify-content:center;height:100%}',
    '.proto-device{transform:scale(1.45);transform-origin:center;box-shadow:0 30px 70px rgba(0,0,0,.85),0 0 0 1px rgba(255,255,255,.1)!important}',
    '@media(max-height:820px){.proto-device{transform:scale(1.15)}}',
    '@media(max-height:680px){.proto-device{transform:scale(.98)}}',
    '.proto-nav{width:44px;height:44px;border-radius:9999px;border:1px solid var(--border-color,#24304c);',
    'background:var(--bg-secondary,#0f172a);color:#e2e8f0;font-size:1.5rem;line-height:1;cursor:pointer;flex:0 0 auto}',
    '.proto-nav:hover:not(:disabled){border-color:var(--accent-cyan,#06b6d4);color:#22d3ee}',
    '.proto-nav:disabled{opacity:.25;cursor:default}',
    /* hotspot */
    '.proto-hotspot{cursor:pointer;position:relative}',
    '.proto-stage.show-hotspot .proto-hotspot{outline:1.5px solid rgba(236,72,153,.85);outline-offset:1px;',
    'border-radius:6px;animation:protoPulse 1.9s ease-in-out infinite}',
    '.proto-stage.show-hotspot .proto-hotspot[data-hotspot-label]::after{content:attr(data-hotspot-label);',
    'position:absolute;left:50%;bottom:calc(100% + 3px);transform:translateX(-50%);white-space:nowrap;',
    'background:#ec4899;color:#fff;font-size:.42rem;font-weight:700;padding:1px 5px;border-radius:4px;z-index:5}',
    '@keyframes protoPulse{0%,100%{outline-color:rgba(236,72,153,.35)}50%{outline-color:rgba(236,72,153,1)}}',
    /* thông tin + rail */
    '.proto-info{text-align:center;max-width:min(760px,92vw);padding:0 1rem}',
    '.proto-title{font-size:.95rem;font-weight:800;color:#f8fafc}',
    '.proto-step{font-size:.75rem;font-weight:700;color:#22d3ee;margin-top:2px}',
    '.proto-cap{font-size:.75rem;color:var(--text-muted,#94a3b8);margin-top:4px;line-height:1.5}',
    '.proto-rail{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;padding:10px 1rem 2px;max-width:92vw}',
    '.proto-dot{width:26px;height:26px;border-radius:8px;border:1px solid var(--border-color,#24304c);',
    'background:var(--bg-secondary,#0f172a);color:var(--text-muted,#94a3b8);font:inherit;font-size:.7rem;',
    'font-weight:700;cursor:pointer}',
    '.proto-dot:hover{color:#fff;border-color:var(--accent-cyan,#06b6d4)}',
    '.proto-dot.active{background:var(--accent-cyan,#06b6d4);color:#061018;border-color:var(--accent-cyan,#06b6d4)}',
    '.proto-counter{font-size:.7rem;color:var(--text-subtle,#64748b);font-weight:700}',
    '@media(max-width:1024px){.proto-header-btn span.lbl{display:none}}',
    /* Header có 4 nút mode + 2 nút công cụ nên dễ xuống dòng ở màn hẹp.
       Thu gọn dần thay vì để wrap: bỏ emoji của mode button trước, rồi tới nhãn nút công cụ. */
    '@media(max-width:1500px){.mode-btn{padding:.45rem .8rem;font-size:.79rem}',
    '.mode-btn>span:first-child{display:none}}',
    '@media(max-width:1400px){.proto-header-btn span.lbl,.spec-export-btn span.lbl{display:none}',
    /* Khối thương hiệu bên trái không tự co nên đẩy toolbar xuống dòng.
       Cho phép co và cắt bớt tiêu đề thay vì để header cao gấp đôi. */
    '.header-left{min-width:0;flex:0 1 auto}',
    '.brand-group{min-width:0}',
    '.brand-info{min-width:0;max-width:280px}',
    '.brand-info h1,.brand-info .app-meta{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}'
  ].join('');

  /* ---------------------------------------------------------------- *
   * 6. Sửa lệch sidebar sticky (lỗi có sẵn của bộ template)
   *    Header cao thật ~97px nhưng CSS neo sidebar ở 65px → khi cuộn,
   *    phần đầu sidebar bị header che mất. Đồng bộ lại theo chiều cao thật.
   * ---------------------------------------------------------------- */
  function syncHeaderOffset() {
    var h = document.querySelector('header');
    var sb = document.querySelector('aside.sidebar');
    if (!h || !sb) return;
    var hh = Math.round(h.getBoundingClientRect().height);
    if (!hh) return;
    sb.style.top = hh + 'px';
    sb.style.height = 'calc(100vh - ' + hh + 'px)';
    document.querySelectorAll('.spec-section, .summary-dashboard').forEach(function (s) {
      s.style.scrollMarginTop = (hh + 20) + 'px';
    });
  }

  /* ---------------------------------------------------------------- *
   * 7. Khởi động
   * ---------------------------------------------------------------- */
  function init() {
    var style = document.createElement('style');
    style.textContent = CSS;
    document.head.appendChild(style);

    if (!collect()) return;          // không có wireframe thì không dựng gì
    buildOverlay();
    mountLaunchers();
    mountHeaderButton();
    syncHeaderOffset();
    // ResizeObserver bắt được cả trường hợp header đổi chiều cao do wrap,
    // điều mà sự kiện resize của window không phải lúc nào cũng báo.
    var hdr = document.querySelector('header');
    if (hdr && window.ResizeObserver) {
      // PHẢI giữ tham chiếu: ResizeObserver không được tham chiếu có thể bị
      // trình duyệt thu hồi và ngừng bắn callback.
      headerRO = new ResizeObserver(function () { syncHeaderOffset(); });
      headerRO.observe(hdr);
    }
    window.addEventListener('resize', syncHeaderOffset);

    window.SpecPrototype = {
      open: open, close: close, flows: function () { return flows; }
    };
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
