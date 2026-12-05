#!/usr/bin/env python3
"""Build portable static pages from the editable WordPress-theme HTML snapshots."""
from pathlib import Path
import argparse,json,re,shutil
from bs4 import BeautifulSoup as B

parser=argparse.ArgumentParser()
parser.add_argument('--output',default='dist')
a=parser.parse_args()
root=Path(__file__).resolve().parents[1]
out=root/a.output
out.mkdir(parents=True,exist_ok=True)
manifest=json.loads((root/'content/manifest.json').read_text())
shutil.copytree(root/'theme',out,dirs_exist_ok=True)
def render(route,text):
    layers=route.strip('/').count('/')+1 if route.strip('/') else 0
    dest=out/route.strip('/')/'index.html'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(text.replace('@@BASE@@','../'*layers or './'),'utf8')
index=[]
for route,entry in manifest.items():
    src=(root/'content'/entry['source']).read_text()
    render(route,src)
    if entry['type']!='archive':
        b=B(src,'lxml')
        texts=' '.join(n.get_text(' ',strip=True) for n in b.select('#main .entry-content, #main .entry-header, #main .entry-summary'))
        index.append({'title':entry['title'],'route':route.lstrip('/'),'text':texts})
(out/'search-index.json').write_text(json.dumps(index,ensure_ascii=False,separators=(',',':')),'utf8')
s=B((root/'content'/manifest['/']['source']).read_text(),'lxml')
s.title.string='Search | APSC 453 Science & Authority'
for t in s.select('link[rel=canonical]'):t.decompose()
s.select_one('#main').clear()
s.select_one('#main').append(B('<article class="page"><header class="entry-header"><h1 class="entry-title">Search Science &amp; Authority</h1></header><div class="entry-content"><form action="./" method="get"><label>Search <input type="search" name="s" required></label> <button>Search</button></form><div id="local-search-results" aria-live="polite"></div><noscript>Search requires JavaScript. The course menu is still available.</noscript></div></article>','html.parser'))
render('/search/',str(s))
(out/'.nojekyll').write_text('')
print(f'Built {len(manifest)+1} routes, {len(index)} searchable pages and posts.')
