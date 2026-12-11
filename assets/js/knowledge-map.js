(() => {
  const svg = document.querySelector('[data-km-svg]');
  if (!svg) return;
  const NS = 'http://www.w3.org/2000/svg';
  const s = (tag, a, t) => { const n = document.createElementNS(NS, tag); for (const k in a) n.setAttribute(k, String(a[k])); if (t !== undefined) n.textContent = t; return n; };
  const el = (tag, text, cls) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = text; return n; };

  const COLS = [
    ['definition', 'Definitions', 'what is encoded'],
    ['assumption', 'Assumptions', 'how it is read'],
    ['theorem', 'Theorems', 'what is proved'],
    ['evidence', 'Evidence', 'where to check it'],
    ['open_problem', 'Open boundaries', 'what does not follow'],
  ];
  const STATUS = {
    published_source: ['source published', 'var(--green)'], source_present: ['source present', 'var(--green)'],
    review_pending: ['review pending', 'var(--gold)'], semantic_review_pending: ['semantic review pending', 'var(--gold)'],
    open: ['open', 'var(--rose)'],
  };
  const REL = { depends_on: 'uses', interpreted_under: 'read under', source_evidence: 'source', not_implied_by: 'not implied by' };
  const wrap = (text, n) => { const out = ['']; text.split(' ').forEach(w => { if ((out[out.length - 1] + ' ' + w).trim().length > n) out.push(w); else out[out.length - 1] = (out[out.length - 1] + ' ' + w).trim(); }); if (out.length > 2) out[1] = out[1].slice(0, n - 1) + '…'; return out; };
  const W = 1200, colW = W / COLS.length, boxW = colW - 76, boxH = 92, TOP = 58;

  fetch('data/public/graph.json').then(r => r.json()).then(g => {
    const pos = {};
    COLS.forEach(([kind], ci) => g.nodes.filter(n => n.kind === kind).forEach((n, i) => { pos[n.id] = { x: ci * colW + 18, y: TOP + 84 + i * (boxH + 26), n }; }));
    const rows = Math.max(1, ...COLS.map(([k]) => g.nodes.filter(n => n.kind === k).length));
    const H = TOP + 84 + rows * (boxH + 26) + 70;
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    const defs = s('defs');
    const m = s('marker', { id: 'km-ar', viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' });
    m.append(s('path', { d: 'M0,0L10,5L0,10z', fill: 'context-stroke' }));
    defs.append(m);
    svg.replaceChildren(defs, ...COLS.map(([, title, sub], i) => {
      const b = s('g');
      b.append(s('rect', { x: i * colW, y: 0, width: colW, height: H, fill: i % 2 ? 'rgba(159,195,222,.035)' : 'none' }),
        s('text', { x: i * colW + 18, y: 22, class: 'km-stage' }, `${i + 1} · ${title}`),
        s('text', { x: i * colW + 18, y: 39, class: 'km-sub' }, sub));
      return b;
    }));
    g.edges.forEach(e => {
      const a = pos[e.from], b = pos[e.to];
      if (!a || !b) return;
      const fwd = a.x < b.x;
      const span = Math.round(Math.abs(a.x - b.x) / colW);
      const color = e.relation === 'not_implied_by' ? 'var(--rose)' : e.relation === 'interpreted_under' ? 'var(--gold)' : 'var(--cyan)';
      let d, lx, ly;
      if (span > 1) { // skip over the boxes in between: arc above (or below for "does not follow")
        const below = e.relation === 'not_implied_by';
        const ax = a.x + boxW / 2, bx = b.x + boxW / 2;
        const ay = below ? a.y + boxH : a.y, by = below ? b.y + boxH : b.y, lift = below ? 62 : -62;
        d = `M${ax},${ay}C${ax},${ay + lift} ${bx},${by + lift} ${bx},${by}`;
        lx = (ax + bx) / 2; ly = ay + lift * 0.75 + (below ? 12 : -4);
      } else {
        const x1 = fwd ? a.x + boxW : a.x, x2 = fwd ? b.x : b.x + boxW, y1 = a.y + boxH / 2, y2 = b.y + boxH / 2, mx = (x1 + x2) / 2;
        d = `M${x1},${y1}C${mx},${y1} ${mx},${y2} ${x2},${y2}`;
        lx = mx; ly = (y1 + y2) / 2 - 8;
      }
      const path = s('path', { d, fill: 'none', stroke: color, 'stroke-width': 2, 'marker-end': 'url(#km-ar)', 'data-from': e.from, 'data-to': e.to });
      if (e.relation === 'not_implied_by') path.setAttribute('stroke-dasharray', '5 5');
      svg.append(path, s('text', { x: lx, y: ly, 'text-anchor': 'middle', class: 'km-rel', 'data-from': e.from, 'data-to': e.to }, REL[e.relation] || e.relation));
    });
    Object.values(pos).forEach(({ x, y, n }) => {
      const [label, color] = STATUS[n.status] || [n.status.replace(/_/g, ' '), 'var(--muted)'];
      const box = s('g', { class: 'km-n', tabindex: 0, role: 'button', 'data-id': n.id, 'aria-label': n.title + ': ' + label });
      box.append(s('rect', { x, y, width: boxW, height: boxH, rx: 7, stroke: color }),
        s('text', { x: x + 12, y: y + 20, class: 'km-id' }, n.id),
        ...wrap(n.title, 22).slice(0, 2).map((line, i) => s('text', { x: x + 12, y: y + 40 + i * 17, class: 'km-t' }, line)),
        s('circle', { cx: x + 16, cy: y + 77, r: 4.5, fill: color }),
        s('text', { x: x + 26, y: y + 81, class: 'km-st', fill: color }, label),
        s('title', {}, n.title));
      svg.append(box);
    });

    const panel = document.querySelector('[data-km-panel]');
    const show = id => {
      const { n } = pos[id];
      const [label, color] = STATUS[n.status] || [n.status, 'var(--muted)'];
      const chip = el('span', label, 'km-chip'); chip.style.background = color;
      const rels = g.edges.filter(e => e.from === id || e.to === id).map(e => e.from === id ? `${REL[e.relation] || e.relation} → ${e.to}` : `${e.from} ${REL[e.relation] || e.relation} → this`);
      const src = el('a', 'Open the source'); src.href = n.source;
      panel.replaceChildren(chip, el('h3', `${n.id} ${n.title}`), el('p', n.public_summary), el('p', 'Connections: ' + (rels.join(' · ') || 'none'), 'km-meta'), src);
      svg.querySelectorAll('.km-n').forEach(b => b.classList.toggle('sel', b.dataset.id === id));
    };
    const focus = id => {
      const keep = new Set(id ? [id] : []);
      if (id) g.edges.forEach(e => { if (e.from === id || e.to === id) { keep.add(e.from); keep.add(e.to); } });
      svg.querySelectorAll('[data-id]').forEach(b => b.classList.toggle('dim', !!id && !keep.has(b.dataset.id)));
      svg.querySelectorAll('[data-from]').forEach(p => p.classList.toggle('dim', !!id && !(p.dataset.from === id || p.dataset.to === id)));
    };
    svg.addEventListener('click', e => { const b = e.target.closest('.km-n'); if (b) show(b.dataset.id); });
    svg.addEventListener('keydown', e => { const b = e.target.closest('.km-n'); if (b && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); show(b.dataset.id); } });
    svg.addEventListener('mouseover', e => { const b = e.target.closest('.km-n'); focus(b ? b.dataset.id : null); });
    svg.addEventListener('mouseleave', () => focus(null));
    show('THM-001');
  }).catch(() => { svg.replaceChildren(s('text', { x: 20, y: 30, fill: 'currentColor' }, 'The knowledge graph could not be loaded.')); });
})();
