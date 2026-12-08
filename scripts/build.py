#!/usr/bin/env python3
"""Build portable static pages from the editable WordPress-theme HTML snapshots."""
from pathlib import Path
import argparse,json,re,shutil
from html import escape
from bs4 import BeautifulSoup as B
from connections import render_connections

parser=argparse.ArgumentParser()
parser.add_argument('--output',default='dist')
a=parser.parse_args()
root=Path(__file__).resolve().parents[1]
out=root/a.output
out.mkdir(parents=True,exist_ok=True)
# Do not leave deleted posts or archive copies in incremental output.
for stale in out.rglob('*.html'):stale.unlink()
manifest=json.loads((root/'content/manifest.json').read_text())
calendar_policy=json.loads((root/'content/calendar-policy.json').read_text())
page_policy=json.loads((root/'content/page-policy.json').read_text())

# An explicitly removed page must not survive as an empty directory listing in
# local previews after an incremental build. Unexpected remaining files fail.
for entry in page_policy.get('removed',[]):
    removed=out/entry['path'].strip('/')
    if removed.exists():removed.rmdir()

post_policy=json.loads((root/'content/post-policy.json').read_text())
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
    # Every sidebar lists only active announcements, never imported post snapshots.
    for widget in soup.select('.widget_recent_entries'):
        widget.clear()
        heading=soup.new_tag('h2',attrs={'class':'widget-title'});heading.string='Announcements';widget.append(heading)
        ul=soup.new_tag('ul');li=soup.new_tag('li')
        link=soup.new_tag('a',href='@@BASE@@'+post_policy['active']['path'].lstrip('/'))
        link.string=post_policy['active']['title'];li.append(link);ul.append(li);widget.append(ul)
    add_connections_navigation(route,soup)
    # Keep reviewed responsive overrides separate from the imported theme assets.
    style=soup.new_tag('link',rel='stylesheet',href='@@BASE@@assets/site.css')
    soup.head.append(style)
    layers=route.strip('/').count('/')+1 if route.strip('/') else 0
    dest=out/route.strip('/')/'index.html'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(str(soup).replace('@@BASE@@','../'*layers or './'),'utf8')
    return soup

pages={route:{**entry,'html':(root/'content'/entry['source']).read_text()} for route,entry in manifest.items()}
pages.update(render_connections(root,manifest))
# Build announcement listings from the sole active post, replacing cached old excerpts.
active=B(pages[post_policy['active']['path']]['html'],'lxml').select_one('#main article')
for route in post_policy['listing_routes']:
    soup=B(pages[route]['html'],'lxml');main=soup.select_one('#main');main.clear()
    header=soup.new_tag('header',attrs={'class':'page-header'})
    heading=soup.new_tag('h1',attrs={'class':'page-title'});heading.string=pages[route]['title'];header.append(heading);main.append(header)
    card=B(str(active),'html.parser').article
    title=card.select_one('.entry-title');label=title.get_text();title.clear()
    link=soup.new_tag('a',href='@@BASE@@'+post_policy['active']['path'].lstrip('/'));link.string=label;title.append(link)
    main.append(card);pages[route]['html']=str(soup)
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
    canonical='https://gregconradismith.github.io/apsc453-science-and-authority-blog'+calendar_policy['current']
    redirect='<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url='+target+'"><link rel="canonical" href="'+canonical+'"><title>Current course calendar</title></head><body><p>Only the current calendar is maintained. <a href="'+target+'">Open the Spring 2026 calendar</a>.</p></body></html>'
    dest=out/route.strip('/')/'index.html'
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(redirect)
# Explicitly retired draft pages keep bookmarks working without entering search.
for entry in page_policy['retired']:
    route=entry['path']
    layers=route.strip('/').count('/')+1 if route.strip('/') else 0
    target='../'*layers+entry['target'].lstrip('/')
    canonical='https://gregconradismith.github.io/apsc453-science-and-authority-blog'+entry['target']
    title=manifest[entry['target']]['title']
    redirect=('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
              '<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url='+escape(target,quote=True)+'">'
              '<link rel="canonical" href="'+escape(canonical,quote=True)+'"><title>'+escape(title)+'</title></head>'
              '<body><p>This page has moved. <a href="'+escape(target,quote=True)+'">Open the current '+escape(title.lower())+'</a>.</p></body></html>')
    dest=out/route.strip('/')/'index.html'
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(redirect)
(out/'.nojekyll').write_text('')
print(f'Built {len(pages)+1} content routes and {len(calendar_policy["retired"])} calendar redirects and {len(page_policy["retired"])} retired page redirects, {len(index)} searchable pages and posts.')
