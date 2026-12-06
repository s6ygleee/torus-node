(() => {
  const stats = document.querySelector('[data-glance-stats]');
  if (!stats) return;
  const get = url => fetch(url).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); });
  const LABEL = { open: 'open', proved: 'proved in Lean', conditional: 'conditional', internal: 'declared choice' };

  Promise.all([get('data/public/logic-chain.json'), get('data/public/literature-watch.json').catch(() => null)]).then(([d, watch]) => {
    const n = st => d.predictions.filter(p => p.status === st).length;
    const critical = [...d.nodes, ...d.junctions].filter(x => x.importance === 'critical' && x.status === 'open').length;
    const values = [[n('refuted'), 'predictions refuted'], [n('consistent'), 'consistent with data'], [n('untested'), 'awaiting experiments'], [critical, 'critical open links']];
    stats.replaceChildren(...values.map(([v, t]) => {
      const div = document.createElement('div');
      const strong = document.createElement('strong'); strong.textContent = String(v);
      const span = document.createElement('span'); span.textContent = t;
      div.append(strong, span); return div;
    }));
    const byId = Object.fromEntries(d.nodes.map(x => [x.id, x]));
    document.querySelectorAll('[data-glance-chain] a[href*="#LC-"]').forEach(a => {
      const node = byId[a.hash.slice(1)];
      if (!node) return;
      a.parentElement.className = 'st-' + node.status;
      if (node.id !== 'LC-09') a.querySelector('span').textContent = LABEL[node.status];
    });
    const meta = document.querySelector('[data-glance-meta]');
    meta.textContent = 'Logic-chain snapshot ' + d.updated_at.slice(0, 10) + (watch ? ' · literature watch ' + watch.updated_at.slice(0, 10) : '') + ' · based on ' + d.manuscript.label + '.';
  }).catch(() => {});
})();
