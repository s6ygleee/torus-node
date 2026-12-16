(() => {
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.querySelector('.site-nav');

  if (toggle && nav) {
    function setOpen(open) {
      nav.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
    }
    toggle.addEventListener('click', () => setOpen(!nav.classList.contains('open')));
    nav.addEventListener('click', event => {
      if (event.target.closest('a')) setOpen(false);
    });
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && nav.classList.contains('open')) {
        setOpen(false);
        toggle.focus();
      }
    });
    document.addEventListener('click', event => {
      if (!event.target.closest('.nav-wrap')) setOpen(false);
    });
    nav.closest('.nav-wrap').addEventListener('focusout', event => {
      if (event.relatedTarget && !event.currentTarget.contains(event.relatedTarget)) setOpen(false);
    });
    window.matchMedia('(max-width: 980px)').addEventListener('change', () => setOpen(false));
    document.documentElement.classList.add('menu-ready');
  }

  const page = location.pathname.split('/').pop() || 'index.html';
  const contents = document.querySelector('.framework-toc');
  if (contents) {
    const desktop = window.matchMedia('(min-width: 981px)');
    const setContentsLayout = () => { contents.open = desktop.matches; };
    setContentsLayout();
    desktop.addEventListener('change', setContentsLayout);
  }
  document.querySelectorAll('.site-nav a').forEach((link) => {
    const href = link.getAttribute('href');
    if (href === page || (page === '' && href === 'index.html')) {
      link.setAttribute('aria-current', 'page');
    }
  });

  document.querySelectorAll('[data-year]').forEach((node) => {
    node.textContent = String(new Date().getFullYear());
  });

  // Markdown files are served as raw text: open the formatted GitHub view instead.
  document.addEventListener('click', (event) => {
    const link = event.target.closest('a[href^="docs/"]');
    if (!link) return;
    const href = link.getAttribute('href');
    if (/\.md(#|$)/.test(href)) link.href = 'https://github.com/s6ygleee/torus-node/blob/main/' + href;
  }, true);

})();
