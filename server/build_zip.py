#!/usr/bin/env python3
"""Đóng gói mọi spec HTML (kể cả spec CLONE) thành 1 file zip để up hosting.

    python server/build_zip.py        → dist/research-apps-YYYYMMDD-HHMM.zip

Lấy: index.html + research-index.html + assets/ + mọi file local mà các trang HTML trỏ tới (src/href, đi đệ quy).
"""
import datetime, os, re, zipfile
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

REF = re.compile(r'''(?:src|href)\s*=\s*["']([^"'#?]+)''', re.I)
CSSURL = re.compile(r'''url\(\s*["']?([^"')#?]+)''', re.I)

files, seen, queue = set(), set(), ['index.html', 'research-index.html']
for d, _, fs in os.walk('assets'):
    files.update(os.path.join(d, f).replace(os.sep, '/') for f in fs)
while queue:
    p = queue.pop()
    if p in seen or not os.path.isfile(p): continue
    seen.add(p); files.add(p)
    if not p.endswith(('.html', '.css')): continue
    s = open(p, encoding='utf8', errors='ignore').read()
    for ref in REF.findall(s) + CSSURL.findall(s):
        ref = unquote(ref.strip())
        if not ref or re.match(r'^(?:[a-z]+:|//|\$\{)', ref, re.I): continue
        q = os.path.normpath(os.path.join(os.path.dirname(p), ref)).replace(os.sep, '/')
        if os.path.isdir(q): q += '/index.html'
        if not q.startswith('..'): queue.append(q)

os.makedirs('dist', exist_ok=True)
out = f'dist/research-apps-{datetime.datetime.now():%Y%m%d-%H%M}.zip'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for p in sorted(files):
        z.write(p, p)
apps = sorted({p.split('/')[1] for p in files if p.startswith('apps/')})
print(f'{out}: {len(files)} file · {os.path.getsize(out) // 1024} KB')
print('app có trong zip:', ', '.join(apps))
