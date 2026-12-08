#!/usr/bin/env python3
"""Check all local references and fail closed on anything resembling raw protected data."""
from bs4 import BeautifulSoup as B
from pathlib import Path
from urllib.parse import urlsplit,unquote
import json,re
root=Path(__file__).resolve().parents[1]
out=root/'dist'
manifest=json.loads((root/'content/manifest.json').read_text())
legacy_aliases=json.loads((root/'content/legacy-link-aliases.json').read_text())
calendar_policy=json.loads((root/'content/calendar-policy.json').read_text())
page_policy=json.loads((root/'content/page-policy.json').read_text())
post_policy=json.loads((root/'content/post-policy.json').read_text())
retired_calendar_routes={entry['path'] for entry in calendar_policy['retired']}
retired_page_targets={entry['path']:entry['target'] for entry in page_policy['retired']}
retired_redirect_routes=retired_calendar_routes|set(retired_page_targets)
removed_pages=page_policy.get('removed',[])
removed_page_routes={entry['path'] for entry in removed_pages}
connections=json.loads((root/'content/connections/index.json').read_text())
assert all(route in manifest for route in ['/', '/syllabus/', '/spring-2026-calendar/', '/readings/'])
assert (out/'search-index.json').exists()
assert {route for route,entry in manifest.items() if entry['type']=='post'}=={post_policy['active']['path']}, 'Publish only the course-availability announcement'
# The original inventory stays intact; every exception must name a retired page.
assert len(retired_page_targets)==len(page_policy['retired']), 'Duplicate retired page'
assert all(route in manifest and manifest[route]['type']=='page' and manifest[route]['source']==source for route,source in post_policy['preserved_pages'].items() if route not in set(retired_page_targets)|removed_page_routes), 'Keep every non-retired course page'
for entry in page_policy['retired']:
    assert post_policy['preserved_pages'].get(entry['path'])==entry['source'], 'Unknown retired page'
    assert entry['path'] not in manifest, 'Retired page remains published'
    assert entry['target'] in manifest and manifest[entry['target']]['type']=='page', 'Redirect target must be a current page'
    assert not (root/'content'/entry['source']).exists(), 'Retired source remains'
# Removed pages deliberately have no redirect, copy, or search entry.
assert len(removed_page_routes)==len(removed_pages)
for entry in removed_pages:
    assert post_policy['preserved_pages'].get(entry['path'])==entry['source']
    assert entry['path'] not in manifest
    assert not (root/'content'/entry['source']).exists()
    assert not (out/entry['path'].strip('/')/'index.html').exists()
for entry in post_policy['retired_posts']+post_policy['retired_archives']:
    assert entry['path'] not in manifest
    assert not (root/'content'/entry['source']).exists(), 'Retired source remains'
    assert not (out/entry['path'].strip('/')/'index.html').exists(), 'Retired output remains'
