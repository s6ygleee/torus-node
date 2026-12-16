(() => {
  const hero = document.querySelector('main .page-hero .shell');
  if (!hero || document.querySelector('main .framework-toc')) return;
  const heads = [...document.querySelectorAll('main section h2')].filter(h => !h.closest('.page-hero') && h.textContent.trim());
  if (heads.length < 3) return;
  const slug = t => t.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 48);
  const nav = document.createElement('nav');
  nav.className = 'page-index';
  nav.setAttribute('aria-label', 'On this page');
  for (const h of heads) {
    const target = h.closest('section[id]') || h;
    if (!target.id) target.id = slug(h.textContent);
    const a = document.createElement('a');
    a.href = '#' + target.id;
    a.textContent = h.textContent.trim().replace(/\s+/g, ' ');
    nav.append(a);
  }
  hero.append(nav);
})();
