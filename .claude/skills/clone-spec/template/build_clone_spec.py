#!/usr/bin/env python3
"""Build spec CLONE thành MỘT file HTML duy nhất (style + ảnh + prototype nhúng sẵn).

    python .claude/skills/clone-spec/template/build_clone_spec.py apps/<app-mình> [--init] [--check]

  --init    chép sườn bắt buộc (spec-body.skeleton.html) → apps/<app>/03-design/spec-body.html rồi dừng
  --check   chỉ kiểm tra sườn, không build

Đầu vào trong apps/<app>/03-design/:
  spec.json        cấu hình: title, key, colors, boards_dir, blobs, notes, ads, kpis  (mẫu: spec.example.json)
  spec-body.html   nội dung 8 tab (<body>…</main>) — PHẢI theo sườn spec-body.skeleton.html
  boards/          export Claude Design: canvas.json + <Board>.dc.html (+ file ảnh tham chiếu)
  frame-map.md     bảng | NN | `Board` | mô tả tiếng Việt |  → mô tả từng màn
Đầu ra: apps/<app>/index.html — mở trực tiếp, không cần file nào khác (trừ font Google + Mermaid CDN).
Prototype: nút ⛶ Full screen, hoặc mở index.html#run để chạy full screen ngay.

SƯỜN BẮT BUỘC (khuôn Folio Redesign Spec): 8 tab đúng thứ tự + mọi anchor JS cần.
Thiếu → build DỪNG, không ghi index.html. Xem check_skeleton() bên dưới.
"""
import base64, html as H, json, mimetypes, os, re, shutil, sys

for _s in (sys.stdout, sys.stderr):   # console Windows mặc định cp1252, thông báo tiếng Việt sẽ crash
    try: _s.reconfigure(encoding='utf-8')
    except Exception: pass

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, 'clone-spec-template.html')
SKELETON = os.path.join(HERE, 'spec-body.skeleton.html')

# 8 tab, đúng thứ tự này — tab bar và <section> phải khớp
TABS = [('overview', 'Tổng quan'), ('proto', 'Prototype'), ('flow', 'Flow'), ('screens', 'Màn hình & Event'),
        ('events', 'Event catalog'), ('ds', 'Design System'), ('ads', 'Ads'), ('dev', 'Dev handoff')]

# anchor id → tab chứa nó; JS trong template bám vào các id này, thiếu là trang vỡ
ANCHORS = {'kpis': 'overview', 'protoList': 'proto', 'pBack': 'proto', 'pRestart': 'proto', 'pReplay': 'proto',
           'protoPhone': 'proto', 'protoInfo': 'proto', 'flowSrc': 'flow', 'flowMmd': 'flow',
           'scrIdx': 'screens', 'scrList': 'screens', 'evCount': 'events', 'evFilter': 'events',
           'evTable': 'events', 'dsHost': 'ds', 'adsHost': 'ads'}

# mục bắt buộc trong tab Dev handoff (khớp theo tiền tố <h2>)
DEV_H2 = ['Kiến trúc', 'DDL', 'API', 'Trạng thái mỗi màn', 'CẦN XÁC MINH']


