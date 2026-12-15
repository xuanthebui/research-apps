#!/usr/bin/env python3
"""Xuất artboard của spec CLONE ra HTML "nhập thẳng vào Figma được".

Figma không tự đọc HTML; plugin **html.to.design** mới là thứ đọc. Plugin nhận .html rời
và cả .zip chứa nhiều trang — mỗi trang thành một frame Figma sửa được. Điều kiện để nhập
đúng: HTML phải **tự chứa** (ảnh là data URI, không link ngoài) và **không nằm trong shadow
DOM** — file spec `index.html` gắn artboard vào shadow DOM nên plugin không nhìn thấy; vì vậy
bộ xuất này dựng lại từ nguồn `03-design/boards/*.dc.html` thành DOM phẳng.

Đầu ra (mặc định `apps/<app>/05-export/figma/`):
    <app>-figma.html        TẤT CẢ artboard trong MỘT file (ảnh trùng gom thành biến CSS,
                            CSS giống nhau nhúng một lần) — nhập một phát ra cả canvas
    boards/NN-Tên.html      mỗi artboard một file, kích thước đúng 390×844 (hoặc w×h khai báo)
    <app>-figma.zip         zip của thư mục boards/ — kéo thẳng vào tab File của plugin
    README.txt              các bước nhập

    python .claude/skills/html-to-figma/tools/export_figma_html.py apps/<app>
"""
import json, os, re, shutil, sys, zipfile

sys.path.insert(0, os.path.join('.claude', 'skills', 'clone-spec', 'template'))
import build_clone_spec as B                      # dùng lại data_uri / inline_refs của bộ build

for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding='utf-8')
    except Exception: pass

IMG_RE = re.compile(r'<img\b([^>]*)>', re.S)
ATTR_RE = re.compile(r'(\w[\w-]*)\s*=\s*"([^"]*)"')

FONT = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">')

# Board có biến trạng thái ({{...}}) — chốt sẵn trạng thái mặc định để xuất ra tĩnh.
ON = ('border:2px solid transparent;background:linear-gradient(#fff,#fff) padding-box,'
      'linear-gradient(90deg,#FFB67D,#FF43A5) border-box;box-shadow:0 4px 12px rgba(255,67,165,.28)')
OFF = 'border:2px solid var(--line);background:#fff;box-shadow:0 4px 14px rgba(255,141,226,.08)'
VARS = {'wSt': OFF, 'ySt': ON, 'wTx': 'color:#4B4560;font-weight:400', 'yTx': 'color:#161320;font-weight:700',
        'pickW': '', 'pickY': ''}


def load(bd, name, blobs):
    s = open(os.path.join(bd, name + '.dc.html'), encoding='utf8').read()
    hel = re.search(r'<helmet>(.*?)</helmet>', s, re.S)
    css = ''.join(re.findall(r'<style[^>]*>(.*?)</style>', hel.group(1), re.S)) if hel else ''
    html = re.search(r'<x-dc>(.*?)</x-dc>', s, re.S).group(1)
    props = json.loads(re.search(r"data-props='([^']*)'", s).group(1))
    html = re.sub(r'/_blob/([0-9a-f]{32})', lambda m: blobs.get(m.group(1), m.group(0)), html)
    html = re.sub(r'\{\{(\w+)\}\}', lambda m: VARS.get(m.group(1), ''), html)
    html = html.replace('onclick=""', '')
    html = re.sub(r'href="(\w+)\.dc\.html"', r'href="\1.html"', html)      # link giữa các trang trong zip
    html, css = B.inline_refs(html, bd), B.inline_refs(css, bd)
    return (convert_html_images(html), convert_css_images(css),
            props['$preview']['width'], props['$preview']['height'])


def convert_css_images(css):
    return re.sub(r'url\((data:image/[^)\'"]+)\)', lambda m: f'url({to_figma_image(m.group(1))})', css)


