#!/usr/bin/env python3
"""Check all local references and fail closed on anything resembling raw protected data."""
from bs4 import BeautifulSoup as B
from pathlib import Path
from urllib.parse import urlsplit,unquote
import json,re
root=Path(__file__).resolve().parents[1]
out=root/'dist'
manifest=json.loads((root/'content/manifest.json').read_text())
assert all(route in manifest for route in ['/', '/syllabus/', '/spring-2026-calendar/', '/readings/'])
assert len(manifest)>140 and (out/'search-index.json').exists()
bad=[]
for f in out.rglob('*'):
    if not f.is_file():continue
    if f.suffix.lower() in {'.xml','.pdf','.wav','.mp3','.docx','.xlsx','.zip'}:bad.append(f.name)
    if f.suffix!='.html':continue
    s=B(f.read_text(),'lxml')
    if s.select('a[href^="https://scienceauthority.wordpress.com/readings"]'):
        bad.append(f'{f.relative_to(out)} still links to the WordPress readings gate')
    if s.select_one('form[action*=postpass], .post-password-form, script:not([src]), #comments'):bad.append(str(f))
    if re.search(r'@@BASE@@|required code is|post_password|password-hint|spring-2020-roster', f.read_text(), re.I):bad.append(str(f))
    for n in s.select('[href],[src],[poster],form[action]'):
        for k in ['href','src','poster','action']:
            if not n.get(k):continue
            z=urlsplit(n[k])
            if z.scheme or z.netloc or not z.path:continue
            path=f.parent/unquote(z.path)
            if not (path/'index.html' if path.is_dir() else path).is_file():bad.append(f'{f.relative_to(out)} {k} {n[k]}')
assert not bad, '\n'.join(bad[:50])
readings=B((out/'readings/index.html').read_text(),'lxml')
pdf_links=[a['href'] for a in readings.select('.reading-citations a') if a.get_text()=='[PDF]']
private_prefix='https://github.com/gregconradismith/science-and-authority-blog-private/blob/main/docs/'
assert len(pdf_links)>=60, 'Readings bibliography is missing private PDF links'
assert all(url.startswith(private_prefix) and url.endswith('.pdf') for url in pdf_links), 'Every reading PDF must stay in the private companion'
assert readings.select_one('a[href$="readings/"][aria-current="page"]'), 'Readings menu must identify the current page'
print(f'Checked every rendered HTML route and local file reference; no protected files in output.')