search=json.loads((out/'search-index.json').read_text())
search_routes=[entry['route'] for entry in search]
assert len(search_routes)==len(set(search_routes)), 'Duplicate routes in search'
assert 'connections/' in search_routes, 'Connections is missing from search'
assert {route for route,entry in manifest.items() if 'calendar' in entry['title'].lower()}=={calendar_policy['current']}, 'Publish only the latest calendar'
assert not any(route.lstrip('/') in search_routes for route in retired_redirect_routes|removed_page_routes), 'Retired pages must not appear in search'
bad=[]
for f in out.rglob('*'):
    if not f.is_file():continue
    if f.suffix.lower() in {'.xml','.pdf','.wav','.mp3','.docx','.xlsx','.zip'}:bad.append(f.name)
    if f.suffix!='.html':continue
    s=B(f.read_text(),'lxml')
    menu_links=s.select('#menu-item-2617 > ul.sub-menu > li > a[href$="connections/"]')
    route='/'+f.relative_to(out).parent.as_posix().strip('/')+'/'
    if route in retired_calendar_routes:
        expected='../'+calendar_policy['current'].lstrip('/')
        refresh=s.select_one('meta[http-equiv=refresh]')
        assert refresh and refresh.get('content')=='0; url='+expected, f'Incorrect redirect: {route}'
        assert s.select_one('meta[name=robots][content=noindex]') and not s.select('table')
        assert s.select_one('a[href]')['href']==expected
    if route in retired_page_targets:
        layers=route.strip('/').count('/')+1 if route.strip('/') else 0
        expected='../'*layers+retired_page_targets[route].lstrip('/')
        canonical='https://gregconradismith.github.io/apsc453-science-and-authority-blog'+retired_page_targets[route]
        refresh=s.select_one('meta[http-equiv=refresh]')
        assert refresh and refresh.get('content')=='0; url='+expected, f'Incorrect retired page redirect: {route}'
        assert s.select_one('meta[name=robots][content=noindex]') and not s.select('article,table')
        assert s.select_one('link[rel=canonical]')['href']==canonical
        assert s.select_one('a[href]')['href']==expected
    if route not in retired_redirect_routes:
        gallery=s.select('#menu-item-3121 > a')
        assert len(gallery)==1 and gallery[0].get_text(strip=True)=='Gallery'
        assert gallery[0]['href'].endswith('gallery/'), 'Gallery navigation must use the current SA page'
    if route not in retired_redirect_routes and len(menu_links)!=1:
        bad.append(f'{f.relative_to(out)} must have one Resources > Connections link')
    for article in s.select('article.type-post'):
        assert article.get('id')=='post-'+str(post_policy['active']['ID']), f'Historical post content remains on {f}'
    for link in s.select('a[href]'):
        url=urlsplit(link['href'])
        course_path=url.path.rstrip('/')+'/'
        if (url.hostname=='apsc450computationalneuroscience.wordpress.com'
            or (url.hostname=='gregconradismith.github.io' and course_path.startswith('/computational-neuroscience-blog/'))
            or (url.hostname=='github.com' and course_path.startswith(('/gregconradismith/computational-neuroscience-blog/','/gregconradismith/computational-neuroscience-blog-private/')))):
            bad.append(f'{f.relative_to(out)} links into the separate CN course')
        if any(course_path.endswith(route) for route in removed_page_routes):
            bad.append(f'{f.relative_to(out)} links to a removed page')
        if 'roster' in url.path.lower():
            bad.append(f'{f.relative_to(out)} links to a roster')
        if link['href'] in legacy_aliases:
            bad.append(f'{f.relative_to(out)} still links to a migrated course/profile URL')
        if url.hostname=='subscribe.wordpress.com' or (url.hostname=='wordpress.com' and 'footer_custom_svg' in url.query):
            bad.append(f'{f.relative_to(out)} still has an obsolete WordPress interface link')
    if s.select('a[href^="https://scienceauthority.wordpress.com/readings"]'):
        bad.append(f'{f.relative_to(out)} still links to the WordPress readings gate')
    if s.select_one('.wordpress-follow-button, .widget_blog_subscription, .wp-block-jetpack-subscriptions'):
        bad.append(f'{f.relative_to(out)} has an obsolete subscription widget')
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
private_prefix='https://github.com/gregconradismith/apsc453-science-and-authority-private/blob/main/docs/'
assert len(pdf_links)>=60, 'Readings bibliography is missing private PDF links'
assert all(url.startswith(private_prefix) and url.endswith('.pdf') for url in pdf_links), 'Every reading PDF must stay in the private companion'
assert readings.select_one('a[href$="readings/"][aria-current="page"]'), 'Readings menu must identify the current page'
connections_page=B((out/'connections/index.html').read_text(),'lxml')
assert connections_page.select_one('#menu-item-connections a[aria-current="page"]'), 'Connections menu must identify the current page'
for entry in connections:
    route=f'connections/{entry["slug"]}/'
    assert route in search_routes, f'{route} is missing from search'
    assert any(a['href'].endswith(route) for a in connections_page.select('#main a[href]')), f'{route} is missing from the Connections index'
    note=B((out/route/'index.html').read_text(),'lxml')
    assert any(a['href']==entry['source_url'] for a in note.select('#main a[href]')), f'{route} is missing its original source'
    course_links=note.select('#course-fit a[href]')
    assert course_links and all(not urlsplit(a['href']).scheme and not urlsplit(a['href']).netloc for a in course_links), f'{route} needs local course connections'
print(f'Checked every rendered HTML route and local file reference; no protected files in output.')
print(f'Checked Connections navigation, index, search, and course placement for {len(connections)} notes.')