def convert_html_images(html):
    """Đổi định dạng ảnh trong <img> sang PNG/JPEG, thu theo kích thước hiển thị."""
    def rep(m):
        at = dict(ATTR_RE.findall(m.group(1)))
        src = at.get('src', '')
        if not src.startswith('data:image'):
            return m.group(0)
        st = at.get('style', '')
        w = re.search(r'(?:^|;)\s*width:\s*([\d.]+)px', st)
        h = re.search(r'(?:^|;)\s*height:\s*([\d.]+)px', st)
        nat = natural_size(src)
        disp = None
        if w and h:
            disp = (float(w.group(1)), float(h.group(1)))
        elif nat and (w or h):
            nw, nh = nat
            disp = ((float(w.group(1)), float(w.group(1)) * nh / nw) if w
                    else (float(h.group(1)) * nw / nh, float(h.group(1))))
        return m.group(0).replace(src, to_figma_image(src, disp))
    # <img src> và cả ảnh nền viết thẳng trong style="background-image:url(…)"
    return convert_css_images(IMG_RE.sub(rep, html))


def page(title, css, html, w, h):
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<title>{title}</title>{FONT}<style>\n'
            f'html,body{{margin:0;padding:0;background:#fff}}body{{width:{w}px;height:{h}px;overflow:hidden}}\n'
            f'{css}\n</style></head><body>\n{html}\n</body></html>\n')




def natural_size(uri):
    """Kích thước gốc của ảnh trong data URI; None nếu không đọc được (giữ nguyên <img> cho an toàn)."""
    import base64, io
    head, _, payload = uri.partition(',')
    try:
        raw = base64.b64decode(payload) if ';base64' in head else payload.encode()
        if 'svg+xml' in head:
            txt = raw.decode('utf8', 'ignore')
            vb = re.search(r'viewBox="[\d.\s-]*?([\d.]+)[\s,]+([\d.]+)"', txt)
            return (float(vb.group(1)), float(vb.group(2))) if vb else None
        from PIL import Image
        return Image.open(io.BytesIO(raw)).size
    except Exception:
        return None


def to_figma_image(uri, disp=None, _cache={}):
    """WebP → PNG/JPEG. Figma KHÔNG đọc được WebP: để nguyên là ảnh vỡ hết khi nhập.

    Ảnh có kênh trong suốt → PNG, ảnh đặc → JPEG. Thu về đúng 2× kích thước hiển thị để file
    không phình (PNG nặng hơn WebP nhiều).
    """
    import base64, io
    head = uri.split(',', 1)[0]
    if 'svg+xml' in head:
        return uri
    key = (uri, disp)
    if key in _cache:
        return _cache[key]
    from PIL import Image
    raw = base64.b64decode(uri.split(',', 1)[1])
    try:
        im = Image.open(io.BytesIO(raw))
        im.load()
    except Exception:
        return uri
    if disp:
        tw, th = min(im.width, int(disp[0] * 2) or 1), min(im.height, int(disp[1] * 2) or 1)
        if (tw, th) != im.size and tw > 0 and th > 0:
            im = im.resize((tw, th), Image.LANCZOS)
    elif max(im.size) > 1200:                     # ảnh nền trong CSS: chặn trần cho khỏi phình
        im.thumbnail((1200, 1200), Image.LANCZOS)
    buf = io.BytesIO()
    alpha = im.mode in ('RGBA', 'LA', 'P') and (im.convert('RGBA').getchannel('A').getextrema()[0] < 255)
    if alpha:
        im.convert('RGBA').save(buf, 'PNG', optimize=True)
        mime = 'png'
    else:
        im.convert('RGB').save(buf, 'JPEG', quality=86, optimize=True, progressive=True)
        mime = 'jpeg'
    # luôn trả về bản PNG/JPEG kể cả khi nặng hơn WebP — Figma không đọc được WebP
    _cache[key] = f'data:image/{mime};base64,' + base64.b64encode(buf.getvalue()).decode()
    return _cache[key]


