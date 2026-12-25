#!/usr/bin/env python3
"""Fail CI if any local file reference is broken or an obvious placeholder ships.
Catches the classes of bug that shipped before: a Download button pointing at a
missing .xlsx, and a github.com/YOUR-HANDLE placeholder."""
import re, os, glob, sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

errors=[]
html=sorted(glob.glob('*.html') + glob.glob('projects/**/index.html', recursive=True) + glob.glob('essays/*/index.html') + glob.glob('minute/index.html'))
for f in html:
    c=open(f,encoding='utf-8').read()
    # 1) local file references must exist
    for m in re.finditer(r'(?:href|src|poster)="([^"]+)"', c):
        u=m.group(1)
        if u.startswith(('http://','https://','//','#','mailto:','tel:','javascript:','data:')) or u.strip()=='' or '{{' in u:
            continue
        path = unquote(urlsplit(u).path)
        target = Path(path.lstrip('/')) if path.startswith('/') else Path(f).parent / path
        if target.is_dir():
            target /= 'index.html'
        if not target.is_file():
            errors.append(f"{f}: broken link -> {u}  (file not found)")
    # 2) obvious placeholders that must never ship
    for pat in ['YOUR-HANDLE','yourusername','your-handle','REPLACE_ME','REPLACEME','lorem ipsum','TODO:','FIXME','your-email@','placeholder.com','example-user']:
        if pat.lower() in c.lower():
            errors.append(f"{f}: placeholder text present -> {pat!r}")

# 3) local files referenced from the page's data file (resume, models, images)
data='assets/js/portfolio-data.js'
if os.path.exists(data):
    d=open(data,encoding='utf-8').read()
    for m in re.finditer(r"['\"]([\w./-]+\.(?:pdf|docx|xlsx|jpg|jpeg|png|webp|svg|gif|mp4|webm))['\"]", d):
        u=m.group(1)
        if not u.startswith(('http','//')) and not os.path.exists(u):
            errors.append(f"{data}: broken link -> {u}  (file not found)")

if errors:
    print("BROKEN LINK / PLACEHOLDER CHECK FAILED:")
    for e in errors: print("  -", e)
    sys.exit(1)
print(f"Site check OK — {len(html)} pages, all local links resolve, no placeholders.")
