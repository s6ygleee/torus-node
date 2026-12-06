(() => {
  const svg = document.querySelector('[data-lc-svg]');
  if (!svg) return;
  const NS = 'http://www.w3.org/2000/svg';
  const NAME = { proved: 'Proved (finite)', conditional: 'Conditional', open: 'Open', consistent: 'Consistent', untested: 'Untested', failed: 'Not reproduced', internal: 'Internal or declared' };
  const DASH = { open: '2 5', conditional: '7 5', internal: '3 3' };
  const color = status => 'var(--' + status + ')';

  const s = (tag, attrs, text) => {
    const node = document.createElementNS(NS, tag);
    for (const [key, value] of Object.entries(attrs || {})) node.setAttribute(key, String(value));
    if (text !== undefined) node.textContent = text;
    return node;
  };
  const el = (tag, text, className) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  };
  const dot = status => { const d = el('span', undefined, 'lc-dot'); d.style.background = color(status); return d; };

  const draw = data => {
    const preds = data.predictions.map(p => ({ ...p, x: 1010, w: 220, h: 40, prediction: true }));
    const all = [...data.nodes, ...preds];
    const by = Object.fromEntries(all.map(n => [n.id, n]));

    const defs = s('defs');
    const marker = s('marker', { id: 'lc-ar', viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' });
    marker.append(s('path', { d: 'M0,0L10,5L0,10z', fill: 'context-stroke' }));
    defs.append(marker);
    svg.replaceChildren(defs,
      s('text', { class: 'lc-lbl', x: 1010, y: 18 }, 'Outputs of the V11 route'),
      s('text', { class: 'lc-lbl', x: 1010, y: 398 }, 'Outputs of the V1 route'));

    for (const p of preds) {
      const a = by[p.from];
      const x1 = a.x + a.w, y1 = a.y + a.h / 2, x2 = p.x, y2 = p.y + p.h / 2, mx = x1 + (x2 - x1) * 0.55;
      svg.append(s('path', { d: `M${x1},${y1}C${mx},${y1} ${mx},${y2} ${x2},${y2}`, fill: 'none', stroke: color(p.status), 'stroke-width': 1.6, opacity: 0.75 }));
    }
    for (const e of data.edges) {
      const a = by[e.from], b = by[e.to];
      const vertical = Math.abs(a.x - b.x) < 40;
      let x1, y1, x2, y2, d;
      if (vertical) {
        x1 = x2 = a.x + a.w / 2;
        y1 = a.y > b.y ? a.y : a.y + a.h;
        y2 = a.y > b.y ? b.y + b.h : b.y;
        d = `M${x1},${y1}L${x2},${y2}`;
      } else {
        x1 = a.x + a.w; y1 = a.y + a.h / 2; x2 = b.x; y2 = b.y + b.h / 2;
        const mx = (x1 + x2) / 2;
        d = `M${x1},${y1}C${mx},${y1} ${mx},${y2} ${x2},${y2}`;
      }
      const path = s('path', { d, fill: 'none', stroke: e.status === 'proved' ? 'currentColor' : color(e.status), 'stroke-width': e.status === 'proved' ? 3 : 2.4, 'marker-end': 'url(#lc-ar)' });
      if (DASH[e.status]) path.setAttribute('stroke-dasharray', DASH[e.status]);
      svg.append(path);
      if (e.label) svg.append(s('text', { class: 'lc-lbl', x: vertical ? x1 + 8 : (x1 + x2) / 2, y: (y1 + y2) / 2 - 6, 'text-anchor': vertical ? 'start' : 'middle' }, e.label));
    }
    for (const n of all) {
      const g = s('g', { class: 'lc-n', tabindex: 0, role: 'button', 'data-id': n.id, 'aria-label': n.title + ': ' + NAME[n.status] });
      const rect = s('rect', { x: n.x, y: n.y, width: n.w, height: n.h, rx: 5, stroke: color(n.status) });
      if (!n.prediction && DASH[n.status]) rect.setAttribute('stroke-dasharray', DASH[n.status]);
      g.append(rect);
      if (n.prediction) {
        g.append(s('circle', { cx: n.x + 14, cy: n.y + n.h / 2, r: 6, fill: color(n.status) }),
          s('text', { x: n.x + 28, y: n.y + n.h / 2 + 4 }, n.title));
      } else {
        g.append(s('circle', { cx: n.x + n.w - 11, cy: n.y + 11, r: 5, fill: color(n.status) }),
          s('text', { class: 't', x: n.x + 10, y: n.y + 19 }, n.title),
          ...n.lines.map((line, i) => s('text', { x: n.x + 10, y: n.y + 36 + i * 15 }, line)));
      }
      svg.append(g);
    }
    for (const j of data.junctions) {
      const g = s('g', { class: 'lc-jn' });
      g.append(s('rect', { x: j.x - 13, y: j.y - 13, width: 26, height: 26, transform: `rotate(45 ${j.x} ${j.y})`, fill: 'var(--ink)' }),
        s('text', { x: j.x, y: j.y + 4, 'text-anchor': 'middle' }, j.id.replace('BR-', 'B')));
      svg.append(g);
    }
    return by;
  };

  const panelFor = (panel, n) => {
    const tag = el('span', NAME[n.status], 'lc-tag');
    tag.style.background = color(n.status);
    const dl = el('dl');
    const rows = n.prediction
      ? [['ID', n.id], ['Route', n.path], ['Model value', n.value], ['Comparison', n.comparison], ['Verdict', n.verdict], ['Conditions and experiments', n.experiment]]
      : [['ID', n.id], ['What it is', n.what], ['Evidence and limits', n.evidence], ['Branches', n.branches]];
    for (const [k, v] of rows) dl.append(el('dt', k), el('dd', v));
    panel.replaceChildren(tag, el('h3', n.title), dl);
  };

  const fill = data => {
    const by = draw(data);
    const panel = document.querySelector('[data-lc-panel]');
    const show = id => {
      svg.querySelectorAll('.lc-n').forEach(g => g.classList.toggle('sel', g.dataset.id === id));
      panelFor(panel, by[id]);
    };
    svg.addEventListener('click', e => { const g = e.target.closest('.lc-n'); if (g) show(g.dataset.id); });
    svg.addEventListener('keydown', e => {
      const g = e.target.closest('.lc-n');
      if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); show(g.dataset.id); }
    });
    show('LC-09');

    const count = st => data.predictions.filter(p => p.status === st).length;
    const verdict = [[count('refuted'), 'refuted predictions'], [count('consistent'), 'consistent, not refuted'], [count('untested'), 'untested'],
      [count('failed'), 'sectors not reproduced or without prediction'], [data.junctions.length, 'branch points'],
      [data.nodes.filter(n => n.status === 'open').length, 'open bridges']];
    document.querySelector('[data-lc-verdict]').replaceChildren(...verdict.map(([v, c]) => { const d = el('div'); d.append(el('strong', String(v)), el('span', c)); return d; }));

    const row = (cells, labels, statusCell) => {
      const tr = el('tr');
      cells.forEach((c, i) => { const td = el('td', c); td.dataset.l = labels[i]; tr.append(td); });
      const td = el('td', undefined, 'nowrap'); td.dataset.l = labels[labels.length - 1];
      td.append(dot(statusCell[0]), document.createTextNode(statusCell[1])); tr.append(td);
      return tr;
    };
    const pl = ['ID', 'Output', 'Route', 'Model value', 'Comparison', 'Verdict'];
    document.querySelector('[data-lc-predictions]').replaceChildren(...data.predictions.map(p => row([p.id, p.title, p.path, p.value, p.comparison], pl, [p.status, p.verdict])));
    const jl = ['Branch', 'Arms', 'What selects', 'Status'];
    document.querySelector('[data-lc-junctions]').replaceChildren(...data.junctions.map(j => row([j.id + ' ' + j.at, j.arms, j.selector], jl, [j.status, NAME[j.status]])));
    document.querySelector('[data-lc-rule]').textContent = data.reading_rule;
    document.querySelector('[data-lc-sources]').replaceChildren(...data.sources.map(src => { const li = el('li'); const a = el('a', src.label); a.href = src.url; li.append(a); return li; }));
    document.querySelector('[data-lc-status]').textContent = 'Snapshot ' + data.source_version + ', based on ' + data.manuscript.label;
  };

  fetch('data/public/logic-chain.json')
    .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(fill)
    .catch(() => { document.querySelector('[data-lc-status]').textContent = 'The snapshot could not be loaded. Open data/public/logic-chain.json directly.'; });
})();