def dedupe_images(items):
    """Gom ảnh trùng nhau thành biến CSS dùng chung — 1 lần base64 thay vì lặp ở mọi board.

    `<img>` đổi thành `<span class="figimg">` có `background-image:var(--imN)`. Ba luật giữ cho
    ảnh không nhảy chỗ / méo khi nhập Figma:

    1. **Không ghi đè kích thước do CSS quyết định.** Kích thước gốc của ảnh (vai trò "intrinsic size"
       của `<img>`) nằm ở một class riêng `.fiN` đặt *trước* CSS của board, độ ưu tiên thấp hơn — nên
       luật nào của board có nói kích thước thì luật đó thắng, không nói thì ảnh tự co theo ảnh gốc.
       Bản cũ ghi thẳng vào `style=""` → cờ ngôn ngữ 512×512 đè luật `.lrow .fl img{width:32px}`,
       tràn ra ngoài thẻ; style chỉ khai một chiều (`width:50%`) thì chiều kia suy từ `aspect-ratio`.
    2. **Selector `img` vẫn trúng.** `scope()` nhân đôi mọi selector có `img` thành `.figimg`,
       nếu không thì `.sec img{24px}` · `.card img.st{74%}` mất tác dụng ngay khi đổi thẻ.
    3. **`object-fit` dịch sang `background-size`** (contain/cover/fill) — nền không có object-fit,
       để mặc định `100% 100%` là ảnh bị kéo méo.
    """
    ids, order, sizes = {}, [], {}

    def uid(uri):
        if uri not in ids:
            ids[uri] = f'--im{len(ids) + 1}'
            order.append(uri)
        return ids[uri]

    def fix_css(css):
        return re.sub(r'url\((data:image/[^)\'"]+)\)', lambda m: f'var({uid(m.group(1))})', css)

    def fix_html(html):
        def rep(m):
            at = dict(ATTR_RE.findall(m.group(1)))
            src = at.get('src', '')
            if not src.startswith('data:image'):
                return m.group(0)
            st, cls = at.get('style', ''), at.get('class', '')
            has_w = re.search(r'(?:^|;)\s*width\s*:', st) is not None
            has_h = re.search(r'(?:^|;)\s*height\s*:', st) is not None
            nat = natural_size(src)
            if not (has_w and has_h) and not nat:
                return m.group(0)            # không đọc được kích thước → để nguyên <img>
            var = uid(src)
            if nat:
                sizes[var] = nat
                if has_w and not has_h:      # style khai 1 chiều → chiều kia suy từ tỉ lệ ảnh
                    st += f';height:auto;aspect-ratio:{nat[0]:g}/{nat[1]:g}'
                elif has_h and not has_w:
                    st += f';width:auto;aspect-ratio:{nat[0]:g}/{nat[1]:g}'
            st = of2bg(st)
            st += f';background-image:var({var})'
            keep = ' '.join(f'{k}="{v}"' for k, v in at.items() if k not in ('src', 'style', 'alt', 'class'))
            cl = ' '.join(x for x in ('figimg', 'fi' + var[5:], cls) if x)
            return f'<span class="{cl}" {keep} style="{st.lstrip(";")}"></span>'.replace('  ', ' ')
        return IMG_RE.sub(rep, html)

    out = [(fix_html(h), fix_css(c), w, hh) for h, c, w, hh in items]
    root = (':root{' + ''.join(f'{ids[u]}:url({u});' for u in order) + '}\n'
            # kích thước gốc từng ảnh — độ ưu tiên (0,1,0), luôn thua CSS board đã được scope
            + ''.join(f'.fi{ids[u][5:]}{{width:{sizes[ids[u]][0]:g}px;height:{sizes[ids[u]][1]:g}px}}'
                      for u in order if ids[u] in sizes))
    return out, root, len(order)


COLS = 4            # số artboard mỗi hàng trong một nhóm
OF_BG = {'contain': 'contain', 'cover': 'cover', 'fill': '100% 100%', 'none': 'auto', 'scale-down': 'contain'}
IMG_SEL = re.compile(r'(?<![\w.#\-])img(?![\w\-])')


def of2bg(decls):
    """Thêm `background-size`/`background-position` tương đương cho mỗi `object-fit` trong khai báo.

    `<img>` thành `<span>` có ảnh nền → `object-fit` hết tác dụng; không dịch thì ảnh `contain`
    (sticker trong ô vuông, cờ tròn) bị kéo giãn méo.
    """
    def rep(m):
        bs = OF_BG.get(m.group(1))
        return m.group(0) if not bs else f'{m.group(0)};background-size:{bs};background-position:center'
    return re.sub(r'object-fit\s*:\s*([a-z-]+)', rep, decls)