def check_skeleton(raw):
    """Trả về (lỗi, cảnh báo). Lỗi → không được build."""
    err, warn = [], []
    body = re.sub(r'<!--.*?-->', '', raw, flags=re.S)   # bỏ comment: markup ví dụ trong comment không tính
    secs = re.findall(r'<section[^>]*\bid="([^"]+)"', body)
    btns = re.findall(r'<button[^>]*\bdata-p="([^"]+)"', body)
    want = [t for t, _ in TABS]

    if btns[:8] != want:
        err.append('tab bar #tabs phải có đúng 8 nút data-p theo thứ tự: ' + ' → '.join(want) +
                   '\n    đang có: ' + (' → '.join(btns) if btns else '(không có nút nào)'))
    if secs[:8] != want:
        miss = [t for t in want if t not in secs]
        err.append('thiếu/sai thứ tự <section class="page" id="…">: cần ' + ' → '.join(want) +
                   (('\n    thiếu hẳn: ' + ', '.join(miss)) if miss else '') +
                   '\n    đang có: ' + (' → '.join(secs) if secs else '(không có section nào)'))

    ids = set(re.findall(r'\bid="([^"]+)"', body))
    for a, tab in ANCHORS.items():
        if a not in ids:
            err.append(f'thiếu anchor id="{a}" (tab {tab}) — JS của template bám vào id này')

    dev = body[body.find('id="dev"'):] if 'id="dev"' in body else ''
    h2 = [re.sub(r'<[^>]+>', '', m).strip() for m in re.findall(r'<h2[^>]*>(.*?)</h2>', dev, re.S)]
    for need in DEV_H2:
        if not any(t.startswith(need) for t in h2):
            err.append(f'tab Dev handoff thiếu mục <h2>{need}…</h2>')

    if 'clone-of:' not in body:
        err.append('header thiếu "clone-of: <app-mẫu>" — spec CLONE phải khai báo app mẫu')
    if not re.search(r'clone-delta', body, re.I):
        err.append('tab Tổng quan thiếu bảng khác biệt (clone-delta)')
    if 'CẦN XÁC MINH' not in body:
        err.append('không có nhãn CẦN XÁC MINH nào — đếm ra 0 nghĩa là chưa soi kỹ, không phải đã xong')
    if 'note verify' not in body:
        warn.append('nên dùng <div class="note verify"> cho mỗi CẦN XÁC MINH (đủ 3 phần: cái gì · vì sao · ai trả lời)')

    n = raw.count('FILL')   # đếm trên bản gốc: chỗ cần điền nằm trong comment
    if n:
        warn.append(f'{n} chỗ còn chữ "FILL" trong spec-body.html — nội dung chưa điền xong')
    return err, warn


def gate(app, D):
    """Cổng sườn: in lỗi và thoát nếu spec-body.html không theo khuôn."""
    p = os.path.join(D, 'spec-body.html')
    if not os.path.isfile(p):
        sys.exit(f'Không có {p}\n  Chạy: python {os.path.relpath(__file__)} {app} --init  (chép sườn bắt buộc)')
    body = open(p, encoding='utf8').read()
    err, warn = check_skeleton(body)
    for w in warn:
        print('  ! ' + w)
    if err:
        print(f'\nSƯỜN SPEC CLONE KHÔNG ĐẠT — {p}')
        for e in err:
            print('  ✗ ' + e)
        sys.exit(f'\nKhuôn chuẩn: {os.path.relpath(SKELETON)}\n'
                 'Sửa spec-body.html cho đủ rồi chạy lại. Không build khi sườn còn thiếu.')
    return body


def fx(s):  # sửa chữ bị mojibake cp1252 trong export
    try: return s.encode('cp1252').decode('utf8')
    except Exception: return s


def data_uri(path):
    mt = mimetypes.guess_type(path)[0] or ('image/svg+xml' if path.endswith('.svg') else 'application/octet-stream')
    return f'data:{mt};base64,' + base64.b64encode(open(path, 'rb').read()).decode()


def inline_refs(s, base):
    """Đổi src="ảnh-tương-đối" và url(ảnh) thành data URI để file HTML tự đủ."""
    def rep(m):
        p = os.path.normpath(os.path.join(base, m.group(2)))
        return m.group(1) + data_uri(p) + m.group(3) if os.path.isfile(p) else m.group(0)
    s = re.sub(r'(src=")(?!data:|https?:|#)([^"]+\.(?:png|jpe?g|webp|gif|svg))(")', rep, s)
    return re.sub(r'(url\([\'"]?)(?!data:|https?:)([^)\'"]+\.(?:png|jpe?g|webp|gif|svg))([\'"]?\))', rep, s)


