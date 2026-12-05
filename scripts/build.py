#!/usr/bin/env python3
"""Build portable static pages from the editable WordPress-theme HTML snapshots."""
from pathlib import Path
import argparse,json,re,shutil
from bs4 import BeautifulSoup as B
from connections import render_connections

parser=argparse.ArgumentParser()
parser.add_argument('--output',default='dist')
a=parser.parse_args()
root=Path(__file__).resolve().parents[1]
out=root/a.output
out.mkdir(parents=True,exist_ok=True)
manifest=json.loads((root/'content/manifest.json').read_text())
calendar_policy=json.loads((root/'content/calendar-policy.json').read_text())
legacy_aliases=json.loads((root/'content/legacy-link-aliases.json').read_text())
shutil.copytree(root/'theme',out,dirs_exist_ok=True)
def add_connections_navigation(route,soup):
    resources=soup.select_one('#primary-menu a[href="@@BASE@@resources/"]')
    if resources is None:
        raise ValueError(f'Resources menu missing on {route}')
    parent=resources.parent
    submenu=parent.find('ul',recursive=False)
    if submenu is None:
        raise ValueError(f'Resources submenu missing on {route}')
    item=submenu.select_one('a[href="@@BASE@@connections/"]')
    if item is None:
        li=soup.new_tag('li',id='menu-item-connections')
        li['class']=['menu-item','menu-item-type-custom','menu-item-object-custom']
        item=soup.new_tag('a',href='@@BASE@@connections/')
        item.string='Connections'
        li.append(item)
        readings=submenu.select_one('a[href="@@BASE@@readings/"]')
        if readings is not None:
            readings.parent.insert_after(li)
        else:
            submenu.append(li)
    if route.startswith('/connections/'):
        parent['class']=list(dict.fromkeys(parent.get('class',[])+['current-menu-ancestor']))
        state='current-menu-item' if route=='/connections/' else 'current-menu-ancestor'
        item.parent['class']=list(dict.fromkeys(item.parent.get('class',[])+[state]))
        if route=='/connections/':
            item['aria-current']='page'
    if route=='/resources/':
        body=soup.select_one('#main .entry-content')
        if body is not None and body.select_one('#connections-introduction') is None:
            intro=B('<p id="connections-introduction"><a href="@@BASE@@connections/">Connections</a>: new readings and other material, with notes on where they fit in the course.</p>','html.parser')
            body.insert(0,intro)

def render(route,text):
    soup=B(text,'lxml')
    # Keep the archived snapshots intact; update only reviewed live destinations.
    for link in soup.select('a[href]'):
        if link['href'] in legacy_aliases:
            link['href']=legacy_aliases[link['href']]
    # A copied Follow widget cannot subscribe visitors to this static site.
    for widget in soup.select('.widget_follow_button_widget, .widget_blog_subscription, .wp-block-jetpack-subscriptions'):
        widget.decompose()
    credit=soup.select_one('#colophon .site-info')
    if credit is not None:
        credit.clear()
        author=soup.new_tag('a',href='https://gregconradismith.github.io/')
        author.string='Greg Conradi Smith'
        credit.append(author)
        credit.append(' · William & Mary')
    add_connections_navigation(route,soup)
    layers=route.strip('/').count('/')+1 if route.strip('/') else 0
    dest=out/route.strip('/')/'index.html'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(str(soup).replace('@@BASE@@','../'*layers or './'),'utf8')
    return soup

pages={route:{**entry,'html':(root/'content'/entry['source']).read_text()} for route,entry in manifest.items()}
pages.update(render_connections(root,manifest))
index=[]
for route,entry in pages.items():
    b=render(route,entry['html'])
    if entry['type']!='archive':
        texts=' '.join(n.get_text(' ',strip=True) for n in b.select('#main .entry-content, #main .entry-header, #main .entry-summary'))
        index.append({'title':entry['title'],'route':route.lstrip('/'),'text':texts})
(out/'search-index.json').write_text(json.dumps(index,ensure_ascii=False,separators=(',',':')),'utf8')
s=B((root/'content'/manifest['/']['source']).read_text(),'lxml')
s.title.string='Search | APSC 453 Science & Authority'
for t in s.select('link[rel=canonical]'):t.decompose()
s.select_one('#main').clear()
s.select_one('#main').append(B('<article class="page"><header class="entry-header"><h1 class="entry-title">Search Science &amp; Authority</h1></header><div class="entry-content"><form action="./" method="get"><label>Search <input type="search" name="s" required></label> <button>Search</button></form><div id="local-search-results" aria-live="polite"></div><noscript>Search requires JavaScript. The course menu is still available.</noscript></div></article>','html.parser'))
render('/search/',str(s))
# Old calendar URLs are unindexed redirects, never copies of historical schedules.
for entry in calendar_policy['retired']:
    route=entry['path']
    layers=route.strip('/').count('/')+1
    target='../'*layers+calendar_policy['current'].lstrip('/')
    canonical='https://gregconradismith.github.io/science-and-authority-blog'+calendar_policy['current']
    redirect='<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url='+target+'"><link rel="canonical" href="'+canonical+'"><title>Current course calendar</title></head><body><p>Only the current calendar is maintained. <a href="'+target+'">Open the Spring 2026 calendar</a>.</p></body></html>'
    dest=out/route.strip('/')/'index.html'
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(redirect)
(out/'.nojekyll').write_text('')
print(f'Built {len(pages)+1} content routes and {len(calendar_policy["retired"])} calendar redirects, {len(index)} searchable pages and posts.')