def scope(css, sid, pre='#', img_alias=None):
    """Giới hạn CSS vào một vùng (`#id` hoặc `.class`) để gộp nhiều board vào một trang không đè nhau.

    `img_alias` (ví dụ `.figimg`): nhân đôi mọi selector có `img` sang alias đó, vì file gộp đã đổi
    `<img>` thành `<span class="figimg">` để gom ảnh trùng — không nhân đôi thì mất hết luật kích thước.
    """
    out, i = [], 0
    while i < len(css):
        m = re.search(r'[{};]', css[i:])
        if not m:
            out.append(css[i:]); break
        j = i + m.start()
        head, ch = css[i:j], css[j]
        if ch != '{':
            out.append(css[i:j + 1]); i = j + 1; continue
        depth, k = 1, j + 1
        while k < len(css) and depth:
            depth += (css[k] == '{') - (css[k] == '}')
            k += 1
        body, selector = css[j + 1:k - 1], head.strip()
        if selector.startswith('@keyframes'):
            out.append(f'{head}{{{body}}}')                       # keyframes dùng chung, giữ nguyên
        elif selector.startswith('@'):
            out.append(f'{head}{{{scope(body, sid, pre, img_alias)}}}')   # @media… → lồng vào
        else:
            parts = []
            for q in selector.split(','):
                q = q.strip()
                if not q:
                    continue
                q = f'{pre}{sid}{q}' if q.startswith(':') else f'{pre}{sid} {q}'
                parts.append(q)
                if img_alias and IMG_SEL.search(q):
                    parts.append(IMG_SEL.sub(img_alias, q))
            out.append(f'{", ".join(parts)}{{{of2bg(body) if img_alias else body}}}')
        i = k
    return ''.join(out)


