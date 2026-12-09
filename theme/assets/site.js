const toggle = document.querySelector('#header-search-toggle');
if (toggle) {
  toggle.setAttribute('role','button');
  toggle.setAttribute('tabindex','0');
  toggle.setAttribute('aria-controls','header-search');
  toggle.setAttribute('aria-expanded','false');
  toggle.addEventListener('click', () => {
    requestAnimationFrame(() => {
      const panel = document.getElementById('header-search');
      const open = panel.classList.contains('toggled');
      toggle.setAttribute('aria-expanded', String(open));
      if (open) {
        // The theme closes navigation when opening search.
        const navigation = document.getElementById('site-navigation');
        navigation?.querySelector('.menu-toggle')?.setAttribute('aria-expanded', 'false');
        navigation?.querySelector('#primary-menu')?.setAttribute('aria-expanded', 'false');
        panel.querySelector('input[type=search]')?.focus();
      }
    });
  });
  toggle.addEventListener('keydown', e => {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle.click(); }
  });
}
const results = document.getElementById('local-search-results');
if (results) {
  const q = new URLSearchParams(location.search).get('s')?.trim() || '';
  document.querySelectorAll('input[name=s]').forEach(f => f.value = q);
  if (!q) results.textContent = 'Enter a search term.';
  else {
    const terms = q.toLocaleLowerCase().split(/\s+/);
    const base = new URL('../', location.href);
    fetch(new URL('search-index.json', base)).then(r => { if (!r.ok) throw Error(); return r.json(); }).then(pages => {
      const matches = pages.map(p => {
        const t=p.title.toLocaleLowerCase(), b=p.text.toLocaleLowerCase();
        return [p, terms.every(w => t.includes(w) || b.includes(w)) ? terms.reduce((n,w) => n + (t.includes(w) ? 4 : 1),0) : 0];
      }).filter(p=>p[1]).sort((a,b)=>b[1]-a[1]);
      results.textContent = matches.length ? `${matches.length} result${matches.length === 1 ? '' : 's'} for “${q}”` : `No results for “${q}”`;
      const list = document.createElement('ul');
      for (const [p] of matches) {
        const item = document.createElement('li'), link = document.createElement('a');
        link.href = new URL(p.route, base).href;
        link.textContent = p.title;
        item.append(link); list.append(item);
      }
      results.append(list);
    }).catch(() => { results.textContent = 'Search is unavailable. Please use the course menu.'; });
  }
}
