(() => {
  const svg = document.querySelector('[data-cx-svg]');
  if (!svg) return;
  const NS = 'http://www.w3.org/2000/svg';
  const s = (tag, attrs, text) => {
    const n = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs || {})) n.setAttribute(k, String(v));
    if (text !== undefined) n.textContent = text;
    return n;
  };
  const el = (tag, text) => { const n = document.createElement(tag); if (text !== undefined) n.textContent = text; return n; };
  const a = (text, href) => { const n = el('a', text); n.href = href; return n; };
  const get = url => fetch(url).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); });
  const clip = (t, n) => t.length > n ? t.slice(0, n - 1) + '…' : t;
  const COLS = [20, 290, 600, 880];
  const COLOR = { work: 'var(--green)', pred: 'var(--gold)', exp: 'var(--cyan)', paper: 'var(--violet)' };

  Promise.all([get('assets/data/research-records.json'), get('data/public/logic-chain.json'), get('data/public/experiments.json'), get('data/public/literature-watch.json').catch(() => ({ queries: [] }))])
    .then(([rec, chain, exps, watch]) => {
      const nodes = [];
      const edges = [];
      const add = (id, col, label, kind, href) => { nodes.push({ id, col, label, kind, href }); };
      rec.series.forEach(x => add(x.id, 0, x.label || x.title, 'work', (x.versions.find(v => v.current) || x.versions[x.versions.length - 1] || {}).url || 'research-record.html'));
      add('logic-chain', 0, 'Public logic chain', 'work', 'logic-chain.html');
      const preds = chain.predictions.filter(p => p.experiments.length || watch.queries.some(q => q.predictions.includes(p.id)));
      preds.forEach(p => { add(p.id, 1, p.id + ' ' + p.title, 'pred', 'logic-chain.html#' + p.id); edges.push(['logic-chain', p.id]); });
      rec.series_relations.forEach(r => edges.push([r.source, r.target]));
      exps.experiments.forEach(x => { add(x.id, 2, x.name, 'exp', x.sources[0].url); x.predictions.forEach(p => edges.push([p, x.id])); });
      watch.queries.forEach(q => q.entries.slice(0, 2).forEach(e => {
        const id = 'arxiv:' + e.arxiv;
        if (!nodes.some(n => n.id === id)) add(id, 3, (e.new ? 'New · ' : '') + e.published + ' ' + e.title, 'paper', e.url);
        q.predictions.forEach(p => edges.push([p, id]));
      }));
      const rows = [0, 0, 0, 0];
      nodes.forEach(n => { n.x = COLS[n.col]; n.y = 40 + rows[n.col]++ * 46; });
      const H = Math.max(...rows) * 46 + 60;
      svg.setAttribute('viewBox', `0 0 1200 ${H}`);
      const by = Object.fromEntries(nodes.map(n => [n.id, n]));
      svg.replaceChildren(...['Torus-Node works', 'Predictions', 'Experiments', 'Recent related papers'].map((t, i) => s('text', { x: COLS[i], y: 18, class: 'cx-head' }, t)));
      edges.forEach(([f, t]) => {
        const A = by[f], B = by[t]; if (!A || !B) return;
        const x1 = A.x + 250, y1 = A.y, x2 = B.x, y2 = B.y, m = (x1 + x2) / 2;
        svg.append(s('path', { d: `M${x1},${y1}C${m},${y1} ${m},${y2} ${x2},${y2}`, fill: 'none', stroke: COLOR[B.kind], 'stroke-width': 1.3, opacity: .55 }));
      });
      nodes.forEach(n => {
        const g = s('a', { href: n.href });
        g.append(s('rect', { x: n.x, y: n.y - 16, width: 250, height: 32, rx: 6, fill: 'rgba(8,21,37,.96)', stroke: COLOR[n.kind] }),
          s('text', { x: n.x + 10, y: n.y + 4, class: 'cx-label' }, clip(n.label, 38)));
        g.append(s('title', {}, n.label));
        svg.append(g);
      });
      const list = document.querySelector('[data-cx-papers]');
      list.replaceChildren(...watch.queries.flatMap(q => q.entries.map(e => {
        const tr = el('tr');
        const t = el('td'); t.append(a(e.title, e.url)); t.dataset.l = 'Paper';
        [[e.published, 'Date'], [q.predictions.join(', '), 'Related to'], [e.new ? 'new' : '', 'Since last run']].forEach(([v, l]) => { const td = el('td', v); td.dataset.l = l; tr.append(td); });
        tr.prepend(t); return tr;
      })));
      document.querySelector('[data-cx-meta]').textContent = 'Literature watch ' + (watch.updated_at || 'not yet run').slice(0, 10) + ' via the arXiv API; experiments checked ' + exps.experiments.map(x => x.checked).sort().pop() + '.';
    })
    .catch(() => { document.querySelector('[data-cx-meta]').textContent = 'The connection data could not be loaded.'; });
})();