def main(app):
    D = os.path.join(app, '03-design')
    cfg = json.load(open(os.path.join(D, 'spec.json'), encoding='utf8'))
    BD = os.path.join(app, cfg.get('boards_dir', '03-design/boards'))
    blobs = {k: B.data_uri(os.path.join(app, v)) for k, v in cfg.get('blobs', {}).items()}
    canvas = json.load(open(os.path.join(BD, 'canvas.json'), encoding='utf8'))

    out = os.path.join(app, '05-export', 'figma')
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, 'boards'), exist_ok=True)

    order = sorted(canvas['boards'].items(), key=lambda kv: (kv[1]['y'], kv[1]['x']))
    # board phụ chỉ dành cho bản xuất Figma (không nằm trong canvas → spec 8 tab không đổi)
    extra = cfg.get('figma_extra') or {}
    order += [(b['name'] + '.dc.html', {'title': b['title']}) for b in extra.get('boards', [])]
    boards = []
    for n, (f, meta) in enumerate(order, 1):
        name = f[:-8]
        html, css, w, h = load(BD, name, blobs)
        boards.append((name, meta['title'], html, css, w, h))
        open(os.path.join(out, 'boards', f'{n:02d}-{name}.html'), 'w', encoding='utf8', newline='\n').write(
            page(f'{n:02d} {meta["title"]}', css, html, w, h))

    # ── một file duy nhất: ảnh trùng gom thành biến CSS, bộ CSS giống nhau chỉ nhúng một lần
    items, root, nimg = dedupe_images([(h, c, w, hh) for _, _, h, c, w, hh in boards])
    sheets, cells = {}, {}
    for n, ((name, title, _, _, _, _), (html, css, w, h)) in enumerate(zip(boards, items), 1):
        if css not in sheets:
            sheets[css] = f'css{len(sheets) + 1}'
        cls = sheets[css]
        cells[name] = (f'<figure style="margin:0"><figcaption style="font:600 13px/1.6 Inter,sans-serif;color:#475467;'
                       f'margin-bottom:8px">{n:02d} · {title}</figcaption>'
                       f'<div class="{cls}" id="b{n:02d}" style="width:{w}px;height:{h}px;overflow:hidden;'
                       f'position:relative;background:#fff">{html}</div></figure>')
    styles = []
    for i, (css, cls) in enumerate(sheets.items()):
        s = scope(css, cls, pre='.', img_alias='.figimg')
        if i:                                     # keyframes giống nhau — chỉ giữ bộ đầu
            s = re.sub(r'@keyframes [^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}', '', s)
        styles.append(s)

    # ── chia nhóm theo luồng: mỗi nhóm một <section> có tiêu đề → nhập Figma ra frame lồng, dễ dò màn
    body_html, used = [], set()
    groups = list(cfg.get('figma_sections', []))
    if extra.get('boards'):
        groups.append({'name': extra.get('section', 'Layout quảng cáo'), 'unit': 'layout',
                       'boards': [b['name'] for b in extra['boards']]})
    for grp in groups + [{'name': 'Khác', 'boards': [b for b in cells if b not in used]}]:
        inside = [cells[b] for b in grp['boards'] if b in cells and b not in used]
        used.update(grp['boards'])
        if not inside:
            continue
        body_html.append(f'<section><h2>{grp["name"]} · {len(inside)} {grp.get("unit", "màn")}</h2>'
                         f'<div class="row">{"".join(inside)}</div></section>')
    miss = [b for b in cells if b not in used]
    if miss:
        print('  ! chưa xếp nhóm (spec.json → figma_sections):', ', '.join(miss))

    allp = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<title>{cfg["title"]} — artboards</title>{FONT}'
            '<style>html,body{margin:0;background:#F2F4F7}'
            'body{padding:64px;display:flex;flex-direction:column;gap:120px;align-items:flex-start}\n'
            # section để trong suốt: nhập Figma ra frame không nền, không che artboard bên dưới
            'section{display:flex;flex-direction:column;gap:32px;background:transparent}\n'
            'h2{margin:0;font:700 24px/1.3 Inter,sans-serif;color:#101828}\n'
            # lưới 4 cột cố định: không phụ thuộc bề rộng cửa sổ lúc nhập, nhóm nào cũng xếp giống nhau
            f'.row{{display:grid;grid-template-columns:repeat({COLS},auto);gap:88px 72px;'
            'align-items:start;justify-items:start}\n'
            '.figimg{display:inline-block;background-repeat:no-repeat;background-size:100% 100%;'
            'background-position:center}\n'
            + root + '\n' + '\n'.join(styles) + '</style></head><body>\n'
            + '\n'.join(body_html) + '\n</body></html>\n')
    single = os.path.join(out, os.path.basename(app) + '-figma.html')
    open(single, 'w', encoding='utf8', newline='\n').write(allp)
    print(f'  file gộp: {len(sheets)} bộ CSS · {nimg} ảnh duy nhất')

    zp = os.path.join(out, os.path.basename(app) + '-figma.zip')
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for fn in sorted(os.listdir(os.path.join(out, 'boards'))):
            z.write(os.path.join(out, 'boards', fn), fn)

    open(os.path.join(out, 'README.txt'), 'w', encoding='utf8', newline='\n').write(
        'Nhập artboard vào Figma\n'
        '=======================\n'
        '1. Mở Figma → Plugins → "html.to.design" (by divRIOTS) → tab File.\n'
        f'2. Kéo {os.path.basename(zp)} vào ô thả: mọi trang trong zip được nhập, mỗi artboard một frame.\n'
        '   • Cần ít frame hơn thì kéo từng file trong boards/.\n'
        '   • Muốn cả canvas trong MỘT lần nhập thì kéo all-boards.html (nặng hơn, Figma xử lý lâu hơn).\n'
        '3. Font: artboard dùng Inter. Cài Inter trên máy (hoặc để Figma thay font) trước khi nhập '
        'thì chữ mới khớp.\n\n'
        'Mọi ảnh đã nhúng sẵn dạng data URI nên không cần mạng và không mất ảnh khi nhập.\n'
        'File sinh tự động bằng skill html-to-figma (tools/export_figma_html.py) — sửa artboard ở 03-design/boards/ rồi chạy lại,\n'
        'đừng sửa tay trong thư mục này.\n')

    mb = os.path.getsize(zp) / 1e6
    print(f'{out}: {len(order)} artboard · zip {mb:.1f} MB · 1 file {os.path.getsize(single) / 1e6:.1f} MB')


if __name__ == '__main__':
    main((sys.argv[1] if len(sys.argv) > 1 else 'apps/sticker-maker-clone').rstrip('/\\'))
