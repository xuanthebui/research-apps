#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""md2xlsx — bien moi bang Markdown trong mot file .md thanh workbook Excel.

    python md2xlsx.py <input.md> <output.xlsx>

Quy tac (theo chuan assets/spec-export.js):
  - Bang co CUNG chu ky cot duoc gom vao mot sheet, them cot `Muc` ghi section goc.
  - Moi sheet co AutoFilter + freeze panes B3.
  - Header xanh dam chu trang, ten bang xanh la, cot `Muc` xam, zebra nhat.
"""
import os
import re
import sys
from collections import OrderedDict

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

try:  # Windows console mac dinh cp1252 -> vo khi in tieng Viet
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


HDR = PatternFill("solid", fgColor="0B5394")
TBL = PatternFill("solid", fgColor="D9EAD3")
SEC = PatternFill("solid", fgColor="EFEFEF")
ZEB = PatternFill("solid", fgColor="F7FAFD")


def parse(md):
    """-> [(section, caption, headers, rows)]"""
    lines = md.splitlines()
    out, section, caption = [], "", ""
    i = 0
    while i < len(lines):
        ln = lines[i]
        h = re.match(r"^(#{1,6})\s+(.*)", ln)
        if h:
            section = re.sub(r"[`*]", "", h.group(2)).strip()
            caption = ""
            i += 1
            continue
        if re.match(r"^\s*\*\*[^*]+\*\*\s*$", ln):
            caption = re.sub(r"[*]", "", ln).strip()
            i += 1
            continue
        if ln.lstrip().startswith("|") and i + 1 < len(lines) and \
                re.match(r"^\s*\|[\s:\-|]+\|\s*$", lines[i + 1]):
            def cells(s):
                return [c.strip() for c in s.strip().strip("|").split("|")]
            headers = cells(ln)
            i += 2
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                r = cells(lines[i])
                r += [""] * (len(headers) - len(r))
                rows.append(r[:len(headers)])
                i += 1
            if rows:
                out.append((section, caption, headers, rows))
            continue
        i += 1
    return out


def clean(v):
    v = re.sub(r"<br\s*/?>", "\n", v)
    v = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", v)
    v = v.replace("\\|", "|")
    return re.sub(r"[`*]", "", v).strip()


def safe(name, used):
    n = re.sub(r"[\\/*?:\[\]]", "-", name).strip() or "Bang"
    n = n[:28]
    base, k = n, 2
    while n in used:
        n = "%s %d" % (base[:25], k)
        k += 1
    used.add(n)
    return n


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8") as f:
        tables = parse(f.read())
    if not tables:
        print("Khong tim thay bang Markdown nao trong %s" % src)
        return 1

    groups = OrderedDict()
    for section, caption, headers, rows in tables:
        key = "|".join(headers)
        groups.setdefault(key, {"headers": headers, "items": []})
        groups[key]["items"].append((section, caption, rows))

    wb = Workbook()
    wb.remove(wb.active)
    used = set()
    for g in groups.values():
        headers, items = g["headers"], g["items"]
        title = items[0][1] or items[0][0] or "Bang"
        ws = wb.create_sheet(safe(title, used))
        ws.cell(1, 1, title).font = Font(bold=True, size=12)
        ws.cell(1, 1).fill = TBL
        cols = ["Muc"] + headers
        for c, h in enumerate(cols, 1):
            cell = ws.cell(2, c, h)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = HDR
            cell.alignment = Alignment(vertical="center", wrap_text=True)
        r = 3
        for section, caption, rows in items:
            label = caption or section
            for row in rows:
                ws.cell(r, 1, label).fill = SEC
                for c, v in enumerate(row, 2):
                    cell = ws.cell(r, c, clean(v))
                    cell.alignment = Alignment(vertical="top", wrap_text=True)
                    if r % 2:
                        cell.fill = ZEB
                r += 1
        ws.freeze_panes = "B3"
        ws.auto_filter.ref = "A2:%s%d" % (get_column_letter(len(cols)), r - 1)
        for c in range(1, len(cols) + 1):
            width = max([len(str(ws.cell(rr, c).value or "")) for rr in range(2, min(r, 200))] + [10])
            ws.column_dimensions[get_column_letter(c)].width = min(max(width + 2, 12), 58)

    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    wb.save(dst)
    print("Da ghi %s — %d sheet tu %d bang" % (dst, len(groups), len(tables)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