def main(app, mode=None):
    D = os.path.join(app, '03-design')

    if mode == '--init':
        os.makedirs(D, exist_ok=True)
        dst = os.path.join(D, 'spec-body.html')
        if os.path.exists(dst):
            sys.exit(f'{dst} đã có — không ghi đè. Xoá tay nếu muốn làm lại từ sườn.')
        shutil.copyfile(SKELETON, dst)
        return print(f'{dst}: đã chép sườn bắt buộc. Điền mọi chỗ <!-- FILL --> rồi chạy lại không kèm --init.')
    if mode == '--check':
        gate(app, D)
        return print('sườn: đạt')

    body_src = gate(app, D)   # cổng sườn — không đạt thì dừng ở đây
    cfg = json.load(open(os.path.join(D, 'spec.json'), encoding='utf8'))
    BD = os.path.join(app, cfg.get('boards_dir', '03-design/boards'))
    blobs = {k: data_uri(os.path.join(app, v)) for k, v in cfg.get('blobs', {}).items()}

    def parse(name):
        s = open(os.path.join(BD, name + '.dc.html'), encoding='utf8').read()
        hel = re.search(r'<helmet>(.*?)</helmet>', s, re.S)
        css = ''.join(re.findall(r'<style[^>]*>(.*?)</style>', hel.group(1), re.S)) if hel else ''
        body = re.search(r'<x-dc>(.*?)</x-dc>', s, re.S).group(1)
        body = re.sub(r'<helmet>.*?</helmet>', '', body, flags=re.S).strip()
        m = re.search(r"<script[^>]*data-dc-script[^>]*data-props='([^']*)'[^>]*>(.*?)</script>", s, re.S) or \
            re.search(r"<script[^>]*data-props='([^']*)'[^>]*data-dc-script[^>]*>(.*?)</script>", s, re.S)
        props = json.loads(m.group(1))
        body = re.sub(r'/_blob/([0-9a-f]{32})', lambda mm: blobs.get(mm.group(1), mm.group(0)), body)
        if '/_blob/' in body: sys.exit(f'{name}: còn /_blob/ chưa map — thêm id vào "blobs" trong spec.json')
        return {'html': inline_refs(fx(body), BD), 'css': inline_refs(css, BD), 'js': m.group(2).strip(),
                'w': str(props['$preview']['width']), 'h': str(props['$preview']['height'])}

    canvas = json.load(open(os.path.join(BD, 'canvas.json'), encoding='utf8'))
    boards, order = {}, []
    for f, meta in sorted(canvas['boards'].items(), key=lambda kv: (kv[1]['y'], kv[1]['x'])):
        name = f[:-8]
        b = parse(name); b['title'] = fx(meta['title'])
        key = 'DesignSystem' if name == 'DesignTokens' else name
        boards[key] = b; order.append(key)

    desc = {}
    fm = os.path.join(D, 'frame-map.md')
    if os.path.exists(fm):
        for _, nm, vi in re.findall(r'^\| (\d+) \| `(\w+)` \| (.+?) \|$', open(fm, encoding='utf8').read(), re.M):
            desc['DesignSystem' if nm == 'DesignTokens' else nm] = vi
    for k, v in cfg.get('notes', {}).items(): desc[k] = desc.get(k, '') + ' — ' + v

    ads = cfg.get('ads', [])
    if ads:
        rows = ''.join(f'<tr><td>{a}</td><td><code>{H.escape(b)}</code></td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in ads)
        boards['Ads'] = {'title': 'Ad map', 'w': '1200', 'h': str(150 + 46 * len(ads)),
                         'js': 'class Component extends DCLogic { renderVals() { return {}; } }',
                         'html': f'<div class="w"><h1>Ad map · {H.escape(cfg["title"])}</h1><p class="s">RC keys inherited from the reference app. Ad content on emulator is test; placement is real (from RC).</p>'
                                 '<table><tr><th>Type</th><th>RC key</th><th>Artboard</th><th>Rule</th></tr>' + rows + '</table></div>',
                         'css': "body{margin:0}.w{width:1200px;box-sizing:border-box;padding:36px;font-family:'Inter',sans-serif;color:#101828;background:#fff}"
                                "h1{margin:0 0 6px;font-size:28px}.s{color:#667085;margin:0 0 18px}table{width:100%;border-collapse:collapse;font-size:15px}"
                                "th,td{border-bottom:1px solid #EAECF0;padding:10px 12px;text-align:left}th{background:#F2F4F7}code{background:#F2F4F7;padding:2px 6px;border-radius:6px}"}
        order.append('Ads')

    # event đề xuất, sinh tự động từ link giữa các màn
    def snake(n): return re.sub(r'(?<!^)(?=[A-Z])', '_', n).lower()
    def slug(t): return '_'.join(re.sub(r'[^a-z0-9]+', '_', t.lower()).strip('_').split('_')[:3]) or 'icon'
    events = {}
    for n in order:
        if n in ('Ads', 'DesignSystem'): continue
        b, sid = boards[n], snake(n)
        adk = sorted(set(re.findall(r'\b((?:native|banner|reward|inter)_[a-z0-9_]+)', b['html'])))
        ev = [[f'{sid}_view', 'Màn hiện', 'source' + (', ad_key' if adk else ''), 'Log màn' + ('; slot ad: ' + ', '.join(adk) if adk else '')]]
        seen = set()
        for href, inner in re.findall(r'<a href="([A-Za-z0-9]+)\.dc\.html"[^>]*>(.*?)</a>', b['html'], re.S):
            txt = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', inner))).strip()
            name = f'{sid}_{slug(txt) if txt else "icon"}_click'
            if (name, href) in seen: continue
            seen.add((name, href))
            tgt = boards.get('DesignSystem' if href == 'DesignTokens' else href, {}).get('title', href)
            ev.append([name, 'Chạm “' + (txt[:40] or 'icon') + '”', '—', '→ ' + tgt])
        events[n] = ev

    # chuyển màn tự động (splash, loading, toast tự tắt…): {"Board": ["BoardTiếp", ms, "lý do"]}
    auto = {k: v for k, v in cfg.get('auto', {}).items() if k in boards}
    for n, (tgt, ms, why) in auto.items():
        if tgt not in boards: sys.exit(f'auto["{n}"]: không có board "{tgt}"')
        events.setdefault(n, []).append([f'{snake(n)}_auto_next', f'Tự chuyển sau {ms / 1000:g}s — {why}',
                                         'wait_ms', '→ ' + boards[tgt]['title']])

    data = {'boards': boards, 'order': order, 'events': events, 'desc': desc, 'auto': auto,
            'key': cfg.get('key', 'clone-spec-tab'), 'kpis': cfg.get('kpis', [])}
    c = cfg.get('colors', {})
    body = inline_refs(body_src, D)
    out = (open(TPL, encoding='utf8').read()
           .replace('{{TITLE}}', H.escape(cfg['title'] + ' Spec'))
           .replace('{{PRIMARY}}', c.get('primary', '#0FA98A')).replace('{{SOFT}}', c.get('soft', '#E6F6F1')).replace('{{DARK}}', c.get('dark', '#0B8A70'))
           .replace('<!--{{BODY}}-->', body)
           .replace('{{DATA}}', json.dumps(data, ensure_ascii=False).replace('</', '<\\/')))
    dst = os.path.join(app, 'index.html')
    open(dst, 'w', encoding='utf8', newline='\n').write(out)
    print(f'{dst}: {len(order)} board · {sum(map(len, events.values()))} event · {len(out) // 1024} KB')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not 1 <= len(a) <= 2 or (len(a) == 2 and a[1] not in ('--init', '--check')):
        sys.exit(__doc__)
    main(a[0].rstrip('/\\'), a[1] if len(a) == 2 else None)
